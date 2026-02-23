# E-commerce Search

## Instalação

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python -c "import nltk; nltk.download('stopwords')"
```

## Uso

```bash
python demo.py           # casos de teste automáticos + modo interativo
python demo.py --testes  # só os casos de teste
python demo.py --busca   # só o modo interativo
```

## Estrutura

```
ecommerce_search/
├── data/
│   ├── generate.py    # gera os arquivos de dados
│   ├── loader.py      # carrega e normaliza JSON e XML
│   ├── products.json  # catálogo (fonte JSON)
│   └── products.xml   # catálogo (fonte XML)
├── search/
│   ├── text.py        # limpeza, stopwords, sinônimos
│   └── engine.py      # fuzzy matching, boosting, ranking
├── demo.py            # interface de demonstração
└── requirements.txt
```
