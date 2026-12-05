"""
08_modelo_preditivo_knn.py
MODELO PREDITIVO (classificação): K-NEAREST NEIGHBORS (K vizinhos mais próximos)
para prever o abandono de clientes.

Ideia: "diz-me com quem andas e dir-te-ei quem és". Para classificar um cliente
novo, procuramos os K clientes mais PARECIDOS no passado e vemos o que fizeram
(a maioria decide).

Passos:
 1. Dividir treino/teste
 2. Mostrar porque é OBRIGATÓRIO padronizar (KNN usa distâncias)
 3. Escolher K com validação cruzada
 4. Avaliar no teste
 5. Prever um cliente novo e ver QUEM são os seus vizinhos
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import classification_report, accuracy_score

PASTA = Path(__file__).parent

# Se faltar algum ficheiro de dados, gera-os automaticamente
if not all((PASTA / f).exists() for f in ("clientes.csv", "vendas_mensais.csv", "cestos_compras.csv")):
    import subprocess, sys
    subprocess.run([sys.executable, str(PASTA / "00_gerar_dados.py")], check=True)
RES = PASTA / "resultados"
RES.mkdir(exist_ok=True)
df = pd.read_csv(PASTA / "clientes.csv")

FEATURES = ["recencia_dias", "frequencia", "ticket_medio", "visitas_site_mes",
            "taxa_devolucao", "n_categorias", "antiguidade_meses"]
X, y = df[FEATURES], df["abandonou"]
X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.25, random_state=42, stratify=y)

# ----------------------------------------------------------------------
# 2. COM vs SEM padronização
# ----------------------------------------------------------------------
sem = KNeighborsClassifier(n_neighbors=7).fit(X_tr, y_tr)
com = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=7)).fit(X_tr, y_tr)
print("Exatidão no teste (K=7):")
print(f"  SEM padronização: {accuracy_score(y_te, sem.predict(X_te)):.3f}")
print(f"  COM padronização: {accuracy_score(y_te, com.predict(X_te)):.3f}")
print("  (sem padronizar, variáveis com valores grandes, como 'recencia_dias' e\n"
      "   'ticket_medio', dominam a distância. Aqui a diferença é pequena, mas pode\n"
      "   ser enorme noutros dados: padronizar é SEMPRE boa prática no KNN.)\n")

# ----------------------------------------------------------------------
# 3. ESCOLHER K (validação cruzada 5x só nos dados de treino)
# ----------------------------------------------------------------------
ks = range(1, 41)
scores = []
for k in ks:
    modelo = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=k))
    scores.append(cross_val_score(modelo, X_tr, y_tr, cv=5, scoring="accuracy").mean())

melhor_k = list(ks)[scores.index(max(scores))]
plt.figure(figsize=(7, 4))
plt.plot(ks, scores, "o-")
plt.axvline(melhor_k, color="red", linestyle="--", label=f"melhor K = {melhor_k}")
plt.xlabel("K (nº de vizinhos)")
plt.ylabel("Exatidão (validação cruzada)")
plt.title("Escolha do K")
plt.legend()
plt.tight_layout()
plt.savefig(RES / "11_knn_escolha_k.png", dpi=120)
print(f"K=1 -> {scores[0]:.3f} (decora o ruído: overfitting) | "
      f"melhor K={melhor_k} -> {max(scores):.3f}")

# ----------------------------------------------------------------------
# 4. AVALIAÇÃO FINAL
# ----------------------------------------------------------------------
knn = make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=melhor_k)).fit(X_tr, y_tr)
print(f"\nKNN com K={melhor_k} (teste):")
print(classification_report(y_te, knn.predict(X_te), target_names=["Ficou", "Abandonou"]))

# ----------------------------------------------------------------------
# 5. CLIENTE NOVO: QUEM SÃO OS VIZINHOS?
# ----------------------------------------------------------------------
novo = pd.DataFrame([dict(recencia_dias=170, frequencia=6, ticket_medio=55,
                          visitas_site_mes=2, taxa_devolucao=0.10,
                          n_categorias=2, antiguidade_meses=20)])
print(f"Probabilidade de abandono do cliente novo: {knn.predict_proba(novo)[0, 1]:.1%}")

escala = knn[0]
vizinhos = knn[-1].kneighbors(escala.transform(novo), n_neighbors=5, return_distance=True)
dist, idx = vizinhos
viz = df.iloc[X_tr.index[idx[0]]][["id_cliente", "recencia_dias", "frequencia",
                                  "visitas_site_mes", "abandonou"]].copy()
viz["distancia"] = dist[0].round(2)
print("\nOs 5 clientes mais parecidos no passado:")
print(viz.to_string(index=False))

plt.show()
