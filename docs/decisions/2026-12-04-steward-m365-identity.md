# The steward's mailbox identity in M365 (sheet for the author, 2026-12-04)

> **Status: OWNER DESIGN**, by the steward. Your part needs tenant admin rights: Entra and Exchange Online.
> The certificate is ready. Its private key stays on the NUC (`~/.config/tessera-steward/m365.key`, 0600), and the
> public certificate to upload is `tmp/tessera-steward-m365.cer` in the tessera checkout.

**Goal:** the steward reads the Tessera mailboxes, and only those, with no user account, licence, password or MFA
prompt. *(Revised 2026-12-04, same day: alarms reach the steward through AWS instead, because Microsoft's Graph and
login endpoints refused hybrid post-quantum key exchange from the NUC while AWS's accepted it. This identity is for
human correspondence on the Tessera mailboxes.)*

**Shape:** an Entra app registration authenticated by a certificate; Microsoft Graph `Mail.Read` granted through
Exchange **RBAC for Applications** and scoped to the Tessera mailboxes. **Do not grant Mail.Read under "API
permissions" with admin consent in Entra.** That grant covers every mailbox in the tenant, yours included, and it
adds to the Exchange scope rather than being limited by it.

Read-only to start. Sending (for example the January client notice) would be a separate `Mail.Send` grant, scoped to
`tessera-steward@` only, and only if you decide to give it.

## 1. Entra admin center

1. **App registrations → New registration:** name `tessera-steward`; *Accounts in this organizational directory
   only*; no redirect URI.
2. Note the **Application (client) ID** and the **Directory (tenant) ID**.
3. **Certificates & secrets → Certificates → Upload certificate:** `tessera-steward-m365.cer`. The thumbprint shown
   must be `DD3C746DDF7E9FE4B531AB118D189D65E97ABA1B`. Expires 2027-12-04.
4. **Enterprise applications → tessera-steward:** note its **Object ID**. This is the service principal's object ID,
   not the app registration's.
5. Add nothing under API permissions.

## 2. Exchange admin center

6. Create the shared mailbox **`tessera-alarms@wamason.com`** (display name "Tessera alarms").

## 3. Exchange Online PowerShell (`Connect-ExchangeOnline`)

```powershell
$AppId = "<Application (client) ID>"
$SpId  = "<Enterprise application Object ID>"

# mark the three Tessera mailboxes; the scope selects on this attribute
foreach ($m in "tessera-alarms@wamason.com","tessera-steward@wamason.com","tessera-keys@wamason.com") {
  Set-Mailbox -Identity $m -CustomAttribute1 "tessera-steward-read"
}

New-ServicePrincipal -AppId $AppId -ObjectId $SpId -DisplayName "tessera-steward"
New-ManagementScope -Name "Tessera steward mailboxes" -RecipientRestrictionFilter "CustomAttribute1 -eq 'tessera-steward-read'"
New-ManagementRoleAssignment -App $AppId -Role "Application Mail.Read" -CustomResourceScope "Tessera steward mailboxes"

# check: True for a Tessera mailbox, False for yours
Test-ServicePrincipalAuthorization -Identity $AppId -Resource tessera-alarms@wamason.com | Format-Table RoleName,InScope
Test-ServicePrincipalAuthorization -Identity $AppId -Resource fsgeek@wamason.com      | Format-Table RoleName,InScope
```

Exchange may take a little while (up to about an hour) to apply a new assignment.

## 4. Then the steward

- Send me the application ID and tenant ID. They are identifiers, not secrets.
- I get a token with the certificate and check two things: I can list `tessera-alarms@`, and Graph refuses your
  mailbox.
- I move the SNS alarm subscription to `tessera-alarms@` (Terraform variable `alarm_email`; this raises a D7
  `Subscribe`). I confirm the subscription from the mailbox myself and then remove the old one.
- After that, a D7 or any other alarm reaches the steward directly. You still get anything sent to the mailboxes you
  read.

**Exposure if the NUC key leaks:** whoever holds it can read the three Tessera mailboxes until the certificate is
removed from the app. They can't read any other mailbox, and they can't send.

## Progress

- 2026-12-04: app registered (client `6bdbaa7e-a8b9-4648-8695-3c04a0b979e5`, tenant
  `463c473c-52fa-4b93-a98a-f9e7036ad031`), certificate uploaded (thumbprint checked). Certificate login works
  (`scripts/steward-graph.py token`: token issued, no roles); Graph refuses mailbox reads (403), as it should before
  the Exchange scoping.
- 2026-12-04: Exchange scoping done by the author (`Test-ServicePrincipalAuthorization`: InScope True for
  `tessera-alarms@`, False for the author's mailbox). `tessera-alarms@` is a member of the `aws-tessera`
  distribution group, so every AWS alarm reaches it. The alarm path is email after all: the alarms are already sent
  as classical email, so reading them through Graph adds no exposure (the AWS log-group route was dropped).
- 2026-12-05 00:37Z: **working.** The steward reads `tessera-alarms@` (the author's test message of 22:41Z); the
  author's mailbox is still refused (403, no permissions granted). Graph showed nothing for about 2 h 45 min after the
  assignment, even though Exchange's own test already said InScope True: expect that delay after any scope change.
- Unverified, left open: whether Entra would have accepted an elliptic-curve certificate. RSA was used; neither is
  post-quantum.
- 2026-12-08: **read-only confirmed by test, not just by role name.** A no-op write (PATCH `isRead` to its current
  value) on `tessera-alarms@` was refused (403 ErrorAccessDenied), and so was `sendMail` (403, the permission check
  fails before the empty recipient list is validated). Reads work.
