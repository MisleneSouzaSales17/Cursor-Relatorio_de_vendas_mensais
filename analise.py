"""
Wrapper para executar a análise.

Mantemos toda a lógica em `parse.py` e chamamos aqui para facilitar
rodar o script com `python analise.py`.
"""

import parse


def main() -> None:
    df = parse.load_and_prepare(parse.CSV_PATH)
    parse.analytics_and_plots(df)


if __name__ == "__main__":
    main()
