// An empty Postgres 17 in a temporary folder, only on this computer, gone when the test ends. The program comes with the test package embedded-postgres.
const { execFileSync, spawn } = require('child_process'), fs = require('fs'), os = require('os'), path = require('path'), net = require('net');
const home = path.join(__dirname, '../node_modules/@embedded-postgres'), BIN = path.join(home, fs.readdirSync(home)[0], 'native/bin');
const free = () => new Promise(ok => { const s = net.createServer().listen(0, '127.0.0.1', () => { const { port } = s.address(); s.close(() => ok(port)); }); });
async function start() {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'game-night-pg-')), port = await free();
  execFileSync(path.join(BIN, 'initdb'), ['-D', dir, '-U', 'test', '-A', 'trust', '-E', 'UTF8', '--no-locale', '--no-sync'], { stdio: 'ignore' });
  const p = spawn(path.join(BIN, 'postgres'), ['-D', dir, '-p', String(port), '-c', 'listen_addresses=127.0.0.1', '-c', 'fsync=off', ...(process.platform === 'win32' ? [] : ['-c', 'unix_socket_directories='])], { stdio: 'ignore' });
  const { Client } = require('pg'), url = `postgres://test@127.0.0.1:${port}/postgres`;
  for (let i = 0; ; i++) { const c = new Client(url); try { await c.connect(); await c.end(); break; } catch (e) { if (i > 80) throw e; await new Promise(ok => setTimeout(ok, 150)); } }
  return { url, stop: async () => { const gone = new Promise(ok => p.once('exit', ok)); try { execFileSync(path.join(BIN, 'pg_ctl'), ['-D', dir, '-m', 'immediate', 'stop'], { stdio: 'ignore' }); } catch { p.kill(); } await gone; fs.rmSync(dir, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 }); } };
}
module.exports = { start };
