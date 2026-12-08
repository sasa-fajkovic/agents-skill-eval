---
name: agents-skill-eval
description: Near-black and warm-white ground, one orange mark, Archivo display type, JetBrains Mono for data, hairline rows, square corners.
colors:
  bg-dark: "#0c0c0c"
  surface-dark: "#151515"
  line-dark: "#262626"
  line-strong-dark: "#3a3a38"
  ink-dark: "#f5f5f2"
  text-dark: "#c9c9c4"
  muted-dark: "#98988f"
  mark-dark: "#ff5a1f"
  tick-dark: "rgba(245, 245, 242, 0.3)"
  bg-light: "#faf9f6"
  surface-light: "#f1efe9"
  line-light: "#e5e3dc"
  line-strong-light: "#cfccc3"
  ink-light: "#0c0c0c"
  text-light: "#3a3a36"
  muted-light: "#6b6b64"
  mark-light: "#e04812"
  tick-light: "rgba(12, 12, 12, 0.28)"
  band: "#ff5a1f"
  band-ink: "#0c0c0c"
typography:
  hero:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(48px, 8.9vw, 122px)"
    fontWeight: 800
    lineHeight: 0.9
    letterSpacing: "-0.05em"
  page-title:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(48px, 7.4vw, 108px)"
    fontWeight: 800
    lineHeight: 0.92
    letterSpacing: "-0.05em"
  band-title:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(52px, 8vw, 120px)"
    fontWeight: 800
    lineHeight: 0.9
    letterSpacing: "-0.05em"
  section-title:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(42px, 5.4vw, 78px)"
    fontWeight: 800
    lineHeight: 0.94
    letterSpacing: "-0.045em"
  numeral-score:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(132px, 16vw, 232px)"
    fontWeight: 800
    lineHeight: 0.78
    letterSpacing: "-0.065em"
  numeral-tier:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(96px, 11.5vw, 176px)"
    fontWeight: 800
    lineHeight: 0.76
    letterSpacing: "-0.06em"
  row-title:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(22px, 2.3vw, 32px)"
    fontWeight: 700
    lineHeight: 1.12
    letterSpacing: "-0.03em"
  lead:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(18px, 1.45vw, 21px)"
    fontWeight: 400
    lineHeight: 1.5
  body:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 400
    lineHeight: 1.55
  button:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "17px"
    fontWeight: 600
    lineHeight: 1
  label:
    fontFamily: "Archivo, ui-sans-serif, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 600
    lineHeight: 1.55
  mono-data:
    fontFamily: "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
    fontSize: "13px"
    fontWeight: 400
    lineHeight: 1.65
rounded:
  base: "2px"
spacing:
  gutter: "clamp(20px, 4vw, 64px)"
  section: "clamp(72px, 9vw, 144px)"
  column-gap: "clamp(32px, 6vw, 96px)"
  row-pad: "40px"
components:
  button-primary:
    backgroundColor: "{colors.ink-dark}"
    textColor: "{colors.bg-dark}"
    rounded: "{rounded.base}"
    padding: "0 26px"
    height: "54px"
    typography: "{typography.button}"
  button-primary-hover:
    backgroundColor: "transparent"
    textColor: "{colors.ink-dark}"
  button-secondary:
    backgroundColor: "transparent"
    textColor: "{colors.ink-dark}"
    rounded: "{rounded.base}"
    padding: "0 24px"
    height: "54px"
  band-button:
    backgroundColor: "{colors.band-ink}"
    textColor: "{colors.ink-dark}"
    rounded: "{rounded.base}"
    padding: "0 26px"
    height: "54px"
  dropzone:
    backgroundColor: "transparent"
    rounded: "{rounded.base}"
    padding: "32px"
  code-block:
    backgroundColor: "{colors.surface-dark}"
    textColor: "{colors.text-dark}"
    rounded: "{rounded.base}"
    padding: "20px 22px"
    typography: "{typography.mono-data}"
---

# Design System: agents-skill-eval

## Overview

**Creative North Star: "The Instrument Dial"**

The site is built like a measuring instrument: a near-black (or warm-white) ground, hairline rules, large tight-set numerals, and a single orange mark that stands for "the reading". The hero draws a 30-tick dial that lights up in orange; the same orange marks the active segment, the score's full stop, the selected provider and the one full-bleed band per page. Everything else is neutral ink on ground.

Density is open at display sizes and tight in the tool: oversized Archivo headlines and numerals sit beside small mono data, separated by 1px lines rather than boxes or shadows. Corners are 2px; nothing is rounded further.

**Key Characteristics:**
- Two themes, same structure; only neutrals and the mark value change. The band stays `#ff5a1f` in both.
- One accent. Orange appears as state or emphasis, never as a text color for body copy.
- Lines, not cards: sections and results are separated by hairline rows.
- Numerals are display type (tier counts, score, rule counts).
- Mono is for data: rule IDs, ranges, file lists, phase steps, JSON, version stamp.

## Colors

Neutral ink and ground with one orange mark. Tokens are CSS custom properties on `:root` (dark, default) with `html[data-theme="light"]` overrides in `frontend/shared.css`. Theme is stored under `agents-skill-eval-theme`.

### Primary
- **Signal Orange** (dark `#ff5a1f`, light `#e04812`, `--mark`): focus rings, selection background, dial lit ticks and labels, score full stop, tier badge square, active scale segment, selected provider top rule, phase progress fill, checked checkbox, error square, JSON numbers/booleans (dark only).
- **Band Orange** (`#ff5a1f`, `--band`, both themes) with **Band Ink** (`#0c0c0c`, `--band-ink`): the single accent band's fill and text.

### Neutral
- **Ground** (dark `#0c0c0c`, light `#faf9f6`, `--bg`): page background; also the text color on filled buttons.
- **Surface** (dark `#151515`, light `#f1efe9`, `--surface`): code blocks, JSON view, log body, dropzone hover, skeleton blocks, provider chip hover.
- **Line** (dark `#262626`, light `#e5e3dc`, `--line`): hairline row and card dividers.
- **Line Strong** (dark `#3a3a38`, light `#cfccc3`, `--line-strong`): control borders, dropzone dashed border, URL input underline, phase tops.
- **Ink** (dark `#f5f5f2`, light `#0c0c0c`, `--ink`): headings, filled buttons, emphasized values.
- **Text** (dark `#c9c9c4`, light `#3a3a36`, `--text`): body copy.
- **Muted** (dark `#98988f`, light `#6b6b64`, `--muted`): secondary copy, labels, mono captions.
- **Tick** (dark `rgba(245,245,242,0.3)`, light `rgba(12,12,12,0.28)`, `--tick`): unlit dial ticks and arcs.

### Named Rules
**The One Mark Rule.** Orange is the only chromatic color. It marks a reading, a selection or a state; headings and body copy never use it.

**The One Band Rule.** Each page has exactly one `.band` section (full-bleed orange, black text, black button) near the end, above the footer. It is not repeated and not used for cards or callouts.

## Typography

**Display and Body Font:** Archivo (variable, weight 100-900, self-hosted woff2, `font-display: swap`) with `ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif`.
**Mono Font:** JetBrains Mono 400 and 500 (self-hosted woff2) with `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`.

**Character:** One grotesque used at two extremes: weight 800 with strong negative tracking for display, 400-600 for reading. Mono carries everything that is a value. Fonts ship under OFL (licenses in `frontend/fonts/`).

### Hierarchy
- **Hero** (800, `clamp(48px, 8.9vw, 122px)`, 0.9, -0.05em, no wrap; 46-60px under 640px): home h1.
- **Page title** (800, `clamp(48px, 7.4vw, 108px)`, 0.92, -0.05em, max 15ch): About and FAQ h1.
- **Band title** (800, `clamp(52px, 8vw, 120px)`, 0.9, -0.05em): band h2.
- **Section title** (800, `clamp(42px, 5.4vw, 78px)`, 0.94, -0.045em): `.section-head h2`.
- **Numerals** (800, lining nums): score `clamp(132px, 16vw, 232px)` at 0.78, -0.065em; tier count `clamp(96px, 11.5vw, 176px)` at 0.76, -0.06em; rule count `clamp(52px, 5.6vw, 84px)` at 0.86, -0.05em.
- **Row title** (700, `clamp(22px, 2.3vw, 32px)`, 1.12, -0.03em; keyed rows `clamp(20px, 1.9vw, 26px)`): list and FAQ rows. Tier h3 is 700 at `clamp(28px, 2.9vw, 42px)`.
- **Lead** (400, `clamp(18px, 1.45vw, 21px)`, 1.5, max 50ch).
- **Body** (400, 17px, 1.55; row body max 64ch; section-head paragraph muted, max 46ch).
- **Label** (600, 14px, sentence case, muted): field and result labels. Secondary copy is 15-16px muted.
- **Mono data** (JetBrains Mono, 12-14px; 13px for ranges, keys, file lists, code blocks and JSON at line-height 1.65): rule IDs 14px/500, phase step and state 12px, row keys 13px/500, footer version 13px.

### Named Rules
**The Mono Is Data Rule.** Mono is used for values (IDs, ranges, sizes, steps, JSON, version), not for headings or decoration.

**The Tight Display Rule.** Weight 800 display text always carries negative letter-spacing (-0.045em to -0.065em) and line-height 0.76-0.94. Headings use `text-wrap: balance`, paragraphs `text-wrap: pretty`.

## Layout

Content sits in `.shell`: max-width 1360px, centered, horizontal padding `--gutter` `clamp(20px, 4vw, 64px)`. Sections are separated by `--section` top padding `clamp(72px, 9vw, 144px)`. Base size is 17px.

**The Shared Right-Column Line.** Every two-part layout uses one grid: `--gx: clamp(32px, 6vw, 96px)`, `--right-col: minmax(0, calc(50% - var(--gx) / 2))`, `--split: minmax(0, 1fr) var(--right-col)`. The right column starts at the same x on every section: hero dial, section heads, band, row-split, results top, run row, LLM option, tier descriptions, source panel, About report and FAQ config. Three-column variants (`.row-keyed` 112px key + flexible + right-col; `.tier` count + name + right-col; `.sources` input + "or" + right-col) keep their last track on `--right-col`.

Responsive: at 860px all split grids collapse to one column; the hero reorders to title, dial (max 340px), lead, actions; phase chips become a vertical list; tiers become count + name over description. At 1100px the 4-up rules and 3-up results grids go to 2 columns; at 1360px the provider toggle goes 2x2; at 640px it stacks, the score scale becomes a vertical list, and the header wraps with nav on its own row. Hero min-height is `min(calc(100svh - 84px), 1040px)` on wide screens.

Rhythm: rows pad 40px top and bottom (30px at 860px); section heads leave `clamp(40px, 5vw, 72px)` below; the band has 128px vertical padding (88px at 860px).

## Elevation & Depth

Flat. No box-shadows, gradients or blurs. Depth comes from 1px hairlines, a single surface tone for code and log regions, and the orange band. The only shadow-like device is a 1px `box-shadow: 0 1px 0 0 var(--mark)` that thickens the URL input underline on focus.

## Shapes

Square. Radius is 2px on buttons, inputs, code blocks, dropzone, provider toggle, checkbox, theme buttons and focus outlines. Borders are 1px; accent rules are 3px (selected provider top edge, phase fill, final score-scale segment). Markers are small solid squares (11px tier badge, 9px error mark), never circles. Dividers between list items are 1px lines, with a 10px by 1px dash as the list bullet.

## Components

### Buttons
- **Primary (`.btn`, `.upload-actions .primary`, `#download-json-button`):** Ink fill, ground-colored text, 1px ink border, 2px radius, min-height 54px (46px for download), padding 0 26px, Archivo 600 17px. Trailing chevron.
- **Hover:** fill goes transparent, text becomes ink, chevron shifts 3px right; transitions 0.18s.
- **Secondary:** transparent, 1px Line Strong border, ink text; border goes ink on hover. **Quiet:** no border, text color.
- **Text link (`.text-link`):** ink 600 17px with chevron, no underline.
- **Disabled:** opacity 0.55, `cursor: progress`.
- **In the band:** black fill, `#f5f5f2` text; hover is transparent with black text.

### Header and Navigation
Brand wordmark (Archivo 700, 20px, -0.035em) left; nav links (15px, Text color, Ink on hover and for `aria-current="page"`) and a two-button theme toggle (36px targets, `aria-pressed`) right. Under 640px the nav drops to a second row.

### Section Head, Rows
Section head: h2 left, muted paragraph right on the split, aligned to the bottom. Rows (`.rows`, `.row`): 1px top border, final 1px bottom border, 40px padding. Keyed rows add a 13px mono key column.

### Dropzone, URL Input, Checkbox
Dropzone: 1px dashed Line Strong, min-height 220px, ink 800 title; hover and drag go ink border and Surface fill (drag turns the border solid). URL input: borderless with a 1px bottom line; hover ink, focus orange. Checkbox: 22px square, 1px Line Strong, orange fill with black tick when checked.

### Provider Toggle
Four-cell segmented control in a 1px Line border; selected cell shows a 3px orange top edge; model name and badge in 12px mono.

### Run Phases and Status
Seven phase chips in a row, each with a 1px Line Strong top and a 3px orange fill that grows via `--phase-fill-progress` (0.25s linear); skipped phases use a dashed top. Status panel is mono 14px between two hairlines; errors add a 9px orange square. Log is a collapsible `details` with a Surface body.

### Results
Score card: giant ink numeral followed by an orange full stop, tier badge with an orange square. Issues list: 76px mono rule ID column plus reason in muted 15px. JSON view: Surface block, 13px mono, copy button 36px. Result cards use a 1px top border, no fill.

### Tier Rows and Score Scale
Tier: large count numeral, h3 name, mono range, muted description on `--right-col`. Scale: a flex bar sized by `--span`, 1px ink segment edges, the last segment capped by a 3px orange top.

### Dial (signature)
Hero SVG, `viewBox="25 16 430 356"`, `aria-hidden`. Thirty ticks on four arcs (base lines 1.3px in `--tick`, arcs 1px at 0.55 opacity). Each tick has a lit overlay line (2.6px `--mark`, `stroke-dasharray: 46 200`, `stroke-dashoffset: 12` at rest). Four mono labels (1.x, 2.x, 3.x, 4.x) sit inside the arcs.
- **Motion:** one 13s infinite loop on `--ease` `cubic-bezier(0.22, 0.7, 0.2, 1)`. Ticks `t0`-`t29` are staggered about 1.15% (~150ms) apart within four groups (ticks 0-9, 10-12, 13-19, 20-29), each group starting at 3%, 17%, 23% and 33% of the loop. Lit ticks extend to offset 0 (full), hold until about 47.7%, retract to offset 12 until 92.3%, then reset to 46 (hidden). Labels `g0`-`g3` go from opacity 0.7 to 1 as their group lights.
- **Reduced motion:** under `prefers-reduced-motion: reduce`, dial animations and skeleton pulses are disabled (`animation: none`); the dial rests at the static state (lit ticks at offset 12, labels fully opaque). Shared CSS sets `scroll-behavior: auto` and reduces all transitions to 0.01ms.

### Footer
Links (15px Text) and a 1px-topped bottom row in muted 14px with a 13px mono version stamp.

## Do's and Don'ts

### Do:
- **Do** take every color from the custom properties; switch themes only by `html[data-theme]`.
- **Do** align any two-part layout to `--split` and `--right-col` so the right column keeps the shared line.
- **Do** separate content with 1px `--line` hairlines and 40px row padding.
- **Do** use 2px radius and 1px borders for all controls.
- **Do** use weight 800 with negative tracking for display and numerals; mono for values.
- **Do** keep one `.band` per page, placed before the footer.
- **Do** keep `:focus-visible` as a 2px `--mark` outline with 3px offset (black inside the band).
- **Do** keep interactive targets at 36px or larger (buttons 46-54px).
- **Do** keep controls working with the dial animation off and transitions near-zero under reduced motion.

### Don't:
- **Don't** add a second accent hue or use orange for body text.
- **Don't** use box-shadows, gradients or rounded cards for separation.
- **Don't** repeat the orange band on a page or use it for in-page callouts.
- **Don't** set mono type for headings or decoration.
- **Don't** make new two-column grids with ad hoc ratios.
- **Don't** convey state by color alone: skipped phases are dashed, selected providers get a top rule, errors get a square marker plus text.

## Accessibility Commitments

- Light and dark themes via the header toggle (`aria-pressed`); `color-scheme` follows the theme.
- Visible focus on every interactive element; custom checkbox keeps a focusable native input.
- Dial SVG is `aria-hidden`; the status panel is `aria-live="polite"`.
- Reduced motion handled in `shared.css` (smooth scroll and transitions) and `index.html` (dial, skeleton).
- Layout reflows to a single column at 860px with no horizontal overflow (`overflow-x: hidden` on body); text scales with `clamp()`.
- Muted text values differ per theme (`#98988f` dark, `#6b6b64` light) so secondary copy keeps its role on both grounds.
