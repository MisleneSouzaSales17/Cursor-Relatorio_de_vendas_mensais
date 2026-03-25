import base64
import html
from pathlib import Path

import matplotlib

# Evita abrir janelas ao gerar o relatório (especialmente quando rodar via terminal).
matplotlib.use("Agg")

import parse


def _img_to_data_uri(png_path: Path) -> str:
    data = png_path.read_bytes()
    b64 = base64.b64encode(data).decode("ascii")
    return f"data:image/png;base64,{b64}"


def main() -> None:
    csv_path = parse.CSV_PATH
    df = parse.load_and_prepare(csv_path)

    # Gera as imagens para embutir no HTML
    parse.analytics_and_plots(df, show_plots=False)

    summary = parse.compute_summary(df)

    vendas_mes = summary["vendas_mes"]
    produto_mais_vendido_qtd = summary["produto_mais_vendido_qtd"]
    produto_maior_receita = summary["produto_maior_receita"]
    top5 = summary["top5"]

    # Arquivos de imagem
    vendas_por_mes_png = Path("vendas_por_mes.png")
    top5_png = Path("top5_produtos_receita.png")

    # Texto
    report_txt = []
    report_txt.append("RELATORIO DE VENDAS\n")

    report_txt.append("1) Total de vendas por mês\n")
    report_txt.append(vendas_mes.to_string(index=False))
    report_txt.append("\n")

    report_txt.append("2) Produto mais vendido (quantidade total)\n")
    report_txt.append(
        f'- {produto_mais_vendido_qtd[parse.COL_PRODUTO]} | '
        f'quantidade={produto_mais_vendido_qtd["quantidade_total"]}'
    )
    report_txt.append("\n")

    report_txt.append("3) Produto com maior receita (quantidade * preço)\n")
    report_txt.append(
        f'- {produto_maior_receita[parse.COL_PRODUTO]} | '
        f'receita={produto_maior_receita["receita_total"]:.2f}'
    )
    report_txt.append("\n")

    report_txt.append("4) Top 5 produtos por receita\n")
    report_txt.append(top5.to_string(index=False))
    report_txt.append("\n")

    Path("report.txt").write_text("\n".join(report_txt), encoding="utf-8")

    # HTML
    uri_vendas_por_mes = _img_to_data_uri(vendas_por_mes_png)
    uri_top5 = _img_to_data_uri(top5_png)

    vendas_mes_html = html.escape(vendas_mes.to_string(index=False))
    top5_html = html.escape(top5.to_string(index=False))

    produto_qtd_name = html.escape(str(produto_mais_vendido_qtd[parse.COL_PRODUTO]))
    produto_receita_name = html.escape(str(produto_maior_receita[parse.COL_PRODUTO]))

    report_html = f"""<!doctype html>
<html lang="pt-br">
<head>
  <meta charset="utf-8" />
  <title>Relatório de Vendas</title>
  <style>
    body {{ font-family: Arial, sans-serif; margin: 24px; color: #111; }}
    h1 {{ margin-bottom: 6px; }}
    h2 {{ margin-top: 22px; }}
    pre {{ background: #f6f6f6; padding: 12px; overflow-x: auto; border-radius: 6px; }}
    .img {{ margin: 14px 0; }}
    img {{ max-width: 100%; height: auto; border: 1px solid #ddd; padding: 6px; border-radius: 6px; background: #fff; }}
  </style>
</head>
<body>
  <h1>Relatório de Vendas</h1>

  <h2>1) Total de vendas por mês</h2>
  <pre>{vendas_mes_html}</pre>
  <div class="img">
    <img src="{uri_vendas_por_mes}" alt="Vendas por mês" />
  </div>

  <h2>2) Produto mais vendido (quantidade total)</h2>
  <p><strong>{produto_qtd_name}</strong> | quantidade={produto_mais_vendido_qtd["quantidade_total"]}</p>

  <h2>3) Produto com maior receita</h2>
  <p><strong>{produto_receita_name}</strong> | receita={produto_maior_receita["receita_total"]:.2f}</p>

  <h2>4) Top 5 produtos por receita</h2>
  <pre>{top5_html}</pre>
  <div class="img">
    <img src="{uri_top5}" alt="Top 5 por receita" />
  </div>
</body>
</html>"""

    Path("report.html").write_text(report_html, encoding="utf-8")
    print("Gerado: report.txt e report.html (com imagens embutidas).")


if __name__ == "__main__":
    main()

