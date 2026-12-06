import fs from 'node:fs';
import http from 'node:http';
import { randomUUID } from 'node:crypto';

const loopback = '127.0.0.1';
const hopHeaders = new Set([
  'connection', 'keep-alive', 'proxy-authenticate', 'proxy-authorization',
  'proxy-connection', 'te', 'trailer', 'transfer-encoding', 'upgrade',
]);

function forwardHeaders(headers) {
  const excluded = new Set([
    ...hopHeaders, ...(headers.connection ?? '').toLowerCase().split(',').map(value => value.trim()),
  ]);
  return Object.fromEntries(Object.entries(headers).filter(([key]) => !excluded.has(key)));
}

function maintenance(response, page) {
  response.writeHead(503, {
    'Content-Type': 'text/html; charset=utf-8',
    'Cache-Control': 'no-store',
    'Retry-After': '60',
    'X-RatRace-Maintenance': '1',
  });
  response.end(page);
}

function serve(port, slots, state, upstreamIdleMs = 120_000) {
  const page = fs.readFileSync(new URL('./origin-maintenance.html', import.meta.url));
  const inFlight = new Map(slots.map(slot => [slot, 0]));
  let previousSlot = null;
  const server = http.createServer((request, response) => {
    response.setHeader('X-RatRace-Origin-Proxy', '1');
    let selected;
    try {
      selected = Number(fs.readFileSync(state, 'utf8').trim());
    } catch {
      return maintenance(response, page);
    }
    if (selected !== previousSlot) {
      if (inFlight.has(previousSlot)) {
        console.log(JSON.stringify({
          event: 'origin-slot-retiring', slot: previousSlot, inFlight: inFlight.get(previousSlot),
        }));
      }
      previousSlot = selected;
    }
    if (!slots.includes(selected)) return maintenance(response, page);

    const upstream = http.request({
      hostname: loopback, port: selected, path: request.url,
      method: request.method, headers: forwardHeaders(request.headers),
      agent: false,
    }, incoming => {
      const headers = forwardHeaders(incoming.headers);
      headers['x-ratrace-origin-proxy'] = '1';
      response.writeHead(incoming.statusCode, headers);
      incoming.on('error', error => response.destroy(error));
      incoming.pipe(response);
    });
    inFlight.set(selected, inFlight.get(selected) + 1);
    upstream.once('close', () => {
      const count = inFlight.get(selected) - 1;
      inFlight.set(selected, count);
      if (count === 0 && selected !== previousSlot) {
        console.log(JSON.stringify({ event: 'origin-slot-drained', slot: selected }));
      }
    });
    upstream.on('error', error => {
      if (response.headersSent) response.destroy(error);
      else if (!response.destroyed) maintenance(response, page);
    });
    response.on('close', () => {
      if (!response.writableEnded) upstream.destroy();
    });
    request.on('error', error => upstream.destroy(error));
    upstream.setTimeout(upstreamIdleMs, () => upstream.destroy(new Error('Upstream idle timeout')));
    request.pipe(upstream);
  });
  server.listen(port, loopback, () => console.log(`Listening on ${loopback}:${port}`));
}

function select(state, target) {
  const temporary = `${state}.${randomUUID()}.tmp`;
  try {
    fs.writeFileSync(temporary, `${target}\n`, { flag: 'wx' });
    fs.renameSync(temporary, state);
  } finally {
    fs.rmSync(temporary, { force: true });
  }
}

const [action, state, listener, first, second, target, hostname, release] = process.argv.slice(2);
const port = Number(listener);
const slots = [Number(first), Number(second)];
if (!state || new Set([port, ...slots]).size !== 3 ||
    ![port, ...slots].every(value => Number.isInteger(value) && value > 0 && value <= 65535)) {
  throw new Error('Supply state file, listener port and two distinct slot ports');
}

if (action === 'serve') {
  const upstreamIdleMs = target === undefined ? undefined : Number(target);
  if (upstreamIdleMs !== undefined && (!Number.isSafeInteger(upstreamIdleMs) || upstreamIdleMs < 1)) {
    throw new Error('Upstream idle timeout must be a positive integer in milliseconds');
  }
  serve(port, slots, state, upstreamIdleMs);
} else if (action === 'select' && target === 'maintenance') {
  select(state, target);
} else if (action === 'select' && slots.includes(Number(target)) && hostname && release) {
  const candidateRelease = await new Promise((resolve, reject) => {
    const probe = http.get({
      hostname: loopback, port: Number(target), path: '/health/ready/',
      headers: { Host: hostname, 'X-Forwarded-Proto': 'https' },
      signal: AbortSignal.timeout(5000),
    }, async response => {
      try {
        if (response.statusCode !== 200) throw new Error('Unhealthy candidate');
        let body = '';
        for await (const chunk of response) {
          body += chunk;
          if (body.length > 8192) throw new Error('Oversized readiness response');
        }
        const readiness = JSON.parse(body);
        resolve(readiness.status === 'ready' ? readiness.release : null);
      } catch (error) {
        response.destroy();
        reject(error);
      }
    });
    probe.on('error', reject);
  });
  if (candidateRelease !== release) {
    throw new Error('Candidate did not report full readiness on the expected release');
  }
  select(state, Number(target));
} else {
  throw new Error('Expected serve or select, with target, hostname and release for a web slot');
}
