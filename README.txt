# Dataset de révision SQL + Python - contexte BNP ODIN / Global Markets

Ce dataset simule des données post-trade issues d’un data lake bancaire.

## Fichiers
- transactions_post_trade.csv : transactions avec anomalies volontaires
- clients.csv : référentiel clients
- products.csv : référentiel produits
- exercices_postgresql.sql : requêtes SQL de révision
- exercices_python_pandas.py : scripts Python/pandas de révision

## Problématiques présentes
- valeurs manquantes
- doublons
- montants négatifs ou très élevés
- dates incohérentes
- jointures clients / produits
- reporting par statut, desk, client, classe d’actif
- catégorisation du risque opérationnel

## Objectif
Réviser exactement les compétences attendues :
- analyse exploratoire des données
- SQL
- data quality
- reporting
- data mining
- Python pandas
- automatisation simple
