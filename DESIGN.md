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
