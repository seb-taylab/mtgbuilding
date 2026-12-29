// Serves the app the way Vercel does. On its own (npm run dev) it also starts a throwaway Postgres and prints the set-up link.
const http = require('http'), fs = require('fs'), path = require('path'), crypto = require('crypto');
const pub = path.join(__dirname, '../public'), conf = JSON.parse(fs.readFileSync(path.join(__dirname, '../vercel.json'), 'utf8')), api = require('../api/index.js');
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css', '.svg': 'image/svg+xml', '.woff2': 'font/woff2', '.webmanifest': 'application/manifest+json' };
const listen = port => new Promise(ok => { const s = http.createServer((q, r) => {
  const p = new URL(q.url, 'http://x').pathname; for (const h of conf.headers[0].headers) if (h.key !== 'Strict-Transport-Security') r.setHeader(h.key, h.value);
  if (p.startsWith('/api/')) return api(q, r);
  const f = path.join(pub, p === '/' ? 'index.html' : path.normalize(p)); if (!f.startsWith(pub) || !fs.existsSync(f) || !fs.statSync(f).isFile()) { r.statusCode = 404; return r.end(); }
  r.setHeader('content-type', TYPES[path.extname(f)] || 'text/plain'); r.end(fs.readFileSync(f)); }).listen(port, '127.0.0.1', () => ok(s)); });
module.exports = { listen };
if (require.main === module) (async () => {
  const pg = process.env.DATABASE_URL ? null : await require('./pg.js').start(); if (pg) process.env.DATABASE_URL = pg.url; process.env.SETUP_TOKEN ||= crypto.randomBytes(18).toString('base64url');
  const s = await listen(+process.argv[2] || 3000); console.log(`http://localhost:${s.address().port}/#setup=${process.env.SETUP_TOKEN}`); process.on('SIGINT', async () => { await pg?.stop(); process.exit(); });
})();
