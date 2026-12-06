# ⚽ Football Data & AI Platform (End-to-End Modern Data Stack)

![CI](https://github.com/iheb-bibani/football-data-ai-platform/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![dbt](https://img.shields.io/badge/dbt-Core-orange)
![DuckDB](https://img.shields.io/badge/DuckDB-OLAP-yellow)
![PySpark](https://img.shields.io/badge/PySpark-Feature%20Engineering-red)
![Docker](https://img.shields.io/badge/Docker-Ready-2496ED)

Plateforme complète d'ingénierie des données, d'analytics, de Machine Learning et d'IA générative appliquée aux championnats européens de football (Ligue 1).

## Architecture du Pipeline

```text
[Football-Data.org API]
         │
         ▼  (Python + Pydantic Validation + Cache Fallback)
[Data Lake Local : JSON brut + Apache Parquet]
         │
         ├───────────────────────────────────────┐
         ▼  (dbt Core + DuckDB)                  ▼  (PySpark Window Functions)
[Data Warehouse : Modèle en Étoile]      [Feature Store : Forme & Repos]
  ├─ stg_matches                                 │
  ├─ dim_teams                                   ▼  (Scikit-learn)
  ├─ fct_matches                         [Modèle Prédictif 1-N-2]
  └─ mart_league_standings                       │
         │                                       │
         └───────────────┬───────────────────────┘
                         ▼
         [Application Streamlit & Copilote Text-to-SQL]
