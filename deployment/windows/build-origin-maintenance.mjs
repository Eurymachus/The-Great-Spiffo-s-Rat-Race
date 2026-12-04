import fs from 'node:fs';
import path from 'node:path';

const website = new URL('../../apps/website/', import.meta.url);
const output = process.argv[2];
if (!output) throw new Error('Supply the destination origin-proxy directory.');

const construction = fs.readFileSync(new URL('templates/maintenance.html', website), 'utf8');
const style = construction.match(/<style>([\s\S]*?)<\/style>/)?.[1];
const rat = construction.match(/<img src="(data:image\/png;base64,[\w+/=]+)" alt="">/)?.[1];
if (!style || !rat) throw new Error('Construction page styling or rat mark is missing.');

const fonts = new Map([
  ['registry/fonts/derelict/derelict_rough.otf', 'font/otf'],
  ['registry/fonts/oswald/Oswald-SemiBold.ttf', 'font/ttf'],
]);
const inlineStyle = style.replace(/{% static '([^']+)' %}/g, (_, asset) => {
  const mimeType = fonts.get(asset);
  if (!mimeType) throw new Error(`Unexpected construction stylesheet asset: ${asset}`);
  const bytes = fs.readFileSync(new URL(`registry/static/${asset}`, website));
  return `data:${mimeType};base64,${bytes.toString('base64')}`;
});

const html = `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <title>The Great Spiffo's Rat Race | Temporarily unavailable</title>
  <style>${inlineStyle}</style>
</head>
<body>
  <div class="top-rule" aria-hidden="true"></div>
  <main class="shell">
    <span class="rat-mark" aria-hidden="true"><img src="${rat}" alt=""></span>
    <p class="eyebrow">An unofficial Project Zomboid challenge</p>
    <h1><span>The Great Spiffo's</span><span>Rat Race</span></h1>
    <div class="starting-line">Website maintenance</div>
    <section class="notice" aria-labelledby="maintenance-heading">
      <div class="notice-copy">
        <h2 id="maintenance-heading">Temporarily unavailable</h2>
        <p>The website is temporarily unavailable. Please try again shortly.</p>
      </div>
    </section>
  </main>
  <footer>The Great Spiffo's Rat Race is not affiliated with or endorsed by The Indie Stone.</footer>
  <div class="bottom-rule" aria-hidden="true"></div>
</body>
</html>
`;

fs.writeFileSync(path.join(output, 'origin-maintenance.html'), html);
