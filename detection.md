# Four seconds across an approval boundary

At 09:32:00 UTC, E67634 matched approved change CH51010. The change expired one second later. E93075 followed at 09:32:04. I'd check the two batch manifests together and confirm the change scope before escalating. The logs show which documents were read. They don't establish what either export contained.

## Replay with Python 3

Run from this folder. The diff commands print nothing when the outputs match.

```sh
python3 run.py detection.sql --seconds 60 > replay-60.csv
python3 run.py detection.sql --seconds 120 > replay-120.csv
diff -u results-60.csv replay-60.csv
diff -u results-120.csv replay-120.csv
python3 tests.py
python3 analyze.py
```

Check for 24 passes, eight caught mutations and two True comparisons. Inspect the printed results because these scripts can exit successfully even if a comparison fails. The supplied runner loads three CSVs into SQLite. My Python comparison reads the saved results.

## Rule and decision

Count successful reads of at least three distinct restricted documents by the same actor, device and session. Include the lower time boundary and exclude reads at the export instant. Suppress an export only while an approved ticket covers all three identifiers. Keep the suppressed row for audit.

| Window | Matches | Suppressed | Review |
|---|---:|---:|---:|
| 60 seconds | 4 | 1 | 3 |
| 120 seconds | 8 | 2 | 6 |

I'd run 120 seconds in shadow mode and tag the 60-second subset. E63969 lands exactly at 120 seconds. The wider window doubles the review queue, and we have no labels to measure whether it improves accuracy. Before paging, I'd review outcomes through month end and clarify why 19 of 35 successful exports refer to document IDs when the schema calls for batches.
