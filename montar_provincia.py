"""Camada "Provincia" do GeoWorld: exposicao do Serra Geral (Brasil), diques e amostras maficas/ultramaficas da provincia
Parana-Etendeka. Grava provincia.json (lat/lon atuais; o gerar_regional.py acrescenta a placa de cada peca).

Fontes (so leitura):
  exposicao  CPRM/SGB, Geologia da Bacia do Parana (litologia, grupo Serra Geral: Pitanga, Paranapanema, Esmeralda, Torres,
             Chapeco, Jaguarao e indiviso). So o lado BRASILEIRO: fora do Brasil nao ha dado publicavel (ver README).
  diques     CPRM/SGB, estruturas da Bacia do Parana (tipos Dique e Falha preenchida por dique) + diques do Serra Geral do
             Mapa Geologico do Brasil 1:2.500.000 que nao repetem os da bacia.
  amostras   GEOROC (Gottingen), DOI 10.25625/2JETOA v15, CC BY-SA 4.0, via 09_Geo World; so as que caem perto da exposicao,
             das amostras do GQMC ou das amostras da Etendeka (Owen-Smith et al. 2021) ja usadas em correlacao.json.
             Entram TODAS as maficas/ultramaficas do acervo na area do Atlantico Sul (AREA_ATLANTICO), de idades diversas;
             o campo "perto" marca as que ficam perto da provincia (destaque na pagina).
NAO usa o GLiM (licenca nao declarada na fonte). Rodar com o python do venv de 1_Modelo_3D_Taio.
"""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from shapely.geometry import MultiPoint, Polygon
from shapely.ops import unary_union

AQUI = Path(__file__).resolve().parent
BASE = Path(r"C:\Users\thuba\Desktop\01_Empresa\01_Base_Cartografica")
GEOWORLD = Path(r"C:\Users\thuba\Desktop\09_Geo World\.claude\worktrees\feat-primeiro-recorte\data\out\intermediate\samples.geojson")
ALBERS = "ESRI:102033"                      # America do Sul, Albers (distancias em m)
SERRA_GERAL = ["K1sg", "K1_beta_pi", "K1_beta_pr", "K1_beta_es", "K1_beta_t", "K1_alfa_ch", "K1_alfa_jg"]
VULCANICA = {"BASALT", "THOLEIITIC BASALT", "ALKALI BASALT", "TRANSITIONAL BASALT", "SUBALKALI BASALT", "CALC-ALKALI BASALT",
             "BASANITE", "TRACHYBASALT", "PICROBASALT", "ANKARAMITE"}
INTRUSIVA = {"DOLERITE", "GABBRO", "GABBRONORITE", "NORITE"}
AREAS_ATLANTICO = [(-62, -62, 35, 0), (-80, 0, 15, 82)]     # (oeste, sul, leste, norte) em graus: Atlantico Sul e Norte, com as margens
FORA = [(3, 28, 20, 46)]                                     # Mediterraneo: nao e Atlantico


def anel(g, nd=2):
    return [[round(x, nd), round(y, nd)] for x, y in g.coords]


def main():
    # --- exposicao -------------------------------------------------------------------------------------------------------
    lito = gpd.read_file(BASE / "Bacia do Parana" / "Litologia" / "bacia_do_parana_lito.shp")
    sg = lito[lito["SIGLA_UNID"].isin(SERRA_GERAL)].to_crs(ALBERS)
    bruta = unary_union([g.buffer(0) for g in sg.geometry])
    area_km2 = bruta.area / 1e6                                  # area das unidades como mapeadas (sem fechar frestas)
    uniao = bruta.buffer(300).buffer(-300).simplify(2500, preserve_topology=True)   # so cura as emendas de folha
    partes = [p for p in getattr(uniao, "geoms", [uniao]) if p.area > 200e6]
    expo = []
    for p in partes:
        buracos = [r for r in p.interiors if Polygon(r).area > 500e6]
        exterior = gpd.GeoSeries([Polygon(p.exterior)], crs=ALBERS).to_crs(4326).iloc[0].exterior
        furos = [gpd.GeoSeries([Polygon(r)], crs=ALBERS).to_crs(4326).iloc[0].exterior for r in buracos]
        expo.append([anel(exterior)] + [anel(f) for f in furos])

    # --- diques ----------------------------------------------------------------------------------------------------------
    est = gpd.read_file(BASE / "Bacia do Parana" / "Estrutura" / "bacia_do_parana_estrutura.shp")
    d1 = est[est["TIPO_ESTRU"].isin(["Dique", "Falha Preenchida por Dique"])].to_crs(ALBERS)
    e25 = gpd.read_file(BASE / "Geologia_Brasil_2.500.000" / "Estruturas" / "MGBrasil_estruturas_terrestres_escala_1_2500000.shp")
    d2 = e25[(e25["TIPO_ESTRU"] == "Dique") & (e25["NMESTRUTUR"] == "Serra Geral")].to_crs(ALBERS)
    cobre = unary_union(list(d1.geometry)).buffer(10000)
    d2 = d2[~d2.geometry.within(cobre)]
    diques = []
    for g in list(d1.geometry) + list(d2.geometry):
        g = gpd.GeoSeries([g.simplify(1500)], crs=ALBERS).to_crs(4326).iloc[0]
        for l in getattr(g, "geoms", [g]):
            if l.length > 0.02:
                diques.append(anel(l))

    # --- amostras (GEOROC) -------------------------------------------------------------------------------------------------
    corr = json.loads((AQUI / "correlacao.json").read_text(encoding="utf-8"))
    pr = gpd.GeoSeries(gpd.points_from_xy([c[1] for c in corr["parana"]], [c[0] for c in corr["parana"]]), crs=4326).to_crs(ALBERS)
    et = gpd.GeoSeries(gpd.points_from_xy([c[1] for c in corr["etendeka"]], [c[0] for c in corr["etendeka"]]), crs=4326).to_crs(ALBERS)
    zona = unary_union([uniao.buffer(120000), unary_union(list(pr.buffer(60000))), unary_union(list(et.buffer(80000)))])
    s = pd.concat([gpd.read_file(GEOWORLD, bbox=b) for b in AREAS_ATLANTICO])   # TODAS as maficas/ultramaficas do acervo no Atlantico
    s = s[s.rock_class.isin(["mafic", "ultramafic"])].drop_duplicates("id")
    for o, su, l, n in FORA:
        s = s[~((s.geometry.x >= o) & (s.geometry.x <= l) & (s.geometry.y >= su) & (s.geometry.y <= n))]
    s = s.copy()
    s["perto"] = s.to_crs(ALBERS).geometry.within(zona).values  # perto da provincia: ficam em destaque na pagina
    nome = s["rock_name_original"].str.upper().str.strip()
    s["t"] = np.where(s.rock_class == "ultramafic", "u", np.where(nome.isin(INTRUSIVA), "i", np.where(nome.isin(VULCANICA), "v", "?")))
    nao = s[s.t == "?"]
    if len(nao):
        print("sem classe (ficam de fora):", nao.rock_name_original.value_counts().to_dict())
    s = s[s.t != "?"]
    n_amostras = len(s)
    s["la"], s["lo"] = s.geometry.y.round(2), s.geometry.x.round(2)
    locais = s.groupby(["la", "lo", "t"], as_index=False).agg(perto=("perto", "max"), n=("t", "size"))   # um ponto por local
    amostras = [[r.la, r.lo, r.t, int(r.perto), int(r.n)] for r in locais.itertuples()]
    contagem = s.groupby(s.geometry.y > 0).t.value_counts().to_dict()

    saida = dict(exposicao=expo, diques=diques, amostras=amostras,
                 meta=dict(area_km2=round(area_km2), n_diques=len(diques), n_locais=len(amostras),
                           por_tipo={t: int((locais.t == t).sum()) for t in "viu"}, amostras_total=n_amostras, perto=int(s.perto.sum()), georoc="10.25625/2JETOA v15"))
    (AQUI / "provincia.json").write_text(json.dumps(saida, separators=(",", ":")), encoding="utf-8")
    print(f"exposicao: {len(expo)} poligonos, {area_km2:,.0f} km2 | diques: {len(diques)} | amostras: {n_amostras} em {len(amostras)} locais {saida['meta']['por_tipo']}")
    print("Norte(True) x Sul(False):", contagem)
    print(f"provincia.json: {(AQUI / 'provincia.json').stat().st_size / 1e3:.0f} KB")


if __name__ == "__main__":
    main()
