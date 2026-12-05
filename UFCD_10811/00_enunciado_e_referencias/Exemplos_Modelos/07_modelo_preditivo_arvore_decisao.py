"""
07_modelo_preditivo_arvore_decisao.py
MODELO PREDITIVO (classificação interpretável): ÁRVORE DE DECISÃO
para prever o abandono de clientes (abandonou = 1).

Porquê esta árvore? Ao contrário da Random Forest, conseguimos LER as regras
do modelo e explicá-las a um gestor ("se a recência > 120 dias e ... então ...").

Passos:
 1. Dividir treino/teste
 2. Mostrar o OVERFITTING: variar a profundidade (max_depth) da árvore
 3. Escolher uma profundidade adequada e desenhar a árvore
 4. Extrair as regras em texto
 5. Prever um cliente novo e explicar o caminho de decisão
"""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier, plot_tree, export_text
from sklearn.metrics import accuracy_score, classification_report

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
# 2. OVERFITTING: árvores cada vez mais profundas
# ----------------------------------------------------------------------
profundidades = range(1, 16)
acc_treino, acc_teste = [], []
for d in profundidades:
    arv = DecisionTreeClassifier(max_depth=d, random_state=42).fit(X_tr, y_tr)
    acc_treino.append(accuracy_score(y_tr, arv.predict(X_tr)))
    acc_teste.append(accuracy_score(y_te, arv.predict(X_te)))

plt.figure(figsize=(7, 4))
plt.plot(profundidades, acc_treino, "o-", label="Treino")
plt.plot(profundidades, acc_teste, "o-", label="Teste")
plt.xlabel("Profundidade máxima (max_depth)")
plt.ylabel("Exatidão (accuracy)")
plt.title("Overfitting: treino sobe, teste estagna ou desce")
plt.legend()
plt.tight_layout()
plt.savefig(RES / "09_arvore_overfitting.png", dpi=120)

melhor = profundidades[max(range(len(acc_teste)), key=lambda i: acc_teste[i])]
print("Profundidade | treino | teste")
for d, a, b in zip(profundidades, acc_treino, acc_teste):
    print(f"{d:>12} | {a:.3f}  | {b:.3f}")
print(f"\nMelhor profundidade no teste: {melhor}")

# ----------------------------------------------------------------------
# 3. ÁRVORE FINAL (simples = explicável)
# >>> ALUNOS: experimentem outros valores de PROFUNDIDADE
# ----------------------------------------------------------------------
PROFUNDIDADE = 3
arvore = DecisionTreeClassifier(
    max_depth=PROFUNDIDADE,
    min_samples_leaf=20,      # cada folha tem de ter pelo menos 20 clientes
    random_state=42,
).fit(X_tr, y_tr)

print(f"\nÁrvore final (max_depth={PROFUNDIDADE})")
print(classification_report(y_te, arvore.predict(X_te),
                            target_names=["Ficou", "Abandonou"]))

plt.figure(figsize=(16, 7))
plot_tree(arvore, feature_names=FEATURES, class_names=["Ficou", "Abandonou"],
          filled=True, rounded=True, fontsize=9)
plt.title("Árvore de decisão - abandono de clientes")
plt.tight_layout()
plt.savefig(RES / "10_arvore_decisao.png", dpi=120)

# ----------------------------------------------------------------------
# 4. REGRAS EM TEXTO
# ----------------------------------------------------------------------
print("=== REGRAS DA ÁRVORE ===")
print(export_text(arvore, feature_names=FEATURES))

imp = pd.Series(arvore.feature_importances_, index=FEATURES)
print("Importância das variáveis (só as usadas):")
print(imp[imp > 0].sort_values(ascending=False).round(3))

# ----------------------------------------------------------------------
# 5. CLIENTE NOVO + CAMINHO DE DECISÃO
# ----------------------------------------------------------------------
cliente = pd.DataFrame([dict(recencia_dias=170, frequencia=6, ticket_medio=55,
                             visitas_site_mes=2, taxa_devolucao=0.10,
                             n_categorias=2, antiguidade_meses=20)])
prob = arvore.predict_proba(cliente)[0, 1]
print(f"\nProbabilidade de abandono do cliente novo: {prob:.1%}")

caminho = arvore.decision_path(cliente).indices
folha = arvore.apply(cliente)[0]
print("Caminho de decisão:")
for no in caminho:
    if no == folha:
        continue
    var = FEATURES[arvore.tree_.feature[no]]
    limiar = arvore.tree_.threshold[no]
    valor = cliente.iloc[0][var]
    sinal = "<=" if valor <= limiar else ">"
    print(f"  {var} = {valor} {sinal} {limiar:.2f}")

plt.show()