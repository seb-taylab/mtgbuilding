"""For a deck: Commander Spellbook combos that are 1 card away. Prints JSON lines."""
import json,sys,urllib.request
sys.path.insert(0,'tools'); import decklist as DL
def near(deck):
    L=DL.load(deck)
    body=json.dumps({'commanders':[{'card':n} for q,n,c in L if c],'main':[{'card':n} for q,n,c in L if not c]}).encode()
    r=json.load(urllib.request.urlopen(urllib.request.Request('https://backend.commanderspellbook.com/find-my-combos',data=body,headers={'Content-Type':'application/json','User-Agent':'mtg-engine/0.1'}),timeout=90))['results']
    have={n for q,n,c in L}; cmd={n for q,n,c in L if c}
    out=[]
    for v in r.get('almostIncluded',[]):
        cards=[u['card']['name'] for u in v['uses']]
        miss=[c for c in cards if c not in have and c.split(' // ')[0] not in {h.split(' // ')[0] for h in have}]
        feats=[p['feature']['name'] for p in v['produces']]
        out.append(dict(id=v['id'],cards=cards,missing=miss,produces=feats,uses_cmd=bool(cmd & set(cards)),bracket=v.get('bracketTag'),popularity=v.get('popularity'),desc=(v.get('description') or '')[:400],prereq=(v.get('easyPrerequisites') or v.get('notablePrerequisites') or '')[:200]))
    return out
if __name__=='__main__':
    for d in sys.argv[1:]:
        o=near(d); json.dump(o,open(f'/tmp/claude-0/-home-claude/548f5c14-d2c6-572e-badc-45fe0548e2bf/scratchpad/b2/near_{d}.json','w'),indent=0); print(d,len(o))
