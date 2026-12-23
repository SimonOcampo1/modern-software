# Design: Software moderno

The locked system. Every Hallmark run reads this first and pages share it. Change it on purpose; the file is the rule.

## System
- Genre: atmospheric
- Shape of the first page: brutalist hero (huge fitted title + halftone emblem + one segmented control), then sections with stacked heads
- Theme: Spore, fonts swapped (vibe: "dark study cellar, brutal type, halftone dots")
- Axes: dark warm paper / grotesk display set huge in caps / one coral accent · posture: quiet chrome, loud type

## Tokens
`web/tokens.css` is the source of truth. The roles:
```css
:root {
  --color-paper: oklch(15% 0.012 60);  --color-paper-2: oklch(19% 0.014 58);  --color-paper-3: oklch(24% 0.02 50);
  --color-ink: oklch(93% 0.022 85);  --color-ink-2: oklch(84% 0.022 78);  --color-muted: oklch(67% 0.02 70);  --color-rule: oklch(31% 0.016 60);
  --color-accent: oklch(77% 0.09 30);  --color-accent-ink: oklch(15% 0.012 60);  --color-focus: oklch(86% 0.06 30);
  --font-display: "Hanken Grotesk", ui-sans-serif, system-ui, sans-serif;  --font-body: "Hanken Grotesk", ui-sans-serif, system-ui, sans-serif;  --font-outlier: "IBM Plex Mono", ui-monospace, monospace;
  --radius-card: 14px;  --radius-pill: 999px;  --rule-hair: 1px;  --shadow-card: 0 16px 40px oklch(8% 0.01 60 / 0.4);
  /* category colours, one per group (units, topics): same lightness, hue steps */
  --unit-0: oklch(77% 0.09 30); --unit-1: oklch(78% 0.09 80); --unit-2: oklch(76% 0.08 150);
  --unit-3: oklch(76% 0.07 210); --unit-4: oklch(74% 0.08 290); --unit-5: oklch(77% 0.08 0);
}
```
The spacing scale, the type scale, the easings and the durations are the scaffold's and live in `tokens.css`.

## Type
- Hero title: display face, 600, uppercase, letter-spacing -0.065em, line-height 0.8, fitted by script to the container width (max two balanced lines, capped by half the viewport height). Words clip only vertically (`overflow: visible clip`) so glyphs never lose their edges.
- Section heads: h2 with the lead stacked under it, left-aligned, `text-wrap: balance`, one hairline under the pair.
- Reading text: light Hanken Grotesk (300; bold 500), 19px, line-height 1.7, justified with `hyphens: auto` and `lang="es"`; subheads with a hairline under them, wiki style.

## Controls
- Primary actions: one segmented pill (two halves, translucent paper-2, hairline ring, 44px), the first half filled ink, centred under the title.
- Chips: pill, hairline ring, a swatch dot in the category colour.

## Chrome
- Top bar fixed: a soft paper gradient over the hero so links read on the dots; past the hero it turns solid (blurred paper, hairline) over 0.5s, never instantly.

## Motion
- Character: calm. Title words rise once; the halftone emblem turns and leans away from the pointer; nothing animates offscreen (IntersectionObserver pauses canvases and the 3D map). Under reduced motion everything ends at once.

## Exports
`web/tokens.css` in this project. Reusable pieces and the lessons behind them: the `design-halftone` skill.
