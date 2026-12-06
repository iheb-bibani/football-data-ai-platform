
  
  create view "football"."main"."stg_matches__dbt_tmp" as (
    SELECT
    CAST(match_id AS BIGINT) AS match_id,
    competition_code,
    CAST(utc_date AS TIMESTAMP) AS match_timestamp,
    CAST(utc_date AS DATE) AS match_date,
    status,
    CAST(matchday AS INTEGER) AS matchday,
    CAST(home_team_id AS BIGINT) AS home_team_id,
    TRIM(home_team_name) AS home_team_name,
    CAST(away_team_id AS BIGINT) AS away_team_id,
    TRIM(away_team_name) AS away_team_name,
    CAST(home_goals AS INTEGER) AS home_goals,
    CAST(away_goals AS INTEGER) AS away_goals,
    CASE
        WHEN status != 'FINISHED' THEN NULL
        WHEN home_goals > away_goals THEN 'HOME_WIN'
        WHEN home_goals < away_goals THEN 'AWAY_WIN'
        ELSE 'DRAW'
    END AS match_outcome
FROM read_parquet('../data/processed/matches_*.parquet')
  );
