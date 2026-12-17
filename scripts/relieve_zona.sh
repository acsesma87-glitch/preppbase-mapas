#!/usr/bin/env bash
# Relieve de una zona: curvas de nivel (vector) y alturas para el sombreado.
# Uso: scripts/relieve_zona.sh ZONA CONTORNO.geojson CARPETA_SALIDA
# Descarga las hojas de 1° x 1° de Copernicus DEM GLO-30 (AWS, acceso
# libre) que cubren el contorno. Las hojas de solo mar no existen: se saltan.
set -euo pipefail
ZONA=$1; CONTORNO=$2; SALIDA=$3
TRABAJO=$(mktemp -d)
mkdir -p "$SALIDA" "$TRABAJO/dem"
read -r O S E N < <(python3 -c "
import json, math
g = json.load(open('$CONTORNO'))['features'][0]['geometry']['coordinates']
xs = [x for p in g for a in p for x, _ in a]; ys = [y for p in g for a in p for _, y in a]
print(math.floor(min(xs)), math.floor(min(ys)), math.ceil(max(xs)), math.ceil(max(ys)))")
for ((la = S; la < N; la++)); do
  for ((lo = O; lo < E; lo++)); do
    if ((la >= 0)); then NS=$(printf 'N%02d' "$la"); else NS=$(printf 'S%02d' "$((-la))"); fi
    if ((lo >= 0)); then EW=$(printf 'E%03d' "$lo"); else EW=$(printf 'W%03d' "$((-lo))"); fi
    H="Copernicus_DSM_COG_10_${NS}_00_${EW}_00_DEM"
    curl -fsS --retry 4 --retry-delay 10 -o "$TRABAJO/dem/$H.tif" \
      "https://copernicus-dem-30m.s3.amazonaws.com/$H/$H.tif" || rm -f "$TRABAJO/dem/$H.tif"
  done
done
ls "$TRABAJO"/dem/*.tif > /dev/null
gdalbuildvrt -q "$TRABAJO/dem.vrt" "$TRABAJO"/dem/*.tif

# Curvas cada 20 m sobre el terreno suavizado a unos 50 m: el modelo de
# Copernicus incluye edificios y árboles, y sin suavizar salen curvas
# llenas de picos.
gdalwarp -q -overwrite -cutline "$CONTORNO" -crop_to_cutline \
  -tr 0.0005 0.0005 -r average -wo NUM_THREADS=ALL_CPUS -multi \
  "$TRABAJO/dem.vrt" "$TRABAJO/suave.tif"
gdal_contour -q -a ele -i 20 -f GeoJSONSeq "$TRABAJO/suave.tif" "$TRABAJO/curvas.geojsonseq"
python3 "$(dirname "$0")/curvas.py" "$TRABAJO/curvas.geojsonseq" "$TRABAJO/curvas2.geojsonseq"
# Zoom 11: solo las de cada 100 m; desde el 12, todas.
tippecanoe -q -f -o "$SALIDA/$ZONA-curvas.pmtiles" -l curvas -Z11 -z13 -S 4 \
  --no-tile-size-limit \
  -j '{"curvas":["any",[">=","$zoom",12],["==","indice",1]]}' \
  --attribution "Copernicus DEM GLO-30 © DLR e.V. 2010-2014 y © Airbus Defence and Space GmbH 2014-2018" \
  -P "$TRABAJO/curvas2.geojsonseq"

python3 "$(dirname "$0")/relieve_dem.py" "$TRABAJO/dem.vrt" "$CONTORNO" 7 12 \
  "$SALIDA/$ZONA-sombreado.pmtiles"
rm -rf "$TRABAJO"
ls -la "$SALIDA"
