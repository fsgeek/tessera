**HIGH** — `docs/requests/2026-12-31-to-yanantin-client-notice.md:9` — “Run to completion, at most 14 days” promises a termination bound A12 explicitly disclaims. Requests can be refused or remain unresolved indefinitely. Use the page’s “Requests already accepted can still complete after the stop.”

**MEDIUM** — `docs/releases/v1-2/service-page.template.html:97`, `../wamason.com/tessera/index.html:94`, `docs/requests/2026-12-31-to-yanantin-client-notice.md:14–15` — The signing explanation is inaccurate. Signing stops by January 28, four days before window closure. Explain that the gap allows time for signing and outstanding work to finish.

**MEDIUM** — Same two HTML lines and client notice `:8` — “From” excludes the cutoff instant, whereas “after” includes it. The issuer permits acceptance at equality (`service/issuer/tessera_issue/api.py:138`). Use “after” consistently.

**MEDIUM** — Client notice `:18` — “At least ten days” implies a real-time minimum that A12.2 item 6 expressly disclaims. Say “Expect a gap of about ten days, possibly weeks.”

The February 2 earliest successor date and conditional opening are sound. The git-key “Planned, not in place” wording is accurate and appropriately drops the next-window commitment.

publish after fixes

