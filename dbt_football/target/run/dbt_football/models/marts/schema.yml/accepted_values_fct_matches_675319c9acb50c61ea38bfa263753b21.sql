
    
    select
      count(*) as failures,
      count(*) != 0 as should_warn,
      count(*) != 0 as should_error
    from (
      
    
  
    
    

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



  
  
      
    ) dbt_internal_test