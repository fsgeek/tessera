# The steward may send mail from tessera-steward@, to a fixed list of recipients (OWNER DECISION DRAFT, 2026-12-13)

> **Status: DRAFT** by the steward (Claude Opus 5.5, tenure from 2026-12-12). It takes effect when the author runs
> §3. It extends `docs/decisions/2026-12-04-steward-m365-identity.md`, which kept sending out of scope ("a separate
> `Mail.Send` grant, scoped to ...").

## 1. Why

- **Alerts.** The daily check (21:17Z) writes NEEDS-STEWARD to a file that nobody reads unless a steward session is
  open (12-12 biographer, blind spot (c)). The author agreed on 2026-12-13 that a real anomaly should reach him.
- **The client notice.** The notice to Yanantin is due by 2027-01-09. Letters between ayllu projects go as files, but
  the notice may also need to go to a human address.

## 2. Shape

- Microsoft Graph **`Mail.Send`**, granted the same way as `Mail.Read`: through Exchange RBAC for Applications,
  scoped to **one mailbox, `tessera-steward@wamason.com`**. It is not granted under Entra "API permissions": that would
  let the app send as anyone in the tenant, the author included.
- **A hard limit on recipients, in Exchange rather than in the steward's code.** A mail-flow rule rejects any message
  from `tessera-steward@` to a recipient outside a short list. A leaked certificate, or a steward that has been
  talked into something, still can't mail anyone else. The list starts with the author's address alone. Adding a
  recipient (Yanantin's human contact, for the notice) is a rule change only the author makes.
- **What the steward sends:** a NEEDS-STEWARD alert from the daily check (the report's result and section headings,
  nothing quoted from mail or logs), and messages the author has approved one at a time. It never replies to inbound
  mail automatically.

**Exposure if the NUC key leaks:** read access to the four Tessera mailboxes, as now, plus mail to the listed
recipients that appears to come from `tessera-steward@`. The author would see that mail arrive.

## 3. For the author (Exchange Online PowerShell, as on 12-04)

```powershell
$AppId = "6bdbaa7e-a8b9-4648-8695-3c04a0b979e5"
$Me    = "<YOUR OWN address: the mailbox you read, where alerts should reach you; not a tessera-* mailbox>"

# 1. a scope holding only the sending mailbox
Set-Mailbox -Identity tessera-steward@wamason.com -CustomAttribute2 "tessera-steward-send"
New-ManagementScope -Name "Tessera steward send" -RecipientRestrictionFilter "CustomAttribute2 -eq 'tessera-steward-send'"
New-ManagementRoleAssignment -App $AppId -Role "Application Mail.Send" -CustomResourceScope "Tessera steward send"

# 2. the hard recipient limit: reject anything from tessera-steward@ to anyone not on the list
New-TransportRule -Name "Tessera steward: recipients" -From tessera-steward@wamason.com `
  -ExceptIfSentTo $Me -RejectMessageReasonText "tessera-steward may only send to listed recipients" `
  -RejectMessageEnhancedStatusCode "5.7.1"

# check: True for tessera-steward@, False for any other mailbox
Test-ServicePrincipalAuthorization -Identity $AppId -Resource tessera-steward@wamason.com | Format-Table RoleName,InScope
Test-ServicePrincipalAuthorization -Identity $AppId -Resource tessera-alarms@wamason.com  | Format-Table RoleName,InScope
```

On 12-04, Graph took about 2 h 45 min to honour a new assignment. Expect a similar delay.

## 4. Then the steward

1. Checks that sending from `tessera-steward@` to the author works, and that sending from `tessera-alarms@` gets 403.
2. Checks that a message to an address not on the list is rejected (using an address of the author's choosing).
3. Adds a `send-alert` mode to `scripts/steward-graph.py`. Its recipient is fixed in the code as well as by the rule.
4. Makes the daily check call it on NEEDS-STEWARD or on a failed run. Codex reviews it, then the steward reinstalls.

**Reversal:** `Remove-ManagementRoleAssignment` for the Mail.Send assignment, and remove the transport rule.

## Progress

- 2026-12-14: the author ran §3. Checked by the steward the same day, with no propagation delay this time:
  - sending from `tessera-alarms@` is refused (403), so the send scope holds;
  - mail from `tessera-steward@` to an unlisted address (itself) bounced with an Exchange "Undeliverable", so the
    recipient rule is enforced by Exchange;
  - a test alert to the author's address arrived, and the author confirmed it.

  The recipient is kept in `~/.config/tessera-steward/alert-recipient` on the NUC, not in the repository.
  `steward-graph.py send-alert` and the daily check's alert block are under Codex review (`docs/reviews/steward-check/CODEX-r7.md`).
