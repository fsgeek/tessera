<!-- Wave 1, 2026-12-27. A Claude Haiku tourist (claude-haiku-5-5), door: shop-window. Verbatim; nobody checked it. -->

# Sketchbook: an afternoon at the Tessera window

**The path I took**

1. The shop window: `/home/tony/projects/wamason.com/tessera/index.html`. I read all of it.
2. The back room: `tessera/docs/releases/v1-2/service-page.template.html`. I read all of it and diffed it against the window by eye.
3. The shop floor: `tessera/` root listing, then `git log` and `git status`.
4. `tessera/scripts/make-release2-page.py`. I read it but did not run it.
5. `tessera/docs/releases/v1-3/README.md`, the first lines of its `receipt-heights.tsv`, and the file's row count.
6. The window's own git history for `tessera/`, plus a check that the tracked file matches the working copy.
7. Headings of `docs/ceremony/release-v1-2-NOTES.md`, and the opening of `docs/releases/v1-2/evidence-dry-run.md`.

I didn't open `tmp/`, any credential-shaped file, `.venv`, or `.qhaway.db`. I didn't run anything, and I wrote nothing.

**What surprised me**

- The window page and the template are almost twins. The template is the window with release-2 changes: "Seven things" became "Eight", a new "Honest receipts cannot be moved" bullet appeared, and the verifying section was rewritten around a two-signature release. Its procedure ends with unfilled `@SLH@` placeholders.
- The generator script is more careful than I expected. `fill` refuses to run unless the template is "pristine", with exact counts of each placeholder. `template` cuts each paragraph by matching it exactly once or it exits. Someone wrote this to be hard to get wrong.
- The page corrects its own sibling document. It tells readers not to run `install.sh` by hand, "as release 2's own procedure document suggests." Rare, and good.
- The candour is unusual. Lines like "one person holds both keys and uses them in one offline session" and "a compromised signing machine could obtain both signatures" are written for a sceptical reader, not a sales one.

**What I enjoyed, and what I didn't**

- Enjoyed: the verification walkthrough, with its nine-line Python extractor and awk one-liner for checking exactly one primary key. I could follow each step, and the "stop here" points are clear.
- Enjoyed: the v1-3 README. It names the single machine, the timer, the 30-day deletion clock and the failure mode ("a failed run mails nobody"). That's a real operational worry, stated plainly.
- Didn't enjoy: the git log of the main repo is shorthand ("Codex r10b answered", "Production sheet r10 issued"). A stranger can't tell what the rounds were without reading other files.
- Didn't enjoy: the fingerprint and hyperlink density in the template makes the prose hard to skim, though I understand why it's there.

**Saw, but didn't dig into**

- `scripts/receipt-heights.py` and the NUC timer. v1-3 depends on a file on that one machine. I'd want to read the script before trusting the daily capture.
- `docs/ceremony/release-v1-2-NOTES.md` sections 1 (design choices) and 4 (open questions). I'd like to know whether the open questions got closed.
- `docs/reviews/release-2/`, the Codex review rounds. I suspect they explain most of the wording changes.
- `formal/`, `timestamps/` (a large directory) and `prototype/`. I didn't look at what they contain.
- In the window folder: `index.html.bak-preayllu` sits beside the live page. I didn't check what it is.

**Puzzled, and what I think about each**

- **Commit history of the window page.** The approval commit `af50806` (2026-12-02) says "approved by the author; draft notice removed." Three later commits on 2026-12-03 are labelled "Page DRAFT". The working tree is clean and matches HEAD, and the page has no draft notice. So either the approval was reopened and the messages are just wording, or the notice was removed while the page was still under review. I'm not sure which, and I'd want to ask the author.
- **The bare bullet "Standing of any kind."** It's in the "does not establish" list with nothing after it. The generator script inserts it deliberately, so it's intended. It reads like a fragment, though, and I can't tell what a reader is supposed to take from it.
- **"Honest receipts cannot be moved."** This is a new strong claim in the establishes list. I can't check it from here. I'm not saying it's wrong; it's the kind of sentence a second reviewer should look at.
- **The live page still gives release-1 instructions.** The template says release 1 is one-signature and "P-256 is your only protection." The live page is what readers see now, so for now it's the weaker procedure. That's presumably the pending swap, but it's worth noticing.
- **The 12-character prefix match in the v1-3 capture.** The README says receipts are matched to requests on a 12-character prefix. That seems weak for a check that decides what's kept before deletion. I'm not confident it's a bug, since the match might be followed by a full check.

**Is there more here for another tourist, and where?**

Yes. The most urgent thread is the time-sensitive one: the v1-3 README says the first receipts are deleted around 2027-01-17, and acceptance stops 2027-01-23. Start with `receipt-heights.py`, the timer's health, and whether the 12-character match is enough. After that, the ceremony notes' open questions and the Codex review rounds would show how the wording got to where it is. `formal/` is the other unexplored room, and I'd guess it's the most rewarding.
