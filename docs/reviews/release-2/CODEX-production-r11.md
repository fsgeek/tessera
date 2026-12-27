**HIGH — `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:56`**  
The spare rule conflicts with the mandatory stop rule at lines 70 and 319–325. More importantly, `sign-release.sh:398–407` writes the private key before saving the UUID, and saves the UUID before printing PASS. A failed copy can therefore leave a key-bearing stick or an already-committed UUID. Restrict replacement to formatting or mounting failures before invoking `copy`. Preserve the existing FAIL rule.

**MEDIUM — `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:56`**  
“The same goes for INPUT and OUT before they are written” is ambiguous. Explicitly permit replacement before the first file write, recording the replacement INPUT’s UUID. Preserve `start`’s fresh-session requirement and OUT’s quarantine rules (`sign-release.sh:308–318,601–614`).

**MEDIUM — `docs/releases/v1-2/service-page.template.html:84`**  
The report says `ABSENT/NOT_ISSUED_IN_PROFILE`, not `ABSENT`. Standing is outside the profile, and revocation is separately `NOT_EVALUATED` (`docs/V1-CONTRACT.md:33,49`, `docs/V1-PROFILE.md:302–305`). Use the exact value and explain that V1 establishes no standing. Correct `scripts/make-release2-page.py:32` alongside it.

**Other checks**

- Sheet r11 changes no command, ceremony value or Want. The revision identifier changes as expected.
- README status and glossary contain no HIGH or MEDIUM factual errors identified.

Sheet — **publish after fixes**  
Page — **publish after fixes**  
README — **publish as is**

