"""Poligonais das provincias (camada provinciasmundo do MyProject.gdb, feita pelo autor) -> poligonais.json.
Leitura so de leitura; reprojeta de World Mercator para lat/lon, tira o Z e simplifica (~5 km). A camada nao tem nomes:
os rotulos abaixo sao INFERIDOS pelo lugar de cada poligono e aparecem na pagina como tal (conferir e, se quiser, preencher
o campo "nome" na camada). Rodar com o python do venv de 1_Modelo_3D_Taio."""
import json
from pathlib import Path

import geopandas as gpd
from shapely import force_2d

AQUI = Path(__file__).resolve().parent
import sys
from pathlib import Path as _P

sys.path.insert(0, str(_P(__file__).resolve().parent))
from caminhos import caminho  # noqa: E402

GDB = caminho("GDB_POLIGONAIS")
# (caixa lon0, lon1, lat0, lat1 do ponto representativo) -> (rotulo, grupo, idade aproximada em Ma)
REGIOES = [
    ((-65, -40, -10, 10), ("Amazonas", "camp", 201)),
    ((-20, -5, 0, 20), ("África Ocidental", "camp", 201)),
    ((-62, -50, -18, -8), ("Mato Grosso", "camp", 201)),
    ((-92, -76, 28, 42), ("Sudeste dos EUA", "camp", 201)),
    ((-78, -68, 39, 45), ("Nordeste dos EUA", "camp", 201)),
    ((-10, 10, 10, 36), ("Norte da África (Argélia–Mali–Marrocos)", "camp", 201)),
    ((-56, -44, -30, -16), ("Paraná", "pe", 134)),
    ((10, 22, -30, -18), ("Etendeka", "pe", 134)),
]


def main():
    g = gpd.read_file(GDB, layer="provinciasmundo").to_crs(4326)
    saida = []
    for geom in g.geometry:
        geom = force_2d(geom).simplify(0.05, preserve_topology=True)
        c = geom.representative_point()
        rot = next((r for (x0, x1, y0, y1), r in REGIOES if x0 <= c.x <= x1 and y0 <= c.y <= y1), None)
        assert rot, (c.x, c.y)
        for p in getattr(geom, "geoms", [geom]):
            aneis = [[[round(x, 3), round(y, 3)] for x, y in r.coords] for r in [p.exterior] + list(p.interiors)]
            saida.append(dict(nome=rot[0], grupo=rot[1], idade=rot[2], lat=round(c.y, 1), lon=round(c.x, 1), aneis=aneis))
    assert len({s["nome"] for s in saida}) == 8, [s["nome"] for s in saida]
    (AQUI / "poligonais.json").write_text(json.dumps(saida, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(len(saida), "poligonos:", [s["nome"] for s in saida], f"{(AQUI / 'poligonais.json').stat().st_size / 1e3:.0f} KB")


if __name__ == "__main__":
    main()
