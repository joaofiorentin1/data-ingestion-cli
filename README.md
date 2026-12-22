# data-ingestion-cli

Ferramenta CLI em Python para ingerir dados de APIs públicas no PostgreSQL. Construída com arquitetura limpa: extractor → transformer → loader.

## Funcionalidades

- Busca o clima atual de qualquer cidade brasileira (API Open-Meteo — sem chave)
- Busca dados de população dos municípios brasileiros (API do IBGE — sem chave)
- Extensível: adicione novas fontes implementando `BaseExtractor`
- CI com GitHub Actions (lint + testes a cada push)

## Instalação

```bash
git clone https://github.com/joaofiorentin1/data-ingestion-cli
cd data-ingestion-cli
pip install -e .
```

## Uso

### Listar as fontes disponíveis

```bash
ingest list
```

```
┌──────────┬──────────────────────────────────────────────────────┐
│ Source   │ Description                                          │
├──────────┼──────────────────────────────────────────────────────┤
│ weather  │ Open-Meteo weather API (current conditions by city)  │
│ ibge     │ IBGE Brazilian municipality population data          │
└──────────┴──────────────────────────────────────────────────────┘
```

### Ingerir dados de clima

```bash
# Usa o DATABASE_URL do ambiente
export DATABASE_URL="postgresql://user:pass@localhost:5432/db"
ingest run --source weather --city "Florianopolis"
ingest run --source weather --city "São Paulo"
```

### Ingerir população do IBGE

```bash
ingest run --source ibge --state SC
ingest run --source ibge --state SP
```

### Verificar o status

```bash
ingest status
```

## Adicionando uma nova fonte

1. Crie `src/ingestion/extractors/your_source.py` estendendo `BaseExtractor`
2. Adicione um modelo Pydantic em `src/ingestion/models/schemas.py`
3. Adicione um método de carga em `src/ingestion/loaders/postgres.py`
4. Registre a fonte em `src/ingestion/cli.py`

```python
class MyExtractor(BaseExtractor):
    source_name = "my_source"

    def extract(self, **kwargs) -> list[MyModel]:
        # busca e retorna os dados
        ...
```

## Estrutura do projeto

```
src/ingestion/
├── cli.py                    # Typer CLI (run, list, status)
├── config.py                 # Configurações via pydantic-settings
├── extractors/
│   ├── base.py               # Classe base abstrata
│   ├── weather.py            # Extractor do Open-Meteo
│   └── ibge.py               # Extractor do IBGE
├── loaders/
│   └── postgres.py           # Loader com SQLAlchemy
└── models/
    └── schemas.py            # Modelos Pydantic
```

## Executando os testes

```bash
pip install -e ".[dev]"
pytest tests/ -v --cov=src/ingestion
```
