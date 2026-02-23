"""
demo.py
-------
Demo interativa do motor de busca de e-commerce PT-BR.

Modos de execução:
    1. Casos de teste automáticos — demonstra cada funcionalidade do sistema
    2. Busca interativa — o usuário digita queries livremente

Uso:
    python demo.py           # roda os casos de teste e entra no modo interativo
    python demo.py --testes  # roda apenas os casos de teste
    python demo.py --busca   # entra direto no modo interativo
"""

import sys
import argparse
from pathlib import Path

# Garante que o diretório raiz do projeto está no path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from data.loader import load_all
from search.engine import search, format_results
from search.text import preprocess

# ---------------------------------------------------------------------------
# Casos de teste predefinidos
# Cada caso demonstra uma funcionalidade específica do sistema.
# ---------------------------------------------------------------------------
TEST_CASES = [
    {
        "label": "Erro de digitação (typo)",
        "query": "ifone azul",
        "description": "Usuário digitou 'ifone' — sistema corrige para 'iphone'",
    },
    {
        "label": "Sinônimo equivalente",
        "query": "celular samsung preto",
        "description": "'celular' é mapeado para 'smartphone'",
    },
    {
        "label": "Sinônimo de inclusão",
        "query": "capinha transparente",
        "description": "'capinha' é mapeado para 'capa protetora'",
    },
    {
        "label": "Sinônimo composto",
        "query": "bateria externa preta",
        "description": "'bateria externa' (bigrama) é mapeado para 'powerbank'",
    },
    {
        "label": "Stopwords removidas",
        "query": "quero comprar um relógio da apple",
        "description": "Verbos e artigos são removidos antes da busca",
    },
    {
        "label": "Erro de digitação de marca",
        "query": "sammsung galax s24",
        "description": "Dois erros na mesma query — marca e modelo corrigidos",
    },
    {
        "label": "Busca por categoria",
        "query": "tablet azul",
        "description": "Busca por categoria com atributo de cor",
    },
    {
        "label": "Busca exata do enunciado",
        "query": "iphone azul",
        "description": "Caso do enunciado — deve priorizar o produto exato",
    },
    {
        "label": "Regionalismo BR",
        "query": "capinha pro zap",
        "description": "'zap' é gíria para WhatsApp — mapeado para smartphone",
    },
    {
        "label": "Query sem resultado esperado",
        "query": "geladeira samsung",
        "description": "Produto fora do catálogo — sistema deve retornar vazio",
    },
]

# ---------------------------------------------------------------------------
# Helpers de formatação
# ---------------------------------------------------------------------------
SEPARATOR = "─" * 72
SEPARATOR_THIN = "·" * 72


def _print_header() -> None:
    print()
    print("╔" + "═" * 70 + "╗")
    print("║" + " E-COMMERCE SEARCH DEMO — PT-BR ".center(70) + "║")
    print(
        "║"
        + " Fuzzy Matching · Sinônimos · Stopwords · Field Boosting ".center(70)
        + "║"
    )
    print("╚" + "═" * 70 + "╝")
    print()


def _print_test_result(case: dict, results: list[dict], processed: str) -> None:
    print(SEPARATOR)
    print(f"  {case['label']}")
    print(f'  Query original : "{case["query"]}"')
    print(f'  Query processada: "{processed}"')
    print(f"  {case['description']}")
    print(SEPARATOR_THIN)
    print(format_results(results, max_results=3))
    print()


# ---------------------------------------------------------------------------
# Modos de execução
# ---------------------------------------------------------------------------


def run_tests(products: list[dict]) -> None:
    """Executa todos os casos de teste predefinidos."""
    print(f"\n{'─' * 72}")
    print(f"  CASOS DE TESTE AUTOMÁTICOS ({len(TEST_CASES)} casos)")
    print(f"{'─' * 72}")

    for case in TEST_CASES:
        results = search(case["query"], products)
        processed = preprocess(case["query"])
        _print_test_result(case, results, processed)


def run_interactive(products: list[dict]) -> None:
    """Loop de busca interativa."""
    print(f"\n{'─' * 72}")
    print("  MODO INTERATIVO")
    print("  Digite sua busca ou 'sair' para encerrar.")
    print(f"{'─' * 72}\n")

    while True:
        try:
            query = input("  Busca: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n  Encerrando.")
            break

        if not query:
            continue

        if query.lower() in ("sair", "exit", "quit"):
            print("  Encerrando.")
            break

        processed = preprocess(query)
        results = search(query, products)

        print(f'  Query processada: "{processed}"')
        print(SEPARATOR_THIN)
        print(format_results(results, max_results=len(results)))
        print()


# ---------------------------------------------------------------------------
# Ponto de entrada
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Demo do motor de busca e-commerce PT-BR"
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--testes", action="store_true", help="Roda apenas os casos de teste"
    )
    group.add_argument(
        "--busca", action="store_true", help="Entra direto no modo interativo"
    )
    args = parser.parse_args()

    _print_header()

    print("  Carregando produtos...")
    products = load_all("data")
    print(
        f"  {len(products)} produtos carregados ({sum(1 for p in products if p['source'] == 'json')} JSON"
        f" + {sum(1 for p in products if p['source'] == 'xml')} XML)\n"
    )

    if args.testes:
        run_tests(products)
    elif args.busca:
        run_interactive(products)
    else:
        run_tests(products)
        run_interactive(products)


if __name__ == "__main__":
    main()
