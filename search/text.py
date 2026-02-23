"""
text.py
-------
Processamento de texto para buscas em PT-BR.

Responsabilidades:
    1. Limpeza da query (minúsculas, acentos via unidecode, pontuação)
    2. Remoção de stopwords (via NLTK PT-BR + extras de e-commerce)
    3. Expansão de sinônimos (equivalentes e de inclusão)

Cada etapa é uma função pura e independente — sem efeitos colaterais,
fácil de testar e de entender individualmente.

Dependências:
    pip install nltk unidecode
    python -c "import nltk; nltk.download('stopwords')"
"""

import re
from unidecode import unidecode
from nltk.corpus import stopwords

# ---------------------------------------------------------------------------
# 1. Stopwords PT-BR
#    Base do NLTK complementada com termos comuns em queries de e-commerce.
# ---------------------------------------------------------------------------
_base_stopwords = set(stopwords.words("portuguese"))
_ecommerce_extra = {
    "quero",
    "preciso",
    "busco",
    "procuro",
    "comprar",
    "ver",
    "novo",
    "nova",
    "bom",
    "boa",
    "melhor",
    "barato",
    "barata",
}
STOPWORDS: frozenset[str] = frozenset(_base_stopwords | _ecommerce_extra)

# ---------------------------------------------------------------------------
# 2. Sinônimos PT-BR
#
#    Dois tipos de relação:
#    - Equivalentes:  celular = smartphone (um substitui o outro)
#    - De inclusão:   iphone ⊂ smartphone (iphone é um tipo de smartphone,
#                     mas numa busca por "iphone" queremos iphones — então
#                     mapeamos o erro/gíria para o termo canônico da marca)
#
#    O dicionário mapeia variações informais/com erro para o termo
#    canônico usado nos dados do catálogo.
#
#    Nota: as chaves já devem estar sem acento (pós-unidecode).
# ---------------------------------------------------------------------------
SYNONYMS: dict[str, str] = {
    # Erros de digitação e apelidos de marca
    "ifone": "iphone",
    "sammsung": "samsung",
    "samsumg": "samsung",
    "galax": "galaxy",
    "xiomi": "xiaomi",
    "xaiomi": "xiaomi",
    "moto": "motorola",
    # Equivalentes: termos populares → termo canônico do catálogo
    "celular": "smartphone",
    "telefone": "smartphone",
    "movel": "smartphone",
    "aparelho": "smartphone",
    "fone": "fone de ouvido",
    "headphone": "fone de ouvido",
    "earphone": "fone de ouvido",
    "headset": "fone de ouvido",
    "tws": "fone de ouvido bluetooth",
    "tablete": "tablet",
    "relogio": "smartwatch",
    "smartband": "smartwatch",
    "pulseira": "smartwatch",
    "capa": "capa protetora",
    "capinha": "capa protetora",
    "case": "capa protetora",
    "fonte": "carregador",
    "adaptador": "carregador",
    "pelicula": "pelicula de vidro",
    "pelicular": "pelicula de vidro",
    "bateria externa": "powerbank",
    "pencil": "caneta apple pencil",
    # Regionalismos e gírias BR
    "zap": "smartphone",
    "insta": "smartphone",
}


def clean(text: str) -> str:
    """
    Limpeza básica de uma query:
        - Converte para minúsculas
        - Remove acentos via unidecode (ex: "Titânio" → "Titanio")
        - Remove pontuação e caracteres especiais
        - Normaliza espaços

    Args:
        text: Query bruta do usuário.

    Returns:
        Query limpa e normalizada.

    Exemplo:
        "iPhone 15?? Pro-Max!!" → "iphone 15 pro max"
    """
    text = text.lower()
    text = unidecode(text)
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def remove_stopwords(tokens: list[str]) -> list[str]:
    """
    Remove stopwords de uma lista de tokens.

    Args:
        tokens: Lista de palavras já limpas (minúsculas, sem acento).

    Returns:
        Lista de tokens sem stopwords.

    Exemplo:
        ["capa", "para", "iphone"] → ["capa", "iphone"]
    """
    return [t for t in tokens if t not in STOPWORDS]


def apply_synonyms(tokens: list[str]) -> list[str]:
    """
    Substitui tokens por seus sinônimos canônicos.

    Tenta primeiro combinações de dois tokens (bigramas) para capturar
    sinônimos compostos como "bateria externa" → "powerbank".
    Depois aplica substituições de token único.

    Args:
        tokens: Lista de tokens sem stopwords.

    Returns:
        Lista de tokens com sinônimos aplicados.

    Exemplo:
        ["ifone", "azul"]        → ["iphone", "azul"]
        ["bateria", "externa"]   → ["powerbank"]
    """
    result = []
    i = 0
    while i < len(tokens):
        if i + 1 < len(tokens):
            bigram = f"{tokens[i]} {tokens[i + 1]}"
            if bigram in SYNONYMS:
                result.extend(SYNONYMS[bigram].split())
                i += 2
                continue
        token = tokens[i]
        result.extend(SYNONYMS.get(token, token).split())
        i += 1
    return result


def preprocess(query: str) -> str:
    """
    Pipeline completo de pré-processamento de uma query de busca.

    Etapas:
        1. Limpeza (minúsculas, sem acentos, sem pontuação)
        2. Tokenização
        3. Remoção de stopwords
        4. Expansão de sinônimos

    Args:
        query: Query bruta digitada pelo usuário.

    Returns:
        Query processada, pronta para o motor de busca.

    Exemplos:
        "Ifone azul"           → "iphone azul"
        "celular da samsung"   → "smartphone samsung"
        "capinha p/ iPhone"    → "capa protetora iphone"
        "bateria externa"      → "powerbank"
    """
    cleaned = clean(query)
    tokens = cleaned.split()
    tokens = remove_stopwords(tokens)
    tokens = apply_synonyms(tokens)
    return " ".join(tokens)


# ---------------------------------------------------------------------------
# Teste rápido
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    test_cases = [
        "Ifone azul",
        "celular da samsung",
        "capinha p/ iPhone 15",
        "bateria externa preta",
        "relógio Apple",
        "sammsung galax s24",
        "fone bluetooth",
        "quero comprar um tablet",
        "pelicula para xiomi",
    ]

    print(f"{'Query original':<35} → {'Query processada'}")
    print("-" * 65)
    for query in test_cases:
        print(f"{query:<35} → {preprocess(query)}")
