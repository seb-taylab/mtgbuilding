// The whole page. It draws from the last answer of the server and draws again after every save.
const $ = s => document.querySelector(s), page = $('#page'), bar = $('#bar'), sheet = $('#sheet'), toast = $('#toast');
const h = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
const some = (n, one, many = one + 's') => `${n} ${n === 1 ? one : many}`;
const key = () => crypto.randomUUID(), today = () => new Date().toLocaleDateString('en-CA');
const day = d => new Date(d + 'T12:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: d.startsWith(today().slice(0, 4)) ? undefined : 'numeric' });
let D = null, view = {}, old = false, busy = false, timer;

class NoSignal extends Error {}
const sure = e => e.status >= 400 && e.status < 500; // the server said no: nothing was saved. Anything else may have been saved
async function call(path, body) {
  let r; try { r = await fetch('/api/' + path, body ? { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body), signal: AbortSignal.timeout(12000) } : { signal: AbortSignal.timeout(8000) }); } catch { throw new NoSignal('No signal. Try again.'); }
  let out; try { out = await r.json(); } catch { throw new NoSignal('No answer from the app. Try again.'); }
  if (r.status === 401 && path !== 'login') { D = null; forget(); door(); }
  if (!r.ok) throw Object.assign(new Error(out.error || 'Something went wrong. Try again.'), { status: r.status }); return out;
}
function say(text, undo) { clearTimeout(timer); (sheet.open ? sheet : document.body).append(toast); toast.innerHTML = `<span>${h(text)}</span>${undo ? '<button data-do="undo">Undo</button>' : ''}`; timer = setTimeout(() => toast.innerHTML = '', undo ? 9000 : 5000); }
// Saves go one after another, so quick taps all count. A save without a clear answer keeps its key: pressed again, it can not count twice.
let line = Promise.resolve(); const tries = new Map(), inTurn = fn => line = line.then(fn, fn);
const save = (act, body) => inTurn(async () => {
  const what = JSON.stringify([act, body]), id = tries.get(what) || key(); tries.set(what, id);
  try { got(await call('do', { act, key: id, ...body })); tries.delete(what); say(D.what, true); return true; }
  catch (e) { if (sure(e)) tries.delete(what); say(sure(e) ? e.message : 'No clear answer. It may not have been saved. Try again.'); return false; }
});
// What this phone last saw, so that the app opens without signal
const store = (k, v) => { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch {} }, stored = k => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } };
const forget = () => store('seen', null);
const seen = () => { const s = stored('seen'); if (s) { D = s; old = true; draw(); } return !!s; };
function got(data) { D = data; old = false; store('seen', { ...data, what: undefined }); draw(); }

// ---- games without signal wait on this phone, in order, until the server has them
const waiting = () => stored('waiting') || [], keep = list => localStorage.setItem('waiting', JSON.stringify(list));
let sending = false;
async function send() {
  if (sending) return; sending = true;
  try { for (let g; (g = waiting().find(x => !x.stuck));) {
    let out; try { out = await call('do', g); } catch (e) { if (!sure(e) || e.status === 401) break; keep(waiting().map(x => x.key === g.key ? { ...x, stuck: e.message } : x)); draw(); continue; }
    keep(waiting().filter(x => x.key !== g.key)); got(out); say('Game saved', true);
  } } finally { sending = false; }
}
addEventListener('online', () => D && !sheet.open ? load() : send()); document.addEventListener('visibilitychange', () => { if (!document.hidden && D && !sheet.open) load(); });

// ---- pieces
const meter = r => { const w = n => (100 * n / r.total).toFixed(1); return `<div class="meter" aria-hidden="true">${[['a', r.hand], ['b', r.coming], ['c', r.missing]].filter(x => x[1].length).map(([c, l]) => `<i class="${c}" data-w="${w(l.length)}"></i>`).join('')}</div>`; };
const state = (r, move = 0) => !r.coming.length && !r.missing.length ? `<span class="state ${move ? 'late' : 'yes'}">${move ? `${some(move, 'card')} to move from another deck` : 'Ready to play'}</span>` : `<span class="state ${r.missing.length ? 'no' : 'late'}">${[r.coming.length && `${r.coming.length} on order`, r.missing.length && `${r.missing.length} to find`].filter(Boolean).join(', ')}</span>`;
const last = () => D.last ? `<div class="panel row spread"><span class="mute">Last change: ${h(D.last.what)}</span><button class="btn" data-do="undo">Undo</button></div>` : '';
const gone = d => D.sleeved[d.id] && !d.lists.some(l => l.id === D.sleeved[d.id]);
const record = r => r.n ? `Won ${r.won} of ${r.n}` : 'No games yet';
const item = (n, right = '') => `<li class="item"><span><button class="link" data-card="${h(n)}">${h(n)}</button></span>${right}</li>`;

// ---- pages
const pages = {
  decks() {
    const stuck = waiting().find(x => x.stuck), n = waiting().filter(x => !x.stuck).length, g = D.games.length;
    return `<div class="stack"><h1>What are you playing?</h1>${old ? '<p class="panel">No signal. This is what your phone saw last.</p>' : ''}${n ? `<p class="panel">${some(n, 'game')} ${n === 1 ? 'waits' : 'wait'} on this phone until there is signal.</p>` : ''}${stuck ? `<div class="panel"><p>The game of ${day(stuck.day)} could not be saved. ${h(stuck.stuck)}</p><button class="btn" data-drop="${h(stuck.key)}">Remove it</button></div>` : ''}
      <div class="decks">${D.decks.map(d => { const l = Logic.pick(d, D), r = Logic.ready(l, D); return `<button class="deck" data-go="deck/${d.id}"><span class="top"><span class="name">${h(d.name)}</span><span class="tag">${gone(d) ? 'Older list sleeved' : D.sleeved[d.id] ? 'Sleeved' : ''}</span></span><img src="${h(d.art)}" alt="${h(d.commander)}" width="626" height="340"><div class="text">${state(r, Logic.borrow(d.id, l, D).length)}${meter(r)}<span class="small mute">${h(l.label)} · ${record(Logic.record(D.games, d.id))}</span></div></button>`; }).join('')}</div>
      ${g < 20 ? `<p class="mute">${some(20 - g, 'more game')} until the simulator can be checked against your table.</p>` : ''}</div>`;
  },
  deck(id, listId) {
    const d = D.decks.find(d => d.id === id); if (!d) return pages.decks(); const l = d.lists.find(l => l.id === listId) || Logic.pick(d, D), r = Logic.ready(l, D), b = Logic.borrow(d.id, l, D), on = D.sleeved[d.id] === l.id, rec = Logic.record(D.games, d.id, l.id);
    const kinds = ['Creature', 'Artifact', 'Enchantment', 'Instant', 'Sorcery', 'Planeswalker', 'Other', 'Land', 'Basic land'];
    return `<div class="two"><div class="stack"><button class="link" data-go="decks">All decks</button><section class="hero"><div class="top"><h1>${h(d.name)}</h1><span class="small">${h(d.commander)}</span></div><img src="${h(d.art)}" alt="" width="626" height="340"><p class="by">Art by ${h(d.artist)}</p></section>
      ${d.lists.length > 1 ? `<div class="pills" role="group" aria-label="Which list">${d.lists.map(x => `<button data-go="deck/${d.id}/${x.id}" aria-pressed="${x === l}">${h(x.label)}</button>`).join('')}</div>` : ''}
      <section class="panel">${gone(d) ? '<p>You sleeved an older list. Check the cards, then press the button.</p>' : ''}${state(r, b.length)}<p class="mute">${r.hand.length} of ${r.total} cards in hand, basic lands not counted</p>${meter(r)}<button class="btn ${on ? '' : 'main'}" data-sleeve="${on ? '' : l.id}" data-deck="${d.id}">${on ? 'Take apart' : 'I sleeved this list'}</button></section></div>
      <div class="stack">${b.length ? `<section class="panel"><h2>Take from another deck</h2><ul class="list">${b.map(x => item(x.name, `<span class="mute">${h(x.from.join(', '))}</span>`)).join('')}</ul></section>` : ''}
      ${r.missing.length ? `<section class="panel"><h2>To find</h2><ul class="list">${r.missing.map(n => item(n, `<button class="btn" data-have="${h(n)}">I have it</button>`)).join('')}</ul></section>` : ''}
      ${r.coming.length ? `<section class="panel"><details><summary>${some(r.coming.length, 'card')} on order</summary><ul class="list">${r.coming.map(n => item(n)).join('')}</ul></details></section>` : ''}
      <section class="panel"><h2>How it does</h2><dl class="pairs"><dt>Your games</dt><dd>${record(rec)}</dd><dt>Simulator, Krenko at the table</dt><dd>${Math.round(l.sim.krenko)} in 100</dd><dt>Simulator, She-Ra at the table</dt><dd>${Math.round(l.sim.shera)} in 100</dd></dl><p class="small mute">The simulator is not checked against real games yet. Use it to compare lists.</p></section>
      <section class="panel"><h2>The list</h2>${kinds.map(k => { const c = Object.keys(l.cards).filter(n => D.cards[n].kind === k).sort((a, b) => D.cards[a].mv - D.cards[b].mv || a.localeCompare(b)); return c.length ? `<details><summary>${{ Sorcery: 'Sorceries' }[k] || k + 's'}, ${c.reduce((s, n) => s + l.cards[n], 0)}</summary><ul class="list">${c.map(n => item(n, `<span class="small ${k === 'Basic land' ? 'mute' : r.hand.includes(n) ? 'yes' : r.coming.includes(n) ? 'late' : 'no'}">${k === 'Basic land' ? l.cards[n] : r.hand.includes(n) ? 'In hand' : r.coming.includes(n) ? 'On order' : 'To find'}</span>`)).join('')}</ul></details>` : ''; }).join('')}<button class="btn" data-copy="${l.id}">Copy the list</button></section></div></div>`;
  },
  cards() {
    const o = Logic.orders(D), q = (view.q || '').toLowerCase().trim(), hits = q.length > 1 ? [...new Set([...Object.keys(D.box), ...Object.keys(D.cards)])].filter(n => n.toLowerCase().includes(q)).sort((a, b) => a.toLowerCase().indexOf(q) - b.toLowerCase().indexOf(q) || a.localeCompare(b)) : [];
    return `<div class="stack"><h1>Cards</h1><label class="f"><span>Do I have it?</span><input type="search" id="q" value="${h(view.q || '')}" autocomplete="off" placeholder="Card name"></label><div id="hits">${found(q, hits)}</div>
      ${o.length ? `<section class="panel"><h2>On order</h2><p class="mute">${some(o.length, 'card')} to come. Those your decks wait for are on top.</p><button class="btn main" data-do="arrived">The whole order arrived</button><ul class="list">${o.slice(0, view.more ? 999 : 6).map(x => item(x.name, `<span class="small mute">${h(x.decks.join(', '))}</span><button class="btn" data-arrived="${h(x.name)}">Arrived</button>`)).join('')}</ul>${!view.more && o.length > 6 ? `<button class="link" data-do="more">Show all ${o.length}</button>` : ''}</section>` : ''}${last()}</div>`;
  },
  games() {
    return `<div class="stack"><h1>Games</h1>${D.games.length ? `<section class="panel"><ul class="list">${D.games.map(g => `<li><button class="item" data-game="${h(g.id)}"><span><strong>${h(D.decks.find(d => d.id === g.deck)?.name || g.deck)}</strong><br><span class="small mute">${day(g.day)}${g.turn ? `, turn ${g.turn}` : ''}</span></span><span class="state ${g.won ? 'yes' : 'no'}">${g.won ? 'Won' : 'Lost'}</span></button></li>`).join('')}</ul></section>` : '<section class="panel"><p>No games yet. Log one right after you play: it takes a few taps.</p><button class="btn main" data-do="log">Log a game</button></section>'}
      ${last()}<section class="panel"><details><summary>Files and sign out</summary><p class="mute">The deck tools read these two files.</p><div class="row"><a class="btn" href="/api/games.csv" download>Games</a><a class="btn" href="/api/box.csv" download>Cards</a><button class="btn" data-do="logout">Sign out</button></div></details></section></div>`;
  },
};
const found = (q, hits) => q.length < 2 ? '' : hits.length ? `<section class="panel"><ul class="list">${hits.slice(0, 12).map(n => { const c = Logic.have(D.box, n), w = Logic.coming(D.box, n); return item(n, `<span class="state ${c ? 'yes' : w ? 'late' : 'no'}">${c ? `${c} in hand` : w ? 'On order' : 'None'}</span>`); }).join('')}</ul>${hits.length > 12 ? `<p class="small mute">${hits.length - 12} more. Type more of the name.</p>` : ''}</section>` : '<p class="panel">Not in your cards.</p>';

function draw() {
  if (!D) return; const a = document.activeElement, caret = a.id === 'q' ? [a.selectionStart, a.selectionEnd] : null, had = page.contains(a) && a !== page && (a.id ? '#' + a.id : Object.entries(a.dataset).map(([k, v]) => `[data-${k}="${CSS.escape(v)}"]`).join('')), [p, ...rest] = (location.hash.slice(1) || 'decks').split('/'), name = Object.hasOwn(pages, p) ? p : 'decks', opened = [...page.querySelectorAll('details[open] > summary')].map(s => s.textContent.replace(/[\d ,]+/g, ''));
  bar.innerHTML = `<nav aria-label="Menu">${[['decks', 'Decks'], ['cards', 'Cards']].map(tab).join('')}<button class="log" data-do="log">Log a game</button>${tab(['games', 'Games'])}</nav>`;
  function tab([id, label]) { return `<button data-go="${id}" ${name === id || (id === 'decks' && name === 'deck') ? 'aria-current="page"' : ''}>${label}</button>`; }
  page.innerHTML = pages[name](...rest); for (const i of page.querySelectorAll('[data-w]')) i.style.width = i.dataset.w + '%';
  if (page.dataset.at === location.hash) for (const s of page.querySelectorAll('details > summary')) if (opened.includes(s.textContent.replace(/[\d ,]+/g, ''))) s.parentElement.open = true;
  page.dataset.at = location.hash; if (had !== false && !sheet.open) (had && page.querySelector(had) || page).focus({ preventScroll: true }); if (caret && $('#q')) $('#q').setSelectionRange(...caret);
}
addEventListener('hashchange', () => { if (/^#setup=/.test(location.hash)) return start(); if (!D) return; view = {}; if (sheet.open) sheet.close(); draw(); scrollTo(0, 0); page.focus({ preventScroll: true }); });

// ---- sheets
function open(title, body, foot = '') { view.card = null; sheet.innerHTML = `<div class="head"><h2 id="sheet-title" tabindex="-1">${h(title)}</h2><button class="close" data-do="close" aria-label="Close">×</button></div>${body}${foot}`; if (toast.innerHTML) sheet.append(toast); if (!sheet.open) sheet.showModal(); sheet.scrollTop = 0; $('#sheet-title').focus(); }
const chips = (name, label, list, on, wide) => `<fieldset><legend>${label}</legend><div class="chips ${wide ? 'wide' : ''}">${list.map(([v, t]) => `<label><input type="radio" name="${name}" value="${h(v)}" ${v === on ? 'checked' : ''}><span>${h(t)}</span></label>`).join('')}</div></fieldset>`;
const step = (name, label, v, lo, hi, none) => `<fieldset><legend>${label}</legend><div class="step" data-lo="${lo}" data-hi="${hi}" data-none="${none}"><button type="button" data-by="-1" aria-label="${label}: less">−</button><output data-name="${name}" data-v="${v ?? ''}">${v ?? none}</output><button type="button" data-by="1" aria-label="${label}: more">+</button></div></fieldset>`;
let draft = stored('draft'); // kept on this phone until it is saved: closing the app does not lose what was typed
function logGame() {
  if (draft && !draft.touched) draft = null;
  const at = location.hash.split('/'), last = D.games[0], first = at[0] === '#deck' ? at[1] : Object.keys(D.sleeved)[0] || last?.deck || D.decks[0].id; draft ||= { key: key(), deck: first, list: at[0] === '#deck' && at[2], foe: last?.foe || 'krenko', day: today() };
  const d = D.decks.find(d => d.id === draft.deck) || D.decks[0], l = d.lists.find(l => l.id === draft.list) || Logic.pick(d, D); draft.list = l.id;
  open('Log a game', `<form id="game" class="body stack">${chips('deck', 'Your deck', D.decks.map(d => [d.id, d.name]), d.id)}${d.lists.length > 1 ? chips('list', 'Which list', d.lists.map(l => [l.id, l.label]), l.id) : ''}${chips('won', 'How did it go?', [['y', 'Won'], ['n', 'Lost']], draft.won, true)}
    <div class="half">${step('turn', 'Ended on turn', draft.turn, 1, 60, '?')}${step('removed', 'Commander removed', draft.removed, 0, 30, '?')}</div>${chips('foe', 'What the Krenko player brought', Logic.FOES, draft.foe)}
    <details ${draft.open || draft.day !== today() ? 'open' : ''}><summary>More</summary><div class="stack">${chips('died', 'If you lost, to what?', Logic.ENDS, draft.died)}${chips('fun', 'How much fun?', [1, 2, 3, 4, 5].map(n => [String(n), String(n)]), draft.fun)}<label class="f"><span>Day</span><input type="date" name="day" value="${h(draft.day)}" max="${today()}"></label><label class="f"><span>Note</span><textarea name="note" maxlength="400">${h(draft.note)}</textarea></label></div></details><p class="error" role="alert"></p></form>`, '<div class="save"><button class="btn main" data-do="savegame">Save game</button></div>');
}
function collect() { const f = $('#game'); if (!f) return; const x = Object.fromEntries(new FormData(f)); Object.assign(draft, x, { open: f.querySelector('details').open }); for (const o of f.querySelectorAll('output')) draft[o.dataset.name] = o.dataset.v === '' ? null : +o.dataset.v; store('draft', draft.touched ? draft : null); }
const touch = e => { if (draft && e.target.closest?.('#game')) { draft.touched = true; collect(); } };
async function saveGame(b) {
  collect(); const bad = $('#game .error'); if (!draft.won) { bad.textContent = 'Choose Won or Lost.'; bad.scrollIntoView({ block: 'center' }); return; } if (!draft.day) { bad.textContent = 'Choose the day of the game.'; $('#game details').open = true; $('#game [name=day]').focus(); return; } if (busy) return; const done = () => { draft = null; store('draft', null); sheet.close(); };
  const g = { act: 'game', key: draft.key, day: draft.day, deck: draft.deck, list: draft.list, foe: draft.foe, won: draft.won === 'y', turn: draft.turn, removed: draft.removed, died: draft.won === 'n' ? draft.died || null : null, fun: draft.fun ? +draft.fun : null, note: draft.note || '' };
  busy = true; b.disabled = true; b.textContent = 'Saving';
  try { const out = await call('do', g); done(); got(out); say(D.what, true); }
  catch (e) { if (!sure(e) || e.status === 401) { keep([...waiting().filter(x => x.key !== g.key), g]); done(); if (D) draw(); else door(); say(D ? 'No signal. The game waits on this phone.' : 'Sign in. The game waits on this phone.'); } else { bad.textContent = e.message; b.disabled = false; b.textContent = 'Save game'; } }
  finally { busy = false; }
}
function showCard(n) {
  const c = D.cards[n], own = Logic.have(D.box, n), w = Logic.coming(D.box, n), decks = D.decks.filter(d => d.lists.some(l => l.cards[n])).map(d => d.name);
  open(n, `<div class="body stack">${c?.img ? `<img class="face" src="${h(c.img)}" alt="${h(n)}" width="488" height="680">` : ''}<dl class="pairs"><dt>In hand</dt><dd>${own}</dd><dt>On order</dt><dd>${w}</dd>${decks.length ? `<dt>Used by</dt><dd>${h(decks.join(', '))}</dd>` : ''}</dl>${c?.kind !== 'Basic land' ? `<div class="row"><button class="btn" data-step="1" data-name="${h(n)}">One more</button><button class="btn" data-step="-1" data-name="${h(n)}" ${own ? '' : 'disabled'}>One less</button>${w ? `<button class="btn" data-order="-1" data-name="${h(n)}">Cancel one order</button>` : `<button class="btn" data-order="1" data-name="${h(n)}">I ordered it</button>`}</div>` : ''}</div>`); view.card = n;
}
function showGame(id) {
  const g = D.games.find(g => g.id === id); if (!g) return; const d = D.decks.find(d => d.id === g.deck), pick = (l, v) => l.find(x => x[0] === v)?.[1];
  open(`${d?.name || g.deck}, ${g.won ? 'won' : 'lost'}`, `<div class="body stack"><dl class="pairs"><dt>Day</dt><dd>${day(g.day)}</dd><dt>List</dt><dd>${h(d?.lists.find(l => l.id === g.list)?.label || g.list)}</dd><dt>Krenko player brought</dt><dd>${h(pick(Logic.FOES, g.foe))}</dd>${[['Ended on turn', g.turn], ['Commander removed', g.removed], ['Lost to', pick(Logic.ENDS, g.died)], ['Fun', g.fun && `${g.fun} of 5`]].filter(x => x[1] !== null && x[1] !== undefined).map(([a, b]) => `<dt>${a}</dt><dd>${h(b)}</dd>`).join('')}</dl>${g.note ? `<p>${h(g.note)}</p>` : ''}<button class="btn" data-ungame="${h(g.id)}">Delete this game</button></div>`);
}
sheet.addEventListener('close', () => { document.body.append(toast); sheet.innerHTML = ''; view.card = null; });
sheet.addEventListener('click', e => { if (e.target === sheet) { collectIf(); sheet.close(); } });
const collectIf = () => { if (draft && $('#game')) collect(); };
document.addEventListener('change', e => { touch(e); if (e.target.name === 'deck' || e.target.name === 'list') { collect(); const by = e.target.name; if (by === 'deck') draft.list = null; logGame(); $(`#game input[name=${by}]:checked`)?.focus(); } });
document.addEventListener('input', e => { touch(e); if (e.target.id !== 'q') return; view.q = e.target.value; const box = document.createElement('div'); box.innerHTML = pages.cards(); $('#hits').innerHTML = box.querySelector('#hits').innerHTML; });

const does = {
  log: logGame, close: () => { collectIf(); sheet.close(); }, savegame: saveGame, more: () => { view.more = true; draw(); },
  undo: () => { const id = D?.last?.id; return id && inTurn(async () => { try { got(await call('undo', { id })); tries.clear(); say(D.what); if (sheet.open && view.card) showCard(view.card); } catch (e) { say(sure(e) ? e.message : 'No clear answer. Look again before you press Undo once more.'); } }); },
  arrived: () => { const n = Logic.orders(D).map(x => x.name); open('Did everything arrive?', `<div class="body"><p>${some(n.length, 'card')} will count as in hand. You can take it back with Undo.</p></div>`, '<div class="save"><button class="btn main" data-do="allarrived">Yes, all of it</button></div>'); },
  allarrived: async () => { if (await save('arrived', { names: Logic.orders(D).map(x => x.name) })) sheet.close(); },
  logout: async () => { if (waiting().length) return say('A game still waits on this phone. Let it save first.'); try { await call('logout', {}); D = null; draft = null; store('draft', null); forget(); door(); } catch (e) { say(e.message); } },
};
document.addEventListener('click', async e => {
  const b = e.target.closest('button'); if (!b || b.disabled) return; const x = b.dataset;
  if (x.by) { const box = b.parentElement, o = box.querySelector('output'), lo = +box.dataset.lo, v = o.dataset.v === '' ? (x.by > 0 ? (o.dataset.name === 'turn' ? 8 : 0) : null) : +o.dataset.v + +x.by, n = v === null || v < lo ? '' : Math.min(v, +box.dataset.hi); o.dataset.v = n; o.textContent = n === '' ? box.dataset.none : n; return touch(e); }
  if (x.step) { if (await save('card', { name: x.name, field: 'own', by: +x.step }) && view.card === x.name) showCard(x.name); return; } // quick taps on One more all count
  if (pressed.has(b)) return; pressed.add(b); try { await press(b, x); } finally { pressed.delete(b); } // everything else counts once, however often it is tapped
});
const pressed = new WeakSet();
async function press(b, x) {
  if (x.do) return does[x.do](b); if (x.go) return void (location.hash = x.go); if (x.card) return showCard(x.card); if (x.game) return showGame(x.game);
  if (x.sleeve !== undefined) return save('sleeve', { deck: x.deck, list: x.sleeve || null }); if (x.have) return save('card', { name: x.have, field: 'own', by: 1 }); if (x.arrived) return save('arrived', { names: [x.arrived] });
  if (x.order) { if (await save('card', { name: x.name, field: 'coming', by: +x.order }) && view.card === x.name) showCard(x.name); return; } if (x.drop) { keep(waiting().filter(g => g.key !== x.drop)); return draw(); } if (x.ungame) { if (await save('ungame', { id: x.ungame })) sheet.close(); return; }
  if (x.copy) { const l = D.decks.flatMap(d => d.lists).find(l => l.id === x.copy); try { await navigator.clipboard.writeText(Object.entries(l.cards).map(([n, c]) => `${c} ${n}`).join('\n')); say('List copied'); } catch { say('The list could not be copied here.'); } return; }
}

// ---- the door
function door(first) {
  bar.innerHTML = ''; toast.innerHTML = ''; if (sheet.open) sheet.close(); const word = new URLSearchParams(location.hash.slice(1)).get('setup'); const setup = !!word || first; view.setup = setup; view.word = word; if (setup) D = null;
  page.innerHTML = `<form class="door stack" id="door"><h1>${setup ? 'Choose your password' : 'Game night'}</h1><p class="mute">${setup ? 'At least 10 characters. Three or four words work well.' : waiting().length ? 'Sign in. Your game waits on this phone.' : 'Your decks, cards and games.'}</p><input type="text" autocomplete="username" value="owner" hidden>${setup && !word ? '<label class="f"><span>Set-up word, as saved in Vercel</span><input type="text" name="word" autocomplete="off" autocapitalize="none" spellcheck="false" required></label>' : ''}<label class="f"><span>${setup ? 'New password' : 'Password'}</span><input type="password" name="password" autocomplete="${setup ? 'new-password' : 'current-password'}" required ${setup ? 'minlength="10"' : ''}></label><p class="error" role="alert"></p><button class="btn main">${setup ? 'Save and open' : 'Sign in'}</button></form>`;
}
document.addEventListener('submit', async e => {
  e.preventDefault(); if (e.target.id !== 'door') return; const b = e.target.querySelector('button'), bad = e.target.querySelector('.error'); b.disabled = true; bad.textContent = '';
  try { await call(view.setup ? 'setup' : 'login', { password: e.target.password.value, ...(view.setup ? { token: view.word || e.target.word.value.trim() } : {}) }); history.replaceState(null, '', '#decks'); await load(); } catch (x) { bad.textContent = x.message; b.disabled = false; }
});
async function load() {
  try { got(await call('data')); tries.clear(); send(); }
  catch (e) { if (D) return; if (!e.status && seen()) return; if (e instanceof NoSignal) { page.innerHTML = `<div class="wait stack"><p>${h('No signal. Your decks can not be loaded.')}</p><button class="btn main" data-do="again">Try again</button></div>`; } else if (!$('#door')) page.innerHTML = `<div class="wait stack"><p>${h(e.message)}</p><button class="btn main" data-do="again">Try again</button></div>`; }
}
does.again = start;
navigator.serviceWorker?.register('sw.js').catch(() => {});
addEventListener('pagehide', () => { if ($('#game')) collect(); });
async function start() { if (/^#setup=./.test(location.hash)) return door(); try { const me = await call('me'); if (me.in) return load(); forget(); door(me.new); } catch { if (seen()) return load(); load(); } }
start();
