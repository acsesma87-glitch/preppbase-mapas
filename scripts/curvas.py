"""Prepara las curvas de nivel de gdal_contour para tippecanoe: altura en
metros enteros y la marca «indice» en las de cada 100 m (las gruesas, con
número). Quita las del nivel del mar.

Uso: python3 curvas.py ENTRADA.geojsonseq SALIDA.geojsonseq
"""
import json
import sys


def main(entrada, salida):
    n = 0
    with open(entrada, encoding="utf-8") as f, \
            open(salida, "w", encoding="utf-8") as o:
        for linea in f:
            linea = linea.strip().lstrip("\x1e")
            if not linea:
                continue
            d = json.loads(linea)
            e = int(round(d["properties"]["ele"]))
            if e <= 0:
                continue
            d["properties"] = {"ele": e, "indice": 1 if e % 100 == 0 else 0}
            o.write(json.dumps(d, separators=(",", ":")) + "\n")
            n += 1
    if n == 0:
        sys.exit("Sin curvas de nivel")
    print(n, "curvas")


if __name__ == "__main__":
    main(*sys.argv[1:3])
