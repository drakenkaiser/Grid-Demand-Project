-- one row per state or entity per month
select
    cast(date_trunc('month', date) as date) as month,
    region,
    state,
    entity_type,
    count(*) as days_with_data,
    sum(energy_met_mu) as total_energy_mu,
    avg(energy_met_mu) as avg_daily_energy_mu,
    max(max_demand_met_mw) as peak_demand_mw,
    sum(energy_shortage_mu) as total_shortage_mu
from {{ ref('fct_demand_daily') }}
group by all