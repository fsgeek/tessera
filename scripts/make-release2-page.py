#!/usr/bin/env python3
"""Release 2's service page. `template LIVE.html` derives docs/releases/v1-2/service-page.template.html from the live page;
`fill SLH_FINGERPRINT OUT.html` fills it after the sitting. Every edit must match exactly once, or nothing is written."""
import pathlib, re, sys
T = pathlib.Path(__file__).resolve().parents[1] / "docs/releases/v1-2/service-page.template.html"


def one(s, a, b):
    if s.count(a) != 1: sys.exit("%d matches: %.80s" % (s.count(a), a))
    return s.replace(a, b)


def cut(s, a, end, new):
    if s.count(a) != 1: sys.exit("%d matches: %.80s" % (s.count(a), a))
    i = s.index(a); return s[:i] + new + s[s.index(end, i):]


if len(sys.argv) < 3 or sys.argv[1] not in ("template", "fill"): sys.exit(__doc__)
SRC = "2878d74abf398c9c2eaa97dd49e9e422f40725d4"
if sys.argv[1] == "fill":
    h = sys.argv[2]
    if not re.fullmatch("[0-9a-f]{64}", h): sys.exit("not a 64-hex fingerprint")
    s = T.read_text()
    if (s.count("@SLH@"), s.count("@SLH-GROUPS@"), s.count(SRC)) != (5, 1, 4): sys.exit("not the pristine template")
    s = s.replace("@SLH-GROUPS@", " ".join(h[i:i + 8] for i in range(0, 64, 8))).replace("@SLH@", h)
    if "@SLH" in s: sys.exit("marks left")
    with open(sys.argv[3], "x") as f: f.write(s)
    sys.exit()
s = pathlib.Path(sys.argv[2]).read_text()
s = cut(s, '        <li><strong>The release signing key</strong> is ECDSA', '        <li><strong>The git key assertion</strong>', """        <li><strong>The verifier release.</strong> From release 2, a release needs <strong>two signatures by two separate keys</strong>: ECDSA P-256 on an offline hardware token, and SLH-DSA-SHA2-256s, a hash-based post-quantum scheme, with its key kept offline on encrypted media. Forging one is not enough. This matters most, because someone who could forge a release could ship a verifier that accepts anything. <strong>If you still use release 1's procedure, P-256 is your only protection:</strong> please move to release 2 by the steps below. What remains: one person holds both keys and uses them in one offline session, so a compromised signing machine could obtain both signatures at that sitting. Each release archive is also anchored with OpenTimestamps, which shows that it existed by then and not who authorized it; keep that proof with the release. A new proof is pending until Bitcoin confirms it.</li>
""")
s = one(s, "        <li><strong>Renewal, degraded modes or wrappers.</strong>", "        <li><strong>That the signing happened inside the keys' window.</strong> The verifier checks only that the declared issue time and the chain time are consistent with it.</li>\n        <li><strong>That it is still in good standing.</strong> V1 issues no evidence of standing, so every report says <code>standing: ABSENT/NOT_ISSUED_IN_PROFILE</code>. That is not a fault in the receipt; it means the question was not asked.</li>\n        <li><strong>Renewal, degraded modes or wrappers.</strong>")
s = one(s, "for the same reason. <em>Exploring:</em> the same second signature.", "on an offline hardware token, and has no second signature yet. This is the main classical-only exposure left that we control. <em>Planned, not in place:</em> an SLH-DSA signature beside it, from the next window's assertion.")
s = one(s, "blob/88c0b4ff4a60c338d261231550530e494b2fe05b/docs/V1-RELYING-PARTY.md", "blob/@SRC@/docs/V1-RELYING-PARTY.md")
s = cut(s, "      <ol>\n        <li><strong>Get the release key's fingerprint from two", "        <li><strong>Check the receipt is for your file.</strong>", """      <p><strong>The verifier is not on PyPI.</strong> A package called <code>tessera-verify</code> there belongs to an unrelated project. Take the verifier only as the signed release below.</p>
      <ol>
        <li><strong>Get both keys' fingerprints from three places, not from here:</strong> the author's <a href="https://orcid.org/0000-0002-0651-5019">ORCID record</a>; the Zenodo record <a href="https://doi.org/10.5281/zenodo.24683403">10.5281/zenodo.24683403</a>; and the dated <a href="https://github.com/fsgeek/tessera/blob/main/docs/releases/v1-2/BOOTSTRAP-RECORD-second-leg.md">bootstrap record</a>. All three must agree. The P-256 key must read <span class="fp">CADC 96CF 0023 55F8 E83F E97F AFF8 0961 D825 035E</span>, and the SLH-DSA key <span class="fp">@SLH-GROUPS@</span>. If anything disagrees, stop and write to us. One person, the author, holds all three, so a capture of the author's identities could change them all. The <a href="https://github.com/fsgeek/tessera/blob/main/docs/ceremony/CUSTODY-RECORD-release-key.md">custody record</a> says how the keys are kept.</li>
        <li><strong>Download <a href="https://github.com/fsgeek/tessera/releases/tag/verifier-v1-2">release 2</a>:</strong> <code>tessera-verifier-v1-2.parts</code>, <code>tessera-verifier-v1-2.parts.sig</code>, <code>tessera-verifier-v1-2.parts.slhdsa.sig</code> and <code>release-CADC96CF002355F8E83FE97FAFF80961D825035E.pub.asc</code>; and the SLH-DSA public key, <a href="https://github.com/fsgeek/tessera/blob/main/docs/releases/v1-2/release-slhdsa-@SLH@.pub.der"><code>release-slhdsa-@SLH@.pub.der</code></a>.</li>
        <li><strong>Get the acceptance script</strong>, <a href="https://github.com/fsgeek/tessera/blob/@SRC@/service/verifier/release/first-accept.sh"><code>first-accept.sh</code></a>, and read it, or have someone you trust read it. It is about 300 lines, and only that reading vouches for it: it is what checks everything else. <a href="https://github.com/fsgeek/tessera/blob/@SRC@/docs/release-2-FIRST-ACCEPTANCE.md">Its procedure</a> says what each step does. It needs bash 4.3 or later, coreutils, <code>gpg</code> (to read the armored key file), OpenSSL 3.5 or later, and <code>gpgv</code> from GnuPG 2.4.4 exactly: upstream's, or a distribution's build that gives upstream's results on our <a href="https://github.com/fsgeek/tessera/tree/@SRC@/service/release-vectors">nine test vectors</a> (the script tries three itself). If yours are not on the path, add <code>--gpgv PATH</code> or <code>--openssl PATH</code> here and in step 5.</li>
        <li><strong>Check both signatures and unpack.</strong> Type each fingerprint from the place named, not one of them three times, and leave out all spaces. <code>CHECKED</code> must not exist yet:
<pre>bash first-accept.sh --archive tessera-verifier-v1-2.parts \\
  --sig tessera-verifier-v1-2.parts.sig --key release-CADC96CF002355F8E83FE97FAFF80961D825035E.pub.asc \\
  --slh-sig tessera-verifier-v1-2.parts.slhdsa.sig --slh-key release-slhdsa-@SLH@.pub.der \\
  --p256-orcid FROM-ORCID --p256-zenodo FROM-ZENODO --p256-bootstrap FROM-THE-RECORD \\
  --slh-orcid FROM-ORCID --slh-zenodo FROM-ZENODO --slh-bootstrap FROM-THE-RECORD --out CHECKED</pre>
        Go on only if it prints <code>ACCEPTED</code> <strong>and then</strong> <code>UNPACKED into CHECKED</code>, and <code>echo $?</code> right after it prints <code>0</code>. <code>STOP</code> means the sources disagree. <code>REFUSED</code> means a signature or the archive is wrong.</li>
        <li><strong>Install with the release tool you have just checked</strong> (Linux x86_64; needs <code>uv</code> or Python 3.14, <code>cc</code> and <code>make</code>. On a fresh Ubuntu: <code>sudo apt install build-essential</code>, and <code>uv</code> from its official installer, <code>curl -LsSf https://astral.sh/uv/install.sh | sh</code>; <code>uv</code> fetches Python 3.14 itself). It checks both signatures again, unpacks and installs into <code>DIR</code>, which must not exist yet:
<pre>python3 CHECKED/service/verifier/release/release_tool.py acquire \\
  tessera-verifier-v1-2.parts tessera-verifier-v1-2.parts.sig \\
  --fingerprint CADC96CF002355F8E83FE97FAFF80961D825035E --key release-CADC96CF002355F8E83FE97FAFF80961D825035E.pub.asc \\
  --slh-sig tessera-verifier-v1-2.parts.slhdsa.sig --slh-key release-slhdsa-@SLH@.pub.der \\
  --slh-fingerprint @SLH@ --out DIR</pre>
        Do not run <code>install.sh</code> by hand, as release 2's own procedure document suggests in its step 9: the installer refuses that.</li>
        <li><strong>Verify:</strong> <code>DIR/service/verifier/.venv/bin/tessera-verify --trust DIR/service/verifier/release/v1-2/trust.json --bundle receipt.json</code>. If the trust configuration is not authenticated, the verifier refuses to start and gives no receipt verdict at all, which is different from a receipt that is <code>UNVERIFIABLE</code>. <strong>Rely on the receipt only if the output says <code>"verdict":"VALID_STRICT"</code>.</strong> Read the word: the program exits without an error for the other two as well. <code>INVALID</code> means reject it. <code>UNVERIFIABLE</code> means this release cannot tell; the reason says why, and the guide says what to do. The time bound in <code>utc_assessment</code> counts only with <code>VALID_STRICT</code>, and only if you accept its assumption.</li>
""")
s = one(s, "<strong>Check the receipt is for your file.</strong> The verdict", "<strong>Only after <code>VALID_STRICT</code>, check the receipt is for your file.</strong> This step says nothing about validity: it works on a forged receipt too. The verdict")
s = one(s, "' receipt.json &gt; content.bin\ncmp content.bin YOUR-FILE", "' receipt.json &gt; content.bin &amp;&amp; \\\ncmp content.bin YOUR-FILE")
s = one(s, "echo \"this receipt is for YOUR-FILE\"", "echo \"the receipt's content is YOUR-FILE\"")
s = cut(s, "      <p><strong>What release 1 covers.</strong>", "      <p>Questions about the keys", """      <p><strong>What release 2 covers.</strong> It pins specific runs of Bitcoin block headers (242 headers, newest 980563). A receipt verifies only if all three of its proofs (the receipt, its DNS snapshot and its git evidence) anchor at pinned heights; the production receipts retained on 2026-12-17 all verify under it. A later receipt can return <code>UNVERIFIABLE / HEADERS_NOT_COVERED</code> until a release pins its headers. We intend a release 3 for the rest of this window, after requests stop in January, but V1 does not promise one. <a href="https://github.com/fsgeek/tessera/releases/tag/verifier-v1-1">Release 1</a> stays available, under its own one-signature procedure.</p>
      <p><strong>What to keep.</strong> If a receipt may matter later, keep together the original bytes, the receipt, and the release you checked it with: its archive, both signatures, both public keys and its OpenTimestamps proof. Write down the date, the release number, and where you got the fingerprints. <strong>The release holds the trust file the verdict depends on, and the receipt does not.</strong></p>
""")
s = cut(s, "<strong>For a reader years from now, keep together:</strong>", "</p>", "<strong>For a reader years from now,</strong> see <em>What to keep</em>, below.")
s = one(s, "        <li><strong>No Tessera needed.</strong>", "        <li><strong>Honest receipts cannot be moved.</strong> Someone who later captures the DNS and git records, but not the service's keys, cannot attach honestly signed material to other keys or bytes.</li>\n        <li><strong>No Tessera needed.</strong>")
s = one(s, "Seven things, under stated assumptions", "Eight things, under stated assumptions")
s = one(s, "published on all three fingerprint channels and here", "published on ORCID, on Zenodo, in the repository and here")
T.write_text(s.replace("@SRC@", "2878d74abf398c9c2eaa97dd49e9e422f40725d4"))
