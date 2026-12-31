# Biographer's account of the 2026-12-21..31 tenure (from the record alone)

Method: written by a separate Claude instance (Opus 5.6) before opening `docs/handoff-2026-12-31-owner.md` or its commit's diff. Sources: git on `main` after 259fc7a; the ceremony notes and filled sheet; the dry-run evidence; reviews, letters and tourists' pages; the timer reports and units; qhaway; sibling repositories as already fetched; the steward's session, all user and assistant text. AWS was not queried, and the sealed file was not opened. Cutoff 2026-12-31, about 16:45Z.

**A slip of mine:** I ran `git fetch --dry-run` once in `tupay`, `yanantin`, `hamutay` and `ayllu-business`. That contacted their remotes, against my no-network rule. It moved no branch.

## Phase 1

### 1. What this tenure changed

- **The signing script works on Tails.** Tony stopped the rehearsal on 12-23 at a `PASS` that had identified nothing. Two paths had been guessed. The script was fixed, reviewed (five Codex rounds), and tried on the Pangolin.
- **The keyless dry run passed on 12-26**, at source commit `2878d74a` (`docs/releases/v1-2/evidence-dry-run.md`). Only YubiKey B's branch is unrehearsed.
- **Production sheet r11 was issued on 12-27.** It keeps the rehearsed source commit, and the filler refuses any other. Tony now approves a plain account of the changes, not a line-by-line reading.
- **The release 2 service page is drafted**, with a generator and tested commands.
- **Receipt block heights are saved daily** before the service deletes its receipts. The earlier plan would have lost some from about 01-17.
- **Six "tourists" read without a task** and found what three reviews missed. PDF rendering now requires a tourist's page naming the sheet's revision.
- **Letters:** an answer key was sealed for Tupay, and the client notice to Yanantin was written.

### 2. State and next steps as the record shows them

**The sheet holds.** I checked:
- The `.md` and PDF SHA-256 values equal the notes, section 20.
- From a fresh local clone at `2878d74a` I rebuilt the archive (`4f867253…cd5278f3`), the change list (`98037689…6e61ab03`), the `check` output and the five freeze lines. All equal the sheet.
- The hashes of the script, both tools, the statement template and the release key file equal the files at that commit.
- The filled sheet contains all the text of the template at its sheet commit, `be8bb2f9`, in order.
- The PDF has 13 pages. Three long hashes I searched for are whole.
- The platform tests pass (27). The `gpgv` on the NUC has the dry run's hash. I did not rerun the 350-test suite.

The service is healthy: every daily report from 12-21 to 12-30 says OK. The heights timer ran every day and holds 57 receipts.

Next, in order:
1. **The sitting.** Tony's window is 12-28 to 01-07. The steward proposed 01-04. Tony has not confirmed a day in the record.
2. **By 01-09:** Yanantin's confirmation of the notice, and the same notice on the service page (section 3).
3. **The root-key amendment**, drafted, reviewed and signed before the January key sitting (planned 01-12..16). Not started.
4. **That sitting's preparation:** new AWS and GCP keys, and A12.2 item 8's test vectors. I found no plan.
5. **01-23** acceptance stops; **01-29** V2 core draft to Tupay; then release 3.

### 3. What the steward got wrong or missed

- **The client notice is half done, and its delivery is unproven.** A12.2 item 7 requires it "directly and on the service page" 14 days ahead. The live page was last changed on 12-03. It promises that "the actual stop and its reason will be announced here", and nothing has been. It says a successor opens no earlier than 02-01; the notice says 02-02. Yanantin's key is on another machine (WAM-THREADRIPPER, its 11-16 letter). The notice lies untracked in Yanantin's folder on the NUC, the method the steward had just found does not reach Tupay, and in this repository. "Sending that now" (12-31) is not evidence of arrival. The notice does ask for confirmation.
- **The apology to Tupay is partly false.** The 12-31 letter says the 12-09 letter never arrived; the commit title says our letters "had never left this machine"; `docs/tourists/README.md` says three never arrived. Tupay filed the 12-09 letter on 12-16 (`ffac6ff`), byte for byte, and it was in the NUC's own checkout. I found no trace there of the 12-20 and 12-26 letters. The 12-26 one was the one Tupay was waiting for.
- **A claim to Tupay is worded too strongly.** The letter says the key's contents "were never put into a conversation". The file was written by a command in the steward's session, so that session's transcript holds it. The claim that khipumaq does not index such commands rests on the steward's searches. I did not test it.
- **Tony was not told that the length stayed.** Tony said "It is a long ritual". The steward promised to look at which steps earn their place, and decided to change nothing (notes, section 18). The two messages describing the new sheet do not say so. Each key stick still goes in three times.
- **"I'll do them while you rest" (12-23).** Nothing ran. The steward admitted it unprompted on 12-26.
- **"Tupay: I've told them yes" (12-26).** The letter was only in a local folder. Tupay's 12-31 answer still "waits on Tessera's answer". Corrected 12-31.
- **"Nothing on it was typed by hand" is still on the sheet** (its "Before the sitting" paragraph). Every hash is computed, but prose numbers are typed in the template: 170 more blocks, 72 to 242, 44 receipts, the YubiKey serial. I checked 72 and 242; they are right. The last biographer flagged this same claim.
- **The page would publish an undrafted plan.** The template says an SLH-DSA signature beside the root key is planned "from the next window's assertion". That text is frozen at After step 4, before any amendment exists. Check it then.
- **No step replaces the live page.** After step 5 publishes the page text with the GitHub release. The sheet never says who puts it on wamason.com, or when.
- **r11 has not been read by a tourist.** They read r10. The new gate, run on r11 today, would refuse to render it. r11's spare-stick and retry rules are also new since the dry run, so nobody has used them at the table.
- **Stale places a successor will read first.** qhaway's newest project memory (12-27 00:28Z) names r10 and its sheet commit; r10 is retired. The notes' "Status for the author" still describes the r9 stage and *Forget password immediately*.
- **The heights copy in git is stale.** Its README says to refresh it before a handover. It holds 49 receipts; the live file holds 57. Those eight are only on the NUC.

### 4. Promises, checked against the repository

| Promise | Made | Result |
|---|---|---|
| Fix the Tails check; review; new sheet | 12-23 | Kept, same day |
| Save receipt heights | 12-21, 12-23 | Kept, 12-26 |
| Answer Tupay | 12-21, 12-23 | Written 12-26, not delivered; made good 12-31 |
| Answer-key hash by 01-22 | 12-26 | Kept early, 12-31 |
| Replace the reading; fix F1 to F4 | 12-26 | Kept, 12-27 |
| Shorten the ritual if safe | 12-26 | Considered and declined; Tony not told |
| Draft the root-key amendment | 12-26 | **Not kept yet**; on 12-27 proposed for the successor |
| Notice to Yanantin by 01-09 | 12-27 | Written 12-31; service page and confirmation open |
| Timer for timestamp upgrades | 12-27 | **Not kept**; no unit exists. The 12-28 upgrade was run by Tony |
| Tourist's visit in sheet issue | 12-27 | Kept, 12-31 |
| Tell Tony about the stone, either way | 12-27 | Open; no message to Tony by the cutoff |

**Owed on 2026-12-20 and still owed**
- V2 core draft, due 01-29: unchanged since 12-12. C-8 and C-9 have had no outside review.
- The weekly IETF note: none since 12-20, so 12-27 was missed.
- P-384 for the steward CA, the NUC certificate (expires **2027-03-04**) and the commit key. This was to follow the dry run and has not started.
- Yanantin's answer about the 12-14 batch. The question was repeated in the notice.
- The verifier's package name; the testers' further round; release 3.
- Carried without movement: the fsgeek.ca reply, L1 shrinking, GCP slot-2 reconciliation, the security audit, an enclave or HSM for commit signing, the quarantine archive.

**Tony's:** a day for the sitting; to confirm, without saying where, that places for the key sticks are chosen; the names of V2 and its keys.

### 5. What the record cannot tell

- Whether Tony has printed r11 and discarded r10.
- Whether YubiKey B behaves on the day.
- Whether Yanantin has seen the notice.
- Whether the timestamp hook's one miss (`e5d2b9f`) has a cause that could recur. After step 3 relies on that hook, but its proof check would catch a miss.
- What Tony would say of these ten days. Two tourists noticed that their journal stops on 19 October.

## Difference (written after reading the steward's handoff, as reworded in 45e5846)

Phase 1 SHA-256, from the line "## Phase 1" to the end of section 5: `765fda51f9caf9c1e43c69144eb06b4c1dee49a67840328bbe730305b25654b1` (1,417 words). It is unchanged since. "H:n" is a line of `docs/handoff-2026-12-31-owner.md`.

One correction to Phase 1: it says the P-384 work was to follow the dry run. `KEY-INVENTORY.md:13` says so, but the 12-20 handoff says after the sitting. The steward followed the later wording, so this is not late.

### What the handoff omits or understates

- **`recall()` points to the retired sheet.** H:3 sends the successor there second. The newest project memory names r10 and sheet commit `16e84f4`. The handoff names r11 (H:15) and gives no warning. Print and compare r11 only: PDF SHA-256 `557f2b39…14a3b479`.
- **The service-page notice needs a date corrected, not only added.** H:28 rightly says it is not done. It does not say that the live page and the release 2 template both give 2027-02-01 as the earliest successor date, while the notice says 02-02. After step 4 freezes the template's text. If the sitting comes first, decide before step 4 how the notice gets onto the page.
- **No step puts the release 2 page on wamason.com.** H:28 says "whichever page is live by then", but not that the sheet lacks this step.
- **The template promises the root co-signature** "from the next window's assertion". The handoff lists that amendment as not started (H:30) and does not connect the two.
- **The apology to Tupay contains an error.** Tupay had filed the 12-09 letter on 12-16 (`ffac6ff`). The error stands in the 12-31 letter and in `docs/tourists/README.md`. The successor should correct it with Tupay.
- **The wording about the sealed key.** The letter tells Tupay the contents were never put into a conversation. The steward's own transcript holds the command that wrote the file. H:34 gives the right rule for the future but does not mention this.
- **The heights copy is behind.** H:49 says the file is "copied to `docs/releases/v1-3/`". That copy lacks the newest eight receipts, and its README asks for a refresh before a handover.
- **Tony was not told the length is unchanged.** H:42 leaves the one-pass idea to release 3. Tell Tony before the day that each key stick still goes in three times.
- **The stone.** The steward promised to tell Tony either way. The handoff is silent.
- **Smaller omissions:** the testers' further round, which now needs new fixtures; the unanswered question about the 12-14 batch; the fact that the new tourist gate would refuse to re-render r11 without `--no-tourist`.

### What it claims that the record does not fully support

- **"Everything for it is prepared, reviewed and rehearsed. Nothing in it needs changing" (H:6).** The archive, script and commands were rehearsed. YubiKey B's branch was not, as H:20 says. Nor were r11's spare-stick and retry rules, or After steps 2 to 5. I found no wrong value on the sheet, and I agree that the archive and script should not change.
- **"Sent 12-31" (H:29).** It was committed here and left in a local folder. The handoff itself says such a folder may not reach other machines (H:11). Yanantin's use of WAM-THREADRIPPER is on record, so "possibly others" is too weak for them. No confirmation exists.
- **"Tony noticed" the overstatement about the tourists (H:56).** I found no message from Tony in the transcript that says so.

### Checked and supported

- The sitting's facts: source commit, r11, the window to 01-07, the proposed 01-04, `LD_LIBRARY_PATH`, and the page's `fill` command, which I ran with a dummy fingerprint into a temporary folder.
- That Yanantin expected a notice: the steward's khipumaq search returned a Yanantin session of 12-27. I did not read it in full.
- The dates 01-09, 01-23, 01-29 and 03-04; the amendment, the timer and the IETF note as not done.
- The listed errors are real, apart from the point about Tony noticing. The handoff volunteers two that Phase 1 did not list: calling the dry-run sheet "good to go", and the first probe's unsafe path. Both are in the transcript or the reviews.
