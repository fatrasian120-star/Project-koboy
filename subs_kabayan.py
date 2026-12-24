C=[(0, 5.0, 'Ini Kabayan. Orang paling rajin di kampung,\\Nkalau urusan tidur...'), (5.2, 9.5, 'Suatu pagi, Ibunya teriak:\\N"Kabayan..! Petik nangka di kebun.."'), (10.1, 12.7, 'Sambil lesu dan mengantuk\\NKabayan berangkat.'), (13.2, 16.0, 'Jalannya pelan, siput saja sampai menyalip.'), (16.5, 21.3, '"Nangkanya besar sekali", Kabayan mencoba\\Nmengangkatnya. "Aduh, berat!"'), (21.5, 25.8, 'Dia melihat sungai, dan muncullah\\Nide cemerlang di otak ngantuknya.'), (26.5, 30.6, '"Nangka, kamu kan sudah tua. Pasti tahu jalan.\\NPulang duluan, ya..!"'), (31.4, 33.1, 'Nangka pun ia hanyutkan di sungai.'), (33.5, 36.3, 'Kabayan pulang dengan santai,\\Nlalu tidur lagi.'), (36.9, 38.8, 'Ibunya bertanya: "Mana nangkanya?"'), (39.4, 43.9, 'Kabayan kaget: "Lho, belum sampai?\\NDasar nangka tidak tahu jalan!"'), (44.2, 47.6, '"Astaga..." Ibunya cuma bisa tepuk jidat.'), (47.85, 49.1, 'Plakk.. Hahaha...')]
T=lambda s:"0:00:%05.2f"%s
print("""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV
Style: D,DejaVu Sans,52,&H00FFFFFF,&H00101010,1,1,5,2,2,50,50,330
[Events]
Format: Layer, Start, End, Style, Text""")
for a,b,t in C: print("Dialogue: 0,%s,%s,D,%s"%(T(a),T(b),t))
