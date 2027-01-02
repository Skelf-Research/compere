# Checking a preference export with DuckDB

This offline example summarises a saved UTF-8 JSON Lines preference export
from `GET /comparisons/export?format=jsonl` without printing any prompt,
answer, name, coordinate or model text. It was tested with **DuckDB 2.0.1**
using only the bundled `json` extension that `read_json_auto` loads.

The exporter keeps a comparison even when one entity is missing, which can
leave `chosen` or `rejected` empty. A pair is complete only when both
`chosen` and `rejected` contain text after trimming whitespace on both sides;
`null`, an empty string and a whitespace-only value (spaces, tabs, CR or LF)
count as incomplete. An empty `prompt` is valid and is not judged here.

Files:

- `pairs.jsonl`: three synthetic rows. Two are complete preference pairs with
  the winner reversed and a non-ASCII answer with an escaped newline; the
  third is incomplete (`rejected` is empty). The answers contain a dummy
  sentinel string only to check that it never appears in the summary.
- `check.sql`: the aggregate query, printing only three counts.
- `pairs_tab_rejected.jsonl`: the same rows with the third row's `rejected`
  set to a tab (`\t`), for the whitespace check.
- `pairs_missing_rejected.jsonl`: the same rows with the `rejected` field
  absent from the whole file, for the failure check.

## Run the check

From this directory, with the DuckDB CLI on `PATH`:

```bash
duckdb -readonly -csv < check.sql
```

Expected output:

```csv
rows,complete_pairs,incomplete_pairs
3,2,1
```

The same query handles tabs and newlines on either side. With the third row's
`rejected` changed to a tab, it still counts the tab-only answer as
incomplete:

```bash
sed 's/pairs\.jsonl/pairs_tab_rejected.jsonl/' check.sql \
  | duckdb -readonly -csv
```

Expected output:

```csv
rows,complete_pairs,incomplete_pairs
3,2,1
```

The summary contains counts only. Confirm the dummy answer string is absent:

```bash
duckdb -readonly -csv < check.sql | grep -F 'DUMMY_ANSWER_SENTINEL'
```

That command should exit 1 and print nothing.

## Check that a missing field fails clearly

A file without the `rejected` field must not be reported as a clean export.
Point the same query at the second fixture; DuckDB stops at the binder check
with a nonzero exit and prints no counts:

```bash
sed 's/pairs\.jsonl/pairs_missing_rejected.jsonl/' check.sql \
  | duckdb -readonly -csv
```

Expected error (and no CSV output):

```text
Binder Error: Referenced column "rejected" not found in FROM clause!
```

The exporter itself is unchanged; this is only a saved-output check.
