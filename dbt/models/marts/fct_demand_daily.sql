-- daily readings with entity type and calendar columns
select
    d.*,
    e.entity_type,
    dayofweek(d.date) in (0, 6) as is_weekend,
    avg(d.energy_met_mu) over (
        partition by d.state
        order by d.date
        range between interval 6 days preceding and current row
    ) as energy_7day_avg_mu
from {{ ref('stg_demand') }} as d
left join {{ ref('entities') }} as e on d.state = e.state