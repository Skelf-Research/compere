WITH pairs AS (
  SELECT
    trim(replace(replace(replace(coalesce(chosen, ''), chr(9), ' '), chr(10), ' '), chr(13), ' ')) AS chosen_text,
    trim(replace(replace(replace(coalesce(rejected, ''), chr(9), ' '), chr(10), ' '), chr(13), ' ')) AS rejected_text
  FROM read_json_auto('pairs.jsonl', format = 'newline_delimited')
)
SELECT
  count(*) AS rows,
  count(*) FILTER (
    WHERE chosen_text <> '' AND rejected_text <> ''
  ) AS complete_pairs,
  count(*) FILTER (
    WHERE chosen_text = '' OR rejected_text = ''
  ) AS incomplete_pairs
FROM pairs;
