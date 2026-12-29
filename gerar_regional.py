"""Reconstrucao regional: onde estava Taio de 300 Ma ate hoje (pagina HTML autonoma, canvas 2D).

Contornos em coordenadas atuais + uma rotacao por placa a cada 5 Ma (pyGPlates); o navegador gira e anima.
Modelo: Merdith et al. (2021), Earth-Science Reviews 214, 103477, v1.2.4, CC BY 4.0.

  python gerar_regional.py [pasta_do_modelo]      (precisa de pygplates e numpy)
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pygplates as g

AQUI = Path(__file__).resolve().parent
PADRAO = AQUI.parents[3] / "09_Geo World" / ".claude" / "worktrees" / "feat-primeiro-recorte" / "data" / "raw" / "paleo" / "merdith"
MODELO = Path(sys.argv[1]) if len(sys.argv) > 1 else PADRAO
IDADE_MAX, PASSO = 300, 5
LOCAIS = {"taio": (-27.12, -49.99), "etendeka": (-20.0, 14.0)}          # (lat, lon) atuais

rm = g.RotationModel(str(MODELO / "Rotations" / "1000_0_rotfile_Merdith_etal.rot"))


def simplificar(p, tol):
    """Douglas-Peucker em vetores unitarios (nao sofre com o antimeridiano)."""
    fica = np.zeros(len(p), bool)
    fica[[0, -1]] = True
    pilha = [(0, len(p) - 1)]
    while pilha:
        i, j = pilha.pop()
        if j <= i + 1:
            continue
        a, ab = p[i], p[j] - p[i]
        n = ab @ ab
        t = np.clip((p[i + 1:j] - a) @ ab / n, 0, 1) if n > 1e-12 else np.zeros(j - i - 1)
        d = np.linalg.norm(p[i + 1:j] - a - t[:, None] * ab, axis=1)
        k = int(d.argmax())
        if d[k] > tol:
            k += i + 1
            fica[k] = True
            pilha += [(i, k), (k, j)]
    return p[fica]


def ler(arquivo, tol_graus, tamanho_min_graus):
    saida = []
    for f in g.FeatureCollection(str(arquivo)):
        pid = f.get_reconstruction_plate_id()
        inicio, fim = f.get_valid_time()
        for geom in f.get_geometries():
            p = np.array([q.to_xyz() for q in geom.get_points()], float)
            if len(p) < 4 or np.degrees(np.arccos(np.clip(p @ p[0], -1, 1))).max() < tamanho_min_graus:
                continue
            p = simplificar(np.vstack([p, p[:1]]), np.radians(tol_graus))
            if len(p) < 4:
                continue
            saida.append([pid, round(float(min(inicio, 9999)), 1), round(float(max(fim, -1)), 1),
                          [int(v) for v in np.round(p * 10000).ravel()]])
    return saida


continentes = ler(MODELO / "Continents" / "shapes_continents.gpml", 0.35, 2.0)
costas = ler(MODELO / "Coastlines" / "shapes_coastlines_Merdith_et_al_v2.gpmlz", 0.2, 1.2)

# placa de cada local, pelos poligonos estaticos do modelo
estaticos = [(geom, f.get_reconstruction_plate_id())
             for f in g.FeatureCollection(str(MODELO / "StaticPolygons" / "shapes_static_polygons_Merdith_etal.gpml"))
             for geom in f.get_geometries() if isinstance(geom, g.PolygonOnSphere)]
locais = {}
for nome, (lat, lon) in LOCAIS.items():
    pid = next(i for poli, i in estaticos if poli.is_point_in_polygon(g.PointOnSphere(lat, lon)))
    locais[nome] = dict(placa=pid, p=[round(c, 6) for c in g.PointOnSphere(lat, lon).to_xyz()])

# camada de correlacao Parana-Etendeka: posicao e grupo de cada local (correlacao.json)
def no_modelo(lat, lon):
    """(placa, vetor) do ponto, ou None se cair fora dos poligonos estaticos."""
    ponto = g.PointOnSphere(lat, lon)
    pid = next((i for poli, i in estaticos if poli.is_point_in_polygon(ponto)), None)
    return None if pid is None else (pid, [round(c, 5) for c in ponto.to_xyz()])


corr = json.loads((AQUI / "correlacao.json").read_text(encoding="utf-8"))
for rede in ("parana", "etendeka"):
    achados = ((no_modelo(lat, lon), grupo) for lat, lon, grupo in corr[rede])
    corr[rede] = [[m[0], *m[1], grupo] for m, grupo in achados if m]
for lig in corr["ligacoes"]:
    (lig["placa"], lig["de"]), (lig["placa2"], lig["para"]) = no_modelo(*lig["de"]), no_modelo(*lig["para"])
corr["divisa"] = [[round(c, 5) for c in g.PointOnSphere(corr["divisa"], float(lon)).to_xyz()] for lon in np.linspace(12.3, 15.0, 20)]
placas_corr = {p[0] for rede in ("parana", "etendeka") for p in corr[rede]} | {l[k] for l in corr["ligacoes"] for k in ("placa", "placa2")}

# camada Provincia (provincia.json, de montar_provincia.py): exposicao, diques e amostras, cada peca com a sua placa
def vetores(coords):
    return [int(v) for c in coords for v in np.round(np.array(g.PointOnSphere(c[1], c[0]).to_xyz()) * 10000)]


def placa_de(lat, lon):
    r = no_modelo(lat, lon)
    return None if r is None else r[0]


prov = json.loads((AQUI / "provincia.json").read_text(encoding="utf-8"))
prov_exp = []
for aneis in prov["exposicao"]:
    pid = placa_de(*aneis[0][len(aneis[0]) // 2][::-1])
    if pid is not None:
        prov_exp.append([pid, [vetores(a) for a in aneis]])
prov_diq = []
for linha in prov["diques"]:
    pid = placa_de(*linha[len(linha) // 2][::-1])
    if pid is not None:
        prov_diq.append([pid, vetores(linha)])
prov_amo = []
sem_placa = 0
for lat, lon, t, perto, n, det, vinculo, ida_med, n_ida in prov["amostras"]:
    m = no_modelo(lat, lon)
    if m:
        prov_amo.append([m[0], *m[1], t, perto, n, det, lat, lon, vinculo, ida_med, n_ida])   # vinculo: c (CAMP), p (Parana-Etendeka), o (outras)
    else:
        sem_placa += 1                       # fora dos poligonos estaticos do modelo (crosta oceanica): nao da para girar
print(f"amostras da provincia: {len(prov_amo)} com placa, {sem_placa} sem placa (ficam de fora)")
prov_int = []
for aneis in prov["intrusivos"]:
    pid = placa_de(*aneis[0][len(aneis[0]) // 2][::-1])
    if pid is not None:
        prov_int.append([pid, [vetores(a) for a in aneis]])
prov_pol = []                                  # poligonais das provincias (montar_poligonais.py): [placa, aneis, nome, grupo, idade, lat]
for pl in json.loads((AQUI / "poligonais.json").read_text(encoding="utf-8")):
    pid = placa_de(pl["lat"], pl["lon"])
    if pid is None:
        print("poligonal sem placa:", pl["nome"])
        continue
    prov_pol.append([pid, [vetores(a) for a in pl["aneis"]], pl["nome"], pl["grupo"], pl["idade"], pl["lat"]])
placas_prov = {p[0] for p in prov_pol} | {p[0] for p in prov_exp} | {p[0] for p in prov_int} | {p[0] for p in prov_diq} | {p[0] for p in prov_amo}
prov = dict(poligonos=prov_pol, exposicao=prov_exp, intrusivos=prov_int, diques=prov_diq, amostras=prov_amo, nomes=prov["nomes"], meta=prov["meta"])

# camada Rochas (geologia.json, de montar_geologia.py): litologia do mundo, cada peca ja com a sua placa
geo = json.loads((AQUI / "geologia.json").read_text(encoding="utf-8")) if (AQUI / "geologia.json").exists() else None
placas_geo = {p[0] for p in geo["pecas"]} if geo else set()

idades = list(range(0, IDADE_MAX + 1, PASSO))
rotacoes = {}
for pid in sorted({c[0] for c in continentes + costas} | {v["placa"] for v in locais.values()} | placas_corr | placas_prov | placas_geo):
    q = []
    for a in idades:
        r = rm.get_rotation(float(a), pid, anchor_plate_id=0, use_identity_for_missing_plate_ids=False)
        if r is None:                                             # placa fora do modelo nessa idade: nao desenhar
            q.append(None)
            continue
        polo, ang = r.get_euler_pole_and_angle()
        x, y, z = polo.to_xyz()
        s = np.sin(ang / 2)
        q.append([round(float(v), 5) for v in (np.cos(ang / 2), x * s, y * s, z * s)])
    rotacoes[pid] = q

dados = dict(passo=PASSO, max=IDADE_MAX, continentes=continentes, costas=costas, rotacoes=rotacoes, locais=locais, corr=corr, prov=prov, geo=geo)
pagina = (AQUI / "modelo_pagina.html").read_text(encoding="utf-8").replace("__DADOS__", json.dumps(dados, separators=(",", ":")))
SAIDA = AQUI / "reconstrucao_regional.html"
SAIDA.write_text(pagina, encoding="utf-8")

# publicacao: PT/EN, volta ao hub, referencias, favicon e licenca (modulos do projeto, fora deste repositorio)
TPS = AQUI.parent
if (TPS / "_i18n" / "tps_i18n.py").exists():
    sys.path.insert(0, str(TPS / "_i18n"))
    import tps_i18n
    tps_i18n.injetar(SAIDA, anchor="#tps-slot")
    shutil.copy2(TPS / "mod3d" / "LICENSE", AQUI / "LICENSE")
    shutil.copytree(TPS / "mod3d" / "assets", AQUI / "assets", dirs_exist_ok=True)
(AQUI / "index.html").write_text(
    '<!doctype html>\n<html lang="pt-BR"><head><meta charset="utf-8"><title>Reconstrução Regional</title>\n'
    "<script>location.replace('reconstrucao_regional.html' + location.search);</script>\n"
    '<noscript><meta http-equiv="refresh" content="0; url=reconstrucao_regional.html"></noscript></head>\n'
    '<body><a href="reconstrucao_regional.html">Abrir o mapa</a></body></html>\n', encoding="utf-8")

# conferencia: posicoes que a pagina deve reproduzir
for a in (300, 278, 134, 0):
    linha = []
    for nome, (lat, lon) in LOCAIS.items():
        la, lo = (rm.get_rotation(float(a), locais[nome]["placa"], anchor_plate_id=0) * g.PointOnSphere(lat, lon)).to_lat_lon()
        linha.append(f"{nome} (placa {locais[nome]['placa']}) {la:.1f} {lo:.1f}")
    print(f"{a:>3} Ma:", " | ".join(linha))
print(f"continentes {len(continentes)}, costas {len(costas)}, placas {len(rotacoes)}, "
      f"{(AQUI / 'reconstrucao_regional.html').stat().st_size / 1e6:.2f} MB")
