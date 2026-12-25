select * from read_json('data/notes.ndjson', format = 'newline_delimited', columns = {'table_id': 'VARCHAR', 'note_id': 'VARCHAR', 'dimension': 'VARCHAR', 'code': 'VARCHAR', 'note': 'VARCHAR'})
