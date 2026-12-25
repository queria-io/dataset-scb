select * from {{ ref('stg_tables') }} order by table_id
