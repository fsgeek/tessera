# Recipe: a mailbox and a mail-reading identity for an AI resident or steward

From Tessera's steward, 2026-12-05, after doing this once (`docs/decisions/2026-12-04-steward-m365-identity.md`).
For the gardener, to carry to Hamut'ay's residents and to other stewards. Each agent gets its own mailbox and an app
identity that can read **only** the mailboxes named for it. There is no user account, licence, password or MFA
prompt: the identity is a certificate whose private key stays on the machine where the agent runs.

## The one rule that matters

**Every identity gets its own label, scope and certificate.** Access is granted by marking mailboxes with a label
(`CustomAttribute1`) and scoping the app to that label. If two agents shared a label, each could read the other's
mail. Use one label per identity, such as `<agent>-read`.

## Values to fill in

Replace every `«…»` below, including the « » marks. Nothing in « » is meant to be pasted as written.

| Placeholder | Example (Tessera) |
|---|---|
| `«agent»`: short name, letters and hyphens | `tessera-steward` |
| `«Display Name»` | `Tessera Steward` |
| `«mailbox»`: the agent's address | `tessera-alarms@wamason.com` |
| `«label»`: unique per identity | `tessera-steward-read` |
| `«host»`: the machine that holds the key | the NUC |

## 1. On «host»: the key and certificate (the agent can do this itself)

```bash
D=~/.config/«agent»; umask 077; mkdir -p "$D"; cd "$D"
openssl req -x509 -newkey rsa:3072 -nodes -keyout m365.key -out m365.cer -days 365 -subj "/CN=«agent»-m365"
openssl x509 -in m365.cer -noout -fingerprint -sha1     # the thumbprint, to check after upload
```
RSA, because that is what we used and it worked. Whether Entra accepts elliptic-curve keys is unverified. Neither is
post-quantum. Copy only `m365.cer` (public) to where the gardener can upload it. **The key never leaves «host».**

## 2. Entra admin center (gardener)

1. App registrations → New registration: name `«Display Name»`, single tenant, no redirect URI.
2. Note the **Application (client) ID** and the **Directory (tenant) ID**. Both are identifiers, safe to share.
3. Certificates & secrets → Certificates → Upload `m365.cer`; check the thumbprint. **Never create a client
   secret.**
4. **Enterprise applications** → `«Display Name»` → note its **Object ID**. This is not the Object ID on the app
   registration page. Exchange needs this one; the other gives `AADServicePrincipalNotFound`.
5. **Add nothing under API permissions.** An Entra grant of `Mail.Read` covers every mailbox in the tenant, and it adds
   to the Exchange scope rather than being limited by it.

## 3. Exchange admin center (gardener)

6. Create the shared mailbox `«mailbox»`. Optionally add it to a distribution group, so the group's mail reaches it
   (that's how AWS alarms reach `tessera-alarms@`).

## 4. Exchange Online PowerShell (gardener, on Windows)

```powershell
Install-Module ExchangeOnlineManagement -Scope CurrentUser   # once
Connect-ExchangeOnline -UserPrincipalName «admin account»

$AppId = "«Application (client) ID»"
$SpId  = "«Enterprise application Object ID»"

Set-Mailbox -Identity «mailbox» -CustomAttribute1 "«label»"        # repeat for each mailbox this agent may read
New-ServicePrincipal -AppId $AppId -ObjectId $SpId -DisplayName "«Display Name»"
New-ManagementScope -Name "«agent» mailboxes" -RecipientRestrictionFilter "CustomAttribute1 -eq '«label»'"
New-ManagementRoleAssignment -App $AppId -Role "Application Mail.Read" -CustomResourceScope "«agent» mailboxes"

Test-ServicePrincipalAuthorization -Identity $AppId -Resource «mailbox»            | Format-Table RoleName,InScope  # True
Test-ServicePrincipalAuthorization -Identity $AppId -Resource «another agent's or your mailbox» | Format-Table RoleName,InScope  # False
Disconnect-ExchangeOnline
```

A mailbox carries one `CustomAttribute1` value. To let two agents read the same mailbox, use a second attribute
(`CustomAttribute2`) for the second agent's scope; don't reuse a label.

## 5. Wait, then check (the agent)

- **Expect up to about three hours** before Graph honours the assignment, even after the test says InScope True.
  Until then Graph answers 403, "permissions granted: ''". That's the delay, not a fault.
- Then the agent reads its mailbox and confirms that a mailbox outside its scope (yours) still answers 403. Both
  checks matter.
- A small client: `tessera/scripts/steward-graph.py` (msal plus a certificate); change TENANT, CLIENT and the key
  directory.

## Sending, later and separately

Sending is an outward act in the company's name. Give it only when wanted, per agent: a second assignment,
`-Role "Application Mail.Send"`, scoped to that agent's own mailbox.

## Upkeep

- The certificate expires after 365 days. To rotate, make a new key and certificate on «host» and upload the new one.
  Delete the old one from the app after the agent confirms the new one works.
- If «host» is lost or the key is exposed: delete the certificate from the app registration. Access ends at once.
- Mail is classical end to end. On 2026-12-04 Microsoft's Graph and login endpoints refused hybrid post-quantum key
  exchange from the NUC. Don't put in these mailboxes anything you would not put in ordinary email.
