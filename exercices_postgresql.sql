-- Dataset revision SQL/PostgreSQL - BNP ODIN / Post-trade
-- Tables: clients, products, transactions_post_trade

-- 1. Voir les premières lignes
SELECT * FROM transactions_post_trade LIMIT 10;

-- 2. Compter le volume total de transactions
SELECT COUNT(*) AS nb_transactions FROM transactions_post_trade;

-- 3. Analyser la répartition des statuts
SELECT status, COUNT(*) AS nb_transactions
FROM transactions_post_trade
GROUP BY status
ORDER BY nb_transactions DESC;

-- 4. Identifier les valeurs manquantes importantes
SELECT
  SUM(CASE WHEN amount IS NULL THEN 1 ELSE 0 END) AS missing_amount,
  SUM(CASE WHEN client_id IS NULL THEN 1 ELSE 0 END) AS missing_client,
  SUM(CASE WHEN trade_date IS NULL THEN 1 ELSE 0 END) AS missing_trade_date
FROM transactions_post_trade;

-- 5. Trouver les doublons sur transaction_id
SELECT transaction_id, COUNT(*) AS nb
FROM transactions_post_trade
GROUP BY transaction_id
HAVING COUNT(*) > 1;

-- 6. Identifier les montants anormaux
SELECT *
FROM transactions_post_trade
WHERE amount <= 0 OR amount IS NULL OR amount > 1000000;

-- 7. Contrôler les dates incohérentes : settlement_date avant trade_date
SELECT *
FROM transactions_post_trade
WHERE settlement_date::date < trade_date::date;

-- 8. Croiser transactions et clients
SELECT t.transaction_id, t.trade_date, c.client_name, c.country, t.amount, t.status
FROM transactions_post_trade t
LEFT JOIN clients c ON t.client_id = c.client_id
LIMIT 20;

-- 9. Reporting par desk et statut
SELECT desk, status, COUNT(*) AS nb_transactions, SUM(amount) AS total_amount
FROM transactions_post_trade
GROUP BY desk, status
ORDER BY desk, nb_transactions DESC;

-- 10. KPI par classe d'actif
SELECT p.asset_class, COUNT(*) AS nb_transactions, AVG(t.amount) AS avg_amount, SUM(t.amount) AS total_amount
FROM transactions_post_trade t
LEFT JOIN products p ON t.product_id = p.product_id
GROUP BY p.asset_class
ORDER BY total_amount DESC;

-- 11. Clients avec le plus grand volume traité
SELECT c.client_name, COUNT(*) AS nb_transactions, SUM(t.amount) AS total_amount
FROM transactions_post_trade t
LEFT JOIN clients c ON t.client_id = c.client_id
GROUP BY c.client_name
ORDER BY total_amount DESC
LIMIT 10;

-- 12. Créer une catégorie de risque opérationnel simple
SELECT transaction_id, amount, status, regulatory_flag,
CASE
  WHEN regulatory_flag = 'BLOCKED' OR status = 'FAILED' THEN 'High Risk'
  WHEN regulatory_flag = 'REVIEW' OR status = 'PENDING' THEN 'Medium Risk'
  ELSE 'Low Risk'
END AS operational_risk
FROM transactions_post_trade;
