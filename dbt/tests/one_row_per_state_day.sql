-- fails if a state has two rows for one day
select state, date
from {{ ref('stg_demand') }}
group by state, date
having count(*) > 1