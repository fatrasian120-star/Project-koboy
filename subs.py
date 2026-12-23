C=[(0,1.1,"Lihat gunung putih ini."),(1.35,3.6,"Ini bukan salju, ini garam!"),(4.05,6.75,"Di peternakan, garam bukan\\Ncuma bumbu dapur."),(7.05,8.95,"Sapi benar-benar membutuhkannya."),(9.3,9.9,"Kenapa?"),(10.2,13.2,"Karena rumput yang mereka makan\\Nhanya mengandung sedikit natrium."),(13.5,17.3,"Natrium penting untuk otot, saraf,\\Ndan menjaga cairan tubuh sapi."),(17.7,21.45,"Kalau kekurangan, sapi bisa mulai\\Nmenjilati tanah atau kayu kandang."),(21.85,24.35,"Nafsu makannya turun,\\Ndan badannya makin kurus."),(24.7,28.35,"Makanya, peternak menyediakan\\Ngaram blok untuk ia jilati."),(28.75,31.3,"Tapi ingat, air minum juga\\Nharus selalu ada."),(31.55,34.3,"Terlalu banyak garam tanpa air\\Nbisa berbahaya."),(34.75,38.95,"Jadi, kalau lihat sapi asyik menjilat\\Ngaram, dia bukan lagi iseng."),(39.15,40.94,"Dia lagi menjaga kesehatannya!")]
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
