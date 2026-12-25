-- どの表にも周期と値がある
select t.table_id
from {{ ref('tables') }} t
where t.frequency is null or t.table_id not in (select table_id from {{ ref('observations') }})
