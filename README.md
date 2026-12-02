# IR Timeline

Tiny incident-response timeline builder that merges JSONL events from endpoint, identity, and network exports into one sortable CSV/JSON view.

## Run

~~~powershell
python -m unittest discover -s .
python ir_timeline.py events.jsonl --csv timeline.csv
~~~

Events are treated as evidence supplied by the operator. The tool normalizes timestamps, preserves source metadata, and never changes the source files or contacts an external system.

## Schema

Required field: timestamp. Useful optional fields are source, event, actor, host, and details.

## License

MIT
