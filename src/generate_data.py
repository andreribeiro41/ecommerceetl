"""
Gera dados fictícios de e-commerce para testar o pipeline.
Execute antes de rodar etl.py
"""

import pandas as pd
# pyrefly: ignore [missing-import]
import numpy as np
from pathlib import Path

np.random.seed(42)

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

CATEGORIAS  = ["Eletrônicos", "Roupas", "Livros", "Casa", "Esportes", "Beleza"]
STATUS_LIST = ["completed", "pending", "cancelled", "refunded"]
CIDADES     = ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba", "Porto Alegre"]
ESTADOS     = ["SP", "RJ", "MG", "PR", "RS"]

N_CUSTOMERS = 500
N_PRODUCTS  = 100
N_ORDERS    = 2000


def generate_customers(n: int) -> pd.DataFrame:
    return pd.DataFrame({
        "customer_id": range(1, n + 1),
        "name":  [f"Cliente {i}" for i in range(1, n + 1)],
        "email": [f"cliente{i}@email.com" for i in range(1, n + 1)],
        "city":  np.random.choice(CIDADES, n),
        "state": np.random.choice(ESTADOS, n),
        "created_at": pd.date_range("2022-01-01", periods=n, freq="h").strftime("%Y-%m-%d"),
    })


def generate_products(n: int) -> pd.DataFrame:
    categories = np.random.choice(CATEGORIAS, n)
    return pd.DataFrame({
        "product_id": range(1, n + 1),
        "name":     [f"Produto {i} - {cat}" for i, cat in enumerate(categories, 1)],
        "category": categories,
        "price":    np.round(np.random.uniform(9.9, 999.9, n), 2),
        "stock":    np.random.randint(0, 500, n),
    })


def generate_orders(n: int, n_customers: int, n_products: int) -> pd.DataFrame:
    return pd.DataFrame({
        "order_id":     range(1, n + 1),
        "customer_id":  np.random.randint(1, n_customers + 1, n),
        "product_id":   np.random.randint(1, n_products + 1, n),
        "quantity":     np.random.randint(1, 6, n),
        "total_amount": np.round(np.random.uniform(10, 1500, n), 2),
        "status":       np.random.choice(STATUS_LIST, n, p=[0.7, 0.15, 0.1, 0.05]),
        "order_date":   pd.date_range("2023-01-01", periods=n, freq="3h").strftime("%Y-%m-%d"),
    })


if __name__ == "__main__":
    print("Gerando dados de exemplo...")

    customers = generate_customers(N_CUSTOMERS)
    products  = generate_products(N_PRODUCTS)
    orders    = generate_orders(N_ORDERS, N_CUSTOMERS, N_PRODUCTS)

    # Introduz alguns valores nulos propositalmente (realismo)
    customers.loc[customers.sample(10).index, "city"]  = None
    orders.loc[orders.sample(20).index, "total_amount"] = None

    customers.to_csv(DATA_DIR / "customers.csv", index=False)
    products.to_csv(DATA_DIR / "products.csv",  index=False)
    orders.to_csv(DATA_DIR / "orders.csv",      index=False)

    print(f"OK - Gerados: {N_CUSTOMERS} clientes, {N_PRODUCTS} produtos, {N_ORDERS} pedidos")
    print(f"   Arquivos salvos em: {DATA_DIR}/")
