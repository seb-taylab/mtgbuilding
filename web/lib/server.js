// Every request to /api. One person owns the app: one password, and a session in a cookie the page's scripts can not read.
const crypto = require('crypto'), { q, tx } = require('./db.js'), DATA = require('./decks.json'), BOX = require('./box.json'), Logic = require('../public/logic.js');
const COOKIE = '__Host-table', DAYS = 90, TRIES = 8, ALL = 200;
class Fail extends Error { constructor(status, text) { super(text); this.status = status; } }
const need = (ok, status, text) => { if (!ok) throw new Fail(status, text); };
const BAD = 'Something went wrong. Reload the page and try again.';
const sha = s => crypto.createHash('sha256').update(String(s)).digest('hex'), token = () => crypto.randomBytes(32).toString('base64url');
const same = (a, b) => crypto.timingSafeEqual(Buffer.from(sha(a)), Buffer.from(sha(b)));
const scrypt = (p, salt) => new Promise((ok, no) => crypto.scrypt(p, salt, 32, { N: 32768, r: 8, p: 1, maxmem: 64 * 1024 * 1024 }, (e, k) => e ? no(e) : ok(k.toString('hex'))));
const hash = async p => { const salt = crypto.randomBytes(16).toString('hex'); return `${salt}:${await scrypt(p, salt)}`; };
const matches = async (p, stored) => { const [salt, key] = stored.split(':'); return same(await scrypt(p, salt), key); };
const cookie = req => (req.headers.cookie || '').split(/; */).find(c => c.startsWith(COOKIE + '='))?.slice(COOKIE.length + 1) || '';
const put = (res, v, days) => res.setHeader('set-cookie', `${COOKIE}=${v}; Path=/; HttpOnly; Secure; SameSite=Lax; Max-Age=${days * 86400}`);
const from = req => String(req.headers['x-real-ip'] || req.socket?.remoteAddress || '').slice(0, 60);

async function json(req) {
  let b = req.body;
  if (b === undefined) { let s = ''; for await (const x of req) { s += x; need(s.length < 2e4, 413, 'That is too long.'); } try { b = JSON.parse(s || '{}'); } catch { b = null; } }
  need(b && typeof b === 'object' && !Array.isArray(b), 400, BAD); return b;
}
const text = (v, max) => { const s = typeof v === 'string' ? v.replace(/[\u0000-\u001f\u007f]/g, ' ').trim() : ''; need(s.length <= max, 400, 'That is too long.'); return s; };
const number = (v, lo, hi) => { if (v === null || v === undefined || v === '') return null; need(Number.isInteger(v) && v >= lo && v <= hi, 400, BAD); return v; };
const oneOf = (v, list) => { need(list.includes(v), 400, BAD); return v; };
const isDay = d => typeof d === 'string' && /^20\d\d-\d\d-\d\d$/.test(d) && !isNaN(Date.parse(d + 'T00:00Z')) && new Date(d + 'T00:00Z').toISOString().startsWith(d);
const deckOf = id => { const d = DATA.decks.find(d => d.id === id); need(d, 400, BAD); return d; };
const listOf = (d, id) => { const l = d.lists.find(l => l.id === id); need(l, 400, BAD); return l; };

// A try is counted before the password is checked, so tries sent together count too.
async function count(req) {
  for (const [k, top] of [['ip:' + from(req), TRIES], ['all', ALL]]) {
    const [{ n }] = await q(`insert into attempts values ($1, 1, now() + interval '15 minutes') on conflict (key) do update set
      n = case when attempts.until < now() then 1 else attempts.n + 1 end, until = case when attempts.until < now() then now() + interval '15 minutes' else attempts.until end returning n`, [k]);
    need(n <= top, 429, 'Too many tries. Wait 15 minutes and try again.');
  }
}
async function signIn(req, res, c) { const t = token(), run = c ? (s, a) => c.query(s, a) : q; await run(`insert into sessions values ($1, now() + interval '${DAYS} days')`, [sha(t)]); await run("delete from sessions where expires < now()"); await run('delete from attempts where key = $1', ['ip:' + from(req)]); put(res, t, DAYS); }
const signedIn = async req => { const t = cookie(req); return !!t && !!(await q('select 1 from sessions where token = $1 and expires > now()', [sha(t)])).length; };

// ---- changes. Each one keeps what was there before, so the last ones can be taken back.
const ROW = { box: ['name', 'own', 'printed', 'coming'], sleeved: ['deck', 'list'], games: ['id', 'day', 'deck', 'list', 'foe', 'won', 'turn', 'removed', 'died', 'fun', 'note'] };
const read = async (c, t, k) => (await c.query(`select ${ROW[t]} from ${t} where ${ROW[t][0]} = $1 for update`, [k])).rows[0] || null;
async function write(c, t, k, row) {
  if (!row) return c.query(`delete from ${t} where ${ROW[t][0]} = $1`, [k]);
  const f = ROW[t]; await c.query(`insert into ${t} (${f}) values (${f.map((_, i) => '$' + (i + 1))}) on conflict (${f[0]}) do update set ${f.slice(1).map(x => `${x} = excluded.${x}`)}`, f.map(x => row[x]));
}
const known = name => Object.hasOwn(DATA.cards, name);
const ACTS = {
  async game(b) {
    const d = deckOf(b.deck); need(typeof b.list === 'string' && /^[\w-]{1,60}$/.test(b.list), 400, BAD); /* a game that waited on a phone may name a list that is gone by now */ need(isDay(b.day), 400, 'Choose the day of the game.'); need(typeof b.won === 'boolean', 400, 'Choose Won or Lost.');
    const row = { id: b.key, day: b.day, deck: d.id, list: b.list, foe: oneOf(b.foe, Logic.FOES.map(f => f[0])), won: b.won, turn: number(b.turn, 1, 60), removed: number(b.removed, 0, 30), died: b.won ? null : b.died ? oneOf(b.died, Logic.ENDS.map(e => e[0])) : null, fun: number(b.fun, 1, 5), note: text(b.note, 400) };
    return { what: `${d.name}: ${b.won ? 'won' : 'lost'}`, set: [['games', row.id, () => row]] };
  },
  async ungame(b) { return { what: 'Game deleted', set: [['games', text(b.id, 60), r => { need(r, 404, 'This game was already deleted.'); return null; }]] }; },
  async sleeve(b) { const d = deckOf(b.deck); if (b.list !== null) listOf(d, b.list); return { what: b.list ? `${d.name} is sleeved` : `${d.name} is taken apart`, set: [['sleeved', d.id, () => b.list ? { deck: d.id, list: b.list } : null]] }; },
  async arrived(b) {
    need(Array.isArray(b.names) && b.names.length && b.names.length <= 1000 && b.names.every(n => typeof n === 'string' && n.length < 200), 400, BAD);
    const names = [...new Set(b.names)].sort();
    return { what: names.length === 1 ? `${names[0]} arrived` : `${names.length} cards arrived`, set: names.map(n => ['box', n, r => { need(r, 400, BAD); return { ...r, printed: r.printed + r.coming, coming: 0 }; }]) };
  },
  async card(b) {
    need(typeof b.name === 'string' && b.name.length < 200, 400, BAD); const by = oneOf(b.by, [1, -1]), f = oneOf(b.field, ['own', 'coming']);
    return { what: `${b.name}: ${f === 'own' ? by > 0 ? 'one more in hand' : 'one less in hand' : by > 0 ? 'on order' : 'order cancelled'}`, set: [['box', b.name, r => {
      need(r || known(b.name), 400, BAD); r ||= { name: b.name, own: 0, printed: 0, coming: 0 }; const at = f === 'own' && by < 0 && !r.own ? 'printed' : f; need(r[at] + by >= 0 && r[at] + by < 1000, 400, 'There is none left to take away.'); return { ...r, [at]: r[at] + by };
    }]] };
  },
};
const flat = r => JSON.stringify(r && Object.fromEntries(Object.entries(r).sort()));

const open = {
  async 'GET me'(req) { return { in: await signedIn(req), new: !(await q('select 1 from owner')).length }; },
  async 'POST login'(req, res, b) {
    await count(req); const o = (await q('select pass from owner'))[0]; need(o, 400, 'The app is not set up yet. Reload the page.');
    need(typeof b.password === 'string' && b.password.length <= 200 && await matches(b.password, o.pass), 401, 'That password is not right.'); await signIn(req, res); return { ok: true };
  },
  // The set-up word works once. To choose a new password, put a new SETUP_TOKEN in Vercel and open the link again: that also signs every phone out.
  async 'POST setup'(req, res, b) {
    await count(req); const word = process.env.SETUP_TOKEN || ''; need(word.length >= 16, 403, 'The set-up word saved in Vercel is missing or too short. It needs at least 16 characters.'); need(typeof b.token === 'string' && same(b.token, word), 403, 'That set-up word is not right.');
    need(typeof b.password === 'string' && b.password.length >= 10 && b.password.length <= 200, 400, 'Use at least 10 characters.'); const pass = await hash(b.password);
    await tx(async c => {
      await c.query('select pg_advisory_xact_lock(105)'); const o = (await c.query('select setup from owner')).rows[0]; need(!o || o.setup !== sha(word), 403, 'This set-up word was already used. Sign in instead.');
      await c.query('insert into owner (pass, setup) values ($1, $2) on conflict (one) do update set pass = excluded.pass, setup = excluded.setup', [pass, sha(word)]); await c.query('delete from sessions');
      if (!o) await c.query('insert into box select * from unnest($1::text[], $2::int[], $3::int[], $4::int[]) on conflict do nothing', [0, 1, 2, 3].map(i => BOX.map(r => r[i])));
      await signIn(req, res, c);
    }); return { ok: true };
  },
};
const all = async () => {
  const [box, sleeved, games, last] = await Promise.all([q('select name, own, printed, coming from box'), q('select deck, list from sleeved'), q(`select ${ROW.games} from games order by day desc, made desc`), q('select id, what from changes where undone is null order by n desc limit 1')]);
  return { decks: DATA.decks, cards: DATA.cards, box: Object.fromEntries(box.map(r => [r.name, [r.own, r.printed, r.coming]])), sleeved: Object.fromEntries(sleeved.map(r => [r.deck, r.list])), games, last: last[0] || null };
};
const closed = {
  'GET data': all,
  async 'POST do'(req, res, b) {
    need(typeof b.key === 'string' && /^[\w-]{16,60}$/.test(b.key), 400, BAD); need(Object.hasOwn(ACTS, b.act), 400, BAD); const { what, set } = await ACTS[b.act](b);
    await tx(async c => {
      await c.query('select pg_advisory_xact_lock(106)'); if ((await c.query('select 1 from changes where id = $1', [b.key])).rows[0]) return; // the same save sent twice counts once
      const was = [], now = []; for (const [t, k, fn] of set) { const old = await read(c, t, k), row = fn(old && { ...old }); await write(c, t, k, row); was.push([t, k, old]); now.push([t, k, row]); }
      need(was.some((w, i) => flat(w[2]) !== flat(now[i][2])), 409, 'This was already done.');
      await c.query('insert into changes (id, what, was, now) values ($1, $2, $3, $4)', [b.key, what, JSON.stringify(was), JSON.stringify(now)]); await c.query('delete from changes where n <= (select max(n) - 200 from changes)');
    }); return { what, ...await all() };
  },
  async 'POST undo'(req, res, b) {
    const what = await tx(async c => {
      await c.query('select pg_advisory_xact_lock(106)'); const x = (await c.query('select what, was, now from changes where id = $1 and undone is null', [String(b.id || '')])).rows[0]; need(x, 404, 'This was already taken back.');
      for (const [t, k, row] of x.now) need(flat(await read(c, t, k)) === flat(row), 409, 'This changed again since, so it can not be taken back.');
      for (const [t, k, row] of x.was) await write(c, t, k, row);
      await c.query('update changes set undone = now() where id = $1', [b.id]); return x.what;
    }); return { what: 'Taken back: ' + what, ...await all() };
  },
  async 'GET games.csv'(req, res) { const d = await all(); return file(res, 'game_log.csv', Logic.gamesCsv(d.games)); },
  async 'GET box.csv'(req, res) { const d = await all(); return file(res, 'collection.csv', Logic.boxCsv(d.box)); },
  async 'POST logout'(req, res) { await q('delete from sessions where token = $1', [sha(cookie(req))]); put(res, '', 0); return { ok: true }; },
};
const file = (res, name, body) => { res.setHeader('content-type', 'text/csv; charset=utf-8'); res.setHeader('content-disposition', `attachment; filename="${name}"`); res.end(body); };

async function handler(req, res) {
  res.setHeader('cache-control', 'no-store');
  const send = (status, body) => { res.statusCode = status; res.setHeader('content-type', 'application/json'); res.end(JSON.stringify(body)); };
  try {
    const u = new URL(req.url, 'http://x'), p = u.searchParams.get('p') || u.pathname.replace(/^\/api\//, ''), name = `${req.method} ${p}`;
    const act = Object.hasOwn(open, name) ? open[name] : Object.hasOwn(closed, name) ? closed[name] : null; need(act, 404, 'Not found.');
    if (req.method === 'POST') { let host = ''; try { host = new URL(req.headers.origin).host; } catch {} need(host && host === req.headers.host, 403, BAD); }
    need(process.env.DATABASE_URL, 503, 'The database is not connected yet.');
    if (Object.hasOwn(closed, name)) need(await signedIn(req), 401, 'Sign in first.');
    const out = await act(req, res, req.method === 'POST' ? await json(req) : null); if (out !== undefined) send(200, out);
  } catch (e) { if (!(e instanceof Fail)) console.error(req.method, String(req.url).split('?')[0], e); if (!res.headersSent) send(e.status || 500, { error: e instanceof Fail ? e.message : 'The app could not do that. Nothing was changed. Try again.' }); }
}
module.exports = { handler };
