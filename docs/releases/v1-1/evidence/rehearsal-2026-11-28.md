# Second release rehearsal, 2026-11-28 (author on the Pangolin; steward on the NUC)

Candidate 6 (source 88c0b4ff, archive e8b57497...3623910d). Part 2, the gpgv-free signing session on Tails 7.16, ended `==> PASS: rehearse`.

**Not verified at this rehearsal:** `baseline` and `sources`. mempool.space did not answer over Tor (curl 28 on 11-26; 97 twice on 11-28, once with the author's temporary 600 s timeout, reverted before the tool's hash was checked). blockstream.info answered. No run of either check has ever reached mempool.space over Tor. Production moves both checks to the author's laptop, direct HTTPS (to be written into the production sheet).

## OUT, mounted on the NUC read-only, noexec
```
978149a2f6b7f2efd3b0ec8fa582de3cb6acb29779e0beedb60286e55dd801ad  record.txt
d432aaa492ab96aad059d4fa7234a05e75de2fbdeec5a8d4761b9fca28356547  tessera-verifier-v1-1.parts.sig
9efd0803aae286b91a4b2919c1ca1b30afddcd9e245924c3fca3a4a29e0ae591  test.pub.pgp
```
## record.txt
```
mode rehearse
started 2026-11-28T21:25:35Z
finished 2026-11-28T21:29:00Z
signer 156525B9757C5E0C926549570FD03092EDA4708B
gpg (GnuPG) 2.4.7
e8b574976787193576e0d26fc0ea2a901a8b3681c7299b3c46b298ad3623910d  tessera-verifier-v1-1.parts
d432aaa492ab96aad059d4fa7234a05e75de2fbdeec5a8d4761b9fca28356547  tessera-verifier-v1-1.parts.sig
```
The Pangolin's archive equals the NUC's two builds of candidate 6.

## Step 16 rehearsed on the NUC (TEST signature)
```
f14d026b9eae172c432e015bce227483293b4966f2f3fdcfa582f71d3dbb2ae8  /usr/bin/gpgv
9/9 match
SIGNATURE PASS: rule O, signer 1565 25B9 757C 5E0C 9265 4957 0FD0 3092 EDA4 708B, gpgv exit 0 with only that key.
REFUSED: gpgv refused (exit 1): ['gpgv: BAD signature from "THROWAWAY TEST release key, rehearsal 2026-11-28T21:25:35Z <throwaway@invalid>"']
REFUSED: signed by 156525B9757C5E0C926549570FD03092EDA4708B, not by the authenticated key CADC96CF002355F8E83FE97FAFF80961D825035E
```
