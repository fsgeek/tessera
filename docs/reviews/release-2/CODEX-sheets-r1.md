# Release 2 ceremony review

**I would hold the dry run for corrections.** The signing design is substantially sound, but the restore test, custody transitions, pre-print verification and production approval procedure have consequential gaps.

I reviewed the draft at `6deccd3`, including the steward’s rulings and the release 1 signing-script diff. Read-only throughout. No files changed, network calls, key generation or signing.

## HIGH

**H1. A restore can pass without demonstrating that the passphrase works.**  
`sign-release.sh:230–250`, `release-v1-2-NOTES.md:29–32,163–164`, production sheet `372–384`.

The script establishes that the filesystem mount ID changed and the LUKS UUID stayed the same. Neither establishes that the encrypted mapping was closed and reopened, or that the operator re-entered the passphrase.

An operator can unmount and remount the filesystem while its encrypted mapping remains open. The restore can then reproduce the fingerprint and verify a signature without testing recovery from locked media. A remembered passphrase creates a related problem.

The steward’s same-boot ruling is workable, but its stated justification overclaims what the script establishes. Require evidence of the locked intermediate state, fresh manual unlocking without saved credentials, and a subsequent restore. Exercise this distinction deliberately in the dry run.

**H2. Four successful copy and restore records do not establish four surviving copies.**  
`sign-release.sh:206–227,230–259,263–266`, production sheet `357–411,469–472`.

The state tracks operations by logical label. Nothing invalidates a successful restore when its physical medium is subsequently reformatted.

A tired operator restores SLH-1, sets it beside the unused sticks, then accidentally formats it as NEXT-1. The remaining steps can all pass. The record reports two SLH copies although only SLH-2 survives. Both SLH sticks could suffer this fate.

The different LUKS UUIDs would look entirely correct because formatting creates new UUIDs.

Separate completed media physically from unused media. Establish a final inventory reconciliation that demonstrates the four expected encrypted volumes still exist before signing. Protocol issue 12 remains open in this respect.

**H3. Production can publish the new authentication channel values before establishing that the release is usable.**  
Production sheet `473–483`; A14 `115–133,150–155`.

The author publishes the SLH fingerprint, then the owner performs acceptance. The last sentence says any failure means a new sitting and nothing is published.

Suppose both channels now name key K, but the NUC subsequently refuses the release. A fresh sitting generates K′. The ceremony has already created public authentication evidence for K, with no procedure for retaining K, withdrawing it, correcting the channels, or reconciling those records.

Separate pre-publication cryptographic validation from channel publication and final channel-based acceptance. Define recovery after each irreversible step. A failed release check should not automatically cause replacement of an already authenticated key.

**H4. The production change-approval procedure cannot work after a source change.**  
Production sheet `157–177`; `release_tool.py:269–281,313–314`; notes `47–50`.

Production requires the change-list digest to match the dry run before branching on whether the source commit changed. The change list embeds the source commit itself.

I confirmed this directly with an in-memory computation:

| Source | Whole change-list SHA-256, abbreviated |
|---|---|
| `27c161b` | `4a467733…f8d05fa7` |
| `6deccd3` | `8fd65ba3…6fbbf1f5` |

The second commit is merely an OTS stamp. Both lists report four changed files.

Even an otherwise irrelevant commit makes the comparison fail. Additionally, the changed-source branch relies on the potentially changed `release_tool.py` to describe its own changes, without repeating the dry run’s independent reading of the actual scripts.

Branch before comparing the old digest. Independently inspect changed executable inputs, and approve the new change-list digest explicitly.

**H5. The pre-print checker can certify an incorrect sheet.**  
`release-v1-2-values.sh:25–34,48–63`; notes `69–79,104–105`.

There are several independent false-success cases.

- A correct archive digest in the table satisfies `grep` even if the digest at the signing prompt is wrong.
- A stale checkout commit can survive because the expected commit appears elsewhere.
- A failed network baseline can be hidden by the final successful `tee`. There is no `pipefail`.
- An unfilled template produces a warning rather than failure.
- With no sheet arguments, the script can return success without checking a sheet. The production sheet’s example at `26` omits the sheet argument.

Protocol issues 8 and 9 therefore remain materially open. Validate each required occurrence in context, require the intended sheets, and propagate every failed computation.

## MEDIUM

**M1. The steward’s Tails upgrade ruling conflicts with A14.3 and both sheets.**  
Notes `173–175`; production `122–123,151–153,345–348`; dry run `139–142,473–474`; A14 `170–172`.

A platform self-test on a replacement image does not repeat the encrypted-media workflow, signing-session environment or restore procedure. The sheets require the dry-run version while the ruling permits changing it.

Retain the rehearsed image or repeat the relevant live-boot rehearsal on the replacement. Record an image identifier sufficient to establish which image was used. A version string alone is weaker evidence than the notes suggest.

**M2. The signed statement cannot satisfy the steward’s bootstrap-record ruling as written.**  
Notes `169–170`; `reanchor-template.txt:23–36`; production `413–420,477–482`.

The ruling says the statement names the second leg’s bootstrap record by hash. The template names release 1’s record only. The second leg’s record is written after the statement is signed.

This is a chronological impossibility under the current procedure. I would have the later bootstrap record name the signed statement and release 1’s bootstrap record by hash. That satisfies A14’s direction of reference without a circular dependency. The steward should explicitly correct the ruling.

**M3. The statement's substantive claims are outside the computed-values check.**  
`release-v1-2-values.sh:21–34`; notes `81–91,176–178`; template `11–31`.

The script hashes the template as a file. It never independently establishes the truth of its contents.

For example, a stale inventory count, incorrect cutoff-head hash or witness result can be incorporated into a perfectly matching template digest and signed.

The proposed inventory also describes receipts retained in the results bucket, while the statement claims receipts issued before the cutoff. Those populations need reconciliation or an explicit qualification.

I independently confirmed the existing release 1 archive digest, detached-signature digest, source commit and release public-key file digest. Those particular printed values agree with the repository evidence.

**M4. The signing script applies the Tails `lsblk` lesson only on paper.**  
`sign-release.sh:52–58,85–89,140,211–216,236–237,373`; `PROTOCOL-ISSUES.md:10`; notes `97,140–156`.

The sheets use `sudo lsblk`. Every internal invocation is unprivileged.

If the previously observed Tails restriction applies here, INPUT identification or encrypted-volume identification fails. More seriously, an unsuccessful `disk_of` is silently skipped during the internal-disk check.

The reported stubbed rehearsal bypassed exactly these functions. Exercise the real helpers on Tails and make inability to establish the required storage facts a failure.

**M5. Private-key removal and session isolation are asserted more strongly than checked.**  
`sign-release.sh:77–90,241–257,355–361,368–370`.

I found no ordinary intended path that copies either private key into OUT or transmits it over the network. The explicit output selection is good.

There are nevertheless gaps:

- Removal of the temporary restored private-key directory is unchecked.
- A restore is recorded as successful before NEXT cleanup completes.
- OUT checks only the two primary private-key filenames.
- The session permits other mounted USB storage, including an accidentally retained unlocked key stick.
- Several environment checks interpret command failures as empty results.

Consequently, the script can announce that only the encrypted sticks hold the key while an additional accessible copy remains. Check cleanup before committing success, enforce the expected mounted-media inventory, and qualify the claim about keys leaving memory.

**M6. A failure after writing OUT can give a false assurance that nothing left the session.**  
`sign-release.sh:40–42,391–399`; production `330–332,450–461`.

If the state save at line 397 fails, OUT has already been written, synced and compared. The generic failure handler reports that nothing has left the session.

The independent manual inspection also lacks an explicit quarantine instruction for unexpected contents unless the script itself announced quarantine.

Once writing begins, every unsuccessful exit needs the same quarantine disposition, including interrupted execution and failed manual checks.

**M7. Production does not explicitly verify the exported statement signature or complete its publication evidence.**  
Production `446–451,477–483`; dry run `460–464`; A14 `116–130`.

The dry run independently verifies the statement on the NUC. Production does not specify that check. The production OUT comparison also omits comparison of the statement signature’s digest against step 2.14.

The owner’s checklist should explicitly require independent statement verification, agreement with the photographed fingerprints and hashes, publication of the DER key in the bootstrap record, and publication and OTS stamping of that record. Presently the explicit stamping instruction covers the statement and signature.

**M8. The ceremony evidence does not establish all A14.3 prerequisites.**  
Dry run `440–464`; production `477–483`; notes `137–156,181–188`; A14 `162–172`.

Part 3 exercises useful acceptance cases, but the nine release-format vectors are not the full A14.3 acquisition and independent first-acceptance matrix.

The remaining cases can be established by separate test evidence. There is no need to perform them all by hand during the ceremony. The publication checklist should identify the qualifying results, tested source commit, independent test authorship and unresolved cases.

Likewise, the exported `record.txt` at `sign-release.sh:382–390` records copy UUIDs but omits the individual restore outcomes. The photographs can supply that evidence if they are explicitly retained and indexed against each copy.

**M9. The keyless dry run cannot exercise the production P-256 branch.**  
Dry run `13–18,407–415`; `sign-release.sh:299–328`; notes `155–156`.

The notes say the dry run must test signing mode with YubiKey B. The sheet expressly excludes it.

The production branch includes card discovery, serial and fingerprint parsing, PIN handling, touch, removal and subsequent verification. Much of this was exercised at release 1, which is useful historical evidence.

Keep the rehearsal keyless as required by the brief. Record this residual explicitly, distinguish inherited release 1 evidence from current-image evidence, and provide a production stop procedure if that branch fails.

**M10. Shell pipelines can turn an unsuccessful check into apparent success.**  
`sign-release.sh:47,83–87,217,341–346,391–396`; `release-v1-2-values.sh:17–19,44–50`.

Examples include:

- `sha256sum | cut` can return success with an empty digest.
- `gpg --verify | awk` discards GnuPG’s exit status.
- `grep` errors during the staged private-key inspection are treated like absence of a match.
- Failed directory listings can look like empty directories.
- The values script does not check `mktemp -d` before using its result.

Check producer exit statuses explicitly and validate expected output forms. A blanket addition of `pipefail` needs care because several existing pipelines deliberately stop consuming input early.

## LOW

**L1. Expected values are still displaced from their confirmation steps.**  
Production `264–266,294–296,380–384,403–411`; dry run `256–257,283–286,388–396`.

The ORCID comparison refers back to the table. INPUT uses an abbreviated public-key digest. Several restore steps rely on earlier instructions, and the dry-run NEXT restores omit explicit insertion and unlocking instructions. Protocol issue 2 is only partly closed.

**L2. The script tells the operator to shut down before the sheet’s independent OUT inspection.**  
`sign-release.sh:399`; production `453–463`; dry run `426–436`.

An operator following the terminal can skip step 2.17. The terminal should direct the operator to the independent inspection first.

**L3. Part 3 is partly pseudocode and lacks its own deviation log.**  
Dry run `440–474`; `PROTOCOL-ISSUES.md:39–40`.

`--archive A` is not an executable reference to the archive path described above it. Several subsequent commands are described by modification rather than printed in full. The owner can reconstruct them, but that introduces needless ambiguity in the evidence-producing portion of the rehearsal.

**L4. The draft’s fixed part count will become stale when the remaining deliverable lands.**  
Production `207,345`; dry run `199,328`; notes `181–187`.

The current archive has 31 parts. Shipping `first-accept.sh` as an additional archive member changes that count. The values checker can catch the `check` output while missing a stale offline `INSPECT PASS` expectation.

## Checks that held

- **Same archive bytes.** `sign-release.sh:297–354` uses the same private in-memory archive pathname for both signatures, verifies both against it and checks the archive digest before and after. I found no ordinary operator sequence producing accepted signatures over different archives.
- **OUT selection.** The production staging list contains six intended public artifacts. NEXT’s public key is also excluded as ruled.
- **Pin formatting.** The `release_tool.py:431–439` change is confined to presentation. I rebuilt the current archive in memory and compared its `check` output with both sheets. All fixed lines matched, including the 212 heights in 34 consecutive runs.
- **Shell syntax.** Both scripts passed `bash -n`. This does not establish their behavior on Tails.

The existing drafts also acknowledge unfinished release content and an unsigned A14. I have treated those as declared prerequisites, separate from the defects above.

The main concern is that the ceremony can produce convincing evidence of stronger recovery and custody guarantees than it actually tested. The same-boot design and keyless rehearsal are both defensible once those distinctions are enforced.

**ready after fixes**

