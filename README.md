# PreppBase · mapas

Paquetes de mapas sin conexión para la aplicación PreppBase, uno por
comunidad autónoma. Se generan solos cada mes con GitHub Actions
(`.github/workflows/mapas.yml`) y se publican en *Releases*.

Cada versión contiene:

- `<zona>.pmtiles`: mapa vectorial (esquema OpenMapTiles), generado con
  Planetiler.
- `<zona>-puntos.json.gz`: puntos de interés (refugios, agua potable,
  puntos de captación, gasolineras, farmacias y centros sanitarios).
- `fuentes.zip`: tipografía para los nombres del mapa.
- `indice.json`: lista de paquetes con tamaño y huella SHA-256, que la
  aplicación comprueba tras descargar.

## Relieve (aparte)

El flujo `relieve.yml` (se lanza a mano: el relieve no cambia cada mes)
genera por zona `<zona>-curvas.pmtiles` (curvas de nivel cada 20 m; las de
cada 100 m marcadas) y `<zona>-sombreado.pmtiles` (alturas del terreno en
teselas «terrarium» para el sombreado). Se publican en su propia versión
(`relieve-…`) con `relieve.json`, y cada índice de mapas enlaza el relieve
de cada zona.

## Licencias de los datos

- Mapa y puntos: © colaboradores de OpenStreetMap, licencia ODbL.
  Extractos de Geofabrik.
- Esquema de teselas: © OpenMapTiles.
- Costa y mar: osmdata.openstreetmap.de (ODbL). Natural Earth (dominio
  público).
- Tipografía Noto Sans: SIL Open Font License.
- Relieve: Copernicus DEM GLO-30 © DLR e.V. 2010-2014 y © Airbus Defence
  and Space GmbH 2014-2018, proporcionado por COPERNICUS (Unión Europea y
  ESA). Hojas públicas en AWS (copernicus-dem-30m).
