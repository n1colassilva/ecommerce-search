"""
engine.py
---------
Motor de busca para o catálogo de produtos.

Responsabilidades:
    1. Construir um blob de busca ponderado por campo (field boosting)
    2. Calcular score de relevância via fuzzy matching (thefuzz)
    3. Aplicar critérios de conversão como desempate (estoque, preço)
    4. Retornar resultados ranqueados

Depende de:
    - search/text.py  — pré-processamento da query
    - thefuzz         — cálculo de similaridade

Dependências:
    pip install thefuzz
"""

from thefuzz import fuzz
from search.text import preprocess, clean

# ---------------------------------------------------------------------------
# Configuração de pesos por campo
#
# O nome do produto tem peso maior pois é o campo mais relevante para
# a intenção de compra. Marca e cor vêm em seguida. Categoria tem peso
# menor pois é um atributo de agrupamento, não de identidade do produto.
#
# Na prática, repetimos o valor do campo N vezes no blob de busca,
# simulando um boost manual sem precisar de um índice invertido.
# ---------------------------------------------------------------------------
FIELD_WEIGHTS: dict[str, int] = {
    "name": 4,  # nome do produto — peso máximo
    "brand": 3,  # marca — peso alto
    "color": 2,  # cor — peso médio
    "category": 1,  # categoria — peso baixo
}

# Score mínimo para um produto aparecer nos resultados (0–100)
RELEVANCE_THRESHOLD = 55


def _build_search_blob(product: dict) -> str:
    """
    Constrói uma string de busca ponderada para um produto,
    repetindo cada campo de acordo com seu peso em FIELD_WEIGHTS.

    Args:
        product: Produto no formato interno do loader.

    Returns:
        String com os campos concatenados e ponderados, em minúsculas
        e sem acentos, pronta para comparação fuzzy.

    Exemplo:
        Para FIELD_WEIGHTS = {name: 2, brand: 1, color: 1, category: 1}
        {"name": "iPhone 15", "brand": "Apple", "color": "Azul", "category": "Smartphone"}
        → "iphone 15 iphone 15 apple azul smartphone"
    """
    parts = []
    for field, weight in FIELD_WEIGHTS.items():
        value = clean(product.get(field, ""))
        parts.extend([value] * weight)
    return " ".join(parts)


def _conversion_score(product: dict) -> float:
    """
    Score secundário baseado em critérios de negócio para desempate.

    Produtos com mais estoque são priorizados (disponibilidade imediata).
    Produtos mais baratos dentro da mesma categoria têm leve vantagem
    (maior probabilidade de conversão).

    Args:
        product: Produto no formato interno do loader.

    Returns:
        Float entre 0 e 1 para uso como critério de desempate.
    """
    stock_score = min(product.get("stock", 0) / 100, 1.0)
    # Normaliza preço inversamente: mais barato = score maior
    # Assume preço máximo de R$15.000 como referência
    price_score = 1.0 - min(product.get("price", 0) / 15000, 1.0)
    return (stock_score * 0.7) + (price_score * 0.3)


def search(
    query: str, products: list[dict], threshold: int = RELEVANCE_THRESHOLD
) -> list[dict]:
    """
    Busca produtos no catálogo usando fuzzy matching com field boosting.

    Pipeline:
        1. Pré-processa a query (sinônimos, stopwords, limpeza)
        2. Para cada produto, calcula score de relevância textual
        3. Filtra produtos abaixo do threshold
        4. Ordena por relevância textual, usando conversão como desempate

    Args:
        query:     Query bruta digitada pelo usuário.
        products:  Lista de produtos no formato interno do loader.
        threshold: Score mínimo de relevância (0–100). Default: 55.

    Returns:
        Lista de dicts com chaves:
            - "product": o produto original
            - "score":   score de relevância textual (0–100)
            - "query":   query processada (útil para debug/demo)
        Ordenada por score decrescente.
    """
    processed_query = preprocess(query)

    if not processed_query:
        return []

    results = []
    for product in products:
        blob = _build_search_blob(product)

        # partial_ratio: encontra a melhor substring correspondente
        # token_sort_ratio: ignora ordem das palavras ("azul iphone" = "iphone azul")
        # Usamos a média dos dois para balancear precisão e flexibilidade
        score_partial = fuzz.partial_ratio(processed_query, blob)
        score_token = fuzz.token_sort_ratio(processed_query, blob)
        score = int((score_partial * 0.7) + (score_token * 0.3))

        if score >= threshold:
            results.append(
                {
                    "product": product,
                    "score": score,
                    "query": processed_query,
                }
            )

    # Ordena por score textual, desempata por conversão
    return sorted(
        results,
        key=lambda r: (r["score"], _conversion_score(r["product"])),
        reverse=True,
    )


def format_results(results: list[dict], max_results: int = 10) -> str:
    """
    Formata os resultados de busca para exibição no terminal.

    Args:
        results:     Lista retornada por search().
        max_results: Número máximo de resultados a exibir.

    Returns:
        String formatada para impressão.
    """
    if not results:
        return "  Nenhum produto encontrado."

    lines = []
    for i, r in enumerate(results[:max_results], start=1):
        p = r["product"]
        lines.append(
            f"  {i:>2}. [{r['score']:>3}%] {p['name']} — {p['color']}"
            f"  |  {p['brand']}  |  {p['category']}"
            f"  |  R$ {p['price']:,.2f}"
            f"  |  Estoque: {p['stock']}"
            f"  |  Fonte: {p['source'].upper()}"
        )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Teste rápido
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

    from data.loader import load_all

    products = load_all("data")

    test_queries = [
        "ifone azul",
        "celular samsung preto",
        "capinha transparente iphone 15",
        "relógio apple",
        "bateria externa",
        "sammsung galax s24",
        "fone bluetooth samsung",
        "tablet xiaomi",
    ]

    for query in test_queries:
        results = search(query, products)
        print(f"\nBusca: '{query}'")
        print(format_results(results, max_results=3))
