"""
04_modelo_descritivo_regras_associacao.py
MODELO DESCRITIVO: REGRAS DE ASSOCIAÇÃO (análise do cesto de compras)

Pergunta: "Que produtos costumam ser comprados JUNTOS?"
Uma regra  A -> B  lê-se: "quem compra A tende a comprar também B".

Métricas:
  SUPORTE    = % de cestos que contêm A e B
  CONFIANÇA  = % dos cestos com A que também têm B   P(B | A)
  LIFT       = confiança / % de cestos com B
               lift > 1: A e B aparecem juntos MAIS do que por acaso (associação real)
               lift = 1: independentes | lift < 1: aparecem menos juntos

(Implementação "à mão" com pandas, para os alunos perceberem as contas.
 Em projetos reais usa-se a biblioteca mlxtend com o algoritmo Apriori.)
"""
from itertools import permutations
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

PASTA = Path(__file__).parent

# Se faltar algum ficheiro de dados, gera-os automaticamente
if not all((PASTA / f).exists() for f in ("clientes.csv", "vendas_mensais.csv", "cestos_compras.csv")):
    import subprocess, sys
    subprocess.run([sys.executable, str(PASTA / "00_gerar_dados.py")], check=True)
RES = PASTA / "resultados"
RES.mkdir(exist_ok=True)

# >>> ALUNOS: experimentem alterar estes limiares
MIN_SUPORTE = 0.02
MIN_CONFIANCA = 0.30
MIN_LIFT = 1.2

# ----------------------------------------------------------------------
# 1. DADOS: um cesto por linha, produtos separados por ';'
# ----------------------------------------------------------------------
df = pd.read_csv(PASTA / "cestos_compras.csv")
cestos = df["produtos"].str.split(";")
print(f"{len(df)} cestos | tamanho médio do cesto: {cestos.str.len().mean():.1f} produtos")

# Tabela True/False: cada coluna é um produto
tabela = pd.DataFrame([{p: True for p in c} for c in cestos]).fillna(False).astype(bool)
suporte_item = tabela.mean().sort_values(ascending=False)
print("\n=== PRODUTOS MAIS COMPRADOS (suporte) ===")
print((suporte_item * 100).map("{:.1f} %".format).to_string())

# ----------------------------------------------------------------------
# 2. CALCULAR REGRAS A -> B
# ----------------------------------------------------------------------
regras = []
for a, b in permutations(tabela.columns, 2):
    sup_ab = (tabela[a] & tabela[b]).mean()
    if sup_ab < MIN_SUPORTE:
        continue
    conf = sup_ab / suporte_item[a]
    lift = conf / suporte_item[b]
    regras.append(dict(se_compra=a, entao_compra=b, suporte=sup_ab,
                       confianca=conf, lift=lift))

regras = pd.DataFrame(regras)
fortes = (regras[(regras["confianca"] >= MIN_CONFIANCA) & (regras["lift"] >= MIN_LIFT)]
          .sort_values("lift", ascending=False).reset_index(drop=True))

print(f"\n{len(regras)} regras com suporte >= {MIN_SUPORTE:.0%}; "
      f"{len(fortes)} regras FORTES (confiança >= {MIN_CONFIANCA:.0%} e lift >= {MIN_LIFT})")
print("\n=== REGRAS FORTES (ordenadas por lift) ===")
print(fortes.round(3).to_string())

# ----------------------------------------------------------------------
# 3. GRÁFICOS
# ----------------------------------------------------------------------
top = fortes.head(10).iloc[::-1]
rotulos = top["se_compra"] + "  →  " + top["entao_compra"]
plt.figure(figsize=(9, 5))
plt.barh(rotulos, top["lift"], color="teal")
plt.axvline(1, color="red", linestyle="--", label="lift = 1 (acaso)")
plt.xlabel("Lift")
plt.title("Top regras de associação")
plt.legend()
plt.tight_layout()
plt.savefig(RES / "19_regras_top_lift.png", dpi=120)

plt.figure(figsize=(7, 5))
sc = plt.scatter(regras["suporte"], regras["confianca"], c=regras["lift"],
                 cmap="viridis", s=60)
plt.colorbar(sc, label="Lift")
plt.xlabel("Suporte"); plt.ylabel("Confiança")
plt.title("Todas as regras: suporte vs confiança (cor = lift)")
plt.tight_layout()
plt.savefig(RES / "20_regras_dispersao.png", dpi=120)

# ----------------------------------------------------------------------
# 4. TRADUZIR PARA AÇÕES DE NEGÓCIO
# ----------------------------------------------------------------------
print("\n=== SUGESTÕES DE AÇÃO (cross-selling) ===")
for _, r in fortes.head(5).iterrows():
    print(f"- {r['confianca']:.0%} dos clientes que levam {r['se_compra']} levam também "
          f"{r['entao_compra']} (lift {r['lift']:.1f}) -> colocar os dois produtos juntos "
          f"na loja/site ou fazer promoção combinada.")

fortes.round(4).to_csv(RES / "regras_associacao.csv", index=False, encoding="utf-8-sig")
plt.show()
