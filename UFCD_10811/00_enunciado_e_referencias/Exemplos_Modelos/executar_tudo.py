"""
executar_tudo.py
Corre todos os scripts do projeto, por ordem, sem abrir janelas de gráficos
(os gráficos ficam guardados na pasta 'resultados').

Uso:  python executar_tudo.py
"""
import os
import subprocess
import sys
from pathlib import Path

PASTA = Path(__file__).parent
SCRIPTS = [
    "00_gerar_dados.py",
    "01_modelo_descritivo_clustering.py",
    "02_modelo_descritivo_dbscan.py",
    "03_modelo_descritivo_pca.py",
    "04_modelo_descritivo_regras_associacao.py",
    "05_modelo_preditivo_classificacao.py",
    "06_modelo_preditivo_regressao.py",
    "07_modelo_preditivo_arvore_decisao.py",
    "08_modelo_preditivo_knn.py",
    "09_modelo_preditivo_serie_temporal.py",
]

env = {**os.environ, "MPLBACKEND": "Agg"}   # sem janelas: só guarda as imagens
for s in SCRIPTS:
    print(f"\n{'=' * 70}\n>>> {s}\n{'=' * 70}")
    r = subprocess.run([sys.executable, str(PASTA / s)], env=env)
    if r.returncode != 0:
        sys.exit(f"Erro em {s}. Verifique se instalou: pip install -r requirements.txt")
print("\nTudo concluído. Veja os resultados na pasta 'resultados'.")
