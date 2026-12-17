"""Alturas del terreno en teselas «terrarium» (WebP sin pérdida) dentro de
un PMTiles. La aplicación las usa para el sombreado del relieve (capa
«hillshade» de MapLibre), que así toma los colores del tema claro u oscuro.

Uso: python3 relieve_dem.py DEM ZONA.geojson ZMIN ZMAX SALIDA
DEM es el mosaico de alturas (Copernicus GLO-30) y ZONA.geojson el contorno
de la zona: fuera de él no se generan teselas.
"""
import io
import json
import os
import subprocess
import sys

import mercantile
import numpy as np
import rasterio
from PIL import Image
from pmtiles.tile import Compression, TileType, zxy_to_tileid
from pmtiles.writer import Writer

LADO = 256
ATRIBUCION = (
    "Copernicus DEM GLO-30 © DLR e.V. 2010-2014 y © Airbus Defence and "
    "Space GmbH 2014-2018, proporcionado por COPERNICUS (Unión Europea y ESA)"
)


def terrarium(h, paso):
    # Alturas redondeadas a [paso] metros: se comprime mucho mejor y para
    # el sombreado no se nota.
    h = np.round(np.nan_to_num(h, nan=0.0) / paso) * paso + 32768.0
    h = np.clip(h, 0, 65535.99)
    r = np.floor(h / 256)
    g = np.floor(h - r * 256)
    b = np.floor((h - np.floor(h)) * 256)
    return np.dstack([r, g, b]).astype(np.uint8)


def limites(contorno):
    with open(contorno, encoding="utf-8") as f:
        g = json.load(f)
    xs, ys = [], []
    for p in g["features"][0]["geometry"]["coordinates"]:
        for anillo in p:
            for x, y in anillo:
                xs.append(x)
                ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def main(dem, contorno, zmin, zmax, salida):
    oeste, sur, este, norte = limites(contorno)
    zmin, zmax = int(zmin), int(zmax)
    teselas = []
    for z in range(zmin, zmax + 1):
        # Toda la zona de una vez, alineada con las teselas de este zoom.
        t0 = mercantile.tile(oeste, norte, z)
        t1 = mercantile.tile(este, sur, z)
        nx, ny = t1.x - t0.x + 1, t1.y - t0.y + 1
        izq = mercantile.xy_bounds(t0)
        der = mercantile.xy_bounds(t1)
        tif = f"{salida}.z{z}.tif"
        subprocess.run(
            ["gdalwarp", "-q", "-overwrite", "-t_srs", "EPSG:3857",
             "-te", str(izq.left), str(der.bottom), str(der.right), str(izq.top),
             "-ts", str(nx * LADO), str(ny * LADO),
             "-r", "bilinear" if z == zmax else "average",
             "-cutline", contorno, "-dstnodata", "nan", "-ot", "Float32",
             "-wo", "NUM_THREADS=ALL_CPUS", "-multi", dem, tif],
            check=True,
        )
        with rasterio.open(tif) as r:
            todo = r.read(1)
        os.remove(tif)
        paso = 1.0 if z >= 11 else 2.0
        for j in range(ny):
            for i in range(nx):
                h = todo[j * LADO:(j + 1) * LADO, i * LADO:(i + 1) * LADO]
                # Fuera de la zona o solo mar: no hace falta tesela.
                if np.all(np.isnan(h)) or np.nanmax(h) <= 0:
                    continue
                bio = io.BytesIO()
                Image.fromarray(terrarium(h, paso)).save(
                    bio, "WEBP", lossless=True, method=4)
                teselas.append(
                    (zxy_to_tileid(z, t0.x + i, t0.y + j), bio.getvalue()))
        print("zoom", z, len(teselas), "teselas", flush=True)
    teselas.sort()
    with open(salida, "wb") as f:
        w = Writer(f)
        for i, d in teselas:
            w.write_tile(i, d)
        w.finalize(
            {
                "tile_type": TileType.WEBP,
                "tile_compression": Compression.NONE,
                "min_zoom": zmin,
                "max_zoom": zmax,
                "min_lon_e7": int(oeste * 1e7),
                "min_lat_e7": int(sur * 1e7),
                "max_lon_e7": int(este * 1e7),
                "max_lat_e7": int(norte * 1e7),
                "center_zoom": zmin,
                "center_lon_e7": int((oeste + este) / 2 * 1e7),
                "center_lat_e7": int((sur + norte) / 2 * 1e7),
            },
            {
                "name": "PreppBase relieve",
                "encoding": "terrarium",
                "attribution": ATRIBUCION,
            },
        )
    print(len(teselas), "teselas")


if __name__ == "__main__":
    main(*sys.argv[1:6])
