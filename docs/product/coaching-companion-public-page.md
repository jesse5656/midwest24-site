# Coaching Companion public page

The public product page is available at `/coaching-companion/`. Its canonical
source is `/coaching-companion/index.html`, with page-specific behavior in
`/js/coaching-companion.js` and presentation in
`/css/coaching-companion.css`. It describes the current product direction only;
it does not create an account, collect an inquiry, upload video, deliver
coaching, or verify safeguarding credentials.

## Visual design source

The page follows the reusable `midwest24-visual-product-design` skill in `/home/jesse/Downloads/Documents/Projects/mwg-ai-skills/skills/midwest24-visual-product-design/SKILL.md`. That skill governs the Midwest24 Core color foundation, service-specific accents, responsive hierarchy, touch targets, keyboard focus, reduced motion, truthful capability language, and future adaptations for other services or training products.

## Current user-facing boundaries

- The page presents practice reflection, competition preparation, local/offline-first direction, and athlete control as product goals.
- Coach delivery, program onboarding, background-check integration, remote video storage, AI analysis, medical guidance, rankings, and injury clearance are explicitly marked planned or unavailable.
- The page intentionally has no contact form because this repository does not contain an approved Coaching Companion submission workflow. The existing Midwest24 Core contact route remains the only linked contact path.

## Verification status

The visual implementation includes responsive service-page styling, visible
focus treatment, reduced-motion handling, and a mobile navigation menu that can
be dismissed by link selection or Escape. Every release must verify the public
route and response headers through the configured Worker before publication is
reported. This page is not a claim that the Coaching Companion mobile
application or its sync, privacy, or coach workflows are live. Re-verify the
product behavior and release state before changing this copy.
