import json,sys,urllib.request
sys.path.insert(0,'tools'); import decklist as DL
L=DL.load(sys.argv[1])
body=json.dumps({'commanders':[{'card':n} for q,n,c in L if c],'main':[{'card':n} for q,n,c in L if not c]}).encode()
r=json.load(urllib.request.urlopen(urllib.request.Request('https://backend.commanderspellbook.com/find-my-combos',data=body,headers={'Content-Type':'application/json','User-Agent':'mtg-engine/0.1'}),timeout=60))['results']
for v in r['included']:
    print(len(v['uses']),'cards:',' + '.join(u['card']['name'] for u in v['uses']),'=>',', '.join(p['feature']['name'] for p in v['produces'])[:150])
