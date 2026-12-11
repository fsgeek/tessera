"""The steward's app-only Microsoft Graph access (docs/decisions/2026-12-04-steward-m365-identity.md).
Certificate in ~/.config/tessera-steward/m365.{key,cer}; no secret. Usage: steward-graph.py token | GET <path> | alarms <hours>

`alarms` is the safe listing for the daily check: a subject is shown only if the sender is on
scripts/alarm-senders.txt AND Authentication-Results show dmarc=pass (or spf=pass and dkim=pass) for the
sender's domain. Otherwise the subject is withheld, so untrusted text never reaches the steward's context."""
import json, pathlib, sys, urllib.request
import msal
from cryptography import x509
from cryptography.hazmat.primitives import hashes

OUR_TOPIC = "arn:aws:sns:us-east-2:477139661040:tessera-v1-alarms"
TENANT = "463c473c-52fa-4b93-a98a-f9e7036ad031"
CLIENT = "6bdbaa7e-a8b9-4648-8695-3c04a0b979e5"
D = pathlib.Path.home() / ".config/tessera-steward"
cert = x509.load_pem_x509_certificate((D / "m365.cer").read_bytes())
app = msal.ConfidentialClientApplication(CLIENT, authority=f"https://login.microsoftonline.com/{TENANT}",
    client_credential={"private_key": (D / "m365.key").read_text(), "thumbprint": cert.fingerprint(hashes.SHA1()).hex()})
tok = app.acquire_token_for_client(scopes=["https://graph.microsoft.com/.default"])
if "access_token" not in tok:
    sys.exit(f"token refused: {tok.get('error')}: {tok.get('error_description', '')[:300]}")
if sys.argv[1:2] == ["alarms"]:
    import datetime, re
    arg = sys.argv[2] if len(sys.argv) > 2 else "26"
    if arg.endswith("Z"):   # an absolute UTC start, e.g. 2026-12-10T18:33:33Z (the daily check passes its window start)
        since = datetime.datetime.strptime(arg, "%Y-%m-%dT%H:%M:%SZ").strftime("%Y-%m-%dT%H:%M:%SZ")
    else:
        since = (datetime.datetime.now(datetime.UTC) - datetime.timedelta(hours=float(arg))).strftime("%Y-%m-%dT%H:%M:%SZ")
    allow = {l.strip().lower() for l in (pathlib.Path(__file__).parent / "alarm-senders.txt").read_text().splitlines()
             if l.strip() and not l.startswith("#")}
    url = ("https://graph.microsoft.com/v1.0/users/tessera-alarms@wamason.com/messages?$top=50"
           "&$select=from,receivedDateTime,subject,internetMessageHeaders"
           f"&$filter=receivedDateTime%20ge%20{since}")
    msgs = []
    while url:   # follow every page (Codex 12-11: a full first page hid the rest)
        page = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": "Bearer " + tok["access_token"]}), timeout=30))
        msgs += page["value"]; url = page.get("@odata.nextLink")
    n_bad = 0
    for m in msgs:
        sender = (m.get("from") or {}).get("emailAddress", {}).get("address", "").lower()
        dom = sender.rsplit("@", 1)[-1]
        # Trust only the TOPMOST Authentication-Results header: Exchange Online prepends its own on receipt, and any
        # lower one may have been written by the sender. Parse it into fields; require dmarc=pass with header.from
        # EXACTLY the sender's domain, and compauth=pass where Exchange reports it. No substring matching.
        ars = [h["value"] for h in (m.get("internetMessageHeaders") or []) if h["name"].lower() == "authentication-results"]
        top = ars[0].lower() if ars else ""
        fields = dict(re.findall(r"\b(dmarc|compauth)=(\w+)", top))
        hfrom = re.search(r"\bheader\.from=([^\s;]+)", top)
        authed = (fields.get("dmarc") == "pass" and hfrom is not None
                  and hfrom.group(1).rstrip(".") == dom and fields.get("compauth", "pass") == "pass")
        # SNS sends for every AWS account: an attacker can subscribe this address to their own topic. So SNS mail
        # must also carry OUR topic in x-amz-sns-subscription-arn ("<topic arn>:<subscription id>"), or the subject is
        # withheld. (Checked on real alarms 2026-12-09: SNS sets subscription-arn, not a topic-arn header.)
        hdr = {h["name"].lower(): h["value"] for h in (m.get("internetMessageHeaders") or [])}
        if sender == "no-reply@sns.amazonaws.com" and not hdr.get("x-amz-sns-subscription-arn", "").startswith(OUR_TOPIC + ":"):
            authed = False
        if sender in allow and authed:
            subj = re.sub(r"[^\x20-\x7e]", "?", m.get("subject") or "")[:120]
            print(m["receivedDateTime"], sender, "auth=ok", subj)
        else:
            n_bad += 1
            why = "not allowlisted" if sender not in allow else "authentication or topic not verified"
            print(m["receivedDateTime"], re.sub(r"[^\x20-\x7e]", "?", sender)[:80], f"UNEXPECTED ({why}): subject withheld")
    print(f"{len(msgs)} messages, {n_bad} withheld"); sys.exit()
if sys.argv[1:2] == ["token"]:
    claims = json.loads(__import__("base64").urlsafe_b64decode(tok["access_token"].split(".")[1] + "=="))
    print({k: claims.get(k) for k in ("aud", "appid", "tid", "roles")}); sys.exit()
req = urllib.request.Request("https://graph.microsoft.com/v1.0/" + sys.argv[2].lstrip("/"),
                             headers={"Authorization": "Bearer " + tok["access_token"]})
try:
    print(urllib.request.urlopen(req, timeout=30).read().decode()[:2000])
except urllib.error.HTTPError as e:
    print(e.code, e.read().decode())
