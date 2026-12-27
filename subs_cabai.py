C=[(0.1, 1.9, 'Halo, aku cabai.'), (2.25, 4.8, 'Dan hari ini, aku akan dimakan.'), (5.7, 7.8, 'Waduh, gelap! Ini mulut siapa?'), (8.3, 12.0, 'Baru digigit sedikit, orangnya sudah teriak:\\NPedas! Pedas!'), (12.3, 16.35, 'Itu karena zat di tubuhku menipu sarafnya,\\Nseolah mulutnya terbakar.'), (16.75, 19.9, 'Lalu aku meluncur di kerongkongan. Wuuuh!'), (20.4, 23.15, 'Sampai di lambung. Lautan asam!'), (23.3, 26.15, 'Ada nasi, ada tahu. Halo, teman-teman!'), (26.7, 29.55, 'Terakhir, usus.\\NDi sini aku mulai berulah.'), (29.9, 31.55, 'Ususnya jadi bergerak lebih cepat.'), (32.0, 33.6, 'Perut berbunyi: kruyuk, kruyuk.'), (33.95, 35.6, 'Dan kamu? Lari ke toilet!')]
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
