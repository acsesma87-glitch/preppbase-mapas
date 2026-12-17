"""Convierte un contorno .poly de Geofabrik en GeoJSON (MultiPolygon),
ampliado un poco para que el relieve no se corte justo en el límite.

Uso: python3 poly_geojson.py ZONA.poly ZONA.geojson
"""
import json
import sys

from shapely.geometry import MultiPolygon, Polygon, mapping
from shapely.ops import unary_union

MARGEN = 0.02  # grados (unos 2 km)


def leer(ruta):
    poligonos, actual, anillo = [], None, None
    with open(ruta, encoding="utf-8") as f:
        lineas = [l.strip() for l in f][1:]
    for l in lineas:
        if not l:
            continue
        if l == "END":
            if anillo is not None:
                actual.append(anillo)
                anillo = None
            continue
        if anillo is None:
            # Cabecera de anillo: «1», «2»… o «!3» si es un hueco.
            if l.startswith("!"):
                actual = poligonos[-1] if poligonos else []
            else:
                actual = []
                poligonos.append(actual)
            anillo = []
            continue
        x, y = map(float, l.split()[:2])
        anillo.append([x, y])
    return poligonos


def main(entrada, salida):
    # Solo los anillos exteriores, ampliados: los huecos no importan.
    zona = unary_union(
        [Polygon(p[0]).buffer(MARGEN) for p in leer(entrada) if p])
    if zona.geom_type == "Polygon":
        zona = MultiPolygon([zona])
    with open(salida, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": [{
            "type": "Feature", "properties": {},
            "geometry": mapping(zona)}]}, f)


if __name__ == "__main__":
    main(*sys.argv[1:3])
