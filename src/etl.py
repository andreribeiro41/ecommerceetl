"""
E-commerce ETL Pipeline - Projeto Iniciante
Extrai dados de CSVs, transforma e carrega em SQLite
"""

import pandas as pd
import sqlite3
import logging
from pathlib import Path
from datetime import datetime

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

DB_PATH = Path("data/ecommerce.db")
DATA_DIR = Path("data")


# ─────────────────────────────
# EXTRACT
# ─────────────────────────────

def extract_orders(filepath: str) -> pd.DataFrame:
    """Lê arquivo CSV de pedidos."""
    logger.info(f"Extraindo pedidos de {filepath}")
    df = pd.read_csv(filepath, parse_dates=["order_date"])
    logger.info(f"{len(df)} pedidos extraídos")
    return df


def extract_products(filepath: str) -> pd.DataFrame:
    """Lê arquivo CSV de produtos."""
    logger.info(f"Extraindo produtos de {filepath}")
    df = pd.read_csv(filepath)
    logger.info(f"{len(df)} produtos extraídos")
    return df


def extract_customers(filepath: str) -> pd.DataFrame:
    """Lê arquivo CSV de clientes."""
    logger.info(f"Extraindo clientes de {filepath}")
    df = pd.read_csv(filepath)
    logger.info(f"{len(df)} clientes extraídos")
    return df


# ─────────────────────────────
# TRANSFORM
# ─────────────────────────────

def transform_orders(df: pd.DataFrame) -> pd.DataFrame:
    """Limpa e enriquece dados de pedidos."""
    logger.info("Transformando pedidos...")

    # Remove duplicatas
    df = df.drop_duplicates(subset=["order_id"])

    # Remove linhas sem valor obrigatório
    df = df.dropna(subset=["order_id", "customer_id", "total_amount"])

    # Garante tipos corretos
    df["total_amount"] = pd.to_numeric(df["total_amount"], errors="coerce")
    df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce").fillna(1).astype(int)

    # Adiciona colunas derivadas
    df["order_year"]  = df["order_date"].dt.year
    df["order_month"] = df["order_date"].dt.month
    df["order_day"]   = df["order_date"].dt.day_name()

    # Classifica tamanho do pedido
    df["order_size"] = pd.cut(
        df["total_amount"],
        bins=[0, 50, 200, 500, float("inf")],
        labels=["pequeno", "médio", "grande", "premium"]
    )

    # Status padrão se ausente
    df["status"] = df["status"].fillna("pending")
    df["status"] = df["status"].str.lower().str.strip()

    logger.info(f"Pedidos transformados: {len(df)} registros válidos")
    return df


def transform_products(df: pd.DataFrame) -> pd.DataFrame:
    """Limpa dados de produtos."""
    logger.info("Transformando produtos...")

    df = df.drop_duplicates(subset=["product_id"])
    df = df.dropna(subset=["product_id", "name", "price"])

    df["price"] = pd.to_numeric(df["price"], errors="coerce")
    df["stock"] = pd.to_numeric(df["stock"], errors="coerce").fillna(0).astype(int)

    # Categoria padrão
    df["category"] = df["category"].fillna("Outros").str.strip().str.title()

    # Margem estimada (simulada)
    df["margin_pct"] = (df["price"] * 0.35).round(2)

    return df


def transform_customers(df: pd.DataFrame) -> pd.DataFrame:
    """Limpa dados de clientes."""
    logger.info("Transformando clientes...")

    df = df.drop_duplicates(subset=["customer_id"])
    df = df.dropna(subset=["customer_id", "email"])

    df["email"] = df["email"].str.lower().str.strip()
    df["name"]  = df["name"].str.strip().str.title()
    df["city"]  = df["city"].fillna("Desconhecida").str.strip().str.title()
    df["state"] = df["state"].fillna("--").str.upper().str.strip()

    return df


def build_fact_sales(orders: pd.DataFrame, products: pd.DataFrame) -> pd.DataFrame:
    """Constrói tabela fato de vendas."""
    logger.info("Construindo fato de vendas...")

    fact = orders.merge(
        products[["product_id", "category", "price", "margin_pct"]],
        on="product_id",
        how="left"
    )

    fact["revenue"]       = fact["total_amount"]
    fact["gross_margin"]  = (fact["total_amount"] * 0.35).round(2)
    fact["loaded_at"]     = datetime.utcnow().isoformat()

    return fact


# ─────────────────────────────
# LOAD
# ─────────────────────────────

def load_to_sqlite(df: pd.DataFrame, table_name: str, conn: sqlite3.Connection, if_exists: str = "replace") -> None:
    """Carrega DataFrame em tabela SQLite."""
    df.to_sql(table_name, conn, if_exists=if_exists, index=False)
    logger.info(f"OK - Tabela '{table_name}' carregada com {len(df)} registros")


# ─────────────────────────────
# PIPELINE PRINCIPAL
# ─────────────────────────────

def run_pipeline():
    logger.info("=== Iniciando E-commerce ETL Pipeline ===")
    DB_PATH.parent.mkdir(exist_ok=True)

    # Extract
    orders    = extract_orders("data/orders.csv")
    products  = extract_products("data/products.csv")
    customers = extract_customers("data/customers.csv")

    # Transform
    orders    = transform_orders(orders)
    products  = transform_products(products)
    customers = transform_customers(customers)
    fact_sales = build_fact_sales(orders, products)

    # Load
    conn = sqlite3.connect(DB_PATH)
    try:
        load_to_sqlite(customers,  "dim_customers", conn)
        load_to_sqlite(products,   "dim_products",  conn)
        load_to_sqlite(orders,     "stg_orders",    conn)
        load_to_sqlite(fact_sales, "fact_sales",    conn)
        conn.commit()
        logger.info("=== Pipeline concluído com sucesso! ===")
    finally:
        conn.close()


if __name__ == "__main__":
    run_pipeline()
