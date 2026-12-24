#!/bin/bash
# 24/12: fotos de Commons para los reels del día (Preciado, Josué Caicedo, Johvani Ibarra, once Emelec).
set -e
mkdir -p cinecode/out/img-2412
cd cinecode/out/img-2412
while IFS='|' read -r nombre archivo; do
  [ -z "$nombre" ] && continue
  curl -sSfL -A "GuineoBot/1.0 (github.com/rodovint/MoneyPrinterTurbo)" -o "$nombre.jpg" "https://commons.wikimedia.org/wiki/Special:FilePath/$(python3 -c 'import sys,urllib.parse;print(urllib.parse.quote(sys.argv[1]))' "$archivo")?width=1600" && echo "OK $nombre" || echo "FALLO $nombre"
  sleep 1
done <<'LISTA'
preciado-2015|Ayrton Preciado 2015.jpg
emelec14-plantel|EMELEC GANA SU ESTRELLA NÚMERO 14 (39118839981).jpg
emelec14-confeti|EMELEC GANA SU ESTRELLA NÚMERO 14 (38237079025).jpg
emelec14-copa-hinchas|EMELEC GANA SU ESTRELLA NÚMERO 14 (39118842811).jpg
emelec14-hinchas|EMELEC GANA SU ESTRELLA NÚMERO 14 (24258259207).jpg
emelec14-festejo|EMELEC GANA SU ESTRELLA NÚMERO 14 (39087788302).jpg
emelec14-salto|EMELEC GANA SU ESTRELLA NÚMERO 14 (24258190577).jpg
mena-emelec|Angel Mena Emelec-Independiente (15838596506) (cropped).jpg
capwell|ESTADIO CAPWELL (31978863013).jpg
johan-cruyff|Estadi Johan Cruyff.jpg
el-juncal|Vista de El Juncal, Provincia de Imbabura, Ecuador, 2015-07-21, DD 34-37 PAN.JPG
tambor-bomba|El tambor de la Bomba.jpg
valle-chota|Ama la Vida - Flickr - Valle de El Chota F (8227391742).jpg
baile-bomba|Woman dancing Ecuadorian bomb (adjusted).png
LISTA
ls -la
