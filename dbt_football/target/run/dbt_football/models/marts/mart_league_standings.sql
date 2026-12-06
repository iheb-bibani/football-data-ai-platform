
    

    create  table
      "football"."main"."mart_league_standings__dbt_tmp"
  
    
    as (
      WITH team_matches AS (
    SELECT
        competition_code,
        home_team_id AS team_id,
        home_goals AS goals_for,
        away_goals AS goals_against,
        home_points AS points
    FROM "football"."main"."fct_matches"
    WHERE status = 'FINISHED'

    UNION ALL

    SELECT
        competition_code,
        away_team_id AS team_id,
        away_goals AS goals_for,
        home_goals AS goals_against,
        away_points AS points
    FROM "football"."main"."fct_matches"
    WHERE status = 'FINISHED'
)
SELECT
    tm.competition_code,
    t.team_name,
    COUNT(*) AS played,
    SUM(CASE WHEN tm.points = 3 THEN 1 ELSE 0 END) AS won,
    SUM(CASE WHEN tm.points = 1 THEN 1 ELSE 0 END) AS drawn,
    SUM(CASE WHEN tm.points = 0 THEN 1 ELSE 0 END) AS lost,
    SUM(tm.goals_for) AS goals_for,
    SUM(tm.goals_against) AS goals_against,
    SUM(tm.goals_for - tm.goals_against) AS goal_difference,
    SUM(tm.points) AS points
FROM team_matches tm
JOIN "football"."main"."dim_teams" t ON tm.team_id = t.team_id
GROUP BY tm.competition_code, t.team_name
ORDER BY tm.competition_code, points DESC, goal_difference DESC, goals_for DESC
    );
    
  