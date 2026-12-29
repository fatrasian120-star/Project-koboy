# teks muncul per kata; kata yang sedang diucapkan berwarna oranye
C=[(0.1,4.4,"Pemuda ini menanam bunga di kebun cabai. Satu kampung ketawa."),(4.85,5.6,"Namanya Jono."),(5.9,8.6,"Gayanya seperti Elvis, tapi kerjanya di kebun."),(9.0,11.7,"Pak Darto, tetangganya, sampai terpingkal-pingkal."),(12.05,14.9,"Jon, kamu mau panen cabai atau mau buka toko bunga?"),(15.3,17.55,"Jono cuma senyum, lalu lanjut menanam."),(18.1,20.25,"Sebulan kemudian, hama mulai datang."),(20.55,23.65,"Daun cabai Pak Darto keriting. Kutu daun di mana-mana."),(23.95,24.9,"Pak Darto panik!"),(25.2,28.2,"Semprot pagi, semprot sore, uangnya habis."),(28.6,30.75,"Sementara di kebun Jono, ada tamu lain."),(31.15,34.3,"Kumbang koksi, lalat buah pemburu, dan tawon kecil."),(34.65,38.2,"Mereka datang karena bunga. Ada makanan dan tempat berteduh."),(38.65,42.2,"Lalu kutu daun di cabai Jono? Disantap oleh mereka."),(42.95,49.0,"Cara ini namanya tanaman refugia. Bukan berarti kebun bebas hama, tapi musuh alami hama jadi betah membantu."),(49.65,52.6,"Panen pun tiba. Cabai Jono merah dan lebat."),(53.55,56.8,"Besok paginya, Jono kaget. Kebun Pak Darto penuh bunga."),(57.65,59.4,"Pak, mau panen cabai atau mau buka toko bunga?"),(59.8,61.4,"Pak Darto cuma bisa garuk kepala.")]
T=lambda s:"0:%02d:%05.2f"%(int(s//60),s%60)
print("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: D,DejaVu Sans,68,&H00FFFFFF,&H00101010,1,1,7,2,2,60,60,380
[Events]
Format: Layer, Start, End, Style, Text""")
for a,b,s in C:
    w=s.split(); groups=[]; g=[]
    for x in w:
        g.append(x)
        if len(g)==3 or x[-1] in ".?!": groups.append(g); g=[]
    if g: groups.append(g)
    tot=sum(len(x)+1 for x in w); t=a
    for g in groups:
        for i,x in enumerate(g):
            d=(b-a)*(len(x)+1)/tot
            line=" ".join(("{\\c&H1F9AFF&}"+y+"{\\c&HFFFFFF&}") if j==i else y for j,y in enumerate(g[:i+1]))
            print("Dialogue: 0,%s,%s,D,%s"%(T(t),T(t+d),line)); t+=d
