# First Hour

**Help shouldn't require disclosure.**

First Hour gives a woman a sourced, dated action plan for the first hour after an intimate image or sexual deepfake of her is shared. It doesn't need her name, her image or her story.

**Live app:** https://first-hour-shield.base44.app
Built at **HerHacks 2026** (Base44 track) by Sanskriti Dabhade and Sweety Das.

---

## The problem

When a sexual image or deepfake of a woman is posted, the first hour decides how far it spreads, and it's when she is most alone. 99% of deepfake videos online depict women (UN Women), and 30.9% of image-based abuse survivors told no one (multinational study, 2025). Every route to help starts by asking her to disclose.

The law just changed, and most people don't know it:
- **United States:** since May 2026, platforms must remove reported intimate images within 48 hours (TAKE IT DOWN Act).
- **Canada:** since June 2026, the intimate-image offence covers sexual deepfakes and threats to share.

## What it does

Three taps (where she is, where it was posted, what's happening) produce a plan with a source and a checked date on every step.

| Feature | What it means for her |
|---|---|
| **Verified steps** | Every step quotes an official law or platform page word for word. "How we know this" shows the exact quote, link and date. |
| **Privacy Receipt** | Shows the exact bytes that left her phone: country, region and platform codes only. No name, no image, no account, no story. |
| **Report message** | Fixed, non-AI text for each platform's report form, copied to the clipboard and never stored. |
| **Send to someone you trust** | A link holding only codes, placed after the `#` so the browser never sends it to a server. A friend opens the same plan and does the reporting for her. |
| **Quick exit** | On every screen, or Escape pressed three times. Clears the session and replaces the page with an everyday website. |
| **Never fails silently** | If a platform's pages can't be read, it shows clearly labelled general steps. If it can't confirm a country's law, it says so instead of guessing. |

## How it works

```
Her phone ──codes only──▶ getPlan (Base44 backend function)
                               │
              cache hit? ──────┼──▶ RulesCache  (PLATFORM|<code>, LAW|<country>[-<region>], 7 days)
                               │
              cache miss ──────▼
        Nimble Search + Extract ─▶ allowlisted government & platform pages
                               │
        Gemini "Rules Scout"   ─▶ steps as JSON, each with a verbatim quote + source URL
                               │
        Verifier               ─▶ 1) code checks the quote is on the page
                                  2) a second Gemini pass checks it supports the step
                               │  anything unproven is deleted
                               ▼
                        verified, cached, shared worldwide
```

- **The AI never sees her.** Gemini only ever reads public pages. Her request is a handful of codes.
- **Plans are split** into a shared platform part and a law part, cached separately, so one verification serves everyone in that country or on that platform.
- **Admin-only `/desk`** shows how many steps were proposed, kept and removed. On the day we presented: 62 proposed, 44 kept, 18 removed.

## Built with

- **Base44:** the app, entities with row-level security (RulesCache can be read by anyone but written only by the server), backend functions, Secrets for API keys, and an admin-only `/desk`. Built on the free plan, entirely through Base44's chat builder.
- **Google Gemini:** drafts quoted steps and audits them.
- **Nimble:** Search + Extract APIs that read live, allowlisted public pages.

## What's in this repo

The production app lives in Base44. Exporting its code to GitHub needs a paid Base44 plan, so this repo holds:

- `docs/First_Hour_Submission.pdf`: problem, user, solution, how we used Base44, and what we learned.
- `prototype/`: the first version of the pipeline we wrote before moving it into Base44.
  - `prototype/base44/entities/`: entity schemas and row-level security rules.
  - `prototype/base44/functions/getPlan/entry.ts`: the original Nimble → Gemini → verifier pipeline. The live version has since been rewritten through Base44 into the global two-part cache, with fallbacks.
  - `prototype/scout-service/`: an optional FastAPI scout service. It was never deployed.

No API keys are included. The live app keeps its keys in Base44 Secrets.

## What we learned

- **Our verifier rejected everything at first.** We relaxed what counts as "supported" but kept the word-for-word quote check, and stopped caching empty plans.
- **Per-request research was slow and local.** Splitting plans into shared platform and law parts made them fast and global.
- **We cut a chatbot.** A companion and "explain simply" were buggy, and an AI chatting with someone in crisis was the wrong product.
- **Testing caught real failures.** When X's help pages couldn't be read, the whole plan vanished. Now each part loads independently, with honest fallbacks.
- **Privacy claims must be provable.** The receipt once double-counted bytes because a preview sent each request twice. We fixed it, so the number shown is the real request.

## Limitations

First Hour gives information, not legal advice. It can't detect stalkerware already on a phone, and it says so. Coverage is strongest where official pages can be read and verified.

## Support

- **StopNCII.org:** for adults, blocks re-uploads using a fingerprint of the image made on your own device.
- **NCMEC Take It Down:** for images taken when you were under 18.
- In immediate danger, contact your local emergency services.
