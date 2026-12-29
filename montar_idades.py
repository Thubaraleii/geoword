"""Idade das rochas da camada "Rochas": junta o GLiM (tipo de rocha, geologia.json) com um mapa geologico do mundo que traz idade.

Mapa de idade: "Generalized Geology of the World" (Chorlton, 2007, Geological Survey of Canada, Open File 5529, doi 10.4095/223767),
servido pela Macrostrat (https://macrostrat.org, CC BY 4.0) como tiles vetoriais `carto/2/x/y` (16 arquivos .pbf, ~1 MB, fonte 154).

  python montar_idades.py tiles <pasta_dos_pbf>   -> chorlton_idades.json  (precisa de mapbox-vector-tile e shapely)
  python montar_idades.py sobrepor                -> reescreve geologia.json com a idade em cada peca (venv do GeoWorld)

Idade de cada peca = idade de base (a mais antiga, em Ma) da unidade do mapa mundial sobre a qual ela cai; 9999 = sem idade (sempre visivel).
peca = [placa, indice_da_classe, idade_de_base, aneis]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely.geometry import MultiPolygon, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree

AQUI = Path(__file__).resolve().parent
CHORLTON = AQUI / "chorlton_idades.json"
GEOLOGIA = AQUI / "geologia.json"
Z = 2


def para_graus(x, y, px, py, ext):
    lon = (x + px / ext) / 2 ** Z * 360 - 180
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y + py / ext) / 2 ** Z))))
    return lon, lat


def tiles(pasta):
    import mapbox_vector_tile as mvt
    por_idade = {}
    n = 0
    for f in sorted(Path(pasta).glob("carto_*_*_*.pbf")):
        _, z, x, y = f.stem.split("_")
        assert int(z) == Z
        x, y = int(x), int(y)
        camada = mvt.decode(f.read_bytes(), y_coord_down=True).get("units")
        if not camada:
            continue
        ext = camada.get("extent", 4096)
        for ft in camada["features"]:
            p = ft["properties"]
            if p.get("source_id") != 154 or p.get("best_age_bottom") is None:     # so o mapa mundial (as outras fontes sao regionais)
                continue
            g = ft["geometry"]
            parts = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]] if g["type"] == "Polygon" else []
            for poly in parts:
                rings = [[para_graus(x, y, px, py, ext) for px, py in r] for r in poly]
                if len(rings[0]) < 4:
                    continue
                pg = shapely.make_valid(Polygon(rings[0], rings[1:]))
                if not pg.is_empty:
                    por_idade.setdefault(round(float(p["best_age_bottom"]), 1), []).append(pg)
                    n += 1
    saida = {}
    for idade, polis in sorted(por_idade.items()):
        u = unary_union(polis)
        partes = [q for q in shapely.get_parts(u) if q.geom_type == "Polygon" and q.area > 0.002]
        saida[str(idade)] = [[list(map(list, q.exterior.coords)), *[list(map(list, h.coords)) for h in q.interiors]] for q in partes]
    CHORLTON.write_text(json.dumps(saida, separators=(",", ":")), encoding="utf-8")
    print(f"{n} poligonos dos tiles, {len(saida)} idades de base, {sum(len(v) for v in saida.values())} areas -> {CHORLTON.name} ({CHORLTON.stat().st_size / 1e6:.2f} MB)")


def desanel(a):
    c = np.cumsum(np.array(a, np.int64).reshape(-1, 2), axis=0) / 100.0
    return c


def anel(coords):
    c = np.round(np.asarray(coords)[:-1] * 100).astype(np.int64)
    keep = np.r_[True, np.any(np.diff(c, axis=0) != 0, axis=1)]
    c = c[keep]
    if len(c) < 3:
        return None
    d = np.diff(c, axis=0, prepend=np.zeros((1, 2), np.int64))
    d[0] = c[0]
    return d.ravel().tolist()


def sobrepor():
    ch = json.loads(CHORLTON.read_text(encoding="utf-8"))
    polis, idades = [], []
    for idade, areas in ch.items():
        for r in areas:
            pg = shapely.make_valid(Polygon(r[0], r[1:]))
            polis.append(pg)
            idades.append(float(idade))
    arv = STRtree(polis)
    geo = json.loads(GEOLOGIA.read_text(encoding="utf-8"))
    if geo["pecas"] and len(geo["pecas"][0]) == 4:
        raise SystemExit("geologia.json ja tem idade; rode montar_geologia.py de novo antes")
    novas, sem_idade_km2, total = [], 0.0, 0.0
    MIN = 0.004
    for placa, k, aneis in geo["pecas"]:
        ext = desanel(aneis[0])
        pg = shapely.make_valid(Polygon(ext, [desanel(h) for h in aneis[1:] if len(h) >= 6]))
        total += pg.area
        cand = arv.query(pg, predicate="intersects")
        resto = pg
        for j in cand:
            cor = pg.intersection(polis[j])
            if cor.is_empty:
                continue
            resto = resto.difference(polis[j])
            for q in shapely.get_parts(cor):
                if q.geom_type != "Polygon" or q.area < MIN:
                    continue
                aa = [a for a in (anel(q.exterior.coords), *[anel(h.coords) for h in q.interiors if Polygon(h).area >= MIN]) if a]
                if aa:
                    novas.append([placa, k, idades[j], aa])
        for q in shapely.get_parts(resto):
            if q.geom_type != "Polygon" or q.area < MIN:
                continue
            sem_idade_km2 += q.area
            aa = [a for a in (anel(q.exterior.coords), *[anel(h.coords) for h in q.interiors if Polygon(h).area >= MIN]) if a]
            if aa:
                novas.append([placa, k, 9999, aa])
    geo["pecas"] = novas
    GEOLOGIA.write_text(json.dumps(geo, separators=(",", ":")), encoding="utf-8")
    print(f"{len(novas)} pecas; sem idade (fora do mapa mundial): {100 * sem_idade_km2 / total:.1f}% da area; {GEOLOGIA.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "tiles":
        tiles(sys.argv[2])
    elif len(sys.argv) >= 2 and sys.argv[1] == "sobrepor":
        sobrepor()
    else:
        raise SystemExit(__doc__)
