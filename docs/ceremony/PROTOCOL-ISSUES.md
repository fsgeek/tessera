# Release protocol: issues to fix before anyone else runs it

Gate: no operator other than the author runs the release protocol until every item here is closed or explicitly
accepted. Collected after the rehearsals of 2026-11-26 and 2026-11-28. The production sitting for release 1 uses the
sheets as verified on 2026-11-28 (`main` 8570c49) and does not wait for these fixes; changing a checked, printed
sheet days before signing is a larger risk than the issues it would fix.

## From the author (operator's notes on the printed sheets, 2026-11-28)

1. **Every `lsblk` needs `sudo` on Tails.** The sheets give it without. (Author's marginal note.)
2. **Put the value to confirm at the step that confirms it.** "The value above" makes no sense on a multi-page
   printout, and flipping back and forth across pages is slow and error-prone. Each step carries its own expected
   value, even if that repeats a value from the table.
3. **Part 2 is typed by hand.** Part 1 can be copied and pasted from the sheet's markdown (after checking it against
   the printout); the offline session has no copy of the instructions. So every command in Part 2 must be short and
   typeable, and the sheet should say plainly that it is typed.
4. **Prefer screenshots (phone photos of the screen) to handwriting** for values and outputs: they can be captured and
   preserved. The author's untested hypothesis: OCR of a captured screen is no worse than OCR of a photographed
   handwritten sheet. Handwriting stays for what is a human act, not a transcription: the approval yes/no and the
   change-list digest the author attests to having read.
   **Strengthened 2026-11-29 (author):** "I trust the photos more than _this_ gardener's ability to write a 64
   character hex value down correctly." Every hex value becomes **[PHOTO]**, not **[WRITE]**; the hand writes only
   decisions and short identifiers (first and last 8 characters, if any).

## From the steward

5. **A sheet rewinds when the operator checks out the source commit.** Sheets are committed after the commit they
   describe, so `git checkout <source>` replaces the sheet in the working tree with an older one. It caught the author
   and, the same day, the steward's own verification script. Fix: keep the sheet outside the release tree, or tell the
   operator to copy it out before the checkout.
6. **The sheet names don't say which is which.** `release-v1-1-SHEET.md` (production) does not say production;
   only the rehearsal sheet names its purpose.
7. **Platform assumptions were never tested before a sitting:** mempool.space over Tor (never answered; decision 7),
   `gpgv` in Tails (absent since Tails 7 / Debian 13; decision 3). Tails changes between sittings; a short platform
   check (tools present, explorers reachable by the route the sheet uses) belongs before each sitting.
8. **Values were copied when they should have been computed:** a stale `release_tool.py` hash (2026-11-26), and a
   script change that needed a new candidate (2026-11-27/28).
9. **Sheet values are checked by the operator, mid-sitting, first.** The steward now checks every value against a
   fresh GitHub clone before the author prints (2026-11-28); that should be a script that runs on every sheet change,
   not a habit.
10. **Keys are named two ways** (runbook and profile number them; the ceremony letters them). Mapped in the runbook
    (2026-11-27); the profile's registered text still says "YubiKey 2".
11. **The sheets have no place to record a deviation** (the 2026-11-28 timeout edit, a `sudo find`, running apt's
    helper by mistake). Each part needs a short deviation log: what, when, why, and what was restored.
12. **Sticks of one make can share a "serial", which defeats the INPUT/OUT identity check.** At the 2026-11-28
    rehearsal GNOME Disks showed only one of INPUT and OUT while `sudo lsblk` showed both (author). The OUT stick
    reports serial `SMI_USB_DISK-0:0` (seen on the NUC), a controller string, not a unique number; udisks merges
    drives of identical vendor/model/serial, which would explain Disks. Consistent with the author's account: at
    the 2026-11-28 rehearsal INPUT and OUT came from the same box of bulk sticks; the 2026-11-10 ceremony, which
    used a Lexar and a Kingston, had no such problem (not yet shown with `lsblk` on both bulk sticks together). The sheets and `sign-release.sh` tell the sticks apart by serial, so with such sticks that check
    passes without distinguishing anything. Rule: on the Pangolin in the offline session, before the script, insert both and run
    `sudo lsblk -o NAME,SERIAL,MODEL,UUID`; the two serials must differ (photograph it). Never on another machine:
    INPUT may not enter an everyday computer, nor OUT any computer (the steward first advised the laptop, 2026-11-29,
    and corrected it before the sitting). If they match, the physical labels are the identity check.
    Different makes help but do not guarantee it: `SMI` is Silicon Motion, a controller sold inside many brands.
    Proposed fix (author's observation, 2026-11-28: the two bulk sticks' FAT serials differed): identify INPUT by its
    FAT volume serial (`lsblk` UUID column, set when Part 1 formats it), not the device serial. It is unique per
    format on any hardware. Like the device serial it is settable by software, so it guards against mixing up the
    sticks, not against a forger; that is the check's purpose.
    Workarounds used: 2026-11-26, INPUT copied to `/tmp/INPUT` and symlinked (the eject and serial checks then saw
    the RAM copy, not the stick; the run stopped at gpgv first); 2026-11-28, INPUT mounted by hand at
    `/media/amnesia/INPUT` (sound; contents were hash-checked).
13. **"Your laptop" is ambiguous: the Pangolin is a laptop.** On 2026-11-29 the author ran Part 0 on the Pangolin under
    Tails (Tor; blockstream answered HTTP error, curl 22), because the sheet says "your laptop". The same slip happened
    on 2026-11-06. Name machines by role and hostname, never "laptop".
14. **"Eject OUT, then shut down" is redundant** (author, 2026-11-29): the script has already synced, read back and
    compared every file on OUT, and shutdown unmounts cleanly. Keep one instruction: "shut down; remove OUT once the
    screen is dark". Fewer steps, same protection (the author followed it exactly at production, as he should have).
15. **`check` prints the 72 header pins as one wrapping block** (author, 2026-11-29): "for a human, a large blob of text
    looks like noise and de-noising it is possible but creates cognitive load." Print one run of six per line, as the
    sheet already lays them out, so the screen and the sheet line up. The output is `release_tool.py check`'s, and the
    tool is part of the archive: this changes in release 2, not on a sheet.
