import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { once } from 'node:events';
import fs from 'node:fs/promises';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { createInterface } from 'node:readline';
import { fileURLToPath } from 'node:url';
import test from 'node:test';

const proxySource = fileURLToPath(new URL('../rat-race-origin.mjs', import.meta.url));
const buildMaintenance = fileURLToPath(new URL('../build-origin-maintenance.mjs', import.meta.url));

async function backend(handler) {
  const server = http.createServer(handler);
  server.listen(0, '127.0.0.1');
  await once(server, 'listening');
  return server;
}

test('readiness-gated handoff preserves in-flight requests without retaining idle sockets', async t => {
  const directory = await fs.mkdtemp(path.join(os.tmpdir(), 'rat-race-origin-'));
  t.after(() => fs.rm(directory, { recursive: true, force: true }));
  const proxy = path.join(directory, 'rat-race-origin.mjs');
  await fs.copyFile(proxySource, proxy);
  execFileSync(process.execPath, [buildMaintenance, directory]);
  let releaseSlowRequest;
  let signalSlowRequest;
  const slowStarted = new Promise(resolve => { signalSlowRequest = resolve; });
  let signalIdleClosed;
  const idleClosed = new Promise(resolve => { signalIdleClosed = resolve; });
  const old = await backend((request, response) => {
    if (request.url === '/') {
      response.end('old direct');
    } else if (request.url === '/slow') {
      releaseSlowRequest = () => response.end('old');
      signalSlowRequest();
    } else if (request.url === '/idle') {
      assert.equal(request.headers.connection, 'close');
      request.socket.once('close', signalIdleClosed);
      response.end('finished');
    } else if (request.url === '/maintenance-preview/') {
      response.writeHead(404).end('Not found');
    } else {
      response.end(JSON.stringify({ status: 'ready', release: 'old' }));
    }
  });
  let signalTimeoutStarted;
  const timeoutStarted = new Promise(resolve => { signalTimeoutStarted = resolve; });
  let signalTimeoutClosed;
  const timeoutClosed = new Promise(resolve => { signalTimeoutClosed = resolve; });
  const next = await backend((request, response) => {
    if (request.url === '/health/ready/') {
      response.end(JSON.stringify({ status: 'ready', release: 'new' }));
    } else if (request.url === '/timeout') {
      request.socket.once('close', signalTimeoutClosed);
      signalTimeoutStarted();
    } else if (request.url === '/signup/') {
      response.end('signup ready');
    } else {
      assert.equal(request.headers.host, 'dev.tgsrr.com');
      assert.equal(request.headers['x-forwarded-proto'], 'https');
      assert.equal(request.headers['cf-connecting-ip'], '1.1.1.1');
      assert.equal(request.headers['x-ratrace-preview-ingress'], 'a'.repeat(64));
      response.end('new');
    }
  });
  t.after(() => { old.closeAllConnections(); old.close(); next.closeAllConnections(); next.close(); });
  const reserve = await backend(() => {});
  const port = reserve.address().port;
  await new Promise(resolve => reserve.close(resolve));
  const state = path.join(directory, 'slot.txt');
  const args = [state, port, old.address().port, next.address().port];
  async function select(target, release) {
    const child = spawn(process.execPath, [proxy, 'select', ...args, target, 'dev.tgsrr.com', release], { stdio: 'ignore' });
    return (await once(child, 'exit'))[0];
  }
  assert.equal(await select(old.address().port, 'old'), 0);
  const processHandle = spawn(process.execPath, [proxy, 'serve', ...args, '5000'], { stdio: ['ignore', 'pipe', 'inherit'] });
  t.after(() => processHandle.kill());
  const lines = createInterface({ input: processHandle.stdout });
  await once(lines, 'line');
  const events = [];
  lines.on('line', line => events.push(JSON.parse(line)));
  const origin = `http://127.0.0.1:${port}`;
  const direct = `http://127.0.0.1:${old.address().port}`;
  const proxied = await fetch(origin);
  const original = await fetch(direct);
  assert.equal(proxied.headers.get('x-ratrace-origin-proxy'), '1');
  assert.equal(original.headers.get('x-ratrace-origin-proxy'), null);
  assert.equal(await proxied.text(), 'old direct');
  assert.equal(await original.text(), 'old direct');
  const preview = await fetch(origin + '/maintenance-preview/');
  assert.equal(preview.status, 404);
  assert.equal(await preview.text(), 'Not found');
  assert.equal(preview.headers.get('retry-after'), null);
  assert.equal(preview.headers.get('x-ratrace-maintenance'), null);
  const previewHead = await fetch(origin + '/maintenance-preview/', { method: 'HEAD' });
  assert.equal(previewHead.status, 404);
  assert.equal(await previewHead.text(), '');
  assert.equal(await (await fetch(origin + '/idle')).text(), 'finished');
  await idleClosed;
  const pending = fetch(origin + '/slow');
  await slowStarted;
  assert.notEqual(await select(next.address().port, 'incorrect'), 0);
  assert.equal((await fs.readFile(state, 'utf8')).trim(), String(old.address().port));
  const retiring = once(lines, 'line');
  assert.equal(await select(next.address().port, 'new'), 0);
  const result = await new Promise((resolve, reject) => {
    http.get(origin, { headers: {
      Host: 'dev.tgsrr.com',
      'X-Forwarded-Proto': 'https',
      'CF-Connecting-IP': '1.1.1.1',
      'X-RatRace-Preview-Ingress': 'a'.repeat(64),
    } }, async response => {
      assert.equal(response.headers['x-ratrace-preview-ingress'], undefined);
      let body = '';
      for await (const chunk of response) body += chunk;
      resolve(body);
    }).on('error', reject);
  });
  assert.equal(result, 'new');
  assert.equal(await (await fetch(origin + '/signup/')).text(), 'signup ready');
  await retiring;
  assert.deepEqual(events, [
    { event: 'origin-slot-retiring', slot: old.address().port, inFlight: 1 },
  ]);
  const retired = once(lines, 'line');
  releaseSlowRequest();
  assert.equal(await (await pending).text(), 'old');
  await retired;
  assert.deepEqual(events.at(-1), { event: 'origin-slot-drained', slot: old.address().port });
  const timedOut = fetch(origin + '/timeout');
  await timeoutStarted;
  assert.equal(await (await fetch(origin + '/signup/')).text(), 'signup ready');
  assert.equal((await timedOut).status, 503);
  await timeoutClosed;
  assert.equal(await (await fetch(origin + '/signup/')).text(), 'signup ready');
  assert.equal(await select('maintenance', ''), 0);
  const unavailable = await fetch(origin);
  assert.equal(unavailable.status, 503);
  assert.equal(unavailable.headers.get('x-ratrace-origin-proxy'), '1');
  assert.equal(unavailable.headers.get('retry-after'), '60');
  assert.equal(unavailable.headers.get('cache-control'), 'no-store');
  assert.equal(unavailable.headers.get('x-ratrace-maintenance'), '1');
  const maintenancePage = await unavailable.text();
  assert.match(maintenancePage, /<h2 id="maintenance-heading">Temporarily unavailable<\/h2>/);
  assert.match(maintenancePage, /data:font\/otf;base64,/);
  assert.match(maintenancePage, /data:font\/ttf;base64,/);
  assert.match(maintenancePage, /src="data:image\/png;base64,/);
  assert.doesNotMatch(maintenancePage, /<(?:link|script)\b|{%|(?:src|href)="(?!data:)/);
  const head = await fetch(origin, { method: 'HEAD' });
  assert.equal(head.status, 503);
  assert.equal(await head.text(), '');
  await fs.rm(state);
  assert.equal(await (await fetch(origin)).text(), maintenancePage);
  await fs.writeFile(state, String(next.address().port));
  next.closeAllConnections();
  await new Promise(resolve => next.close(resolve));
  const upstreamUnavailable = await fetch(origin);
  assert.equal(upstreamUnavailable.status, 503);
  assert.equal(await upstreamUnavailable.text(), maintenancePage);
  assert.equal(await (await fetch(direct)).text(), 'old direct');
});
