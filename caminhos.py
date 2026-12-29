"""Caminhos locais dos scripts de montagem (nada de pasta pessoal no repositorio).

Cada caminho vem, nesta ordem, de: variavel de ambiente -> arquivo `caminhos_locais.json` (fica so na maquina, esta no .gitignore).
  GEOWORLD_DIR         pasta do GeoWorld (a que tem data/raw e data/out)
  BASE_CARTOGRAFICA    pasta com as bases CPRM/SGB usadas em montar_provincia.py
  GDB_POLIGONAIS       geodatabase com as poligonais do CAMP e do Parana-Etendeka (montar_poligonais.py)
Exemplo de caminhos_locais.json: {"GEOWORLD_DIR": "D:/GeoWorld", "BASE_CARTOGRAFICA": "D:/bases", "GDB_POLIGONAIS": "D:/arcgis/projeto.gdb"}
"""
import json
import os
from pathlib import Path

_ARQ = Path(__file__).resolve().parent / "caminhos_locais.json"


def caminho(nome):
    v = os.environ.get(nome)
    if not v and _ARQ.exists():
        v = json.loads(_ARQ.read_text(encoding="utf-8")).get(nome)
    if not v:
        raise SystemExit(f"Defina {nome}: variavel de ambiente ou chave em caminhos_locais.json (veja caminhos.py).")
    return Path(v)
