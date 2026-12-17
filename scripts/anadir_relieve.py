"""Relieve (curvas de nivel y alturas para el sombreado).

  python3 anadir_relieve.py lista CARPETA ETIQUETA
      Crea CARPETA/relieve.json con los archivos de relieve de cada zona
      (tamaño y huella SHA-256) y la versión donde se publican.
  python3 anadir_relieve.py indice INDICE.json RELIEVE.json
      Añade a cada zona del índice de mapas su relieve, si lo tiene.

El relieve va en su propia versión de Releases («relieve-…») porque no
cambia cada mes como el mapa: la aplicación lo descarga de esa versión.
"""
import json
import os
import sys

from indice import archivo


def lista(carpeta, etiqueta):
    raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    with open(os.path.join(raiz, "zonas.json"), encoding="utf-8") as f:
        todas = json.load(f)
    zonas = {}
    for z in todas:
        curvas = f'{z["id"]}-curvas.pmtiles'
        sombreado = f'{z["id"]}-sombreado.pmtiles'
        if all(os.path.exists(os.path.join(carpeta, a))
               for a in (curvas, sombreado)):
            zonas[z["id"]] = {"curvas": archivo(carpeta, curvas),
                              "sombreado": archivo(carpeta, sombreado)}
    if not zonas:
        sys.exit("No se ha generado el relieve de ninguna zona")
    with open(os.path.join(carpeta, "relieve.json"), "w",
              encoding="utf-8") as f:
        json.dump({"version": 1, "etiqueta": etiqueta, "zonas": zonas}, f,
                  ensure_ascii=False, indent=1)


def indice(ruta_indice, ruta_relieve):
    with open(ruta_indice, encoding="utf-8") as f:
        ind = json.load(f)
    with open(ruta_relieve, encoding="utf-8") as f:
        rel = json.load(f)
    for z in ind["zonas"]:
        if z["id"] in rel["zonas"]:
            z["relieve"] = {"etiqueta": rel["etiqueta"], **rel["zonas"][z["id"]]}
    with open(ruta_indice, "w", encoding="utf-8") as f:
        json.dump(ind, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    {"lista": lista, "indice": indice}[sys.argv[1]](*sys.argv[2:4])
