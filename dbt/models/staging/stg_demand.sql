-- one row per state or entity per day
select
    cast(date as date) as date,
    region,
    state,
    -- zero or negative is not possible, so make it null
    case when max_demand_met_mw > 0 then max_demand_met_mw end as max_demand_met_mw,
    shortage_max_demand_mw,
    case when energy_met_mu > 0 then energy_met_mu end as energy_met_mu,
    drawal_schedule_mu,
    od_ud_mu,
    max_od_mw,
    energy_shortage_mu,
    max_ace_mw
from {{ source('raw', 'states') }}