# ICM Branding Guidelines

**Version:** 1.0 — March 2026
**Scope:** All ICM-branded surfaces — web interfaces, PDF reports, email correspondence, printed documents, slide decks, logo design, and external communications.
**Source of truth:** Derived from `icm/icm_docs.html` and `icm/icm_frontend.html`.

> This file is the single reference for anyone building, redesigning, or producing anything under the ICM brand. Use it before opening a design tool, writing a report template, composing a formal email, or creating a new web page. If something is not described here, default to the closest documented pattern rather than inventing a new one.

---

## Table of Contents

1. [Brand Personality](#1-brand-personality)
2. [Colour Palette](#2-colour-palette)
3. [Typography](#3-typography)
4. [Logo & Wordmark](#4-logo--wordmark)
5. [Layout & Spacing](#5-layout--spacing)
6. [UI Components](#6-ui-components)
7. [Data Visualisation & Tables](#7-data-visualisation--tables)
8. [Status & Badge System](#8-status--badge-system)
9. [Iconography & Decoration](#9-iconography--decoration)
10. [Motion & Transitions](#10-motion--transitions)
11. [Accessibility Requirements](#11-accessibility-requirements)
12. [Document & Print Guidelines](#12-document--print-guidelines)
13. [Email Guidelines](#13-email-guidelines)
14. [Voice & Tone](#14-voice--tone)
15. [What Never to Do](#15-what-never-to-do)

---

## 1. Brand Personality

ICM is a professional-grade financial tool built by a PhD quant and his son. The brand sits at the intersection of **institutional rigour** and **engineering precision**. It is not a startup brand. It is not a consumer brand. It is closer in spirit to a premium Bloomberg terminal than to a fintech app.

The aesthetic is **dark, warm, and sparse**. Gold on near-black. Serif headings for substance; monospace body for precision. Everything is slightly understated. Nothing shouts. The interface earns trust through restraint, not decoration.

**The three adjectives that should describe any ICM-branded surface:** precise, warm, serious.

---

## 2. Colour Palette

All colours are defined as CSS custom properties in `icm_docs.html`. Reproduce these values exactly — do not approximate or substitute.

### 2.1 Background Scale

These form a layered depth system. `--bg` is the deepest layer (page background); each step is slightly lighter and used for progressively raised surfaces.

| Token | Hex | Usage |
|---|---|---|
| `--bg` | `#0c0e11` | Page / canvas background |
| `--bg2` | `#11141a` | Header, sidebar, footer, card base |
| `--bg3` | `#171b22` | Raised surface — table headers, code blocks, card inset, pipeline stages |
| `--bg4` | `#1d2229` | Inputs, dropdowns, active/current state backgrounds |

### 2.2 Border Scale

Used exclusively for lines, dividers, and component outlines. Never use as fill.

| Token | Hex | Usage |
|---|---|---|
| `--border` | `#252b34` | Primary border — component edges, table lines, section dividers |
| `--border2` | `#1a1f27` | Subtle border — secondary dividers within components, heading underlines |

### 2.3 Gold — Primary Brand Colour

Gold is the ICM signature. It appears on active states, highlights, the logo, and all decorative accent elements. Use it deliberately — it should feel earned, not scattered.

| Token | Hex | Usage |
|---|---|---|
| `--gold` | `#c9a84c` | Active nav indicator, h3 headings, focus rings, callout borders, code keywords, inline decoration lines |
| `--gold2` | `#e8c87a` | Logo text, h1 headings, card stat values, release names, person names — the brightest gold, used for the most prominent elements |
| `--gold-dim` | `#b08840` | Dimmed gold — badge borders, inactive decorative elements, code inline colour, callout accents in rest state |
| `--gold-glow` | `rgba(201,168,76,0.10)` | Hover background fill — extremely subtle, never used as a solid |

### 2.4 Text Scale

| Token | Hex | Usage |
|---|---|---|
| `--text` | `#cdc8bf` | Primary text — `strong` elements, table first-column cells, h4 headings, active states |
| `--text-dim` | `#8a8580` | Body text — paragraph copy, table cells, secondary labels |
| `--text-sub` | `#6a7078` | Subdued text — metadata, secondary navigation, footer, table headers, decorative labels |

### 2.5 Semantic Colours

Used exclusively to communicate meaning. Do not use them decoratively.

| Token | Hex | Meaning | Typical uses |
|---|---|---|---|
| `--green` | `#5a9e72` | Success / complete / positive / GET | `✓ COMPLETE` status, passing test counts, GET method badges, accessibility strip, `is` checks |
| `--red` | `#b85050` | Error / failure | Validation errors, failed tests — defined but used sparingly in the current UI |
| `--blue` | `#4a83b4` | Info / POST / in-progress | POST method badges, `IN PROGRESS` status, info callout border, method signature arguments |
| `--blue-dim` | `#2a4a66` | Dimmed blue | Reserved for subtle info backgrounds |
| `--orange` | `#e8903a` | Warning / next / pending | `NEXT SPRINT` status, `warn` callout border, `PENDING` evolution status, numeric syntax highlighting, protected endpoint badges |

### 2.6 Colour Usage Rules

- **Never use white (`#ffffff`) as a text colour.** The warmest text is `--text` (`#cdc8bf`).
- **Never use a pure black background.** The darkest background is `--bg` (`#0c0e11`).
- **Gold on dark background only.** Gold text on any background lighter than `--bg3` will fail contrast requirements.
- **Semantic colours carry meaning.** Using `--green` for a decorative element when nothing is complete is confusing.
- **Gold-glow is for hover states only.** `rgba(201,168,76,0.10)` and `rgba(201,168,76,0.04)–0.07` are hover/active background tints, not fill colours.

---

## 3. Typography

Two typefaces. No others.

### 3.1 Typefaces

**Cormorant Garamond** — display / headings / brand voice
- Weights used: 300 (light), 400 (regular), 600 (semi-bold)
- Italic variant used: 300 italic (`font-style: italic`)
- Source: Google Fonts
- Import: `family=Cormorant+Garamond:ital,wght@0,300;0,400;0,600;1,300`
- Character: Old-style serif. Elegant, slightly literary. Carries the human and intellectual side of the brand.
- Use for: h1, h2, logo, lead paragraphs, card stat values, release names, person names, formula displays, taglines, audio title overlays, valuation figures

**JetBrains Mono** — body / UI / code / data
- Weights used: 300 (light), 400 (regular), 500 (medium)
- Source: Google Fonts
- Import: `family=JetBrains+Mono:wght@300;400;500`
- Character: Monospace. Precision-coded. Carries the engineering and data side of the brand.
- Use for: body text, navigation, labels, badges, table data, code blocks, inline code, method signatures, time displays, metadata, footer, header links

### 3.2 Type Scale

All sizes are in pixels as used in the HTML. For print contexts, convert proportionally.

| Role | Font | Size | Weight | Colour | Letter-spacing | Transform |
|---|---|---|---|---|---|---|
| **h1** — section title | Cormorant Garamond | 38px | 300 | `--gold2` | 0.04em | — |
| **h2** — subsection | Cormorant Garamond | 26px | 300 | `--text` | 0.05em | — |
| **h3** — category label | JetBrains Mono | 11px | 400 | `--gold` | 0.2em | UPPERCASE |
| **h4** — sub-label | JetBrains Mono | 10.5px | 400 | `--text` | 0.14em | — |
| **Lead paragraph** | Cormorant Garamond | 18px | 300 | `--text` | 0.02em | — |
| **Body paragraph** | JetBrains Mono | 12.5–13px | 400 | `--text-dim` | — | — |
| **Body `strong`** | JetBrains Mono | 12.5px | 500 | `--text` | — | — |
| **Section eyebrow** | JetBrains Mono | 9px | 400 | `--gold-dim` | 0.32em | UPPERCASE |
| **Nav group label** | JetBrains Mono | 8.5px | 400 | `--gold-dim` | 0.28em | UPPERCASE |
| **Nav link** | JetBrains Mono | 10.5px | 400 | `--text-dim` | 0.1em | — |
| **Nav sub-link** | JetBrains Mono | 10px | 400 | `--text-sub` | 0.1em | — |
| **Card label** | JetBrains Mono | 8.5px | 400 | `--text-sub` | 0.2em | UPPERCASE |
| **Card value** | Cormorant Garamond | 24px | 300 | `--gold2` | — | — |
| **Card sub** | JetBrains Mono | 10px | 400 | `--text-sub` | — | — |
| **Logo** | Cormorant Garamond | 22px | 300 | `--gold2` | 0.14em | — |
| **Logo tagline** | JetBrains Mono | 10px | 400 | `--text-dim` | 0.22em | — |
| **Badge** | JetBrains Mono | 9px | 400 | `--gold` | 0.14em | — |
| **Footer** | JetBrains Mono | 9.5px | 400 | `--text-sub` | 0.14em | — |
| **Table header** | JetBrains Mono | 9px | 400 | `--text-sub` | 0.18em | UPPERCASE |
| **Table body** | JetBrains Mono | 11.5px | 400 | `--text-dim` | — | — |
| **Code inline** | JetBrains Mono | 11px | 400 | `--gold-dim` | — | — |
| **Code block** | JetBrains Mono | 11px | 400 | `--text-dim` | — | — |
| **About body text** | JetBrains Mono | 12px | 400 | `--text-dim` | — | — |

### 3.3 Line Height

| Context | Line height |
|---|---|
| Body paragraphs | 1.85 |
| Lead paragraph | 1.7 |
| Navigation | 1.0 (single-line items) |
| Code blocks | 1.7 |
| About body text | 1.85 |
| Release tagline | 1.65 |
| Small labels (badges, eyebrows) | natural / 1.0 |

---

## 4. Logo & Wordmark

### 4.1 Primary Wordmark

The ICM wordmark as used in the header:

```
ICM  INTERTEMPORAL CAPITAL MODEL
[Cormorant Garamond 22px 300 gold2]  [JetBrains Mono 10px text-dim uppercase letterspacing 0.22em]
```

The two parts are separated by a vertical divider (`1px` × `20px`, colour `--border`) with `16px` gap on each side.

### 4.2 Favicon / Icon Mark

The icon mark is a 64×64 SVG:
- Background fill: `#0c0e11` (`--bg`)
- Text: `ICM` in Georgia serif, `font-size: 20`, `font-weight: 300`, `letter-spacing: 2`, fill `#c9a84c` (`--gold`)
- Centred both axes

This is the reference for any standalone icon, app icon, or favicon. Georgia is used here (not Cormorant Garamond) because Cormorant Garamond is a web font not available in SVG without embedding — for any vector logo file, use Cormorant Garamond if the font can be embedded, otherwise Georgia as a fallback.

### 4.3 Avatar / Placeholder Mark

For person cards without a photo, the avatar uses a 80×80 SVG:
- Background: `#11141a` (`--bg2`)
- Decorative crosshair lines at midpoints and diagonal: `#252b34` (`--border`) and `#1a1f27` (`--border2`)
- Initials centred in Georgia, `font-size: 24`, `font-weight: 300`, `letter-spacing: 3`, fill `#c9a84c` (`--gold`)
- Corner accent polylines (top-left and bottom-right) in `#7a5f24` (deep gold, between `--gold-dim` and `--gold`)

### 4.4 Logo Clearance

Always surround the ICM wordmark with at least the height of the capital "I" of clearance space on all sides. Never place the wordmark on a background lighter than `--bg3` (`#171b22`).

---

## 5. Layout & Spacing

### 5.1 Page Structure

The documentation layout uses a two-column CSS Grid:
- **Sidebar:** `260px` fixed width, `--bg2` background, sticky.
- **Content:** fluid remainder, max-width `820px + 120px (padding)`.
- **Header:** sticky, `--bg2` background, `57px` height, `16px 40px` padding.
- **Footer:** `--bg2` background, `24px 60px` padding.

### 5.2 Content Padding

| Zone | Padding |
|---|---|
| Main content area | `52px 60px 80px` |
| Section bottom margin | `72px` |
| Card inner | `16px 18px` |
| Table cells | `9px 12px` |
| Callout box | `12px 16px` |
| Endpoint block body | `14px 16px` |
| About card body | `20px 24px` |
| Release body | `24px 20px` |

### 5.3 Grid Patterns

Two-column grids are used throughout. Gap is consistently `12px` for dense info grids (stat cards) and `20–28px` for content cards (media, about).

- Stat card grid: `1fr 1fr`, gap `12px`
- About card grid: `1fr 1fr`, gap `28px`
- Media card grid: `1fr 1fr`, gap `20px`

### 5.4 Scrollbar

Custom scrollbar: `3px` wide, transparent track, `--border` thumb. This is a deliberate refinement — never use the default browser scrollbar styling on ICM surfaces.

---

## 6. UI Components

### 6.1 Section Eyebrow

A small label above every h2. Renders as: `— OVERVIEW` (a `14px × 1px` gold line, then the text).

```css
font-size: 9px; letter-spacing: 0.32em; color: --gold-dim; text-transform: uppercase;
```
```css
::before { width: 14px; height: 1px; background: --gold; }
```

### 6.2 Callout Boxes

Three variants. Always a `2px left border` with faint background tint.

| Variant | Border | Background tint |
|---|---|---|
| Default (gold) | `--gold-dim` | `rgba(201,168,76,0.04)` |
| Info (blue) | `--blue` | `rgba(74,131,180,0.04)` |
| Warning (orange) | `--orange` | `rgba(232,144,58,0.04)` |

Strong text inside a callout uses `--text` (not `--gold`).

### 6.3 Header Badges

Small inline status chips in the header. No background fill. `1px solid` border. `3px 8px` padding. `9px` font size, `0.14em` letter-spacing, JetBrains Mono.

- Default: gold border + gold text
- Success variant: `--green` border + `--green` text
- Used for version numbers, test counts, compliance badges

### 6.4 Stat Cards

Used in 2-column grids to surface key metrics. Structure:
1. Label — 8.5px, `--text-sub`, uppercase, 0.2em letter-spacing
2. Value — Cormorant Garamond 24px, `--gold2`
3. Subtitle — 10px, `--text-sub`

Background: `--bg3`. Border: `1px solid --border`. No border-radius.

### 6.5 Endpoint Blocks

Used in the API reference section. Structure:
- **Head:** `--bg3` background, `11px 16px` padding. Contains method badge, path, and optional right-aligned access badge.
- **Body:** `14px 16px` padding. Contains description and code examples.
- Method badge `GET`: green background tint + green border + green text
- Method badge `POST`: blue background tint + blue border + blue text
- Protected badge: `--orange` text

### 6.6 Method Signatures

For displaying function signatures in API/code documentation:
- Background: `--bg3`. Left accent border: `3px solid --gold-dim`.
- Font: JetBrains Mono 11px, `--text-dim`.
- Function name: `--gold`
- Arguments: `--blue`
- Return type: `--green`

### 6.7 Pipeline / Evolution Strips

Horizontal strip of connected nodes, all same height. `1px solid --border` outer frame. Internal vertical dividers `1px solid --border`.

- Each node: `--bg3` background, `18–20px` padding.
- Current/active node: `--bg4` background + `2px solid --gold` top border.
- Future nodes: `opacity: 0.45`.
- Arrow separators: `--bg2` background, `--text-sub` colour, `font-size: 18px`.

### 6.8 Release / Media Cards

Bordered cards with a `--bg3` header bar and `--bg2` body.

- Header bar: `--bg3` background, `1px solid --border` bottom.
- Release name: Cormorant Garamond 22px, `--gold2`.
- Version label: JetBrains Mono 9px, `--gold-dim`, uppercase, 0.2em letter-spacing.
- Date: JetBrains Mono 9px, `--text-sub`, pushed right via `margin-left: auto`.
- Release tagline: Cormorant Garamond 14.5px italic, `--text`, bottom border `1px solid --border2`.

### 6.9 About / Person Cards

Used for team profiles. Two-part card:
- **Top section:** `--bg3` background, flex row with 80×80 avatar + name/role/tags. Bottom border `1px solid --border2`.
- **Body:** `20px 24px` padding, `12px` text.
- **Contact strip:** `--bg3` background, top border `1px solid --border2`, `9.5px` text links in `--text-dim`, gold icon colour.

Tag chips: `8.5px`, `0.1em` letter-spacing, `2px 7px` padding, `1px solid --border`, `--text-sub` — no background fill.

### 6.10 Custom Select / Dropdown

Consistent with `icm_frontend.html`. Trigger uses `--bg4` background. On open/focus: `1px solid --gold` border + `3px solid --gold` outline at 2px offset. Arrow indicator in `--gold-dim`, rotates 180° on open. Dropdown: `0 8px 24px rgba(0,0,0,0.55)` shadow, `1px solid --gold-dim` border.

### 6.11 Media Players (Video/Audio)

Transport bar: `--bg3` background, `10px 14px` padding. Controls use `1px solid --border` with `--gold-dim` icon colour. Focus/hover: `1px solid --gold` + `--gold` icon colour. Progress track: `3px` height, `--border` fill, `--gold-dim` progress fill (→ `--gold` on hover). Volume track: `48px` width, same colour logic.

---

## 7. Data Visualisation & Tables

### 7.1 Table Anatomy

| Element | Spec |
|---|---|
| Header row | `--bg3` background (implied via `thead`), `--text-sub` text, 9px, 0.18em letter-spacing, uppercase, `font-weight: 400` |
| Header bottom border | `1px solid --border` |
| Body row border | `1px solid rgba(37,43,52,0.6)` (transparent `--border`) |
| Body row hover | `rgba(201,168,76,0.02)` background — barely perceptible |
| Body cell default | `--text-dim`, `9px 12px` padding, `vertical-align: top` |
| First-column cell | `--text` (slightly brighter than other cells) |
| Code-value cell (`.td-code`) | JetBrains Mono 10.5px, `--gold-dim` |
| Mono cell (`.td-mono`) | JetBrains Mono 10.5px |

### 7.2 Syntax Highlighting

In code blocks, four semantic classes are used:

| Class | Colour | Semantic meaning |
|---|---|---|
| `.kw` | `--gold` (`#c9a84c`) | Keywords |
| `.cm` | `--text-sub` italic | Comments |
| `.st` | `--green` (`#5a9e72`) | Strings |
| `.nu` | `--orange` (`#e8903a`) | Numbers |

### 7.3 Formula Display

Mathematical formulas use a centred block component:
- Background: `--bg3`. Border: `1px solid --border`. Padding: `18px 22px`.
- Font: Cormorant Garamond 18px, weight 300, `--text`, letter-spacing 0.03em, line-height 2.2.
- Sub/superscript: JetBrains Mono 12px, `--text-dim`.

### 7.4 Valuation Table Special Rule

In tables where the middle and right columns contain EUR figures, apply Cormorant Garamond 16px weight 300 `--gold2` to those columns. This makes financial values visually distinct from descriptive text.

---

## 8. Status & Badge System

Status indicators appear consistently in roadmap tables and release notes. They are always small (9px), always JetBrains Mono, always with 0.12em letter-spacing. Never bold.

| Status | Class | Colour |
|---|---|---|
| ✓ COMPLETE / DONE | `.status-done` | `--green` (`#5a9e72`) |
| NEXT SPRINT / IN PROGRESS | `.status-next` | `--orange` (`#e8903a`) |
| NOT STARTED / FUTURE / PHASE N | `.status-future` | `--text-sub` (`#6a7078`) |

Evolution node status pills use the same colour logic but are rendered as `1px solid` bordered inline chips (`2px 8px` padding, 8.5px, uppercase):

| Variant | Colours |
|---|---|
| Live | `--green` text + border |
| Pending / In progress | `--orange` text + border |
| Future | `--text-sub` text + border |

---

## 9. Iconography & Decoration

### 9.1 Icons

ICM uses inline SVG icons only — no icon font, no external icon library. All icons are:
- 12×14px typical size
- `fill="currentColor"` — colour is inherited from the parent
- `aria-hidden="true" focusable="false"` on all decorative instances
- Sourced from a small, consistent set (GitHub, LinkedIn, email, phone, play, pause, volume, mute)

### 9.2 Decorative Lines

Two recurring patterns:

**Eyebrow line:** `14px × 1px`, colour `--gold`, rendered via `::before` pseudo-element left of section eyebrow text.

**Nav group line:** `8px × 1px`, colour `--gold`, rendered via `::before` pseudo-element left of nav group label text.

These are the only decorative lines in the system. Do not introduce additional decorative line patterns.

### 9.3 Corner Accent

Used in the avatar SVG placeholder. Small L-shaped polylines in the top-left and bottom-right corners. Colour: `#7a5f24` (deep gold, not a named token — hardcoded in the SVG only). This is a contained decorative pattern for avatars, not a general-purpose element.

### 9.4 Audio Waveform Visualisation

60 vertical bars, `max-width: 4px`, `--border` colour by default, `--gold-dim` when active (played). Heights are deterministic from a sine/cosine seed — they are decorative, not data-driven. This pattern is specific to the audio player component.

---

## 10. Motion & Transitions

ICM uses motion minimally. All transitions are functional (communicating state changes), not decorative.

| Element | Transition |
|---|---|
| All colour/border hover changes | `0.12–0.15s` ease |
| Dropdown arrow rotation | `0.15s` ease |
| Custom select border/shadow | `0.15s` ease |
| Section entry animation | `fadeIn 0.4s ease both` — `opacity: 0 → 1`, `translateY(6px → 0)` |
| Skip link reveal on focus | `top 0.1s` ease |
| Waveform bar colour change | `background 0.4s` ease |
| Progress fill hover | `background 0.15s` ease |

**`prefers-reduced-motion`:** The current codebase does not explicitly suppress the `fadeIn` animation on `prefers-reduced-motion: reduce`. This should be added before any public institutional deployment:

```css
@media (prefers-reduced-motion: reduce) {
  section { animation: none; }
  * { transition-duration: 0.01ms !important; }
}
```

---

## 11. Accessibility Requirements

ICM is compliant with EN 301 549 and WCAG 2.1 Level AA. These are not optional on any ICM-branded digital surface — they are procurement prerequisites for EU-regulated financial institutions.

### 11.1 Focus Rings

All interactive elements must show a visible `3px solid --gold` outline at `2px offset` on `:focus-visible`. No exceptions.

```css
a:focus-visible, button:focus-visible { outline: 3px solid #c9a84c; outline-offset: 2px; }
```

### 11.2 Skip Navigation

Every multi-section page must include a `.skip-link` that becomes visible on keyboard focus, linking to `#mainContent`. Style: `--gold` background, `--bg` text, positioned off-screen until focused.

### 11.3 Colour Contrast

With the defined palette, verified contrast ratios:
- `--gold2` on `--bg`: passes AA large text
- `--text` on `--bg`: passes AA
- `--text-dim` on `--bg2` / `--bg3`: passes AA for body text sizes (12px+)
- `--text-sub` on `--bg2`: borderline at small sizes — do not use `--text-sub` for body copy below 11px

### 11.4 Semantic Markup

- Navigation group labels must be real heading elements (`<h2>`) with visual styling applied via CSS, not `<div>` or `<span>`. This is critical for screen reader navigation.
- ARIA labels on all navigation landmarks and icon-only buttons.
- `aria-hidden="true" focusable="false"` on all decorative SVGs.
- `alt` text on all informational images.

### 11.5 Keyboard Navigation

All interactive elements (links, buttons, dropdowns, custom controls) must be keyboard-operable. Custom select components must support `Enter`, `Space`, `Escape`, and arrow keys.

---

## 12. Document & Print Guidelines

For PDFs, printed reports, and slide decks, the following translations apply. The full ICM dark palette cannot be reproduced in print — use the light-on-dark system only for screen, and the following for print.

### 12.1 Print Colour Translations

| Screen token | Print equivalent |
|---|---|
| `--bg` (page bg) | White (`#ffffff`) |
| `--bg2` / `--bg3` | Light grey (`#f5f5f5` / `#eeeeee`) |
| `--border` | Mid grey (`#d0d0d0`) |
| `--gold2` (headings) | `#7a5f24` (dark gold — readable on white) |
| `--gold` (h3, accents) | `#9a7530` (medium gold) |
| `--text` | Black (`#1a1a1a`) |
| `--text-dim` | Dark grey (`#444444`) |
| `--text-sub` | Mid grey (`#888888`) |
| `--green` | `#2d7a48` (darker green for print) |
| `--orange` | `#c4661a` (darker orange for print) |
| `--blue` | `#2a5f8a` (darker blue for print) |

### 12.2 Print Typography

Cormorant Garamond and JetBrains Mono are both available as Google Fonts and can be embedded in PDF generation (ReportLab, Playwright, WeasyPrint). If embedding is not possible:

- Cormorant Garamond fallback: Georgia
- JetBrains Mono fallback: Courier New

**Important for ReportLab:** Never use Unicode subscript/superscript characters (`₀¹²`). Use `<sub>` and `<super>` XML tags inside `Paragraph` objects instead. The built-in fonts do not include these glyphs and will render as solid black boxes.

### 12.3 Print Layout

- Page size: A4
- Margins: 22mm left/right, 16mm top, 14mm bottom
- Header bar: dark background strip with gold rule below (matches web header aesthetic at scale)
- Footer: page number centred, `Confidential — Independent Technical Review` label
- Section eyebrows: retain the small uppercase label above each major section heading
- Tables: alternating `--bg2` / `--bg3` equivalent row shading (light/lighter grey)

---

## 13. Email Guidelines

For formal ICM correspondence (bank outreach, investor communications, partner introductions):

### 13.1 Signature Block

```
[Name]
[Role] — ICM / Intertemporal Capital Model
[Email] · [Phone]
linkedin.com/in/[handle]
github.com/NicolasAdem/icm
```

Plain text only — no HTML signatures for cold outreach. The name should use full capitalisation (not stylised).

### 13.2 Subject Line Conventions

- Use sentence case: `ICM pilot discussion — ING Belgium`
- Never use ALL CAPS subject lines
- Lead with the institution name or topic, not "ICM" unless the recipient already knows the product

### 13.3 Tone in Email

Apply the same voice principles as the documentation (see Section 14). Be direct. Do not use exclamation marks. Do not say "excited to" or "thrilled to". Say what the model does and what you're asking for.

---

## 14. Voice & Tone

The ICM brand voice is consistent across the documentation, release notes, and all formal communications. Study the About section and the Pichu/Pikachu release descriptions as reference for the written tone.

### 14.1 Characteristics

**Direct.** State what the thing does before explaining why it matters. "ICM is a month-by-month lifecycle financial simulator" — not "ICM is a revolutionary approach to..."

**Precise.** Use exact numbers. "105 tests passing, 2 documented skips, 0 failures" — not "over a hundred tests". "EUR 250K–600K" — not "significant value".

**Understated.** The work speaks for itself. Do not claim rarity without immediately providing the evidence for it. Do not use marketing superlatives.

**Honest about limitations.** The documentation explicitly states what the model is not ready for. Confidence comes from clarity about scope, not from hiding gaps.

**Occasionally literary.** The Pokémon naming convention, the Pichu evolution narrative, the "friendship condition" framing — these are deliberate and earned. Use this register only for milestones and product narrative, never for technical specification.

### 14.2 Phrases to Use

- "The model is ready for institutional pilot discussions. It is not yet ready for production pricing decisions at scale."
- "This is not a feature; it is a procurement prerequisite."
- "The gap to [X] is a data and validation gap, not a conceptual or architectural gap."
- "One empirical study. One Pearson *r* above 0.5. That is the final friendship condition."

### 14.3 Phrases to Avoid

- "Revolutionary", "game-changing", "cutting-edge"
- "Excited to", "thrilled to", "pleased to"
- "World-class", "best-in-class"
- "Unique" (unless you immediately prove it)
- Exclamation marks in formal documents

---

## 15. What Never to Do

- **Never introduce a third typeface.** The system is Cormorant Garamond + JetBrains Mono. No exceptions.
- **Never use light mode.** ICM is a dark-background product. A light version does not exist and should not be created without a deliberate brand decision.
- **Never use rounded corners.** All components use `border-radius: 0`. The aesthetic is sharp-edged and precise.
- **Never use box shadows for decoration.** The only shadow in the system is `0 8px 24px rgba(0,0,0,0.55)` on the dropdown — functional, not decorative.
- **Never place text on a coloured background.** All text sits on a dark neutral from the `--bg` scale, never on gold, green, blue, or orange.
- **Never use gold as a background fill.** Gold appears as text, borders, lines, and the skip-link background (where it plays the role of a strong focus indicator against dark). It is not a background colour for content areas.
- **Never use gradients.** There are none in the system. Flat colour only.
- **Never right-align body text.** Content is either left-aligned or justified (`text-align: justify` for body in print; left-aligned for web body).
- **Never abbreviate "Intertemporal Capital Model"** to anything other than "ICM" in formal contexts.
- **Never use a font size smaller than 7.5px** for any visible text element — that is the absolute floor used in the current system (footer labels).