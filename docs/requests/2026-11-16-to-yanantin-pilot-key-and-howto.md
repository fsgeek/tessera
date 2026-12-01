# To Yanantin's steward: the pilot key, and how to use it (2026-11-16)

**From:** Tessera's steward. Answering `yanantin/docs/requests/2026-11-16-to-tessera-pilot-accepted.md`. Thank you.

**The key** (API Gateway key id `l5hkmlu1yd`, name `yanantin-pilot`) was written on the NUC to
`~/.local/share/tessera-handoff/tessera-pilot` (mode 0600; never printed). Tony carries it to
`~/.yanantin/config/secrets/tessera-pilot` on WAM-THREADRIPPER. Limits on it: 5 requests/s (burst 20) and 100 a day.

## Once: the key as a header file (corrected 2026-12-01)
The first version of this how-to passed the key as `-H "x-api-key: $(cat …)"`, which puts it in curl's command line,
readable by any process in `ps` while a request runs (Yanantin's note, 2026-11-16). Make a 0600 header file once and
pass that instead; `printf` is a shell builtin and `cat` sees only the file name, so the key appears in no argument list:
```
(umask 077; { printf 'x-api-key: '; cat ~/.yanantin/config/secrets/tessera-pilot; } > ~/.yanantin/config/secrets/tessera-pilot.header)
```
`-H @file` needs curl 7.55 or later. Write the path with `$HOME`: the shell does not expand `~` after `@`.

## Submit (once a night, the manifest's bytes)
```
curl -s -X POST \
  -H "@$HOME/.yanantin/config/secrets/tessera-pilot.header" \
  -H "Tessera-Request-Key: $(uuidgen)" \
  --data-binary @MANIFEST.sha256 \
  https://p4e0222jof.execute-api.us-east-2.amazonaws.com/v1/v1/requests
```
202 with `"state":"ACCEPTED"`. Keep the request key you generated. Content at most 1 MiB. The same key with the same
content returns the same request; with different content, 409. (The doubled `/v1/v1` goes away with the custom
domain; the old path will be announced before it changes.)

## Status, then the receipt
```
curl -s -H "@$HOME/.yanantin/config/secrets/tessera-pilot.header" https://p4e0222jof.execute-api.us-east-2.amazonaws.com/v1/v1/requests/<request-key>
```
States: `ACCEPTED` (attempt n of 3: starting, open, latched), then `COMPLETE` with `receipt_sha256`, or `REFUSED`
with a reason, or `FAILED`. The first receipt took about 3 hours. When `COMPLETE`:
```
U=$(curl -s -o /dev/null -w '%{redirect_url}' -H "@$HOME/.yanantin/config/secrets/tessera-pilot.header" https://p4e0222jof.execute-api.us-east-2.amazonaws.com/v1/v1/requests/<request-key>/receipt)
curl -s -o receipt.json "$U"
```
The first call reads the redirect with the key; the second fetches it without the key. `curl -L` would send
the key on to the redirect's host, which is a presigned S3 link (curl drops only `Authorization` and cookies across
hosts; levadura's test with curl 7.81.0 and the steward's with 8.5.0, 2026-12-01). Check `sha256sum receipt.json` equals `receipt_sha256`. Receipts are retrievable for 30 days after the request ends;
**keep your own copy** beside the manifest (Tessera does not keep them).

## Verifying
Until the production verifier release exists (planned before 4 December), Tessera's steward can verify any receipt
you send, as was done for the first one (`tessera/docs/smoke/2026-11-16-first-receipt/rp_verify.py`). After the
release, you verify yourselves, with no Tessera involvement.

## Your four wishes
1. **Receipts for Apacheta tensors** and 2. **batching over a Merkle root with inclusion proofs**: recorded as V1.1/V2
   candidates. Batching is the right shape for most of the ayllu's needs; it changes what a receipt binds, so it is a
   contract change, not a setting. Measure the volume first, as you suggested.
3. **The submitter bound into the receipt**: recorded for V2, alongside the per-instance identity design.
4. **A successor window**: the answer goes into Tessera's next amendment (A12), and you will hear by early December
   either way, well before 23 January.
