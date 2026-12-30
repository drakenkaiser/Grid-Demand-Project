# suggested questions and their saved SQL
QUERIES = {
    "Which states use the most electricity per day?": """
select state, round(avg(energy_met_mu), 1) as avg_daily_mu
from fct_demand_daily
where entity_type in ('state', 'union_territory')
  and date > (select max(date) from fct_demand_daily) - interval 365 day
group by state
order by avg_daily_mu desc
limit 10
""",
    "Which states have the highest peak demand on record?": """
select state, max(max_demand_met_mw) as peak_mw
from fct_demand_daily
where entity_type in ('state', 'union_territory')
group by state
order by peak_mw desc
limit 10
""",
    "How has India's total demand changed month by month?": """
select month, round(sum(total_energy_mu)) as energy_mu
from fct_demand_monthly
where month > (select date_trunc('month', min(date)) from fct_demand_daily)
  and month < (select date_trunc('month', max(date)) from fct_demand_daily)
group by month
order by month
""",
    "How do the five regions compare?": """
select region, round(avg(day_mu), 1) as avg_daily_mu
from (
    select region, date, sum(energy_met_mu) as day_mu
    from fct_demand_daily
    where date > (select max(date) from fct_demand_daily) - interval 365 day
    group by region, date
)
group by region
order by avg_daily_mu desc
""",
    "Which states grew fastest compared with a year ago?": """
with latest as (
    select max(date) as day from fct_demand_daily
),
recent as (
    select state, avg(energy_met_mu) as mu
    from fct_demand_daily, latest
    where date > day - interval 30 day
      and entity_type in ('state', 'union_territory')
    group by state
),
before as (
    select state, avg(energy_met_mu) as mu
    from fct_demand_daily, latest
    where date > day - interval 1 year - interval 30 day
      and date <= day - interval 1 year
    group by state
)
select recent.state, round(100 * (recent.mu / before.mu - 1), 1) as growth_percent
from recent
join before on recent.state = before.state
order by growth_percent desc
limit 10
""",
    "Which states had the most energy shortage this year?": """
select state, round(sum(energy_shortage_mu), 1) as shortage_mu
from fct_demand_daily
where entity_type in ('state', 'union_territory')
  and year(date) = (select year(max(date)) from fct_demand_daily)
group by state
order by shortage_mu desc
limit 10
""",
}