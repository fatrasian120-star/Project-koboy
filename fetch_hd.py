# Tekstur & langit gratis lisensi CC0: ambientCG dan Poly Haven
import io, os, zipfile, urllib.request
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Project-koboy/1.0"}),timeout=180).read()
os.makedirs("hd",exist_ok=True); used=[]
for name,ids in {"rumput":["Ground037","Ground003"],"tanah":["Ground048","Ground054"],"genteng":["RoofingTiles014A","RoofingTiles013A"],"tembok":["PaintedPlaster017","Plaster001"],
                 "bata":["Bricks076A","Bricks059"],"kayu":["Planks023A","Planks012"],"kulit":["Bark014","Bark012"]}.items():
    for i in ids:
        try:
            z=zipfile.ZipFile(io.BytesIO(get(f"https://ambientcg.com/get?file={i}_2K-JPG.zip")))
            for suf,out in (("_Color.jpg","color"),("_NormalGL.jpg","normal")):
                open(f"hd/{name}_{out}.jpg","wb").write(z.read(next(n for n in z.namelist() if n.endswith(suf))))
            used.append(f"- {name}: ambientCG {i}"); print("OK",name,i); break
        except Exception as e: print("lewati",i,e)
h="kloofendal_48d_partly_cloudy_puresky"
open("hd/langit.hdr","wb").write(get(f"https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/{h}_2k.hdr")); used.append("- langit: Poly Haven "+h)
open("hd/LISENSI.md","w").write("Semua CC0 1.0\n"+"\n".join(used)+"\n")
