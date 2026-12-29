// What the numbers mean. Used by the page, the server and the tests.
(function (root) {
  const FOES = [['krenko', 'Krenko'], ['shera', 'She-Ra'], ['other', 'Something else']], ENDS = [['combat', 'Combat'], ['drain', 'Drain'], ['combo', 'Combo'], ['concede', 'Gave up']];
  // The box may hold a two-sided card under its front name only.
  const at = (box, name) => box[name] || box[name.split(' // ')[0]] || [0, 0, 0];
  const have = (box, name) => at(box, name)[0] + at(box, name)[1], coming = (box, name) => at(box, name)[2];
  const basic = (cards, n) => cards[n]?.kind === 'Basic land';
  // Every card that is not a basic land: in hand, on order, or neither.
  function ready(list, data) {
    const out = { hand: [], coming: [], missing: [], total: 0 };
    for (const n of Object.keys(list.cards)) { if (basic(data.cards, n)) continue; out.total++; (have(data.box, n) > 0 ? out.hand : coming(data.box, n) > 0 ? out.coming : out.missing).push(n); }
    return out;
  }
  // An older sleeved list is not in the app any more. The newest one is close to it, so its cards still count as in use.
  const listIn = (data, deck) => { const d = data.decks.find(d => d.id === deck); return data.sleeved[deck] ? d?.lists.find(l => l.id === data.sleeved[deck]) || d?.lists[0] : undefined; };
  // Cards this list needs that now sit in another sleeved deck, because there are fewer copies than decks.
  function borrow(deck, list, data) {
    const out = [];
    for (const n of Object.keys(list.cards)) {
      if (basic(data.cards, n) || !have(data.box, n)) continue;
      const others = data.decks.filter(d => d.id !== deck && listIn(data, d.id)?.cards[n]); if (others.length && have(data.box, n) <= others.length) out.push({ name: n, from: others.map(d => d.name) });
    }
    return out;
  }
  // The list to show first: the sleeved one, else the first complete one, else the one with the fewest gaps.
  function pick(d, data) {
    const s = d.lists.find(l => l.id === data.sleeved[d.id]); if (s) return s;
    const gaps = l => { const r = ready(l, data); return r.coming.length + r.missing.length; }; return [...d.lists].reverse().sort((a, b) => gaps(a) - gaps(b))[0];
  }
  const record = (games, deck, list) => { const g = games.filter(x => x.deck === deck && (!list || x.list === list)); return { n: g.length, won: g.filter(x => x.won).length }; };
  // Everything on order, and which decks wait for it.
  const orders = data => Object.keys(data.box).filter(n => data.box[n][2] > 0).map(n => ({ name: n, n: data.box[n][2], decks: data.decks.filter(d => d.lists.some(l => Object.keys(l.cards).some(c => c === n || c.split(' // ')[0] === n))).map(d => d.name) })).sort((a, b) => b.decks.length - a.decks.length || a.name.localeCompare(b.name));
  const cell = v => { const s = v === null || v === undefined ? '' : String(v); return /[",\r\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
  // A note is free text: a leading sign must not turn into a formula in a spreadsheet.
  const plain = s => /^[=+\-@\t]/.test(s) ? "'" + s : s;
  const csv = rows => rows.map(r => r.map(cell).join(',')).join('\n') + '\n';
  const gamesCsv = games => csv([['date', 'deck', 'opponent', 'won', 'ended_turn', 'cmd_removed', 'removed_by', 'died_to', 'notes', 'list', 'fun', 'id'], ...[...games].reverse().map(g => [g.day, g.deck, g.foe, g.won ? 'y' : 'n', g.turn, g.removed, '', g.died, plain(g.note), g.list, g.fun, g.id])]);
  const boxCsv = box => csv([['card', 'real', 'proxy_printed', 'proxy_pending', 'note'], ...Object.keys(box).sort().map(n => [n, ...box[n], ''])]);
  const api = { FOES, ENDS, have, coming, basic, ready, borrow, pick, record, orders, gamesCsv, boxCsv };
  if (typeof module === 'object') module.exports = api; else root.Logic = api;
})(this);
