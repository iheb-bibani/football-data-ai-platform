
    

    create  table
      "football"."main"."fct_matches__dbt_tmp"
  
    
    as (
      SELECT
    match_id,
    competition_code,
    match_timestamp,
    match_date,
    status,
    matchday,
    home_team_id,
    away_team_id,
    home_goals,
    away_goals,
    (home_goals + away_goals) AS total_goals,
    match_outcome,
    CASE
        WHEN match_outcome = 'HOME_WIN' THEN 3
        WHEN match_outcome = 'DRAW' THEN 1
        WHEN match_outcome = 'AWAY_WIN' THEN 0
        ELSE NULL
    END AS home_points,
    CASE
        WHEN match_outcome = 'AWAY_WIN' THEN 3
        WHEN match_outcome = 'DRAW' THEN 1
        WHEN match_outcome = 'HOME_WIN' THEN 0
        ELSE NULL
    END AS away_points
FROM "football"."main"."stg_matches"
    );
    
  