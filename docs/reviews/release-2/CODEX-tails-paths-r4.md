**HIGH — None.**

**MEDIUM**

- `docs/ceremony/sign-release.sh:305` — `remember_sudo` changes sudoers **before** `session_checks` establishes that the machine is offline. A mistaken networked Tails boot receives the relaxation even though the ceremony subsequently refuses to proceed. Move the unprivileged network checks at lines 157–163 ahead of `remember_sudo`. The accepted cost explicitly assumes an offline session.
- `docs/ceremony/release-v1-2-NOTES.md:486–487`, `docs/ceremony/sign-release.sh:290,295` — Four hours is a **renewable inactivity timeout**. Each successful `sudo -v` in `load` refreshes it. The override applies to `amnesia` throughout the boot, with separate authentication records per terminal under sudo's default configuration. Other terminals can establish their own four-hour caches. State the actual exposure in the acceptance record. [sudoers(5)](https://manpages.debian.org/trixie/sudo/sudoers.5.en.html)

**LOW**

- `docs/ceremony/release-v1-2-DRYRUN-SHEET.md:266–267`, `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:298–299` — The prompt counts are correct on a fresh boot. Replace “same terminal window” with “same terminal tab” and describe the four hours as inactivity since the last successful sudo.

**Verified at `787feca`**

- The Tails identity check precedes any sudoers write. It relies on the integrity of `/etc/os-release`.
- Stubbed failures of `tee`, `sudo -v`, and `sudo -n true` all stopped execution correctly. A successful write survives subsequent failure until shutdown.
- Separate Bash processes in the same terminal share the default per-terminal credential record. `load` works as intended.
- Both sheets correctly predict one password prompt in 2.1 and two in 2.3.

Read-only review. No real sudo invocation or independent Tails boot.

publish after fixes