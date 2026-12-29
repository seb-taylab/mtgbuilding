const test = require('node:test'), assert = require('node:assert/strict'), crypto = require('crypto'), BOX = require('../lib/box.json');
test('the server', async t => {
  const pg = await require('./pg.js').start(); process.env.DATABASE_URL = pg.url; process.env.SETUP_TOKEN = crypto.randomBytes(18).toString('hex');
  const db = require('../lib/db.js'), s = await require('./dev-server.js').listen(0), base = `http://127.0.0.1:${s.address().port}`, PASS = crypto.randomBytes(12).toString('hex');
  const who = ip => { let jar = ''; return async (path, body, extra = {}) => { const r = await fetch(base + '/api/' + path, { method: body ? 'POST' : 'GET', headers: { cookie: jar, 'x-real-ip': ip, ...(body ? { origin: base, 'content-type': 'application/json' } : {}), ...extra }, body: body && JSON.stringify(body) }); const c = r.headers.getSetCookie()[0]; if (c) jar = c.split(';')[0]; return { s: r.status, c, b: r.headers.get('content-type').includes('json') ? await r.json() : await r.text() }; }; };
  const me = who('1'), stranger = who('2'), id = () => crypto.randomUUID(), act = (a, b, key = id()) => me('do', { act: a, key, ...b });
  const game = { day: '2026-12-29', deck: 'wakanda', list: 'wakanda_v20', foe: 'krenko', won: true, turn: 8, removed: 1, fun: 5, note: 'close one' };
  try {
    await t.test('nothing without a login, and the set-up word is needed', async () => {
      for (const p of ['data', 'games.csv', 'box.csv']) assert.equal((await stranger(p)).s, 401, p); assert.equal((await stranger('do', { act: 'game', key: id(), ...game })).s, 401); assert.equal((await stranger('undo', { id: 'x' })).s, 401);
      const saved = process.env.SETUP_TOKEN; process.env.SETUP_TOKEN = 'fifteen-letters'; const short = await stranger('setup', { token: 'fifteen-letters', password: PASS }); assert.equal(short.s, 403); assert.match(short.b.error, /too short/); process.env.SETUP_TOKEN = saved;
      assert.equal((await stranger('setup', { token: 'wrong', password: PASS })).s, 403); assert.equal((await me('setup', { token: process.env.SETUP_TOKEN, password: 'short' })).s, 400);
    });
    await t.test('set-up opens the app once and reads the box', async () => {
      const r = await me('setup', { token: process.env.SETUP_TOKEN, password: PASS }); assert.equal(r.s, 200); assert.match(r.c, /^__Host-table=.*HttpOnly; Secure; SameSite=Lax/);
      assert.equal(Object.keys((await me('data')).b.box).length, BOX.length); assert.equal((await stranger('setup', { token: process.env.SETUP_TOKEN, password: PASS + 'x' })).s, 403); assert.equal((await stranger('data')).s, 401);
    });
    await t.test('another site can not save', async () => { assert.equal((await me('do', { act: 'game', key: id(), ...game }, { origin: 'https://evil.example' })).s, 403); assert.equal((await me('do', { act: 'game', key: id(), ...game }, { origin: '' })).s, 403); });
    await t.test('a game sent twice counts once, and Undo takes it back', async () => {
      const key = id(); await act('game', game, key); const r = await act('game', game, key); assert.equal(r.b.games.length, 1); assert.equal(r.b.games[0].day, '2026-12-29'); assert.match((await me('games.csv')).b, /2026-12-29,wakanda,krenko,y,8,1,,,close one,wakanda_v20,5,/);
      assert.equal((await me('undo', { id: r.b.last.id })).b.games.length, 0); assert.equal((await me('undo', { id: key })).s, 404);
    });
    await t.test('a deleted game comes back whole', async () => { const key = id(), a = await act('game', game, key), d = await act('ungame', { id: key }); assert.equal(d.b.games.length, 0); assert.deepEqual((await me('undo', { id: d.b.last.id })).b.games, a.b.games); });
    await t.test('the order arrives, and Undo puts it back', async () => {
      const before = (await me('data')).b.box, names = Object.keys(before).filter(n => before[n][2]); assert.ok(names.length > 20); const r = await act('arrived', { names }); for (const n of names) assert.deepEqual(r.b.box[n], [before[n][0], before[n][1] + before[n][2], 0]);
      assert.deepEqual((await me('undo', { id: r.b.last.id })).b.box, before);
    });
    await t.test('the same thing done twice is not a second change', async () => { const a = await act('sleeve', { deck: 'arcum', list: 'arcum_v66' }); assert.equal((await act('sleeve', { deck: 'arcum', list: 'arcum_v66' })).s, 409); assert.equal((await me('data')).b.last.id, a.b.last.id); await me('undo', { id: a.b.last.id }); });
    await t.test('an older change is not taken back over a newer one', async () => {
      const a = await act('card', { name: 'Mind Stone', field: 'own', by: 1 }), b = await act('card', { name: 'Mind Stone', field: 'own', by: 1 }); assert.equal((await me('undo', { id: a.b.last.id })).s, 409); assert.deepEqual((await me('data')).b.box['Mind Stone'], b.b.box['Mind Stone']);
    });
    await t.test('a closed idle connection does not end the server', async () => {
      await Promise.all([me('data'), me('data')]); const c = new (require('pg').Client)(pg.url); await c.connect(); await c.query("select pg_terminate_backend(pid) from pg_stat_activity where pid <> pg_backend_pid() and backend_type = 'client backend'"); await c.end(); await new Promise(ok => setTimeout(ok, 200)); assert.equal((await me('data')).s, 200);
    });
    await t.test('a game that names a list from an older version is kept', async () => { const r = await act('game', { ...game, list: 'wakanda_v19' }); assert.equal(r.b.games[0].list, 'wakanda_v19'); await me('undo', { id: r.b.last.id }); });
    await t.test('two taps at once both count, and nothing goes below zero', async () => {
      const n = (await me('data')).b.box['Sol Ring'] || [0, 0, 0]; await Promise.all([1, 1, 1].map(by => act('card', { name: 'Sol Ring', field: 'own', by }))); assert.equal((await me('data')).b.box['Sol Ring'][0], n[0] + 3);
      const m = (await me('data')).b, none = Object.keys(m.cards).find(c => !m.box[c]); assert.equal((await act('card', { name: none, field: 'own', by: -1 })).s, 400);
    });
    await t.test('badly shaped saves are refused', async () => {
      for (const x of [{ deck: 'x' }, { list: '../x' }, { won: 'y' }, { turn: 1.5 }, { turn: 999 }, { day: '2026-02-31' }, { foe: '__proto__' }, { note: 'a'.repeat(401) }, { fun: 6 }]) assert.equal((await act('game', { ...game, ...x })).s, 400, JSON.stringify(x));
      assert.equal((await act('toString', {})).s, 400); assert.equal((await act('card', { name: 'constructor', field: 'own', by: 1 })).s, 400); assert.equal((await act('arrived', { names: ['No such card'] })).s, 400); assert.equal((await me('constructor')).s, 404); assert.equal((await act('sleeve', { deck: 'winota', list: 'wakanda_v20' })).s, 400);
    });
    await t.test('guessing is stopped, a phone that is signed in keeps working', async () => {
      const guess = who('9'); for (let i = 0; i < 8; i++) assert.equal((await guess('login', { password: 'nope nope nope' })).s, 401); assert.equal((await guess('login', { password: PASS })).s, 429); assert.equal((await me('data')).s, 200);
      const phone = who('3'); assert.equal((await phone('login', { password: PASS })).s, 200); assert.equal((await phone('logout', {})).s, 200); assert.equal((await phone('data')).s, 401);
    });
    await t.test('a new set-up word gives a new password, signs phones out and keeps the data', async () => {
      process.env.SETUP_TOKEN = crypto.randomBytes(18).toString('hex'); const r = await who('4')('setup', { token: process.env.SETUP_TOKEN, password: PASS + 'new' }); assert.equal(r.s, 200); assert.equal((await me('data')).s, 401); await me('login', { password: PASS + 'new' }); assert.equal((await me('data')).b.games.length, 1);
    });
  } finally { s.closeAllConnections(); s.close(); await db.end(); await pg.stop(); }
});
