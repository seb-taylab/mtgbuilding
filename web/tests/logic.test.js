const test = require('node:test'), assert = require('node:assert/strict'), L = require('../public/logic.js'), DATA = require('../lib/decks.json');
const cards = { A: { kind: 'Creature' }, B: { kind: 'Artifact' }, C: { kind: 'Instant' }, Plains: { kind: 'Basic land' }, 'F // G': { kind: 'Creature' } };
const l1 = { id: 'l1', cards: { A: 1, B: 1, C: 1, Plains: 20 } }, l2 = { id: 'l2', cards: { B: 1, Plains: 20, 'F // G': 1 } }, decks = [{ id: 'one', name: 'One', lists: [l1] }, { id: 'two', name: 'Two', lists: [l2] }];
const data = (box, sleeved = {}) => ({ cards, decks, box, sleeved });
test('a card is in hand, on order or to find; basic lands do not count', () => {
  const r = L.ready(l1, data({ A: [0, 1, 0], B: [0, 0, 1] })); assert.deepEqual(r, { hand: ['A'], coming: ['B'], missing: ['C'], total: 3 });
});
test('a card in hand counts as in hand while another copy is on order', () => assert.deepEqual(L.ready(l2, data({ B: [1, 0, 1] })).hand, ['B']));
test('a two-sided card is found under its front name', () => assert.deepEqual(L.ready(l2, data({ F: [1, 0, 0], B: [1, 0, 0] })).missing, []));
test('one copy in another sleeved deck has to move; a second copy does not', () => {
  assert.deepEqual(L.borrow('one', l1, data({ B: [1, 0, 0] }, { two: 'l2' })), [{ name: 'B', from: ['Two'] }]);
  assert.deepEqual(L.borrow('one', l1, data({ B: [1, 1, 0] }, { two: 'l2' })), []); assert.deepEqual(L.borrow('one', l1, data({ B: [1, 0, 0] })), []);
});
test('an older sleeved list still holds its cards', () => assert.deepEqual(L.borrow('one', l1, data({ B: [1, 0, 0] }, { two: 'gone' })), [{ name: 'B', from: ['Two'] }]));
test('files: commas and quotes survive, a note can not become a formula', () => {
  const g = { day: '2026-12-30', deck: 'wakanda', foe: 'krenko', won: true, turn: 8, removed: null, died: null, note: '=1+1, "hi"', list: 'wakanda_v20', fun: 4, id: 'abc' };
  assert.equal(L.gamesCsv([g]).split('\n')[1], `2026-12-30,wakanda,krenko,y,8,,,,"'=1+1, ""hi""",wakanda_v20,4,abc`); assert.match(L.boxCsv({ "Akroma, X": [1, 0, 0] }), /"Akroma, X",1,0,0,/);
});
test('every list in the app has 100 cards and at most 3 Game Changers', () => {
  for (const d of DATA.decks) for (const l of d.lists) { assert.equal(Object.values(l.cards).reduce((a, b) => a + b), 100, l.id); assert.ok(Object.keys(l.cards).filter(n => DATA.cards[n].gc).length <= 3, l.id); assert.ok(l.cards[d.commander], l.id); assert.ok(l.sim.krenko > 0 && l.sim.shera > 0); for (const n of Object.keys(l.cards)) assert.match(DATA.cards[n].img, /^https:\/\/cards\.scryfall\.io\//, n); }
});
