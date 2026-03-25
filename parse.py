import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

# ========= Configurações =========
CSV_PATH = "vendas.csv"   # <- ajuste o caminho do seu CSV

COL_DATA = "data"
COL_PRODUTO = "produto"
COL_QTD = "quantidade vendida"
COL_PRECO = "preço"

# Se o seu formato de data for bem definido, você pode usar:
# ex.: "2024-03-25" -> DATE_FORMAT = "%Y-%m-%d"
DATE_FORMAT = None  # deixe None se quiser que o pandas inferira

# Se o preço vier como string com vírgula (ex: "12,50"), ajuste isto:
# Muitas vezes resolve automaticamente com pd.to_numeric + regex, mas deixo pronto.
# =================================


def load_and_prepare(csv_path: str) -> pd.DataFrame:
    # 1. Carregar dados CSV
    df = pd.read_csv(csv_path)

    # Padroniza nomes e remove espaços invisíveis (se houver)
    df.columns = [c.strip() for c in df.columns]

    # Converte tipos
    if DATE_FORMAT:
        df[COL_DATA] = pd.to_datetime(df[COL_DATA], format=DATE_FORMAT, errors="coerce")
    else:
        df[COL_DATA] = pd.to_datetime(df[COL_DATA], errors="coerce")

    # Força numérico para quantidade e preço
    df[COL_QTD] = pd.to_numeric(df[COL_QTD], errors="coerce").fillna(0)
    df[COL_PRECO] = pd.to_numeric(
        df[COL_PRECO].astype(str).str.replace(".", "", regex=False).str.replace(",", ".", regex=False),
        errors="coerce"
    ).fillna(0)

    # Receita por linha (quantidade * preço)
    df["receita"] = df[COL_QTD] * df[COL_PRECO]

    # Remove linhas inválidas de data (se existirem)
    df = df.dropna(subset=[COL_DATA]).copy()
    return df


def compute_summary(df: pd.DataFrame) -> dict:
    """
    Calcula as métricas pedidas (por mês e por produto) para uso tanto no console quanto no relatório.
    """
    tmp = df.copy()

    # 2. Calcular o total de vendas por mês
    tmp["ano_mes"] = tmp[COL_DATA].dt.to_period("M").dt.to_timestamp()
    vendas_mes = (
        tmp.groupby("ano_mes")
        .agg(
            total_quantidade=(COL_QTD, "sum"),
            total_receita=("receita", "sum"),
        )
        .reset_index()
        .sort_values("ano_mes")
    )

    # 3. Determinar o produto mais vendido (quantidade) e de maior receita
    por_produto = (
        tmp.groupby(COL_PRODUTO)
        .agg(
            quantidade_total=(COL_QTD, "sum"),
            receita_total=("receita", "sum"),
        )
        .reset_index()
    )

    produto_mais_vendido_qtd = por_produto.loc[por_produto["quantidade_total"].idxmax()]
    produto_maior_receita = por_produto.loc[por_produto["receita_total"].idxmax()]

    # Top 5 por receita para o passo 5 do enunciado
    top5 = por_produto.sort_values("receita_total", ascending=False).head(5)

    return {
        "vendas_mes": vendas_mes,
        "por_produto": por_produto,
        "produto_mais_vendido_qtd": produto_mais_vendido_qtd,
        "produto_maior_receita": produto_maior_receita,
        "top5": top5,
    }


def analytics_and_plots(df: pd.DataFrame, show_plots: bool = True) -> None:
    summary = compute_summary(df)
    vendas_mes = summary["vendas_mes"]
    por_produto = summary["por_produto"]
    produto_mais_vendido_qtd = summary["produto_mais_vendido_qtd"]
    produto_maior_receita = summary["produto_maior_receita"]
    top5 = summary["top5"]

    # Impressão dos resultados
    print("\n=== Total de vendas por mês ===")
    print(vendas_mes.to_string(index=False))

    print("\n=== Produto mais vendido (em quantidade) ===")
    print(f'{produto_mais_vendido_qtd[COL_PRODUTO]} | quantidade={produto_mais_vendido_qtd["quantidade_total"]}')

    print("\n=== Produto com maior receita ===")
    print(f'{produto_maior_receita[COL_PRODUTO]} | receita={produto_maior_receita["receita_total"]:.2f}')

    # 4. Gráfico de vendas por mês
    x = vendas_mes["ano_mes"].dt.strftime("%Y-%m")
    y = vendas_mes["total_receita"]

    plt.figure(figsize=(10, 5))
    plt.bar(x, y)
    plt.title("Vendas por Mês (Receita Total)")
    plt.xlabel("Mês")
    plt.ylabel("Receita (€)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig("vendas_por_mes.png", dpi=200)
    if show_plots:
        plt.show()
    plt.close()

    # 5. Gráfico dos 5 principais produtos por receita

    plt.figure(figsize=(10, 5))
    sns.barplot(data=top5, x=COL_PRODUTO, y="receita_total")
    plt.title("Top 5 Produtos (Receita)")
    plt.xlabel("Produto")
    plt.ylabel("Receita")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()
    plt.savefig("top5_produtos_receita.png", dpi=200)
    if show_plots:
        plt.show()
    plt.close()


if __name__ == "__main__":
    df = load_and_prepare(CSV_PATH)
    analytics_and_plots(df)