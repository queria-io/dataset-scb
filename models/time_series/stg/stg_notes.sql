select table_id, note_id::integer as note_id, dimension, code, note from {{ ref('raw_notes') }}
