
    

    create  table
      "football"."main"."dim_teams__dbt_tmp"
  
    
    as (
      WITH all_teams AS (
    SELECT DISTINCT home_team_id AS team_id, home_team_name AS team_name
    FROM "football"."main"."stg_matches"
    UNION
    SELECT DISTINCT away_team_id AS team_id, away_team_name AS team_name
    FROM "football"."main"."stg_matches"
)
SELECT
    team_id,
    MAX(team_name) AS team_name
FROM all_teams
GROUP BY team_id
    );
    
  