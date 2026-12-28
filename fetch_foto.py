# Foto gratis dari Wikimedia Commons (hanya CC0, domain publik, atau CC BY)
import json, os, re, time, urllib.request, urllib.parse
UA={"User-Agent":"Project-koboy/1.0 (github.com/fatrasian120-star/Project-koboy)"}
def get(u):
    for i in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read()
        except Exception as e:
            print("coba lagi",e,flush=True); time.sleep(15*(i+1))
    return b""
Q={"wisma":["Houses in Indonesia","Houses in Central Java","Houses in Bali","Houses in Yogyakarta","Houses in Malaysia","Houses with tiled roofs"],
   "nyiur":["Cocos nucifera (habit)","Cocos nucifera in Indonesia","Cocos nucifera (trees)","Cocos nucifera in India"]}
os.makedirs("foto",exist_ok=True); info={}
for cat,qs in Q.items():
    n=0; seen=set()
    for q in qs:
        p=dict(action="query",format="json",generator="categorymembers",gcmtitle="Category:"+q,gcmtype="file",gcmlimit=60,prop="imageinfo",iiprop="url|extmetadata|size",iiurlwidth=1280)
        time.sleep(3); d=json.loads(get("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(p)) or b"{}")
        for pg in sorted(d.get("query",{}).get("pages",{}).values(),key=lambda x:x["title"]):
            if "imageinfo" not in pg: continue
            ii=pg["imageinfo"][0]; m=ii.get("extmetadata",{}); lic=m.get("LicenseShortName",{}).get("value","")
            if pg["title"] in seen or n>=16 or not re.match(r"(CC0|Public domain|CC BY \d)",lic) or ii["width"]<1000 or not re.search(r"\.(jpe?g|png)$",pg["title"],re.I): continue
            seen.add(pg["title"])
            if sum(1 for t in seen if t[:12]==pg["title"][:12])>3: continue
            try:
                ext=".png" if pg["title"].lower().endswith("png") else ".jpg"; name=f"{cat}_{n:02d}{ext}"
                blob=get(ii.get("thumburl",ii["url"])); time.sleep(3)
                if not blob: continue
                open("foto/"+name,"wb").write(blob)
                info[name]=dict(judul=pg["title"],lisensi=lic,oleh=re.sub("<[^>]+>","",m.get("Artist",{}).get("value",""))[:80],sumber=ii["descriptionurl"]); n+=1
            except Exception as e: print("gagal",e); time.sleep(5)
    print(cat,n)
old=json.load(open("foto/kredit.json")); old.update(info); json.dump(old,open("foto/kredit.json","w"),indent=1,ensure_ascii=False)
