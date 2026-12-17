#!/usr/bin/env python3
"""Recompute the self-repair on-time reading from commons/incidents.tsv alone.

Rule (as bin/watch-health --on-time states it): an incident counts when it opens within the
last 7 days of AS_OF. It is timely when it closes as 'repaired' within 3600 s of opening.
It is a miss when it closes otherwise, or when it is still open more than 3600 s after opening.
Opens still inside their hour are not counted yet. Rows with kind 'job' or
'repaired-before-ledger' are skipped. Output: timely/total and the share.
Usage: verify-ontime.py [LEDGER] [--as-of 2026-12-17T13:46:00Z]
Standard library only; run with -I.
"""
import calendar, sys, time

WINDOW, DAYS = 3600, 7
args = sys.argv[1:]
ledger = "/home/vlad/slime/commons/incidents.tsv"
as_of = None
i = 0
while i < len(args):
    if args[i] == "--as-of":
        as_of = calendar.timegm(time.strptime(args[i + 1], "%Y-%m-%dT%H:%M:%SZ")); i += 2
    else:
        ledger = args[i]; i += 1
now = as_of if as_of is not None else time.time()
ts = lambda s: calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ"))
opened, results = {}, []   # unit -> open time ; results: (unit, open, verdict)
for line in open(ledger):
    parts = line.rstrip("\n").split("\t")
    if len(parts) < 4:
        continue
    stamp, event, unit = parts[0], parts[1], parts[2]
    kind = parts[4] if len(parts) > 4 else ""
    try:
        at = ts(stamp)
    except ValueError:
        continue
    if at > now:
        break
    if event == "open":
        opened.setdefault(unit, at)
    elif event == "close" and unit in opened:
        o = opened.pop(unit)
        if kind in {"job", "repaired-before-ledger"}:
            continue
        results.append((unit, o, "timely" if kind == "repaired" and at - o <= WINDOW else "miss"))
for unit, o in opened.items():
    if now - o > WINDOW:
        results.append((unit, o, "miss-open"))
window = [r for r in results if now - DAYS * 86400 <= r[1] <= now]
hit = sum(1 for r in window if r[2] == "timely")
miss = len(window) - hit
print(f"as_of={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(now))} {hit}/{hit + miss} timely, {miss} missed, share {100*hit/max(1,hit+miss):.1f}")
