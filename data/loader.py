"""
loader.py
---------
Carrega produtos de fontes semiestruturadas (JSON e XML) e os normaliza
para um formato interno único, independente da origem.

Formato interno de cada produto:
{
    "id":       int   - identificador único
    "name":     str   - nome do produto
    "brand":    str   - marca
    "color":    str   - cor
    "category": str   - categoria
    "price":    float - preço em reais
    "stock":    int   - quantidade em estoque
    "source":   str   - origem do registro ("json" ou "xml")
}
"""

import json
import xml.etree.ElementTree as ET
from pathlib import Path


def _normalize_json(raw: dict, source: str = "json") -> dict:
    """Converte um produto no formato JSON para o formato interno."""
    return {
        "id": int(raw["id"]),
        "name": raw["name"].strip(),
        "brand": raw["brand"].strip(),
        "color": raw["color"].strip(),
        "category": raw["category"].strip(),
        "price": float(raw["price"]),
        "stock": int(raw["stock"]),
        "source": source,
    }


def _normalize_xml_element(element: ET.Element, source: str = "xml") -> dict:
    """Converte um elemento <produto> do XML para o formato interno."""
    return {
        "id": int(element.attrib["id"]),
        "name": element.findtext("nome", default="").strip(),
        "brand": element.findtext("marca", default="").strip(),
        "color": element.findtext("cor", default="").strip(),
        "category": element.findtext("categoria", default="").strip(),
        "price": float(element.findtext("preco", default="0")),
        "stock": int(element.findtext("estoque", default="0")),
        "source": source,
    }


def load_json(filepath: str | Path) -> list[dict]:
    """
    Carrega produtos de um arquivo JSON.

    Args:
        filepath: Caminho para o arquivo .json

    Returns:
        Lista de produtos no formato interno.

    Raises:
        FileNotFoundError: Se o arquivo não existir.
        ValueError: Se o JSON estiver malformado.
    """
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"Arquivo JSON não encontrado: {filepath}")

    with open(filepath, encoding="utf-8") as f:
        try:
            raw_products = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"JSON malformado em {filepath}: {e}") from e

    return [_normalize_json(p) for p in raw_products]


def load_xml(filepath: str | Path) -> list[dict]:
    """
    Carrega produtos de um arquivo XML.

    Args:
        filepath: Caminho para o arquivo .xml

    Returns:
        Lista de produtos no formato interno.

    Raises:
        FileNotFoundError: Se o arquivo não existir.
        ValueError: Se o XML estiver malformado.
    """
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"Arquivo XML não encontrado: {filepath}")

    try:
        tree = ET.parse(filepath)
    except ET.ParseError as e:
        raise ValueError(f"XML malformado em {filepath}: {e}") from e

    root = tree.getroot()
    return [_normalize_xml_element(el) for el in root.findall("produto")]


def load_all(data_dir: str | Path = ".") -> list[dict]:
    """
    Carrega e combina todos os produtos das fontes JSON e XML
    encontradas no diretório informado.

    Args:
        data_dir: Diretório onde os arquivos de dados estão localizados.

    Returns:
        Lista unificada de produtos no formato interno, ordenada por ID.
    """
    data_dir = Path(data_dir)
    products = []

    for json_file in sorted(data_dir.glob("*.json")):
        products.extend(load_json(json_file))

    for xml_file in sorted(data_dir.glob("*.xml")):
        products.extend(load_xml(xml_file))

    return sorted(products, key=lambda p: p["id"])


if __name__ == "__main__":
    # Teste rápido do loader
    products = load_all("data")
    print(f"Total de produtos carregados: {len(products)}\n")
    for p in products[:5]:
        print(p)
