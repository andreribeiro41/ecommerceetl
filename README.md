# 🟢 E-commerce ETL Pipeline — Projeto Iniciante

> Pipeline ETL completo para dados de e-commerce usando Python, Pandas e SQLite.

## O que este projeto demonstra

- Ingestão de dados de múltiplas fontes CSV
- Limpeza e validação de dados (tratamento de nulos, duplicatas, tipos)
- Modelagem dimensional básica (tabelas fato e dimensão)
- Carga em banco relacional (SQLite)
- Queries SQL analíticas para negócio

## Arquitetura

```
CSV (orders, products, customers)
        │
        ▼
   [Extract] ──► pandas DataFrames
        │
        ▼
   [Transform] ──► limpeza, enriquecimento, modelagem
        │
        ▼
   [Load] ──► SQLite (ecommerce.db)
        │
        ▼
   [Analytics] ──► SQL queries / relatórios
```

## Estrutura de arquivos

```
iniciante_ecommerce_etl/
├── src/
│   ├── etl.py            # Pipeline principal (Extract → Transform → Load)
│   └── generate_data.py  # Gerador de dados fictícios para teste
├── sql/
│   └── analytics.sql     # Queries analíticas de negócio
├── data/                 # CSVs de entrada e banco SQLite (gerado pelo pipeline)
├── requirements.txt
└── README.md
```

## Modelo de dados

| Tabela          | Tipo      | Descrição                             |
|-----------------|-----------|---------------------------------------|
| `dim_customers` | Dimensão  | Cadastro de clientes                  |
| `dim_products`  | Dimensão  | Catálogo de produtos                  |
| `stg_orders`    | Staging   | Pedidos brutos transformados          |
| `fact_sales`    | Fato      | Vendas com métricas calculadas        |

## Como executar

```bash
# 1. Instalar dependências
pip install -r requirements.txt

# 2. Gerar dados de exemplo
python src/generate_data.py

# 3. Rodar o pipeline
python src/etl.py

# 4. Explorar os dados(Excute no terminal)
python src/run_analytics.py
```

## Conceitos demonstrados

- **ELT vs ETL**: este projeto usa o padrão ETL clássico — transformação antes da carga
- **Modelagem dimensional**: separação entre tabelas fato (métricas) e dimensões (entidades)
- **Data Quality**: remoção de duplicatas, tratamento de nulos, validação de tipos
- **SQL analítico**: Window Functions, CTEs, agregações

## Requisitos

- Python 3.9+
- pandas
- sqlite3 (built-in)
