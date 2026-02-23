"""
generate.py
-----------
Gera os arquivos products.json e products.xml de forma programática
a partir de templates de produtos reais do mercado brasileiro.

Execute este script para (re)gerar os dados:
    python data/generate.py

Os arquivos gerados serão salvos em data/products.json e data/products.xml.
"""

import json
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.dom import minidom

# ---------------------------------------------------------------------------
# Templates: (nome, marca, categoria, cores disponíveis, preço base)
# ---------------------------------------------------------------------------
TEMPLATES = [
    # Smartphones Apple
    (
        "iPhone 15 Pro Max",
        "Apple",
        "Smartphone",
        ["Azul", "Preto", "Branco", "Titânio"],
        9999.99,
    ),
    ("iPhone 15 Pro", "Apple", "Smartphone", ["Preto", "Branco", "Natural"], 8499.99),
    ("iPhone 15", "Apple", "Smartphone", ["Azul", "Rosa", "Amarelo", "Verde"], 7999.99),
    (
        "iPhone 14",
        "Apple",
        "Smartphone",
        ["Amarelo", "Preto", "Roxo", "Branco"],
        5999.99,
    ),
    (
        "iPhone 13",
        "Apple",
        "Smartphone",
        ["Meia-Noite", "Azul", "Rosa", "Branco"],
        4499.99,
    ),
    ("iPhone SE", "Apple", "Smartphone", ["Preto", "Branco", "Vermelho"], 3499.99),
    # Smartphones Samsung
    (
        "Samsung Galaxy S24 Ultra",
        "Samsung",
        "Smartphone",
        ["Preto", "Cinza", "Violeta"],
        8999.99,
    ),
    (
        "Samsung Galaxy S24",
        "Samsung",
        "Smartphone",
        ["Azul", "Preto", "Amarelo"],
        5499.99,
    ),
    (
        "Samsung Galaxy S23 FE",
        "Samsung",
        "Smartphone",
        ["Verde", "Roxo", "Grafite"],
        2999.99,
    ),
    (
        "Samsung Galaxy A55",
        "Samsung",
        "Smartphone",
        ["Azul", "Verde", "Lilás"],
        2499.99,
    ),
    (
        "Samsung Galaxy A35",
        "Samsung",
        "Smartphone",
        ["Azul", "Preto", "Lilás"],
        1999.99,
    ),
    (
        "Samsung Galaxy A15",
        "Samsung",
        "Smartphone",
        ["Azul", "Preto", "Verde"],
        1199.99,
    ),
    # Smartphones Xiaomi
    ("Xiaomi 14 Ultra", "Xiaomi", "Smartphone", ["Preto", "Branco"], 7499.99),
    (
        "Xiaomi Redmi Note 13",
        "Xiaomi",
        "Smartphone",
        ["Preto", "Azul", "Verde"],
        1799.99,
    ),
    ("Xiaomi Redmi 13C", "Xiaomi", "Smartphone", ["Preto", "Azul", "Verde"], 999.99),
    # Smartphones Motorola
    ("Motorola Edge 40", "Motorola", "Smartphone", ["Preto", "Verde", "Azul"], 2199.99),
    ("Motorola Moto G84", "Motorola", "Smartphone", ["Azul", "Marsala"], 1399.99),
    ("Motorola Moto G54", "Motorola", "Smartphone", ["Azul", "Preto"], 999.99),
    # Tablets
    ("iPad Pro 12.9", "Apple", "Tablet", ["Cinza", "Prateado"], 10999.99),
    ("iPad Air", "Apple", "Tablet", ["Azul", "Roxo", "Rosa", "Cinza"], 6499.99),
    ("iPad Mini", "Apple", "Tablet", ["Roxo", "Rosa", "Cinza"], 4999.99),
    ("Samsung Galaxy Tab S9", "Samsung", "Tablet", ["Preto", "Bege"], 5999.99),
    ("Samsung Galaxy Tab A9", "Samsung", "Tablet", ["Cinza", "Azul"], 1899.99),
    ("Xiaomi Pad 6", "Xiaomi", "Tablet", ["Cinza", "Dourado"], 2799.99),
    # Smartwatches
    ("Apple Watch Ultra 2", "Apple", "Smartwatch", ["Titânio"], 7499.99),
    (
        "Apple Watch Series 9",
        "Apple",
        "Smartwatch",
        ["Preto", "Branco", "Rosa", "Prata"],
        3499.99,
    ),
    ("Apple Watch SE", "Apple", "Smartwatch", ["Preto", "Branco", "Prata"], 2199.99),
    (
        "Samsung Galaxy Watch 6",
        "Samsung",
        "Smartwatch",
        ["Preto", "Dourado", "Prata"],
        1999.99,
    ),
    ("Xiaomi Smart Band 8", "Xiaomi", "Smartwatch", ["Preto", "Branco"], 299.99),
    ("Motorola Moto Watch 70", "Motorola", "Smartwatch", ["Preto"], 499.99),
    # Acessórios
    (
        "Capa Protetora para iPhone 15",
        "Genérico",
        "Acessório",
        ["Azul", "Transparente", "Preto"],
        49.99,
    ),
    (
        "Capa Protetora para Samsung Galaxy S24",
        "Genérico",
        "Acessório",
        ["Preto", "Transparente"],
        44.99,
    ),
    (
        "Película de Vidro para iPhone 15",
        "Genérico",
        "Acessório",
        ["Transparente"],
        29.99,
    ),
    ("Carregador MagSafe para iPhone", "Apple", "Acessório", ["Branco"], 199.99),
    ("Carregador USB-C 65W", "Anker", "Acessório", ["Branco", "Preto"], 129.99),
    ("Cabo USB-C para Lightning", "Apple", "Acessório", ["Branco"], 99.99),
    ("Powerbank 20000mAh", "Anker", "Acessório", ["Preto", "Branco"], 249.99),
    ("AirPods Pro", "Apple", "Acessório", ["Branco"], 1799.99),
    (
        "Samsung Galaxy Buds 2",
        "Samsung",
        "Acessório",
        ["Branco", "Preto", "Lavanda"],
        599.99,
    ),
    ("Fone de Ouvido Bluetooth", "Samsung", "Acessório", ["Preto", "Branco"], 299.99),
    ("Fone de Ouvido com Fio", "Genérico", "Acessório", ["Branco", "Preto"], 39.99),
    ("Caneta Apple Pencil 2", "Apple", "Acessório", ["Branco"], 999.99),
    ("Teclado Bluetooth Dobrável", "Genérico", "Acessório", ["Preto", "Cinza"], 179.99),
    ("Suporte Veicular para Celular", "Genérico", "Acessório", ["Preto"], 59.99),
    (
        "Capa de Couro para iPad Pro",
        "Genérico",
        "Acessório",
        ["Marrom", "Preto"],
        149.99,
    ),
]

# Divisão: primeiros 60% dos produtos vão para JSON, restante para XML
# Isso garante que ambos os arquivos tenham uma boa mistura de categorias
SPLIT_RATIO = 0.6


def expand_templates(templates: list[tuple]) -> list[dict]:
    """
    Expande os templates gerando uma entrada por combinação de (produto, cor).

    Args:
        templates: Lista de tuplas (nome, marca, categoria, cores, preço)

    Returns:
        Lista de produtos no formato interno, com IDs sequenciais.
    """
    products = []
    current_id = 1

    for name, brand, category, colors, price in templates:
        for color in colors:
            products.append(
                {
                    "id": current_id,
                    "name": name,
                    "brand": brand,
                    "color": color,
                    "category": category,
                    "price": price,
                    "stock": _estimate_stock(category, price),
                }
            )
            current_id += 1

    return products


def _estimate_stock(category: str, price: float) -> int:
    """
    Estima o estoque com base na categoria e preço.
    Produtos mais baratos e acessórios tendem a ter mais estoque.
    """
    if category == "Acessório":
        base = 150
    elif price < 2000:
        base = 50
    elif price < 5000:
        base = 25
    else:
        base = 10

    # Pequena variação para não parecer inventado
    import hashlib

    seed = int(hashlib.md5(f"{category}{price}".encode()).hexdigest(), 16) % 20
    return base + seed - 10


def save_json(products: list[dict], filepath: Path) -> None:
    """Salva uma lista de produtos em formato JSON."""
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)
    print(f"  JSON salvo: {filepath} ({len(products)} produtos)")


def save_xml(products: list[dict], filepath: Path) -> None:
    """Salva uma lista de produtos em formato XML."""
    root = ET.Element("produtos")

    for p in products:
        produto = ET.SubElement(root, "produto", id=str(p["id"]))
        ET.SubElement(produto, "nome").text = p["name"]
        ET.SubElement(produto, "marca").text = p["brand"]
        ET.SubElement(produto, "cor").text = p["color"]
        ET.SubElement(produto, "categoria").text = p["category"]
        ET.SubElement(produto, "preco").text = str(p["price"])
        ET.SubElement(produto, "estoque").text = str(p["stock"])

    # Formata o XML para ficar legível
    raw_xml = ET.tostring(root, encoding="unicode")
    pretty_xml = minidom.parseString(raw_xml).toprettyxml(indent="  ")
    # Remove a linha <?xml ...?> duplicada que minidom adiciona
    lines = pretty_xml.splitlines()
    clean_xml = "\n".join(lines[1:])  # pula a primeira linha gerada pelo minidom

    with open(filepath, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        f.write(clean_xml)

    print(f"  XML salvo:  {filepath} ({len(products)} produtos)")


def generate(data_dir: str | Path = ".") -> None:
    """
    Ponto de entrada principal. Gera e salva os dois arquivos de dados.

    Args:
        data_dir: Diretório onde os arquivos serão salvos.
    """
    data_dir = Path(data_dir)
    data_dir.mkdir(parents=True, exist_ok=True)

    all_products = expand_templates(TEMPLATES)
    split_at = int(len(all_products) * SPLIT_RATIO)

    json_products = all_products[:split_at]
    xml_products = all_products[split_at:]

    print(f"Gerando dataset com {len(all_products)} produtos no total...")
    save_json(json_products, data_dir / "products.json")
    save_xml(xml_products, data_dir / "products.xml")
    print("Pronto.")


if __name__ == "__main__":
    generate("data")
