
    
    

with all_values as (

    select
        match_outcome as value_field,
        count(*) as n_records

    from (select * from "football"."main"."fct_matches" where status = 'FINISHED') dbt_subquery
    group by match_outcome

)

select *
from all_values
where value_field not in (
    'HOME_WIN','AWAY_WIN','DRAW'
)


