// The whole page. It draws from the last answer of the server and draws again after every save.
const $ = s => document.querySelector(s), page = $('#page'), bar = $('#bar'), sheet = $('#sheet'), toast = $('#toast');
const h = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const some = (n, one, many = one + 's') => `${n} ${n === 1 ? one : many}`;
const key = () => crypto.randomUUID(), today = () => new Date().toLocaleDateString('en-CA');
const day = d => new Date(d + 'T12:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: d.startsWith(today().slice(0, 4)) ? undefined : 'numeric' });
let D = null, view = {}, busy = false, timer;

class NoSignal extends Error {}
async function call(path, body) {
  let r; try { r = await fetch('/api/' + path, body ? { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body), signal: AbortSignal.timeout(12000) } : { signal: AbortSignal.timeout(12000) }); } catch { throw new NoSignal('No signal. Nothing was saved. Try again.'); }
  let out; try { out = await r.json(); } catch { throw new NoSignal('No answer from the app. Try again.'); }
  if (r.status === 401 && path !== 'login') { D = null; door(); }
  if (!r.ok) throw new Error(out.error || 'Something went wrong. Try again.'); return out;
}
function say(text, undo) { clearTimeout(timer); toast.innerHTML = `<span>${h(text)}</span>${undo ? '<button data-do="undo">Undo</button>' : ''}`; timer = setTimeout(() => toast.innerHTML = '', undo ? 9000 : 5000); }
async function save(act, body, id = key()) {
  if (busy) return false; busy = true;
  try { const out = await call('do', { act, key: id, ...body }); D = out; draw(); say(out.what, true); return true; }
  catch (e) { say(e.message); return false; } finally { busy = false; }
}

// ---- games without signal wait on this phone, in order, until the server has them
const waiting = () => { try { return JSON.parse(localStorage.getItem('waiting') || '[]'); } catch { return []; } };
const keep = list => localStorage.setItem('waiting', JSON.stringify(list));
let sending = false;
async function send() {
  if (sending) return; sending = true;
  try { for (let g; (g = waiting()[0]);) {
    try { D = await call('do', g); } catch (e) { if (e instanceof NoSignal || !D) break; keep(waiting().map((x, i) => i ? x : { ...x, stuck: e.message })); break; }
    keep(waiting().filter(x => x.key !== g.key)); draw(); say('Game saved');
  } } finally { sending = false; }
}
addEventListener('online', send); document.addEventListener('visibilitychange', () => { if (!document.hidden && D && !sheet.open) load(); });

// ---- pieces
const meter = r => { const w = n => (100 * n / r.total).toFixed(1); return `<div class="meter" aria-hidden="true">${[['a', r.hand], ['b', r.coming], ['c', r.missing]].filter(x => x[1].length).map(([c, l]) => `<i class="${c}" data-w="${w(l.length)}"></i>`).join('')}</div>`; };
const state = r => !r.coming.length && !r.missing.length ? '<span class="state yes">Ready to play</span>' : `<span class="state ${r.missing.length ? 'no' : 'late'}">${[r.coming.length && `${r.coming.length} on order`, r.missing.length && `${r.missing.length} to find`].filter(Boolean).join(', ')}</span>`;
const record = r => r.n ? `Won ${r.won} of ${r.n}` : 'No games yet';
const item = (n, right = '') => `<li class="item"><span><button class="link" data-card="${h(n)}">${h(n)}</button></span>${right}</li>`;

// ---- pages
const pages = {
  decks() {
    const n = waiting().length, g = D.games.length;
    return `<div class="stack"><h1>What are you playing?</h1>${n ? `<p class="panel">${some(n, 'game')} ${n === 1 ? 'waits' : 'wait'} on this phone. ${h(waiting()[0].stuck || 'It is sent when there is signal.')} ${waiting()[0].stuck ? '<button class="link" data-do="drop">Remove it</button>' : ''}</p>` : ''}
      <div class="decks">${D.decks.map(d => { const l = Logic.pick(d, D), r = Logic.ready(l, D); return `<button class="deck" data-go="deck/${d.id}"><span class="top"><span class="name">${h(d.name)}</span><span class="tag">${D.sleeved[d.id] ? 'Sleeved' : ''}</span></span><img src="${h(d.art)}" alt="${h(d.commander)}" width="626" height="340"><div class="text">${state(r)}${meter(r)}<span class="small mute">${h(l.label)} · ${record(Logic.record(D.games, d.id))}</span></div></button>`; }).join('')}</div>
      ${g < 20 ? `<p class="mute">${some(20 - g, 'more game')} until the simulator can be checked against your table.</p>` : ''}</div>`;
  },
  deck(id, listId) {
    const d = D.decks.find(d => d.id === id); if (!d) return pages.decks(); const l = d.lists.find(l => l.id === listId) || Logic.pick(d, D), r = Logic.ready(l, D), b = Logic.borrow(d.id, l, D), on = D.sleeved[d.id] === l.id, rec = Logic.record(D.games, d.id, l.id);
    const kinds = ['Creature', 'Artifact', 'Enchantment', 'Instant', 'Sorcery', 'Planeswalker', 'Other', 'Land', 'Basic land'];
    return `<div class="two"><div class="stack"><button class="link" data-go="decks">All decks</button><section class="hero"><div class="top"><h1>${h(d.name)}</h1><span class="small">${h(d.commander)}</span></div><img src="${h(d.art)}" alt="" width="626" height="340"><p class="by">Art by ${h(d.artist)}</p></section>
      ${d.lists.length > 1 ? `<div class="pills" role="group" aria-label="Which list">${d.lists.map(x => `<button data-go="deck/${d.id}/${x.id}" aria-pressed="${x === l}">${h(x.label)}</button>`).join('')}</div>` : ''}
      <section class="panel">${state(r)}<p class="mute">${r.hand.length} of ${r.total} cards in hand, basic lands not counted</p>${meter(r)}<button class="btn ${on ? '' : 'main'}" data-sleeve="${on ? '' : l.id}" data-deck="${d.id}">${on ? 'Take apart' : 'I sleeved this list'}</button></section></div>
      <div class="stack">${b.length ? `<section class="panel"><h2>Take from another deck</h2><ul class="list">${b.map(x => item(x.name, `<span class="mute">${h(x.from.join(', '))}</span>`)).join('')}</ul></section>` : ''}
      ${r.missing.length ? `<section class="panel"><h2>To find</h2><ul class="list">${r.missing.map(n => item(n, `<button class="btn" data-have="${h(n)}">I have it</button>`)).join('')}</ul></section>` : ''}
      ${r.coming.length ? `<section class="panel"><details><summary>${some(r.coming.length, 'card')} on order</summary><ul class="list">${r.coming.map(n => item(n)).join('')}</ul></details></section>` : ''}
      <section class="panel"><h2>How it does</h2><dl class="pairs"><dt>Your games</dt><dd>${record(rec)}</dd><dt>Simulator, Krenko at the table</dt><dd>${Math.round(l.sim.krenko)} in 100</dd><dt>Simulator, She-Ra at the table</dt><dd>${Math.round(l.sim.shera)} in 100</dd></dl><p class="small mute">The simulator is not checked against real games yet. Use it to compare lists.</p></section>
      <section class="panel"><h2>The list</h2>${kinds.map(k => { const c = Object.keys(l.cards).filter(n => D.cards[n].kind === k).sort((a, b) => D.cards[a].mv - D.cards[b].mv || a.localeCompare(b)); return c.length ? `<details><summary>${{ Sorcery: 'Sorceries' }[k] || k + 's'}, ${c.reduce((s, n) => s + l.cards[n], 0)}</summary><ul class="list">${c.map(n => item(n, `<span class="small ${k === 'Basic land' ? 'mute' : r.hand.includes(n) ? 'yes' : r.coming.includes(n) ? 'late' : 'no'}">${k === 'Basic land' ? l.cards[n] : r.hand.includes(n) ? 'In hand' : r.coming.includes(n) ? 'On order' : 'To find'}</span>`)).join('')}</ul></details>` : ''; }).join('')}<button class="btn" data-copy="${l.id}">Copy the list</button></section></div></div>`;
  },
  cards() {
    const o = Logic.orders(D), q = (view.q || '').toLowerCase().trim(), hits = q.length > 1 ? [...new Set([...Object.keys(D.box), ...Object.keys(D.cards)])].filter(n => n.toLowerCase().includes(q)).sort((a, b) => a.toLowerCase().indexOf(q) - b.toLowerCase().indexOf(q) || a.localeCompare(b)) : [];
    return `<div class="stack"><h1>Cards</h1><label class="f"><span>Do I have it?</span><input type="search" id="q" value="${h(view.q || '')}" autocomplete="off" placeholder="Card name"></label><div id="hits">${found(q, hits)}</div>
      ${o.length ? `<section class="panel"><h2>On order</h2><p class="mute">${some(o.length, 'card')} to come. Those your decks wait for are on top.</p><button class="btn main" data-do="arrived">The whole order arrived</button><ul class="list">${o.slice(0, view.more ? 999 : 6).map(x => item(x.name, `<span class="small mute">${h(x.decks.join(', '))}</span><button class="btn" data-arrived="${h(x.name)}">Arrived</button>`)).join('')}</ul>${!view.more && o.length > 6 ? `<button class="link" data-do="more">Show all ${o.length}</button>` : ''}</section>` : ''}</div>`;
  },
  games() {
    return `<div class="stack"><h1>Games</h1>${D.games.length ? `<section class="panel"><ul class="list">${D.games.map(g => `<li><button class="item" data-game="${h(g.id)}"><span><strong>${h(D.decks.find(d => d.id === g.deck)?.name || g.deck)}</strong><br><span class="small mute">${day(g.day)}${g.turn ? `, turn ${g.turn}` : ''}</span></span><span class="state ${g.won ? 'yes' : 'no'}">${g.won ? 'Won' : 'Lost'}</span></button></li>`).join('')}</ul></section>` : '<section class="panel"><p>No games yet. Log one right after you play: it takes a few taps.</p><button class="btn main" data-do="log">Log a game</button></section>'}
      <section class="panel"><details><summary>Files and sign out</summary><p class="mute">The deck tools read these two files.</p><div class="row"><a class="btn" href="/api/games.csv" download>Games</a><a class="btn" href="/api/box.csv" download>Cards</a><button class="btn" data-do="logout">Sign out</button></div></details></section></div>`;
  },
};
const found = (q, hits) => q.length < 2 ? '' : hits.length ? `<section class="panel"><ul class="list">${hits.slice(0, 12).map(n => { const c = Logic.have(D.box, n), w = Logic.coming(D.box, n); return item(n, `<span class="state ${c ? 'yes' : w ? 'late' : 'no'}">${c ? `${c} in hand` : w ? 'On order' : 'None'}</span>`); }).join('')}</ul>${hits.length > 12 ? `<p class="small mute">${hits.length - 12} more. Type more of the name.</p>` : ''}</section>` : '<p class="panel">Not in your cards.</p>';

function draw() {
  if (!D) return; const [p, ...rest] = (location.hash.slice(1) || 'decks').split('/'), name = Object.hasOwn(pages, p) ? p : 'decks', opened = [...page.querySelectorAll('details[open] > summary')].map(s => s.textContent.replace(/[\d ,]+/g, ''));
  bar.innerHTML = `<nav aria-label="Menu">${[['decks', 'Decks'], ['cards', 'Cards']].map(tab).join('')}<button class="log" data-do="log">Log a game</button>${tab(['games', 'Games'])}</nav>`;
  function tab([id, label]) { return `<button data-go="${id}" ${name === id || (id === 'decks' && name === 'deck') ? 'aria-current="page"' : ''}>${label}</button>`; }
  page.innerHTML = pages[name](...rest); for (const i of page.querySelectorAll('[data-w]')) i.style.width = i.dataset.w + '%';
  if (page.dataset.at === location.hash) for (const s of page.querySelectorAll('details > summary')) if (opened.includes(s.textContent.replace(/[\d ,]+/g, ''))) s.parentElement.open = true;
  page.dataset.at = location.hash;
}
addEventListener('hashchange', () => { if (!D) return; view = {}; if (sheet.open) sheet.close(); draw(); scrollTo(0, 0); page.focus({ preventScroll: true }); });

// ---- sheets
function open(title, body, foot = '') { sheet.innerHTML = `<div class="head"><h2 id="sheet-title" tabindex="-1">${h(title)}</h2><button class="close" data-do="close" aria-label="Close">×</button></div>${body}${foot}`; if (!sheet.open) sheet.showModal(); sheet.scrollTop = 0; $('#sheet-title').focus(); }
const chips = (name, label, list, on, wide) => `<fieldset><legend>${label}</legend><div class="chips ${wide ? 'wide' : ''}">${list.map(([v, t]) => `<label><input type="radio" name="${name}" value="${h(v)}" ${v === on ? 'checked' : ''}><span>${h(t)}</span></label>`).join('')}</div></fieldset>`;
const step = (name, label, v, lo, hi, none) => `<fieldset><legend>${label}</legend><div class="step" data-lo="${lo}" data-hi="${hi}" data-none="${none}"><button type="button" data-by="-1" aria-label="${label}: less">−</button><output data-name="${name}" data-v="${v ?? ''}">${v ?? none}</output><button type="button" data-by="1" aria-label="${label}: more">+</button></div></fieldset>`;
let draft = null;
function logGame() {
  const at = location.hash.split('/'), last = D.games[0], first = at[0] === '#deck' ? at[1] : Object.keys(D.sleeved)[0] || last?.deck || D.decks[0].id; draft ||= { key: key(), deck: first, list: at[0] === '#deck' && at[2], foe: last?.foe || 'krenko', day: today() };
  const d = D.decks.find(d => d.id === draft.deck) || D.decks[0], l = d.lists.find(l => l.id === draft.list) || Logic.pick(d, D); draft.list = l.id;
  open('Log a game', `<form id="game" class="body stack">${chips('deck', 'Your deck', D.decks.map(d => [d.id, d.name]), d.id)}${d.lists.length > 1 ? chips('list', 'Which list', d.lists.map(l => [l.id, l.label]), l.id) : ''}${chips('won', 'How did it go?', [['y', 'Won'], ['n', 'Lost']], draft.won, true)}
    <div class="half">${step('turn', 'Ended on turn', draft.turn, 1, 60, '?')}${step('removed', 'Commander removed', draft.removed, 0, 30, '?')}</div>${chips('foe', 'What the Krenko player brought', Logic.FOES, draft.foe)}
    <details ${draft.open ? 'open' : ''}><summary>More</summary><div class="stack">${chips('died', 'If you lost, to what?', Logic.ENDS, draft.died)}${chips('fun', 'How much fun?', [1, 2, 3, 4, 5].map(n => [String(n), String(n)]), draft.fun)}<label class="f"><span>Day</span><input type="date" name="day" value="${h(draft.day)}" max="${today()}"></label><label class="f"><span>Note</span><textarea name="note" maxlength="400">${h(draft.note)}</textarea></label></div></details><p class="error" role="alert"></p></form>`, '<div class="save"><button class="btn main" data-do="savegame">Save game</button></div>');
}
function collect() { const f = $('#game'); if (!f) return; const x = Object.fromEntries(new FormData(f)); Object.assign(draft, x, { open: f.querySelector('details').open }); for (const o of f.querySelectorAll('output')) draft[o.dataset.name] = o.dataset.v === '' ? null : +o.dataset.v; }
async function saveGame(b) {
  collect(); const bad = $('#game .error'); if (!draft.won) { bad.textContent = 'Choose Won or Lost.'; bad.scrollIntoView({ block: 'center' }); return; } if (busy) return;
  const g = { act: 'game', key: draft.key, day: draft.day, deck: draft.deck, list: draft.list, foe: draft.foe, won: draft.won === 'y', turn: draft.turn, removed: draft.removed, died: draft.won === 'n' ? draft.died || null : null, fun: draft.fun ? +draft.fun : null, note: draft.note || '' };
  busy = true; b.disabled = true; b.textContent = 'Saving';
  try { D = await call('do', g); draft = null; sheet.close(); draw(); say(D.what, true); }
  catch (e) { if (e instanceof NoSignal) { keep([...waiting().filter(x => x.key !== g.key), g]); draft = null; sheet.close(); draw(); say('No signal. The game waits on this phone.'); } else if (D) { bad.textContent = e.message; b.disabled = false; b.textContent = 'Save game'; } }
  finally { busy = false; }
}
function showCard(n) {
  const c = D.cards[n], own = Logic.have(D.box, n), w = Logic.coming(D.box, n), decks = D.decks.filter(d => d.lists.some(l => l.cards[n])).map(d => d.name);
  open(n, `<div class="body stack">${c?.img ? `<img class="face" src="${h(c.img)}" alt="${h(n)}" width="488" height="680">` : ''}<dl class="pairs"><dt>In hand</dt><dd>${own}</dd><dt>On order</dt><dd>${w}</dd>${decks.length ? `<dt>Used by</dt><dd>${h(decks.join(', '))}</dd>` : ''}</dl>${c && c.kind !== 'Basic land' ? `<div class="row"><button class="btn" data-step="1" data-name="${h(n)}">One more</button><button class="btn" data-step="-1" data-name="${h(n)}" ${own ? '' : 'disabled'}>One less</button></div>` : ''}</div>`);
}
function showGame(id) {
  const g = D.games.find(g => g.id === id); if (!g) return; const d = D.decks.find(d => d.id === g.deck), pick = (l, v) => l.find(x => x[0] === v)?.[1];
  open(`${d?.name || g.deck}, ${g.won ? 'won' : 'lost'}`, `<div class="body stack"><dl class="pairs"><dt>Day</dt><dd>${day(g.day)}</dd><dt>List</dt><dd>${h(d?.lists.find(l => l.id === g.list)?.label || g.list)}</dd><dt>Krenko player brought</dt><dd>${h(pick(Logic.FOES, g.foe))}</dd>${[['Ended on turn', g.turn], ['Commander removed', g.removed], ['Lost to', pick(Logic.ENDS, g.died)], ['Fun', g.fun && `${g.fun} of 5`]].filter(x => x[1] !== null && x[1] !== undefined).map(([a, b]) => `<dt>${a}</dt><dd>${h(b)}</dd>`).join('')}</dl>${g.note ? `<p>${h(g.note)}</p>` : ''}<button class="btn" data-ungame="${h(g.id)}">Delete this game</button></div>`);
}
sheet.addEventListener('close', () => { if (draft && $('#game')) collect(); sheet.innerHTML = ''; });
sheet.addEventListener('click', e => { if (e.target === sheet) { collectIf(); sheet.close(); } });
const collectIf = () => { if (draft && $('#game')) collect(); };
document.addEventListener('change', e => { if (e.target.name === 'deck' || e.target.name === 'list') { collect(); const by = e.target.name; if (by === 'deck') draft.list = null; logGame(); $(`#game input[name=${by}]:checked`)?.focus(); } });
document.addEventListener('input', e => { if (e.target.id !== 'q') return; view.q = e.target.value; const box = document.createElement('div'); box.innerHTML = pages.cards(); $('#hits').innerHTML = box.querySelector('#hits').innerHTML; });

const does = {
  log: logGame, close: () => { collectIf(); sheet.close(); }, savegame: saveGame, more: () => { view.more = true; draw(); },
  undo: async () => { if (busy || !D.last) return; busy = true; try { D = await call('undo', { id: D.last.id }); draw(); say(D.what); } catch (e) { say(e.message); } finally { busy = false; } },
  arrived: () => { const n = Logic.orders(D).map(x => x.name); open('Did everything arrive?', `<div class="body"><p>${some(n.length, 'card')} will count as in hand. You can take it back with Undo.</p></div>`, '<div class="save"><button class="btn main" data-do="allarrived">Yes, all of it</button></div>'); },
  allarrived: async () => { if (await save('arrived', { names: Logic.orders(D).map(x => x.name) })) sheet.close(); },
  drop: () => { keep(waiting().slice(1)); draw(); send(); },
  logout: async () => { if (waiting().length) return say('A game still waits on this phone. Let it save first.'); try { await call('logout', {}); D = null; door(); } catch (e) { say(e.message); } },
};
document.addEventListener('click', async e => {
  const b = e.target.closest('button'); if (!b || b.disabled) return; const x = b.dataset;
  if (x.do) return does[x.do](b); if (x.go) return void (location.hash = x.go); if (x.card) return showCard(x.card); if (x.game) return showGame(x.game);
  if (x.sleeve !== undefined) return save('sleeve', { deck: x.deck, list: x.sleeve || null }); if (x.have) return save('card', { name: x.have, field: 'own', by: 1 }); if (x.arrived) return save('arrived', { names: [x.arrived] });
  if (x.step) { if (await save('card', { name: x.name, field: 'own', by: +x.step })) showCard(x.name); return; } if (x.ungame) { if (await save('ungame', { id: x.ungame })) sheet.close(); return; }
  if (x.copy) { const l = D.decks.flatMap(d => d.lists).find(l => l.id === x.copy); try { await navigator.clipboard.writeText(Object.entries(l.cards).map(([n, c]) => `${c} ${n}`).join('\n')); say('List copied'); } catch { say('The list could not be copied here.'); } return; }
  if (x.by) { const box = b.parentElement, o = box.querySelector('output'), lo = +box.dataset.lo, v = o.dataset.v === '' ? (x.by > 0 ? (o.dataset.name === 'turn' ? 8 : 0) : null) : +o.dataset.v + +x.by, n = v === null || v < lo ? '' : Math.min(v, +box.dataset.hi); o.dataset.v = n; o.textContent = n === '' ? box.dataset.none : n; }
});

// ---- the door
function door(first) {
  bar.innerHTML = ''; if (sheet.open) sheet.close(); const word = new URLSearchParams(location.hash.slice(1)).get('setup'); view.word = word;
  page.innerHTML = `<form class="door stack" id="door"><h1>${word ? 'Choose your password' : 'Game night'}</h1><p class="mute">${word ? 'At least 10 characters. Three or four words work well.' : first ? 'Not set up yet. Open the set-up link.' : 'Your decks, cards and games.'}</p><input type="text" autocomplete="username" value="owner" hidden><label class="f"><span>Password</span><input type="password" name="password" autocomplete="${word ? 'new-password' : 'current-password'}" required ${word ? 'minlength="10"' : ''}></label><p class="error" role="alert"></p><button class="btn main">${word ? 'Save and open' : 'Sign in'}</button></form>`;
}
document.addEventListener('submit', async e => {
  e.preventDefault(); if (e.target.id !== 'door') return; const b = e.target.querySelector('button'), bad = e.target.querySelector('.error'); b.disabled = true; bad.textContent = '';
  try { await call(view.word ? 'setup' : 'login', { password: e.target.password.value, ...(view.word ? { token: view.word } : {}) }); history.replaceState(null, '', '#decks'); await load(); } catch (x) { bad.textContent = x.message; b.disabled = false; }
});
async function load() {
  try { D = await call('data'); draw(); send(); }
  catch (e) { if (D) return; if (e instanceof NoSignal) { page.innerHTML = `<div class="wait stack"><p>${h('No signal. Your decks can not be loaded.')}</p><button class="btn main" data-do="again">Try again</button></div>`; } else if (!$('#door')) page.innerHTML = `<div class="wait stack"><p>${h(e.message)}</p><button class="btn main" data-do="again">Try again</button></div>`; }
}
does.again = start;
async function start() { if (/^#setup=/.test(location.hash)) return door(); try { const me = await call('me'); if (me.in) return load(); door(me.new); } catch { load(); } }
start();
