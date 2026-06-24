-- ============================================================
-- E-commerce Analytics Queries
-- Banco: SQLite (ecommerce.db)
-- ============================================================
-- 0. Tabelas existentes no banco de dados
SELECT name AS nome_tabela
FROM sqlite_master
WHERE type = 'table' AND name NOT LIKE 'sqlite_%';

-- 1. Receita total e ticket médio por mês
SELECT
    order_year,
    order_month,
    COUNT(*)                          AS total_pedidos,
    SUM(total_amount)                 AS receita_total,
    ROUND(AVG(total_amount), 2)       AS ticket_medio,
    SUM(gross_margin)                 AS margem_bruta
FROM fact_sales
WHERE status = 'completed'
GROUP BY order_year, order_month
ORDER BY order_year, order_month;


-- 2. Top 10 categorias por receita
SELECT
    category,
    COUNT(*)                          AS total_pedidos,
    SUM(total_amount)                 AS receita_total,
    ROUND(SUM(total_amount) * 100.0
        / SUM(SUM(total_amount)) OVER (), 2) AS pct_receita
FROM fact_sales
WHERE status = 'completed'
GROUP BY category
ORDER BY receita_total DESC
LIMIT 10;


-- 3. Clientes com maior LTV (Lifetime Value)
SELECT
    c.customer_id,
    c.name,
    c.city,
    c.state,
    COUNT(f.order_id)             AS total_compras,
    SUM(f.total_amount)           AS ltv_total,
    ROUND(AVG(f.total_amount), 2) AS ticket_medio,
    MIN(f.order_date)             AS primeira_compra,
    MAX(f.order_date)             AS ultima_compra
FROM fact_sales f
JOIN dim_customers c ON f.customer_id = c.customer_id
WHERE f.status = 'completed'
GROUP BY c.customer_id, c.name, c.city, c.state
ORDER BY ltv_total DESC
LIMIT 20;


-- 4. Taxa de cancelamento por mês
SELECT
    order_year,
    order_month,
    COUNT(*)                                          AS total_pedidos,
    SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) AS cancelados,
    ROUND(
        SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) * 100.0
        / COUNT(*), 2
    )                                                 AS taxa_cancelamento_pct
FROM fact_sales
GROUP BY order_year, order_month
ORDER BY order_year, order_month;


-- 5. Produtos sem estoque mas com pedidos recentes
SELECT
    p.product_id,
    p.name,
    p.category,
    p.stock,
    COUNT(f.order_id) AS pedidos_recentes
FROM dim_products p
JOIN fact_sales f ON p.product_id = f.product_id
WHERE p.stock = 0
  AND f.order_date >= date('now', '-30 days')
  AND f.status = 'pending'
GROUP BY p.product_id, p.name, p.category, p.stock
ORDER BY pedidos_recentes DESC;


-- 6. Distribuição de pedidos por tamanho
SELECT
    order_size,
    COUNT(*)                          AS quantidade,
    ROUND(AVG(total_amount), 2)       AS ticket_medio,
    SUM(total_amount)                 AS receita_total
FROM fact_sales
WHERE status = 'completed'
GROUP BY order_size
ORDER BY receita_total DESC;


-- 7. Performance por estado
SELECT
    c.state,
    COUNT(DISTINCT f.customer_id)     AS clientes_ativos,
    COUNT(f.order_id)                 AS total_pedidos,
    SUM(f.total_amount)               AS receita_total,
    ROUND(AVG(f.total_amount), 2)     AS ticket_medio
FROM fact_sales f
JOIN dim_customers c ON f.customer_id = c.customer_id
WHERE f.status = 'completed'
GROUP BY c.state
ORDER BY receita_total DESC;



