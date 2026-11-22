import json,sys,collections,csv,openpyxl,re
from openpyxl.styles import Font,PatternFill
S='/tmp/claude-0/-home-claude/548f5c14-d2c6-572e-badc-45fe0548e2bf/scratchpad/'
sys.path.insert(0,S+'mtg-engine/tools'); import decklist as DL
U,i=DL.universe(); canon=lambda n: U[i[n.lower()]]['name'] if n.lower() in i else n
DECKS=[('Wakanda','wakanda_v4',"Wakanda v4 — T'Challa","Kill: T'Challa voltron (Genji Glove, Colossus Hammer, Kaldra) with Puresteel Paladin equip {0}. v4 (16 Nov, aim win by T8): Shuri out, Leyline Axe in. Sim vs pod: win by T8 16.8%, T12 80.3%, pod win 39.1%."),
 ('Arcum','arcum_v54','Arcum v5.4',"Fetch Simulacrum Synthesizer, then Thousand-Year Elixir. Kill: Constructs + Akroma's Memorial; Blightsteel, Portal, Statue. v5.4 (aim T8): Retrofitter Foundry out, Whirler Rogue in — faster (with disruption win by T8 14% → 18%) but weaker if Synthesizer never shows (43% → 34%)."),
 ('Winota','winota_v5','Winota v5','Non-Humans attack → Humans from the top. v3: Own the Day → Flare of Fortitude, Black Widow → Boros Signet. v4: Imperial Recruiter → Springleaf Drum. v5 (22 Nov): Remote Farm → Plateau. Sim vs pod: win by T8 56.4%, T12 91.3%, pod win 63.5%.'),
 ('Landfall (Aesi)','aesi_landfall_v5','Landfall v5 — Aesi','Kill: Craterhoof on Avenger/Scute/Field tokens; Tatyova flying lands. v4: Simic Signet, Kodama\'s Reach, Roiling Regrowth, Force of Negation in. v5 (22 Nov): tapped lands out — Prismatic Vista, Otawara, Mistrise Village in for Thornwood Falls, Lonely Sandbar, Tranquil Thicket. Sim vs pod: win by T8 21.0%, T12 83.2%, pod win 42.5%.'),
 ('Vivi','vivi_v4','Vivi v4 — Izzet spellslinger',"Replaces Korvold (22 Nov). Every non-creature spell = +1/+1 counter on Vivi and 1 damage to each opponent; Vivi taps for mana equal to her power. Engine: Curiosity / Ophidian Eye / Tandem Lookout on Vivi (3 cards per spell), Niv-Mizzet Visionary, Harmonic Prodigy, Veyran. Find Curiosity: Dizzy Spell (transmute), Gamble, Imperial Recruiter. Kill: pings + Vivi commander damage (Whispersilk Cloak, Key to the City, Rogue's Passage), Aetherflux Reservoir. Sim vs pod: win by T8 57%, T12 84%, pod win 61% (Korvold v3 was 9% / 78% / 33%).")]
SP=[('Arcum','The Peregrine Dynamo','Print','Tezzeret the Seeker + Peregrine Dynamo + Sol Ring (or Thran Dynamo / Chalice / Basalt) = infinite mana → Retrofitter Foundry Constructs'),
('Arcum','Drafna, Founder of Lat-Nam','Print',"Drafna + Urza + Sai = endless Thopters; Akroma's Memorial gives haste"),
('Landfall (Aesi)','Kodama of the East Tree','Have (in Spares)','Kodama + Simic Growth Chamber + Scute Swarm / Baloths / Field of the Dead = infinite landfall and tokens'),
('Landfall (Aesi)','Sakura-Tribe Scout','Print','Retreat to Coralhelm + Simic Growth Chamber + Scout = infinite landfall')]
dem={k:collections.Counter({canon(n):q for q,n,c in DL.load(v)}) for k,_,v,_ in [(a,None,b,None) for a,b,_,_ in DECKS]}
order=[d[0] for d in DECKS]
tot=collections.Counter()
for v in dem.values(): tot.update(v)
own=collections.Counter()
for r in csv.DictReader(open(S+'mtg-engine/inventory/collection.csv')): own[canon(r['card'])]+=int(r['real'] or 0)+int(r['proxy_printed'] or 0)
isbasic=lambda n:'Basic' in U[i[n.lower()]]['type']
need={n:tot[n]-own[n] for n in tot if not isbasic(n) and tot[n]>own[n]}
basics_short={n:tot[n]-own[n] for n in tot if isbasic(n) and tot[n]>own[n]}
prev=collections.defaultdict(list)
for r in csv.DictReader(open(S+'mtg-engine/inventory/allocations.csv')):
    if r['source']=='have': prev[r['card']].append(r['deck'])
alloc={}
for n in tot:
    ds=[k for k in order if dem[k].get(n)]
    ds=sorted(ds,key=lambda k:(0 if k in prev[n] else 1,order.index(k)))
    left=own[n]
    for k in ds:
        q=dem[k][n]; h=min(q,left); left-=h; alloc[(k,n)]=(h,q-h)
with open(S+'mtg-engine/inventory/allocations.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['deck','card','qty','source'])
    for k in order:
        for n,q in sorted(dem[k].items()):
            h,p=alloc[(k,n)]
            if h: w.writerow([k,n,h,'have'])
            if p: w.writerow([k,n,p,'buy basic' if isbasic(n) else 'batch 2 print'])
role={}
for r in json.load(open(S+'b2_check.json')): role.setdefault(r['card'],r['role'])
for fn,pre in (('b2/landfall_roles.json','Landfall: '),):
    for k,s in json.load(open(S+fn))['roles'].items():
        for n in s.split('|'): role[canon(n)]=pre+k.lower()
role.update({'Aesi, Tyrant of Gyre Strait':'Landfall: commander','Simic Growth Chamber':'Landfall: bounce land','Reliquary Tower':'Landfall: no hand-size limit','Tatyova, Benthic Druid':'Landfall: backup draw engine',"Nature's Lore":'Ramp','Three Visits':'Landfall: ramp',
 'Vivi Ornitier':'Vivi: commander','Curiosity':'Vivi: main engine (on Vivi)','Ophidian Eye':'Vivi: engine (flash Curiosity)','Tandem Lookout':'Vivi: engine (pair with Vivi)','Niv-Mizzet, Visionary':'Vivi: draw engine','Harmonic Prodigy':'Vivi: doubles Vivi triggers','Veyran, Voice of Duality':'Vivi: doubles spell triggers','Dizzy Spell':'Vivi: transmute for Curiosity','Whispersilk Cloak':'Vivi: unblockable + shroud','Key to the City':'Vivi: unblockable','Aetherflux Reservoir':'Vivi kill','Gamble':'Vivi tutor (GC)','Rograkh, Son of Rohgahh':'Winota: free non-Human attacker','Hope of Ghirapur':'Winota: non-Human flier, stops spells','Battlefield Forge':'Winota: land','Ornithopter of Paradise':'Winota: non-Human flier + mana',
 'Blightsteel Colossus':'Arcum kill','Thopter Spy Network':'Arcum engine','Everflowing Chalice':'Arcum ramp','Sai, Master Thopterist':'Arcum engine','Thought Monitor':'Arcum draw','Thran Dynamo':'Ramp',
 'Yawgmoth, Thran Physician':'Auntie engine','Nest of Scarabs':'Auntie engine','Contagion Engine':'Auntie kill','Scheming Aspirant':'Auntie kill','Grim Affliction':'Auntie: proliferate','Persistent Constrictor':'Auntie: drain','Darkness Descends':'Auntie sweeper','Crumbling Ashes':'Auntie removal','Massacre Wurm':'Auntie kill','Demonic Tutor':'Auntie tutor (GC)','Staff of Compleation':'Auntie: proliferate','Cankerbloom':'Auntie: removal/proliferate'})
B=Font(bold=True); H=Font(bold=True,size=14); fill=PatternFill('solid',fgColor='DDEBF7'); pfill=PatternFill('solid',fgColor='FFF2CC'); gfill=PatternFill('solid',fgColor='E2EFDA')
P='/mnt/user-data/outputs/MTG master print list.xlsx'; wb=openpyxl.load_workbook(P)
for t in list(wb.sheetnames):
    if t!='Spares (free to use)': del wb[t]
def sheet(t):
    ws=wb.create_sheet(t); r=[1]
    def put(v,font=None,f=None):
        for c,x in enumerate(v,1):
            cell=ws.cell(r[0],c,x)
            if font: cell.font=font
            if f: cell.fill=f
        r[0]+=1
    return ws,r,put
# Start here
s,sr,sput=sheet('Start here')
sput(['MTG decks — current state (15 Nov 2026)'],H)
sput(['One tab per deck (100 cards, legal, ≤3 Game Changers, no 2-card infinites, no monarch). Yellow rows = coming in batch 2. Old versions are in the archive workbook.'])
sr[0]+=1; sput(['Deck','Version','Cards you have','Coming in batch 2','How it wins'],B,fill)
recv=collections.defaultdict(list)
for (k,n),(h,p) in alloc.items():
    if p and not isbasic(n): recv[n].append(k)
for tab,d,ver,note in DECKS:
    ws,r,put=sheet('Deck - '+tab)
    put([ver],H); put([note]); r[0]+=1
    put(['Card','Qty','Type / role','Status'],B,fill)
    items=[]
    for q,n,cm in DL.load(d):
        n=canon(n); u=U[i[n.lower()]]; h,p=alloc[(tab,n)]
        tp='Commander' if cm else ('Land' if 'Land' in u['type'] and 'Creature' not in u['type'] else u['type'].split(' — ')[0].replace('Legendary ',''))
        st='Have' if not p else (('Buy basic' if isbasic(n) else 'Print (batch 2)') if not h else (f'Have {h}, buy {p}' if isbasic(n) else f'Have {h}, print {p}'))
        items.append((0 if cm else (2 if tp=='Land' else 1),tp,n,q,st,0 if isbasic(n) else p))
    for _,tp,n,q,st,p in sorted(items):
        row=r[0]; put([n,q,tp,st])
        if p:
            for c in range(1,5): ws.cell(row,c).fill=pfill
    for col,w in zip('ABCD',(38,6,26,22)): ws.column_dimensions[col].width=w
    npend=sum(x[5] for x in items); sput([tab,ver,100-npend,npend,note])
rows=sorted([(n,U[i[n.lower()]]['type'].split(' — ')[0],', '.join(recv[n]),role.get(n,''),q) for n,q in need.items()],key=lambda x:(x[2].split(', ')[0],x[0]))
dt=sum(x[4] for x in rows); ns=sum(1 for x in SP if x[2]=='Print')
sr[0]+=1; sput([f'Batch 2 print: {dt} copies for the 5 decks + {ns} combo spares = {dt+ns}. Buy real basics: '+', '.join(f'{b} {q}' for b,q in sorted(basics_short.items()))],B)
for col,w in zip('ABCDE',(18,26,14,16,110)): s.column_dimensions[col].width=w
b,br,bput=sheet('Batch 2 print (FINAL)')
bput([f'Batch 2 print — FINAL — {dt+ns} copies ({dt} for the decks + {ns} combo spares)'],H)
bput(['Decks: '+', '.join(v for _,_,v,_ in DECKS)+'. "Deck" = the deck the printed copy goes to.'])
br[0]+=1; bput(['PRINT'],B); bput(['Card','Type','Deck','Role','Print qty'],B,fill)
for x in rows: bput(list(x))
br[0]+=1; bput(['COMBO SPARES — not in the 99; swap in for a 3-card infinite (Spellbook-checked)'],B); bput(['Card','Source','Deck','Combo','Print qty'],B,gfill)
for d,n,src,why in SP: bput([n,src,d,why,1 if src=='Print' else 0])
bput(["Wakanda, Winota and Korvold: no combo spares (Winota's only option makes a 2-card infinite; Korvold already has 3-card loops)."])
br[0]+=1; bput(['Buy real basics (not printed): '+', '.join(f'{k} {v}' for k,v in sorted(basics_short.items()))],B)
for col,w in zip('ABCDE',(34,20,24,70,10)): b.column_dimensions[col].width=w
# spares
sp=wb['Spares (free to use)']; wb.remove(sp); sp=wb.create_sheet('Spares (free to use)')
free={n:own[n]-tot[n] for n in own if own[n]>tot[n] and not isbasic(n)}
sp.cell(1,1,'Cards you own that no current deck uses').font=H
for c,x in enumerate(['Card','Spare copies','Colour identity','Type'],1): sp.cell(3,c,x).font=B; sp.cell(3,c).fill=fill
rr=4
for n in sorted(free,key=lambda n:(''.join(sorted(U[i[n.lower()]]['ci'])) or 'Z',n)):
    u=U[i[n.lower()]]; sp.cell(rr,1,n); sp.cell(rr,2,free[n]); sp.cell(rr,3,''.join(sorted(u['ci'])) or 'Colourless'); sp.cell(rr,4,u['type'].split(' — ')[0]); rr+=1
for col,w in zip('ABCD',(40,12,16,30)): sp.column_dimensions[col].width=w
wb._sheets=[wb['Start here'],wb['Batch 2 print (FINAL)']]+[wb['Deck - '+d[0]] for d in DECKS]+[wb['Spares (free to use)']]
wb.save(P)
with open('/mnt/user-data/outputs/MTG print list - batch 2 FINAL.txt','w') as f:
    f.write(f"MTG print list - batch 2 FINAL (22 Nov 2026) - {dt+ns} copies: {dt} for 5 decks + {ns} combo spares.\n\n")
    for x in sorted(rows): f.write(f"{x[4]} x {x[0]}\n")
    f.write('\nCombo spares (3-card infinites, not in the 99):\n'+''.join(f'1 x {n}   [{d}]\n' for d,n,src,w in SP if src=='Print')+'(Kodama of the East Tree: you have it - no print)\n\nNot printed - buy real basics: '+', '.join(f'{k} {v}' for k,v in sorted(basics_short.items()))+'\n')
c=S+'mtg-engine/inventory/collection.csv'; rs=list(csv.DictReader(open(c))); seen=set(); spn={n for d,n,src,w in SP if src=='Print'}
for x in rs: n=canon(x['card']); x['proxy_pending']=str(need.get(n,0)+(1 if n in spn else 0)); seen.add(n)
for n in set(need)|spn:
    if n not in seen: rs.append(dict(card=n,real='0',proxy_printed='0',proxy_pending=str(need.get(n,0)+(1 if n in spn else 0)),note='batch 2 final'))
rs.sort(key=lambda x:x['card']); w=csv.DictWriter(open(c,'w',newline=''),fieldnames=['card','real','proxy_printed','proxy_pending','note']); w.writeheader(); w.writerows(rs)
json.dump(dict(need=need,basics=basics_short,dem={k:dict(v) for k,v in dem.items()}),open(S+'b2/order_final.json','w'),indent=1)
print('deck copies',dt,'spares',ns,'TOTAL',dt+ns,'| basics',basics_short,'| spares pool',len(free))
# verification: every card covered
for k in order:
    for n,q in dem[k].items():
        h,p=alloc[(k,n)]; assert h+p==q
print('per deck prints:',{k:sum(alloc[(k,n)][1] for n in dem[k] if not isbasic(n)) for k in order})
