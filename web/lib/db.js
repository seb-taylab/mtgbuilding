// The only file that talks to Postgres (Neon when online). The tables are made on first use.
const { Pool, types } = require('pg');
types.setTypeParser(1082, v => v); // a day stays "2027-01-03"
let pool, ready;
const SCHEMA = `
create table if not exists owner (one int primary key default 1 check (one = 1), pass text not null, setup text not null);
create table if not exists sessions (token text primary key, expires timestamptz not null);
create table if not exists attempts (key text primary key, n int not null, until timestamptz not null);
create table if not exists box (name text primary key, own int not null check (own >= 0), printed int not null check (printed >= 0), coming int not null check (coming >= 0));
create table if not exists sleeved (deck text primary key, list text not null);
create table if not exists games (id text primary key, day date not null, deck text not null, list text not null, foe text not null, won boolean not null, turn int, removed int, died text, fun int, note text not null, made timestamptz not null default now());
create table if not exists changes (id text primary key, n bigserial, made timestamptz not null default now(), what text not null, was jsonb not null, now jsonb not null, undone timestamptz);`;
// Says in full what pg does today for these modes: check the server's certificate and name.
const address = s => s?.replace(/([?&]sslmode=)(prefer|require|verify-ca)(?=&|$)/, '$1verify-full');
function getPool() {
  if (!pool) { pool = new Pool({ connectionString: address(process.env.DATABASE_URL), max: 3, idleTimeoutMillis: 5000 }); pool.on('error', e => console.error('idle connection closed', e.message)); } // Neon closes idle connections when it sleeps; unheard, that error ends the whole server
  return pool;
}
async function tx(fn, raw) {
  if (!raw) await setup();
  const c = await getPool().connect();
  try { await c.query('begin'); const r = await fn(c); await c.query('commit'); return r; }
  catch (e) { await c.query('rollback').catch(() => {}); throw e; }
  finally { c.release(); }
}
// The lock stops two cold starts making the tables at once.
const setup = () => ready ||= tx(async c => { await c.query('select pg_advisory_xact_lock(104)'); await c.query(SCHEMA); }, true).catch(e => { ready = null; throw e; });
const q = async (text, args) => { await setup(); return (await getPool().query(text, args)).rows; };
module.exports = { q, tx, end: () => pool?.end() };
