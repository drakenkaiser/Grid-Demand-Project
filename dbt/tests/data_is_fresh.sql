-- warns if the newest date is over 7 days old
{{ config(severity='warn') }}
select max(date) as latest_date
from {{ ref('stg_demand') }}
having max(date) < current_date - interval 7 day