# Unduh model 3D CC0 dari Poly Haven (https://polyhaven.com/license)
import json, os, urllib.request
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"Project-koboy/1.0"}),timeout=120).read()
all_=json.loads(get("https://api.polyhaven.com/assets?t=models"))
want=["grass_medium_01","grass_medium_02","grass_bermuda_01","shrub_01","shrub_02","shrub_03","shrub_04","shrub_sorrel_01","fern_02","tree_small_02","island_tree_02","periwinkle_plant","nettle_plant","celandine_01","dandelion_01","weed_plant_02","rock_moss_set_01","wooden_bucket_01","potted_plant_01","calathea_orbifolia_01","pachira_aquatica_01","anthurium_botany_01"]
os.makedirs("assets",exist_ok=True); total=0; done=[]
open("assets/DAFTAR_TERSEDIA.txt","w").write("\n".join(sorted(k for k,v in all_.items() if any(c in ("nature","plants") for c in v.get("categories",[])))))
for a in want:
    if a not in all_: print("tidak ada",a); continue
    g=json.loads(get("https://api.polyhaven.com/files/"+a)).get("gltf",{}).get("1k",{}).get("gltf")
    if not g: continue
    files={a+".gltf":g,**g.get("include",{})}; size=sum(f["size"] for f in files.values())
    if size>25e6 or total+size>110e6: print("lewati (besar)",a,size//1e6); continue
    for rel,f in files.items():
        p=os.path.join("assets",a,rel); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"wb").write(get(f["url"]))
    total+=size; done.append(a); print("OK",a,round(size/1e6,1),"MB")
open("assets/LISENSI.md","w").write("Model 3D dari Poly Haven, lisensi CC0 1.0 (https://polyhaven.com/license):\n"+"".join(f"- {a}\n" for a in done))
