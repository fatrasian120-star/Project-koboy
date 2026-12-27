# Foto gratis dari Wikimedia Commons (hanya CC0, domain publik, atau CC BY)
import json, os, re, time, urllib.request, urllib.parse
UA={"User-Agent":"Project-koboy/1.0 (github.com/fatrasian120-star/Project-koboy)"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read()
Q={"kelapa":["Cocos nucifera single tree blue sky","coconut palm tree against sky","coconut tree transparent background png"],
   "rumah":["Indonesia village house tile roof","rumah desa Jawa genteng","traditional house Java village front"],
   "desa":["Indonesia village rice field coconut palms","sawah desa Indonesia pemandangan"]}
os.makedirs("foto",exist_ok=True); info={}
for cat,qs in Q.items():
    n=0; seen=set()
    for q in qs:
        p=dict(action="query",format="json",generator="search",gsrnamespace=6,gsrsearch=q,gsrlimit=20,prop="imageinfo",iiprop="url|extmetadata|size",iiurlwidth=1600)
        d=json.loads(get("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(p)))
        for pg in sorted(d.get("query",{}).get("pages",{}).values(),key=lambda x:x.get("index",99)):
            ii=pg["imageinfo"][0]; m=ii["extmetadata"]; lic=m.get("LicenseShortName",{}).get("value","")
            if pg["title"] in seen or n>=14 or not re.match(r"(CC0|Public domain|CC BY \d)",lic) or ii["width"]<1000 or not re.search(r"\.(jpe?g|png)$",pg["title"],re.I): continue
            seen.add(pg["title"])
            try:
                ext=".png" if pg["title"].lower().endswith("png") else ".jpg"; name=f"{cat}_{n:02d}{ext}"
                open("foto/"+name,"wb").write(get(ii.get("thumburl",ii["url"]))); time.sleep(1.2)
                info[name]=dict(judul=pg["title"],lisensi=lic,oleh=re.sub("<[^>]+>","",m.get("Artist",{}).get("value",""))[:80],sumber=ii["descriptionurl"]); n+=1
            except Exception as e: print("gagal",e); time.sleep(5)
    print(cat,n)
json.dump(info,open("foto/kredit.json","w"),indent=1,ensure_ascii=False)
