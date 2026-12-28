# Foto CC0 / domain publik dari Openverse (tidak wajib kredit)
import json,os,time,urllib.request,urllib.parse
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Project-koboy/1.0"}),timeout=60).read()
Q={"omah":["indonesian house","village house tile roof","rumah","wooden house tropical","house front red roof"],"pohon":["coconut palm tree","palm tree blue sky"],"alam":["village rice field indonesia","tropical village road"]}
os.makedirs("cc0",exist_ok=True); info={}
for cat,qs in Q.items():
    n=0
    for q in qs:
        try: d=json.loads(get("https://api.openverse.org/v1/images/?"+urllib.parse.urlencode(dict(q=q,license="cc0,pdm",page_size=20,category="photograph"))))
        except Exception as e: print(q,e); time.sleep(20); continue
        k=0
        for r in d.get("results",[]):
            if k>=6 or (r.get("width") or 0)<900: continue
            try:
                b=get(r["url"]); 
                if len(b)>6e6: continue
                name=f"{cat}_{n:02d}.jpg"; open("cc0/"+name,"wb").write(b); info[name]=dict(judul=r.get("title"),lisensi=r["license"],sumber=r.get("foreign_landing_url")); n+=1; k+=1
            except Exception as e: print(e)
        time.sleep(4)
    print(cat,n)
json.dump(info,open("cc0/kredit.json","w"),indent=1)
