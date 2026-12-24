# NodePager design system

Dome Light is the visual system for nodepager.com. Tokens live in `site.css`. This file is the lock for agents and reviewers.

## Surface, ink, border

| Token | Value | Use |
| --- | --- | --- |
| `--page` | `#ffffff` | Page surface |
| `--panel` | `#f3f6fc` | Soft panel |
| `--board` | `#f2f2f7` | Board and media frames |
| `--ink` | `#141414` | Primary text and filled CTA |
| `--ink2` | `#2b303b` | Body copy |
| `--mute` | `#5b6070` | Labels and notes |
| `--line` | `#d5dcec` | Section hairline |
| `--hair` | `#c7c7cc` | Tile edge |
| `--accent` | `#2159d9` | Links, focus, primary accent |
| `--accent-deep` | `#163fa3` | Link hover |
| `--emergency` | `#c8161d` | Emergency only |

## Room-state colours

Match the app, not a marketing palette.

- Ready: plain white tile, hairline edge.
- Paged: flashing fill in that person's colour.
- Occupied: solid fill in that person's colour.
- Hold: orange tint `#f5e5d6` with `#c25e00` hand.
- Emergency: fixed red `#c8161d`. Staff colours never recolour this screen.

Staff sample swatches in CSS: teal, blue, indigo, violet, magenta, green, cyan, gray. The app also offers light and dark presets and a full colour wheel.

## Typography

- System sans: `ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`.
- Weights 400 and 600 only.
- Body 17/27. H1, H2 and H3 stay tight and balanced.
- Line length: lead about 38rem, body about 42.5rem.
- Scannable hierarchy for skimmers: one H1, short H2 bands, one idea per paragraph. No walls of text.

## Hero CTA isolation

The filled App Store button is the first landing point in the hero. Keep it ink-filled and high contrast. Use `--accent` `#2159d9` for links and focus, not for a second competing button. No other coloured buttons in the same viewport.

## Apple HIG cues

NodePager is an iPad and iPhone app on iOS or iPadOS 26.0 or later. The site should feel like a quiet iOS surface: system type, generous tap targets, hairlines, and room-state colour used as status, not decoration.

## Mobile-first bar (375px to 390px)

Verify every changed page at 375px and 390px:

- Zero horizontal overflow.
- Zero above-the-fold layout shift.
- Image `width` and `height` declared.
- Tap targets at least 44px.

## Anti-slop

- No generic gradients.
- No purple or neon SaaS clichés.
- No buzzwords.
- No "not just X" phrasing.
- No reflexive groups of three.
- No em dashes or en dashes.
- Canadian spelling: colour, centre, licence.
- No invented stats, client names, reviews, benchmarks or certifications.
- Squint test: one element wins per view. The filled App Store button stays that element in the hero.
- Fix in order: meaning first, then layout, then styling.
- No empty desktop right halves on inner heroes. Reuse `hero-split` and `hero-aside`.
- Earned spacing: `band tight` for short bands under about 60 words. More space above a heading than below.
- Tables: `tabular-nums`, right-aligned money and numeric columns, a subtle `is-us` panel tint on the NodePager row, compact mobile rows.
- CSS hygiene: no `transition: all`, instant `:focus-visible`, `overflow-x: clip`, `minmax(0, 1fr)`, `scroll-margin-top` on anchored folds, reduced-motion respect.
- Keep uppercase monospace labels. They are NodePager's instrument voice.
- Keep the site still. Nothing moves except the existing zero-JS tap demo. No scroll reveals, no hover lifts, no fades.

## Pre-preview finish gate

Before a preview, check all eight:

1. Competitor-swap specificity: the page still names NodePager facts if the rival name is swapped out.
2. Width: measure and line length hold at 1440px and 390px.
3. Rhythm: short bands use `band tight`; long bands keep full section padding.
4. Duplication: a Q&A fold adds a distinct answer and does not repeat the paragraph above it.
5. Tables: NodePager row tint, numeric alignment, compact mobile rows.
6. Anchor links: FAQ and fold targets land with `scroll-margin-top`, and each home question points at the right destination.
7. Rendered check at 1440px and 390px with zero horizontal overflow.
8. CSS stays under 60 KB.
