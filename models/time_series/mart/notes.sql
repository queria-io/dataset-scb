select * from {{ ref('stg_notes') }} order by table_id, note_id
