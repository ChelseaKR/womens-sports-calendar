# Incident: live listings went past the 30-hour SLA after a test failed on its fixture date — 2026-12-01

**Severity:** SEV2 · **Status:** Resolved · **Related issue:** #113

## Summary

The nightly pages build on 2026-12-01 failed in its test step, so nothing was
published and the previous night's site stayed live. The code had not
changed since the night before (`3f7f39f` both nights). One test,
`tests/test_measure_gap.py::test_main_writes_counts_only`, checks that the
gap report never writes a fixture game's date, `2026-12-01`. The test called
`main()`, which reads the wall clock and writes the run date into the report.
On 2026-12-01 the run date was that string, so the check failed. The listings
passed the 30-hour SLA at about 14:29 UTC, and `freshness.yml` opened #113.
The next nightly build, on 2026-12-02, ran the same commit on a different
date, passed, and published. No games were removed from anyone's calendar.

## Timeline (UTC)

| Time | Event |
|---|---|
| 2026-11-30 08:24 | Last good publish (pages run 46381393720 at `3f7f39f`); listings `fetched_at` 08:28:48. |
| 2026-12-01 08:28 | Nightly pages run 46607312188 starts at the same commit, `3f7f39f`. |
| 2026-12-01 08:30 | `make test` fails: `test_main_writes_counts_only`, `AssertionError: 2026-12-01` (1 failed, 1366 passed). Deploy and IndexNow skipped; the previous deploy stays live. |
| 2026-12-01 ~14:29 | Listings pass the 30-hour SLA. |
| 2026-12-01 15:17 | `freshness.yml` (run 46677331362) opens #113 (listings 30.8 h old). |
| 2026-12-02 08:27 | Nightly pages run 46841405689 starts, again at `3f7f39f`. |
| 2026-12-02 08:31 | The run passes and deploys; the listings are current again. |
| 2026-12-02 15:16 | `freshness.yml` passes. #113 stays open, because the workflow never closes its own issue. |

## Impact

- The listings were about 48 hours old at their worst, about 18 hours of it
  past the SLA.
- Calendar subscribers kept every game from 2026-11-30. A game added, moved
  or cancelled at the source in that window reached subscribers a day late;
  how many, if any, was not measured.
- Nothing was published wrong. The build failed closed, as it should.

## Detection

`freshness.yml` caught the SLA breach about 48 minutes after it began and
opened #113. The failed pages run at 08:30 raised nothing beyond its own red
status, the same gap the 2026-11-18 postmortem names. Nothing was done about
#113 by hand: the next scheduled build fixed it by running on a different date.

## Root cause

A test that depended on the calendar. `test_main_writes_counts_only` patched
`measure()` to use the fixture sources, but passed it the wall-clock date and
time `main()` reads. Two things followed:

- On 2026-12-01 the report's own `generated_at` and `counted_from` held the
  string `2026-12-01`, the fixture date the leak check looks for, so the test
  failed for one day only.
- From then on the fixture's December games were in the past on every run,
  so the report counted no shared games at all. The leak check still passed,
  but it was checking a report that never saw the fixture's dates. Measured on
  2026-12-19: 2 shared games with the date pinned to 2026-11-06, 0 with the
  real date.

The pages workflow runs the whole test suite before it builds, as it should,
so this test bug stopped the data refresh.

## What went well

- The failed build kept the last good deploy live; nothing wrong was published.
- The freshness check caught the breach within the hour.
- The run log named the failing test and the exact string.

## What went poorly

- A test read the wall clock, so it failed on one date and then quietly checked nothing.
- A failed nightly publish again produced no alert of its own.
- `freshness.yml` again left its stale-data issue open after the listings recovered.

## Action items

| Action | Owner | Due | Tracking issue |
|---|---|---|---|
| Pin `test_main_writes_counts_only` (and the other `main()` tests) to the fixture's date, and assert the report really counts the fixture's games | Agent | Done on branch `fix/measure-gap-clock-2026-12-19` | #113 |
| Open an incident issue when the nightly pages run fails, not only when the SLA passes (carried over from 2026-11-18) | Chelsea | Proposed, not scheduled | none yet |
| Let `freshness.yml` close its own `stale-data` issue when a later check passes (carried over from 2026-11-18) | Chelsea | Proposed, not scheduled | none yet |

## Related

- docs/incidents/2026-11-18-stale-listings-503.md
- Pages runs 46607312188 (failed) and 46841405689 (recovered)
- Freshness run 46677331362
