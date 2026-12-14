# Disposition of Codex r7 (alert mail; steward, 2026-12-14)

- **HIGH, the alert could quote subjects, alarm names and history:** fixed by design. The alert is no longer filtered
  from the report. Each check records a reason with `why` at the point where it decides, as a fixed label plus a
  number (for example "watcher findings (D1-D7): 3" or "alarm mail: 2 messages, 0 withheld"). No report line, mail
  subject, alarm name or log text goes into the alert.
- **MEDIUM, a bare manual run took the scheduled branch:** fixed. The mode is explicit: `--scheduled` (passed by the
  timer unit; the installer was updated) or a number of hours (manual, which never touches scheduled state or sends).
  No argument is a usage error (exit 2).
- **MEDIUM, early failures skipped the alert:** fixed. One `trap ... EXIT` handler sends for every non-zero end of a
  scheduled run, whatever the exit path. With no reason recorded, it says "the run stopped before recording a reason".
  Residual: a failure before the mode is parsed (creating the state directory) exits before the trap is set. That
  shows only in `systemctl --user --failed`.
- **LOW, one event can alert on two consecutive days** (the 26 h minimum window overlaps): accepted. A repeated alert
  is better than a missed one.

Tested with a harness copy (AWS forced to fail, the send replaced by a file): the alert lists only fixed labels; the
manual run sends nothing; a bare run exits 2.

## r8 (2026-12-14)

Codex r8: every r7 finding ANSWERED, except the pre-trap state-directory failure (PARTIAL; recorded residual). It
checked every `why()` argument: only fixed text and digit counts. **New MEDIUM, a send failure early in the run left
no record:** fixed. A failed send is always written to stderr (the systemd journal), and to the report only after the
report has been published (`PUBLISHED=1`).
