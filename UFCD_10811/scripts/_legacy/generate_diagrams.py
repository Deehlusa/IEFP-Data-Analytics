"""
UC10811 - Projeto de Análise de Dados
Geração do diagrama entidade-relação 2D em formato PNG e SVG para as 8 tabelas da base de dados.
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUTPUT_DIR = os.path.join(BASE_DIR, "entregaveis_fase1")
os.makedirs(OUTPUT_DIR, exist_ok=True)

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Segoe UI", "Helvetica"]


def draw_entity_box(ax, x, y, width, height, title, pks, fks, attrs, header_color="#1E3A8A", bg_color="#FFFFFF"):
    """Desenha uma tabela em caixa retangular com cabeçalho e lista de atributos."""
    # Sombra
    shadow = patches.FancyBboxPatch(
        (x + 0.15, y - 0.15), width, height,
        boxstyle="round,pad=0.08,rounding_size=0.15",
        facecolor="#E2E8F0", edgecolor="none", zorder=1
    )
    ax.add_patch(shadow)

    # Caixa principal
    box = patches.FancyBboxPatch(
        (x, y), width, height,
        boxstyle="round,pad=0.08,rounding_size=0.15",
        facecolor=bg_color, edgecolor="#94A3B8", linewidth=1.5, zorder=2
    )
    ax.add_patch(box)

    # Cabeçalho
    header_height = 0.85
    header_y = y + height - header_height
    header = patches.FancyBboxPatch(
        (x, header_y), width, header_height,
        boxstyle="round,pad=0.08,rounding_size=0.15",
        facecolor=header_color, edgecolor="#94A3B8", linewidth=1.2, zorder=3
    )
    ax.add_patch(header)

    header_rect = patches.Rectangle(
        (x, header_y), width, header_height * 0.5,
        facecolor=header_color, edgecolor=header_color, zorder=3
    )
    ax.add_patch(header_rect)

    # Nome da tabela
    ax.text(
        x + width / 2, header_y + header_height / 2, title,
        color="#FFFFFF", fontsize=11, fontweight="bold",
        ha="center", va="center", zorder=4
    )

    # Linha separadora
    ax.plot([x, x + width], [header_y, header_y], color="#64748B", linewidth=1.2, zorder=4)

    # Campos
    line_y = header_y - 0.38
    spacing = 0.36

    # Chaves primárias
    for pk in pks:
        ax.text(x + 0.25, line_y, "PK", color="#D97706", fontsize=8.5, fontweight="bold", zorder=4)
        ax.text(x + 0.95, line_y, pk, color="#0F172A", fontsize=9, fontweight="bold", zorder=4)
        line_y -= spacing

    # Chaves estrangeiras
    for fk in fks:
        ax.text(x + 0.25, line_y, "FK", color="#2563EB", fontsize=8.5, fontweight="bold", zorder=4)
        ax.text(x + 0.95, line_y, fk, color="#1E293B", fontsize=9, fontstyle="italic", zorder=4)
        line_y -= spacing

    # Outros atributos
    for attr in attrs:
        ax.text(x + 0.95, line_y, attr, color="#475569", fontsize=8.5, zorder=4)
        line_y -= spacing


def generate_er_diagram():
    """Gera o diagrama relacional 2D com as 8 tabelas do sistema."""
    fig, ax = plt.subplots(figsize=(24, 15), dpi=300)
    ax.set_facecolor("#F8FAFC")
    fig.patch.set_facecolor("#F8FAFC")

    # Título do Diagrama
    plt.suptitle(
        "MODELO DE DADOS RELACIONAL",
        fontsize=20, fontweight="bold", color="#0F172A", y=0.97
    )
    plt.title(
        "UC10811 – Projeto de Análise de Dados | Comércio Eletrónico em Portugal | 8 Tabelas",
        fontsize=12, color="#475569", pad=12
    )

    # 1. customers (topo esquerdo)
    draw_entity_box(
        ax, x=1.5, y=10.0, width=5.0, height=3.2,
        title="customers",
        pks=["customer_id"],
        fks=[],
        attrs=["customer_unique_id", "customer_zip_code_prefix", "customer_city", "customer_state"],
        header_color="#1E3A8A"
    )

    # 2. orders (centro esquerdo)
    draw_entity_box(
        ax, x=9.5, y=9.0, width=5.6, height=4.5,
        title="orders",
        pks=["order_id"],
        fks=["customer_id"],
        attrs=[
            "order_status", "order_purchase_timestamp",
            "order_approved_at", "order_delivered_carrier_date",
            "order_delivered_customer_date", "order_estimated_delivery_date"
        ],
        header_color="#0D9488"
    )

    # 3. order_payments (baixo esquerdo)
    draw_entity_box(
        ax, x=9.5, y=3.2, width=5.6, height=3.5,
        title="order_payments",
        pks=["(order_id, payment_sequential)"],
        fks=["order_id"],
        attrs=["payment_type", "payment_installments", "payment_value (€)"],
        header_color="#4F46E5"
    )

    # 4. order_reviews (topo central)
    draw_entity_box(
        ax, x=9.5, y=15.0, width=5.6, height=3.8,
        title="order_reviews",
        pks=["review_id"],
        fks=["order_id"],
        attrs=[
            "review_score (1-5)", "review_comment_title",
            "review_comment_message", "review_creation_date",
            "review_answer_timestamp"
        ],
        header_color="#D97706"
    )

    # 5. order_items (centro direito)
    draw_entity_box(
        ax, x=18.0, y=8.8, width=5.4, height=4.6,
        title="order_items",
        pks=["(order_id, order_item_id)"],
        fks=["order_id", "product_id", "seller_id"],
        attrs=["shipping_limit_date", "price (€)", "freight_value (€)"],
        header_color="#0D9488"
    )

    # 6. sellers (baixo direito)
    draw_entity_box(
        ax, x=18.0, y=2.8, width=5.4, height=3.4,
        title="sellers",
        pks=["seller_id"],
        fks=[],
        attrs=["seller_zip_code_prefix", "seller_city", "seller_state"],
        header_color="#7C3AED"
    )

    # 7. products (topo direito)
    draw_entity_box(
        ax, x=18.0, y=15.0, width=5.4, height=3.3,
        title="products",
        pks=["product_id"],
        fks=["product_category_name"],
        attrs=["product_weight_g"],
        header_color="#0284C7"
    )

    # 8. product_category_name_translation (extremo direito)
    draw_entity_box(
        ax, x=25.5, y=15.0, width=5.8, height=2.6,
        title="product_category_translation",
        pks=["product_category_name"],
        fks=[],
        attrs=["product_category_name_english"],
        header_color="#64748B"
    )

    # Ligações e Cardinalidades
    def connect_line(p1, p2, text_from, text_to, color="#334155", rad=0.0):
        con = patches.ConnectionPatch(
            xyA=p1, xyB=p2, coordsA="data", coordsB="data",
            arrowstyle="-", color=color, linewidth=2.0,
            connectionstyle=f"arc3,rad={rad}", zorder=10
        )
        ax.add_patch(con)

        ax.text(p1[0], p1[1], text_from, color="#DC2626", fontsize=10, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", facecolor="#FFFFFF", edgecolor="#CBD5E0", alpha=0.9),
                ha="center", va="center", zorder=15)
        ax.text(p2[0], p2[1], text_to, color="#DC2626", fontsize=10, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", facecolor="#FFFFFF", edgecolor="#CBD5E0", alpha=0.9),
                ha="center", va="center", zorder=15)

    # customers (1) -> orders (N)
    connect_line((6.5, 11.6), (9.5, 11.6), "1", "N")

    # orders (1) -> order_items (N)
    connect_line((15.1, 11.2), (18.0, 11.2), "1", "N")

    # orders (1) -> order_payments (N)
    connect_line((12.3, 9.0), (12.3, 6.7), "1", "N")

    # orders (1) -> order_reviews (N)
    connect_line((12.3, 13.5), (12.3, 15.0), "1", "N")

    # products (1) -> order_items (N)
    connect_line((20.7, 15.0), (20.7, 13.4), "1", "N")

    # sellers (1) -> order_items (N)
    connect_line((20.7, 6.2), (20.7, 8.8), "1", "N")

    # product_category_name_translation (1) -> products (N)
    connect_line((25.5, 16.3), (23.4, 16.3), "1", "N")

    # Legenda
    legend_text = (
        "LEGENDA:\n"
        "• PK: Chave Primária\n"
        "• FK: Chave Estrangeira\n"
        "• 1 : N: Relação 1 para N"
    )
    ax.text(
        1.5, 3.5, legend_text,
        fontsize=10, color="#1E293B",
        bbox=dict(boxstyle="round,pad=0.8", facecolor="#F1F5F9", edgecolor="#94A3B8", linewidth=1.5),
        zorder=20
    )

    ax.set_xlim(0, 32.5)
    ax.set_ylim(1.5, 20.0)
    ax.axis("off")

    png_path = os.path.join(OUTPUT_DIR, "01_diagrama_er_relacional.png")
    svg_path = os.path.join(OUTPUT_DIR, "01_diagrama_er_relacional.svg")
    plt.savefig(png_path, bbox_inches="tight", dpi=300)
    plt.savefig(svg_path, bbox_inches="tight")
    plt.close()
    print(f"Diagramas guardados em: {png_path} e {svg_path}")


if __name__ == "__main__":
    generate_er_diagram()
