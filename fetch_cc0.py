# Unduh tekstur CC0 dari ambientCG (https://ambientcg.com, lisensi CC0 1.0)
import io, os, zipfile, urllib.request
WANT={"grass":["Grass004","Grass001"],"wood":["Planks012","Planks021","WoodFloor040","Wood049"],"brick":["Bricks059","Bricks031","Bricks075A"],
      "roof":["RoofingTiles013A","RoofingTiles006","RoofingTiles012A"],"thatch":["ThatchedRoof001A","ThatchedRoof001B","ThatchedRoof002A"],"soil":["Ground054","Ground048","Ground037"]}
os.makedirs("tex",exist_ok=True); used=[]
for name,ids in WANT.items():
    for i in ids:
        try:
            req=urllib.request.Request(f"https://ambientcg.com/get?file={i}_1K-JPG.zip",headers={"User-Agent":"Project-koboy/1.0"})
            z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(req,timeout=60).read()))
            for suf,out in (("_Color.jpg","color"),("_NormalGL.jpg","normal")):
                f=next(n for n in z.namelist() if n.endswith(suf)); open(f"tex/{name}_{out}.jpg","wb").write(z.read(f))
            used.append(f"- {name}: {i} (ambientCG, CC0 1.0) https://ambientcg.com/a/{i}"); print("OK",name,i); break
        except Exception as e: print("lewati",i,e)
open("tex/LISENSI.md","w").write("Tekstur dari ambientCG, lisensi CC0 1.0.\n\n"+"\n".join(used)+"\n\nLangit spruit_sunrise_1k.hdr: Poly Haven, CC0 1.0.\n")
