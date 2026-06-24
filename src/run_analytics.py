"""
Script utilitário para ler e executar as queries SQL do arquivo sql/analytics.sql
contra o banco de dados SQLite ecommerce.db e exibir os resultados formatados.
"""

import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = Path("data/ecommerce.db")
SQL_PATH = Path("sql/analytics.sql")

def main():
    if not DB_PATH.exists():
        print(f"Erro: O banco de dados {DB_PATH} não foi encontrado. Execute o pipeline ETL primeiro.")
        return

    if not SQL_PATH.exists():
        print(f"Erro: O arquivo de queries {SQL_PATH} não foi encontrado.")
        return

    print("Conectando ao banco de dados SQLite e lendo queries analíticas...")
    conn = sqlite3.connect(DB_PATH)

    with open(SQL_PATH, "r", encoding="utf-8") as f:
        content = f.read()

    # Divide o arquivo por ponto e vírgula para separar as queries
    raw_queries = content.split(";")
    
    query_idx = 0
    for query_block in raw_queries:
        query_block = query_block.strip()
        if not query_block:
            continue
            
        # Extrai comentários/títulos no início do bloco da query
        lines = query_block.split("\n")
        title_lines = []
        sql_lines = []
        
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("--"):
                clean_comment = stripped.lstrip("-").strip()
                if clean_comment and not clean_comment.startswith("==="):
                    title_lines.append(clean_comment)
            else:
                sql_lines.append(line)
        
        title = " / ".join(title_lines) if title_lines else f"Query {query_idx}"
        sql_query = "\n".join(sql_lines).strip()
        
        # Ignora se não houver SQL válido
        if not sql_query or not sql_query.lower().startswith("select"):
            continue

        print("\n" + "=" * 80)
        print(f"[{query_idx}] {title}")
        print("=" * 80)
        
        try:
            # Executa a query e lê como DataFrame do pandas para formatação bonita
            df = pd.read_sql_query(sql_query + ";", conn)
            
            # Configura exibição do pandas para não truncar colunas
            pd.set_option("display.max_columns", None)
            pd.set_option("display.width", 1000)
            
            if df.empty:
                print("(Nenhum registro retornado)")
            else:
                print(df.to_string(index=False))
        except Exception as e:
            print(f"Erro ao executar query: {e}")
            
        query_idx += 1

    conn.close()
    print("\n" + "=" * 80)
    print("Execução de queries concluída!")

if __name__ == "__main__":
    main()
