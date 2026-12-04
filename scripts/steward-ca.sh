#!/usr/bin/env bash
# Make the steward's Roles Anywhere CA and the NUC's end-entity certificate
# (docs/decisions/2026-12-03-steward-read-only-identity.md). Run once; renew the end-entity cert every 90 days with
#   scripts/steward-ca.sh renew
# The CA key should then leave the NUC (the author's encrypted USB) or be destroyed (re-issue = new trust anchor).
set -euo pipefail
D="$HOME/.config/tessera-steward"; umask 077; mkdir -p "$D"; cd "$D"
CN=tessera-steward-nuc
if [[ "${1:-}" != renew ]]; then
  [[ -e ca.key ]] && { echo "ca.key exists; refusing to overwrite" >&2; exit 1; }
  openssl ecparam -name prime256v1 -genkey -noout -out ca.key
  openssl req -x509 -new -key ca.key -sha256 -days 730 -subj "/O=wamason.com LLC/CN=tessera-steward-ca" \
    -addext "basicConstraints=critical,CA:TRUE,pathlen:0" -addext "keyUsage=critical,keyCertSign,cRLSign" -out ca.pem
fi
[[ -e ca.key ]] || { echo "no ca.key: it is destroyed after issuing; renew by making a new CA (run without arguments after moving ca.pem aside) and re-applying the trust anchor" >&2; exit 1; }
openssl ecparam -name prime256v1 -genkey -noout -out nuc.key
openssl req -new -key nuc.key -subj "/O=wamason.com LLC/CN=$CN" -out nuc.csr
openssl x509 -req -in nuc.csr -CA ca.pem -CAkey ca.key -CAcreateserial -sha256 -days 90 \
  -extfile <(printf 'basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\n') -out nuc.pem
rm -f nuc.csr
chmod 600 ./*.key
openssl x509 -in nuc.pem -noout -subject -enddate
echo "CA certificate (public): $D/ca.pem"
