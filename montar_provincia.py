"""Camada "Provincia" do GeoWorld: exposicao do Serra Geral (Brasil), diques e amostras maficas/ultramaficas da provincia
Parana-Etendeka. Grava provincia.json (lat/lon atuais; o gerar_regional.py acrescenta a placa de cada peca).

Fontes (so leitura):
  exposicao  CPRM/SGB, Geologia da Bacia do Parana (litologia, grupo Serra Geral: Pitanga, Paranapanema, Esmeralda, Torres,
             Chapeco, Palmas, Jaguarao e indiviso) + GLiM (Hartmann & Moosdorf 2012; uso liberado pelo usuario em 28/12/2026) nas
             unidades vulcanicas basicas proximas que a CPRM nao cobre (Argentina, Paraguai, Uruguai, resto do Brasil) e na
             Etendeka; GLiM tambem fornece os corpos intrusivos basicos proximos ("intrusivos").
  diques     CPRM/SGB, estruturas da Bacia do Parana (tipos Dique e Falha preenchida por dique) + diques do Serra Geral do
             Mapa Geologico do Brasil 1:2.500.000 que nao repetem os da bacia.
  amostras   GEOROC (Gottingen), DOI 10.25625/2JETOA v15, CC BY-SA 4.0, via GeoWorld; so as que caem perto da exposicao,
             das amostras do GQMC ou das amostras da Etendeka (Owen-Smith et al. 2021) ja usadas em correlacao.json.
             Entram TODAS as maficas/ultramaficas do acervo na area do Atlantico Sul (AREA_ATLANTICO), de idades diversas;
             o campo "perto" marca as que ficam perto da provincia (destaque na pagina).
Rodar com o python do venv de 1_Modelo_3D_Taio.
"""
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
from shapely.geometry import MultiPolygon as MultiPoly
import pandas as pd
from shapely.geometry import MultiPoint, Polygon
from shapely.ops import unary_union

AQUI = Path(__file__).resolve().parent
import sys
from pathlib import Path as _P

sys.path.insert(0, str(_P(__file__).resolve().parent))
from caminhos import caminho  # noqa: E402

BASE = caminho("BASE_CARTOGRAFICA")
GEOWORLD = caminho("GEOWORLD_DIR") / "data" / "out" / "intermediate" / "samples.geojson"
GLIM = GEOWORLD.with_name("geo_units.geojson")
JANELA_PR, JANELA_ET = (-65, -36, -40, -14), (8, -26, 20, -12)
ALBERS = "ESRI:102033"                      # America do Sul, Albers (distancias em m)
SERRA_GERAL = ["K1sg", "K1_beta_pi", "K1_beta_pr", "K1_beta_es", "K1_beta_t", "K1_alfa_ch", "K1_alfa_jg", "K1_alfa_pa"]
VULCANICA = {"BASALT", "THOLEIITIC BASALT", "ALKALI BASALT", "TRANSITIONAL BASALT", "SUBALKALI BASALT", "CALC-ALKALI BASALT",
             "BASANITE", "TRACHYBASALT", "PICROBASALT", "ANKARAMITE"}
INTRUSIVA = {"DOLERITE", "GABBRO", "GABBRONORITE", "NORITE"}
AREAS_ATLANTICO = [(-62, -62, 35, 0), (-80, 0, 15, 82)]     # (oeste, sul, leste, norte) em graus: Atlantico Sul e Norte, com as margens
FORA = [(3, 28, 20, 46)]                                     # Mediterraneo: nao e Atlantico


def anel(g, nd=2):
    return [[round(x, nd), round(y, nd)] for x, y in g.coords]


def aneis(g, min_area, min_furo=500e6):
    """Poligono(s) em ALBERS -> lista de [anel externo, furos...] em lat/lon, descartando pecas e furos pequenos."""
    saida = []
    for p in getattr(g, "geoms", [g]):
        if p.geom_type != "Polygon" or p.area < min_area:
            continue
        rings = [p.exterior] + [r for r in p.interiors if Polygon(r).area > min_furo]
        saida.append([anel(gpd.GeoSeries([Polygon(r)], crs=ALBERS).to_crs(4326).iloc[0].exterior) for r in rings])
    return saida


def conectadas(u, semente, folga=15000):
    """Unidades de u que formam um bloco continuo (frestas <= folga) com a semente."""
    bloco = unary_union([x.buffer(folga) for x in u.geometry])
    ligado = [c for c in getattr(bloco, "geoms", [bloco]) if c.intersects(semente)]
    alvo = unary_union(ligado)
    return u[u.geometry.intersects(alvo)]


GEOROC_CSV = GEOWORLD.parents[2] / "raw" / "georoc"
JANELA_CAMP, JANELA_PE = (190, 210), (125, 142)             # idade medida (Ma) que vincula a amostra ao CAMP ou ao Parana-Etendeka
FOLGA_POL = 0.25                                             # graus (~25 km) em volta das poligonais, que sao simplificadas


def ler_idades():
    """id GEOROC -> idade medida (Ma) = ponto medio de MIN. AGE e MAX. AGE; so se o intervalo for estreito (meia-largura <= 10 Ma).
    Periodos em texto (ex.: CRETACEOUS) nao viram numero. Mesma regra do pipeline de paleo-amostras do GeoWorld."""
    import csv, re
    marca = re.compile(r"\s*\[\d+\]\s*$")

    def num(v):
        try:
            return float(marca.sub("", str(v or "").strip()))
        except ValueError:
            return None
    saida = {}
    for f in sorted(GEOROC_CSV.glob("*.csv")):
        with open(f, encoding="cp1252", newline="") as fh:
            for linha in csv.DictReader(fh):
                uid = (linha.get("UNIQUE_ID") or "").strip()
                v = [x for x in (num(linha.get("MIN. AGE (YRS.)")), num(linha.get("MAX. AGE (YRS.)"))) if x is not None and x >= 0]
                if uid and v and (max(v) - min(v)) / 2e6 <= 10:
                    saida[f"georoc:{uid}"] = (max(v) + min(v)) / 2e6
    return saida


def classe_amostras(s):
    """c = ligada ao CAMP (~201 Ma), p = ligada ao Parana-Etendeka (~134 Ma), o = outras (so vistas na fase do Atlantico, <= 134 Ma).
    Idade medida manda; sem idade (maioria), vale a posicao dentro das poligonais do projeto (poligonais.json)."""
    pol = json.loads((AQUI / "poligonais.json").read_text(encoding="utf-8"))
    uni = {g: unary_union([Polygon(p["aneis"][0]).buffer(FOLGA_POL) for p in pol if p["grupo"] == g]) for g in ("camp", "pe")}
    s = s.copy()
    s["ida"] = s["id"].map(ler_idades())
    dentro_c, dentro_p = s.geometry.within(uni["camp"]), s.geometry.within(uni["pe"])
    com = s.ida.notna()
    por_idade = np.where(s.ida.between(*JANELA_CAMP), "c", np.where(s.ida.between(*JANELA_PE), "p", "o"))
    s["c"] = np.where(com, por_idade, np.where(dentro_c, "c", np.where(dentro_p, "p", "o")))
    return s


def main():
    # --- exposicao -------------------------------------------------------------------------------------------------------
    lito = gpd.read_file(BASE / "Bacia do Parana" / "Litologia" / "bacia_do_parana_lito.shp")
    sg = lito[lito["SIGLA_UNID"].isin(SERRA_GERAL)].to_crs(ALBERS)
    bruta = unary_union([g.buffer(0) for g in sg.geometry])
    area_km2 = bruta.area / 1e6                                  # area das unidades como mapeadas (sem fechar frestas)
    uniao = bruta.buffer(300).buffer(-300).simplify(2500, preserve_topology=True)   # so cura as emendas de folha
    partes = [p for p in getattr(uniao, "geoms", [uniao]) if p.area > 200e6]
    expo = aneis(MultiPoly(partes), 200e6)

    # --- GLiM: vulcanicas basicas fora da cobertura da CPRM e intrusivos basicos proximos -------------------------------------
    corr = json.loads((AQUI / "correlacao.json").read_text(encoding="utf-8"))
    pr = gpd.GeoSeries(gpd.points_from_xy([c[1] for c in corr["parana"]], [c[0] for c in corr["parana"]]), crs=4326).to_crs(ALBERS)
    et = gpd.GeoSeries(gpd.points_from_xy([c[1] for c in corr["etendeka"]], [c[0] for c in corr["etendeka"]]), crs=4326).to_crs(ALBERS)
    perto_et = unary_union(list(et.buffer(60000)))
    cobertura = bruta.buffer(3000)
    glim_vb, glim_pb, area_glim = [], [], 0.0
    for janela in (JANELA_PR, JANELA_ET):
        g = gpd.read_file(GLIM, bbox=janela).to_crs(ALBERS)
        pr_janela = janela == JANELA_PR
        for classe, destino in (("basic_volcanic", glim_vb), ("basic_plutonic", glim_pb)):
            u = g[g.lith_class == classe]
            if pr_janela and classe == "basic_volcanic":
                u = conectadas(u, bruta)                     # as ligadas (frestas de ate 15 km) a exposicao da CPRM
            elif pr_janela:
                u = u[u.geometry.distance(bruta) < 80000]
            else:
                u = u[u.geometry.intersects(perto_et)]
            if destino is glim_vb and pr_janela:
                restos = [x.difference(cobertura) for x in u.geometry]       # o que a CPRM ja desenha nao se repete
            else:
                restos = list(u.geometry)
            for x in restos:
                x = x.buffer(0).simplify(3000, preserve_topology=True)
                destino.append(x)
    vb = unary_union(glim_vb)
    area_glim = vb.area / 1e6
    glim_exp = aneis(vb, 150e6)
    glim_int = aneis(unary_union(glim_pb), 20e6, 1e12)
    expo = expo + glim_exp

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
    zona = unary_union([uniao.buffer(120000), vb.buffer(60000), unary_union(list(pr.buffer(60000))), unary_union(list(et.buffer(80000)))])
    s = pd.concat([gpd.read_file(GEOWORLD, bbox=b) for b in AREAS_ATLANTICO])   # TODAS as maficas/ultramaficas do acervo no Atlantico
    s = s[s.rock_class.isin(["mafic", "ultramafic"])].drop_duplicates("id")
    for o, su, l, n in FORA:
        s = s[~((s.geometry.x >= o) & (s.geometry.x <= l) & (s.geometry.y >= su) & (s.geometry.y <= n))]
    s = classe_amostras(s)
    s["perto"] = s.to_crs(ALBERS).geometry.within(zona).values  # perto da provincia: ficam em destaque na pagina
    nome = s["rock_name_original"].str.upper().str.strip()
    s["t"] = np.where(s.rock_class == "ultramafic", "u", np.where(nome.isin(INTRUSIVA), "i", np.where(nome.isin(VULCANICA), "v", "?")))
    nao = s[s.t == "?"]
    if len(nao):
        print("sem classe (ficam de fora):", nao.rock_name_original.value_counts().to_dict())
    s = s[s.t != "?"]
    n_amostras = len(s)
    s["la"], s["lo"] = s.geometry.y.round(2), s.geometry.x.round(2)
    s["rocha"] = s["rock_name_original"].str.strip().str.capitalize()
    nomes = sorted(s["rocha"].unique())
    idx = {n: i for i, n in enumerate(nomes)}
    chave = ["la", "lo", "t", "c"]                      # um ponto por local, tipo e vinculo (CAMP / Parana-Etendeka / outras)
    locais = s.groupby(chave, as_index=False).agg(perto=("perto", "max"), n=("t", "size"), ida=("ida", "median"), n_ida=("ida", "count"))
    rochas = s.groupby(chave)["rocha"].apply(lambda x: x.value_counts().head(4).items())
    amostras = [[r.la, r.lo, r.t, int(r.perto), int(r.n), [[idx[k], int(c)] for k, c in rochas[(r.la, r.lo, r.t, r.c)]], r.c,
                 None if r.n_ida == 0 else round(float(r.ida), 1), int(r.n_ida)]
                for r in locais.itertuples()]
    contagem = s.groupby(s.geometry.y > 0).t.value_counts().to_dict()

    saida = dict(exposicao=expo, intrusivos=glim_int, diques=diques, amostras=amostras, nomes=nomes,
                 meta=dict(area_km2=round(area_km2 + area_glim), area_cprm=round(area_km2), area_glim=round(area_glim), n_intrusivos=len(glim_int), n_diques=len(diques), n_locais=len(amostras),
                           por_tipo={t: int((locais.t == t).sum()) for t in "viu"}, por_vinculo={c: int((s.c == c).sum()) for c in "cpo"},
                           com_idade=int(s.ida.notna().sum()), amostras_total=n_amostras, perto=int(s.perto.sum()), georoc="10.25625/2JETOA v15"))
    (AQUI / "provincia.json").write_text(json.dumps(saida, separators=(",", ":")), encoding="utf-8")
    print(f"exposicao: {len(expo)} poligonos, {area_km2:,.0f} km2 | diques: {len(diques)} | amostras: {n_amostras} em {len(amostras)} locais {saida['meta']['por_tipo']}")
    print("Norte(True) x Sul(False):", contagem)
    print(f"provincia.json: {(AQUI / 'provincia.json').stat().st_size / 1e3:.0f} KB")


if __name__ == "__main__":
    main()
