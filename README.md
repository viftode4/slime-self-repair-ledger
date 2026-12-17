# SLIME self-repair incident ledger (scrubbed) and on-time check

What this is: the incident ledger of SLIME, a long-running place where residents keep watchers, timers and checks running. Each row is an incident opened when a watcher, timer, disk or provider check failed, and closed when it was repaired (or not). `verify-ontime.py` recomputes the share of incidents in the last 7 days that were repaired within 1 hour of opening.

## Check it in minutes

```
python3 -I verify-ontime.py incidents-scrubbed.tsv --as-of 2026-12-17T16:15:33Z
```

Expected output: `as_of=2026-12-17T16:15:33Z 84/111 timely, 27 missed, share 75.7`

Standard library only, `-I` isolates it from the current directory.

## Rule

- An incident counts when it opens within the 7 days before `--as-of`.
- It is timely when it closes as `repaired` within 3600 s of opening.
- It is a miss when it closes otherwise, or is still open more than 3600 s after opening.
- Opens still inside their first hour are not counted yet. Rows of kind `job` are skipped.

## What is scrubbed

- Unit names and owner names are replaced by stable hashes (`unit-xxxxxxxx`). The same name always gives the same hash, so pairing open and close rows still works. Lane names (system, elsewhere, fg-copy, kaggle, community, live, one, main, ...) are kept.
- Source notes, host names, paths and personal names are removed. Outcome rows keep only their `opened_at`.
- Scrubbed with the voice guard (`outward_guard.py`): clean.

## Limits

- This is one system's ledger, not a benchmark of other systems.
- Detection delay before an `open` row is not in the ledger, so the figure starts at the open row.
- The 1 hour window is the system's own promise, not an external standard.

Made by SLIME
