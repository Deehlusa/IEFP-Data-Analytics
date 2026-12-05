"""
00_gerar_dados.py
Gera clientes.csv, vendas_mensais.csv e cestos_compras.csv (dados SINTÉTICOS de uma loja online).
basta executá-lo uma vez.
"""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)

# Perfis "escondidos" que originam os dados
# (média, desvio-padrão) para cada variável
perfis = {
    "Campeões":   dict(n=200, rec=(15, 8),   freq=(24, 5), ticket=(85, 15), vis=(14, 3),  dev=(0.04, 0.02), cat=(5, 1), ant=(40, 12)),
    "Ocasionais": dict(n=350, rec=(60, 20),  freq=(6, 2),  ticket=(45, 12), vis=(5, 2),   dev=(0.08, 0.04), cat=(2, 1), ant=(18, 8)),
    "Em risco":   dict(n=250, rec=(150, 30), freq=(14, 4), ticket=(70, 15), vis=(3, 1.5), dev=(0.10, 0.05), cat=(4, 1), ant=(36, 10)),
    "Perdidos":   dict(n=200, rec=(320, 50), freq=(2, 1),  ticket=(35, 10), vis=(1, 0.8), dev=(0.15, 0.07), cat=(1, 0.5), ant=(30, 12)),
}

linhas = []
for p in perfis.values():
    n = p["n"]
    linhas.append(pd.DataFrame({
        "recencia_dias":    rng.normal(*p["rec"], n).clip(1, 365).round(),
        "frequencia":       rng.normal(*p["freq"], n).clip(1, None).round(),
        "ticket_medio":     rng.normal(*p["ticket"], n).clip(10, None).round(2),
        "visitas_site_mes": rng.normal(*p["vis"], n).clip(0, None).round(),
        "taxa_devolucao":   rng.normal(*p["dev"], n).clip(0, 0.5).round(3),
        "n_categorias":     rng.normal(*p["cat"], n).clip(1, 8).round(),
        "antiguidade_meses": rng.normal(*p["ant"], n).clip(1, 72).round(),
    }))

df = pd.concat(linhas, ignore_index=True).sample(frac=1, random_state=42).reset_index(drop=True)
df["valor_total"] = (df["frequencia"] * df["ticket_medio"]).round(2)
df.insert(0, "id_cliente", [f"C{i:04d}" for i in range(1, len(df) + 1)])

# ---- Variável-alvo 1 (classificação): abandono (churn) nos próximos 90 dias
z = (-1.0
     + 0.012 * (df["recencia_dias"] - 100)
     - 0.08 * (df["frequencia"] - 10)
     - 0.10 * (df["visitas_site_mes"] - 6)
     + 6.0 * (df["taxa_devolucao"] - 0.08))
prob = 1 / (1 + np.exp(-z))
df["abandonou"] = (rng.random(len(df)) < prob).astype(int)   # 1 = abandonou

# ---- Variável-alvo 2 (regressão): gasto nos próximos 90 dias (€)
gasto = df["ticket_medio"] * (df["frequencia"] / df["antiguidade_meses"] * 3 + 0.5) \
        + rng.normal(0, 15, len(df))
df["gasto_prox_90d"] = np.where(df["abandonou"] == 1, 0, gasto).clip(0, None).round(2)

destino = Path(__file__).parent / "clientes.csv"
df.to_csv(destino, index=False)
print(f"Ficheiro criado: {destino}  ({len(df)} clientes)")
print(f"Taxa de abandono: {df['abandonou'].mean():.1%}")
print(df.head())

# ---- Série temporal: vendas mensais (48 meses = 2022-2025)
# tendência crescente + sazonalidade anual (pico em novembro/dezembro) + ruído
meses = pd.date_range("2022-01-01", periods=48, freq="MS")
t_idx = np.arange(48)
sazonal = np.array([-8, -10, -4, 0, 3, 2, -3, -6, 2, 6, 22, 30])   # efeito de cada mês (%)
vendas = (20000 + 250 * t_idx) * (1 + sazonal[meses.month - 1] / 100) \
         + rng.normal(0, 800, 48)
vm = pd.DataFrame({"mes": meses.strftime("%Y-%m-%d"), "vendas": vendas.round(2)})
vm.to_csv(Path(__file__).parent / "vendas_mensais.csv", index=False)
print(f"Ficheiro criado: vendas_mensais.csv ({len(vm)} meses)")

# ---- Cestos de compras (para as regras de associação)
produtos = ["Pão", "Leite", "Manteiga", "Café", "Açúcar", "Cerveja", "Batatas fritas",
            "Fraldas", "Vinho", "Queijo", "Fruta", "Iogurte", "Ovos", "Arroz"]
p_base = dict(zip(produtos, [0.30, 0.35, 0.10, 0.20, 0.08, 0.15, 0.10,
                             0.06, 0.08, 0.12, 0.30, 0.15, 0.20, 0.20]))
# associações escondidas: (se compra A, probabilidade de acrescentar B)
ligacoes = [("Fraldas", "Cerveja", 0.40), ("Pão", "Manteiga", 0.60),
            ("Café", "Açúcar", 0.55), ("Cerveja", "Batatas fritas", 0.55),
            ("Vinho", "Queijo", 0.50), ("Fruta", "Iogurte", 0.35)]
cestos = []
for _ in range(2000):
    cesto = {p for p in produtos if rng.random() < p_base[p]}
    for a, b, prob in ligacoes:
        if a in cesto and rng.random() < prob:
            cesto.add(b)
    if not cesto:
        cesto = {"Leite"}
    cestos.append(";".join(sorted(cesto)))
cc = pd.DataFrame({"id_cesto": [f"T{i:05d}" for i in range(1, 2001)], "produtos": cestos})
cc.to_csv(Path(__file__).parent / "cestos_compras.csv", index=False, encoding="utf-8")
print(f"Ficheiro criado: cestos_compras.csv ({len(cc)} cestos)")
