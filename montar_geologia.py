"""Camada "Rochas" do GeoWorld: litologia do mundo (GLiM) simplificada, uma peca por classe e por placa.

Fonte: GLiM, Hartmann e Moosdorf (2012), Geochem. Geophys. Geosyst. 13, Q12004 (LiMW_GIS 2015, camada GLiM_export, campo `xx`).
Uso informado como gratuito pelo responsavel do projeto (28/12/2026); o vetor nao traz licenca explicita (ver README).
As pecas sao cortadas pelos poligonos estaticos do modelo de Merdith et al. (2021), para cada uma girar com a sua placa.

  python montar_geologia.py [pasta_do_modelo]      (venv do GeoWorld: precisa de pygplates, geopandas, pyogrio, pyproj, shapely)
Saida: geologia.json   [classes, pecas]; peca = [placa, indice_da_classe, aneis]; anel = lon,lat em centesimos de grau, da 2a em diante em diferencas.
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pyogrio
import pygplates as g
import shapely
from pyproj import Transformer
from shapely.geometry import Polygon, box
from shapely.strtree import STRtree

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from caminhos import caminho  # noqa: E402
GEOWORLD = caminho("GEOWORLD_DIR")
GDB = GEOWORLD / "data" / "raw" / "glim_extracted" / "LiMW_GIS 2015.gdb"
MODELO = Path(sys.argv[1]) if len(sys.argv) > 1 else GEOWORLD / "data" / "raw" / "paleo" / "merdith"
SAIDA = AQUI / ("geologia_teste.json" if "GEO_TESTE" in os.environ else "geologia.json")

CLASSES = ["su", "ss", "sc", "sm", "ev", "py", "va", "vi", "vb", "pa", "pi", "pb", "mt"]     # sem agua (wb), gelo (ig) e sem dado (nd)
# janela de interesse (America do Sul, Africa e o Atlantico): mais detalhe; no resto do mundo, mais simples
JANELA = (-90, -48, 58, 24)
FINO = dict(tol=0.04, area=0.006)
GROSSO = dict(tol=0.14, area=0.06)
LADO = 12

eck = Transformer.from_crs("ESRI:54012", "EPSG:4326", always_xy=True)
dir_ = Transformer.from_crs("EPSG:4326", "ESRI:54012", always_xy=True)


def placas():
    """Poligonos estaticos do modelo (lon/lat, ja partidos no antimeridiano) com o numero da placa."""
    polis, ids = [], []
    cortador = g.DateLineWrapper()
    for f in g.FeatureCollection(str(MODELO / "StaticPolygons" / "shapes_static_polygons_Merdith_etal.gpml")):
        pid = f.get_reconstruction_plate_id()
        for geom in f.get_geometries():
            if not isinstance(geom, g.PolygonOnSphere):
                continue
            for w in cortador.wrap(geom):
                ll = [(p.get_longitude(), p.get_latitude()) for p in w.get_exterior_points()]
                if len(ll) >= 4:
                    p = shapely.make_valid(Polygon(ll))
                    if not p.is_empty:
                        polis.append(p)
                        ids.append(pid)
    return polis, np.array(ids)


def janela_eckert(w, s, e, n):
    lon = np.concatenate([np.linspace(w, e, 25), np.full(25, e), np.linspace(e, w, 25), np.full(25, w)])
    lat = np.concatenate([np.full(25, s), np.linspace(s, n, 25), np.full(25, n), np.linspace(n, s, 25)])
    x, y = dir_.transform(lon, lat)
    return float(np.min(x)) - 2e4, float(np.min(y)) - 2e4, float(np.max(x)) + 2e4, float(np.max(y)) + 2e4


def em_graus(geoms):
    c = shapely.get_coordinates(geoms)
    x, y = eck.transform(c[:, 0], c[:, 1])
    return shapely.set_coordinates(geoms.copy(), np.column_stack([x, y]))


def anel(coords):
    """lon/lat em centesimos de grau; do 2o ponto em diante, diferencas (o 1o e o ultimo nao se repetem)."""
    c = np.round(np.asarray(coords)[:-1] * 100).astype(np.int64)
    keep = np.r_[True, np.any(np.diff(c, axis=0) != 0, axis=1)]
    c = c[keep]
    if len(c) < 3:
        return None
    d = np.diff(c, axis=0, prepend=np.zeros((1, 2), np.int64))
    d[0] = c[0]
    return d.ravel().tolist()


polis, ids = placas()
arvore = STRtree(polis)
print(f"placas estaticas: {len(polis)} pedacos, {len(set(ids))} placas")

pecas, sem_placa = [], 0.0
t0 = time.time()
n_tile = 0
S0, S1, W0, W1 = map(int, os.environ.get("GEO_TESTE", "-60,84,-180,180").split(","))      # recorte so para teste
for s in range(S0, S1, LADO):
    for w in range(W0, W1, LADO):
        e, n = w + LADO, s + LADO
        df = pyogrio.read_dataframe(GDB, layer="GLiM_export", bbox=janela_eckert(w, s, e, n), columns=["xx"])
        df = df[df["xx"].isin(CLASSES)]
        if df.empty:
            continue
        geoms = em_graus(df.geometry.values)
        cx_, cy_ = (w + e) / 2, (s + n) / 2
        par = FINO if (JANELA[0] <= cx_ <= JANELA[2] and JANELA[1] <= cy_ <= JANELA[3]) else GROSSO
        ret = box(w, s, e, n)
        geoms = shapely.clip_by_rect(geoms, w, s, e, n)
        geoms = shapely.simplify(geoms, par["tol"])                # com topologia preservada
        geoms = np.array([x if x.is_valid else shapely.make_valid(x) for x in geoms], object)
        for k, cls in enumerate(CLASSES):
            sel = geoms[(df["xx"].values == cls) & ~shapely.is_empty(geoms)]
            if not len(sel):
                continue
            uni = shapely.union_all(sel)
            uni = shapely.simplify(uni, par["tol"])
            for p in shapely.get_parts(uni):
                if p.geom_type != "Polygon" or p.area < par["area"]:
                    continue
                for j in arvore.query(p, predicate="intersects"):
                    cor = p.intersection(polis[j])
                    for q in shapely.get_parts(cor):
                        if q.geom_type != "Polygon" or q.area < par["area"]:
                            continue
                        aneis = [a for a in (anel(q.exterior.coords), *[anel(h.coords) for h in q.interiors if Polygon(h).area >= par["area"]]) if a]
                        if aneis:
                            pecas.append([int(ids[j]), k, aneis])
        n_tile += 1
        print(f"  lat {s:>4} lon {w:>5}: {len(df):>6} poligonos | pecas {len(pecas):>6} | {time.time() - t0:5.0f} s", flush=True)

nv = sum(len(a) // 2 for p in pecas for a in p[2])
SAIDA.write_text(json.dumps(dict(classes=CLASSES, pecas=pecas), separators=(",", ":")), encoding="utf-8")
print(f"{len(pecas)} pecas, {nv} vertices, {SAIDA.stat().st_size / 1e6:.2f} MB, {time.time() - t0:.0f} s")
