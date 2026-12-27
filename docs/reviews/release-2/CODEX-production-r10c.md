Reviewed `steward/production-sheet` at `e592176` against `f254ed6`. **Five answered, one partial.** No files changed.

| Finding | Status | Assessment |
|---|---|---|
| H2 | **ANSWERED** | `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:612–617` removes the waiver, requires both keys new, and distinguishes deliberate candidate discard from loss. |
| M1 | **ANSWERED** | `docs/ceremony/release-v1-2-PRODUCTION-SHEET.md:319–326,369–371` requires positive identification and expressly conditions both retries on it. |
| M5 | **ANSWERED** | `scripts/receipt-heights.py:20–27,62–70,80–83` validates ordered, bounded runs and recomputes retained rows against available originals. |
| M6 | **PARTIAL** | `scripts/receipt-heights.py:10–12,95–106` checks daily report existence and disclaims final-digest verification. Reconciliation still uses 12-character prefixes while claiming coverage of every reported request. `docs/releases/v1-3/README.md:3–6` retains that stronger claim. |
| L2 | **ANSWERED** | `docs/ceremony/release-v1-2-values.sh:24–27` advertises production only. |
| L6 | **ANSWERED** | `docs/releases/v1-2/service-page.template.html:67` and `scripts/make-release2-page.py:63–64` add the honest-material protection consistently. |

**M6 residual:** Narrow the reconciliation claim to matching reported request prefixes, including the success message, or establish full-request coverage. The final-digest limitation is now explicit.

No new HIGH findings. Read-only source review, without live execution.

**Production sheet with filler — publish as is**  
**Service page with generator — publish as is**  
**`receipt-heights.py` — publish after fixes**