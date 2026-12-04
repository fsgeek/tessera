"""The steward's app-only Microsoft Graph access (docs/decisions/2026-12-04-steward-m365-identity.md).
Certificate in ~/.config/tessera-steward/m365.{key,cer}; no secret. Usage: steward-graph.py token | GET <path>"""
import json, pathlib, sys, urllib.request
import msal
from cryptography import x509
from cryptography.hazmat.primitives import hashes

TENANT = "463c473c-52fa-4b93-a98a-f9e7036ad031"
CLIENT = "6bdbaa7e-a8b9-4648-8695-3c04a0b979e5"
D = pathlib.Path.home() / ".config/tessera-steward"
cert = x509.load_pem_x509_certificate((D / "m365.cer").read_bytes())
app = msal.ConfidentialClientApplication(CLIENT, authority=f"https://login.microsoftonline.com/{TENANT}",
    client_credential={"private_key": (D / "m365.key").read_text(), "thumbprint": cert.fingerprint(hashes.SHA1()).hex()})
tok = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])
if "access_token" not in tok:
    sys.exit(f"token refused: {tok.get('error')}: {tok.get('error_description', '')[:300]}")
if sys.argv[1:2] == ["token"]:
    claims = json.loads(__import__("base64").urlsafe_b64decode(tok["access_token"].split(".")[1] + "=="))
    print({k: claims.get(k) for k in ("aud", "appid", "tid", "roles")}); sys.exit()
req = urllib.request.Request("https://graph.microsoft.com/v1.0/" + sys.argv[2].lstrip("/"),
                             headers={"Authorization": "Bearer " + tok["access_token"]})
try:
    print(urllib.request.urlopen(req, timeout=30).read().decode()[:2000])
except urllib.error.HTTPError as e:
    print(e.code, e.read().decode()[:400])
