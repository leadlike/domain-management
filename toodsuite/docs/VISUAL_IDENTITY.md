# ToodSuite visual identity

ToodSuite has its own identity, distinct from the 7 brands it publishes for (in particular from the slate
and blue palette proposed for leadlike.fr). Proposal dated 5 December 2026, pending the architect's approval.

## Direction

- **Idea:** a core that receives content and distributes it to channels, without mixing. Motif: a dark
  central disc, curved violet routes, rounded tiles for channels, mint dots for "published".
- **Style:** flat geometric illustration, 3 px strokes, very rounded corners (12 to 16 px), solid fills
  with no gradient or shadow, plenty of negative space.
- **Tone:** calm, precise, technical without jargon. Formal address ("vous") on the French site.
- **Avoid:** platform logos, realistic people, "AI" robots and brains, neon, rainbow gradients, text
  embedded in images, watermarks.

## Palette

| Role | Color |
|---|---|
| Ink (text, core) | `#161427` |
| Secondary text | `#4B4862` |
| ToodSuite violet (accent, routes) | `#5B3DF5` |
| Mint (published, success) | `#2DD4A7` |
| Illustration background tint | `#EFECFF` |
| Paper (alternating sections) | `#F7F6F2` |
| Rules | `#E6E3DA` |

Typography: system font (`system-ui`), headings at 600 to 700, slightly tight letter spacing.

## Site visuals (current version)

The four visuals in `sites/toodsuite.com/assets/` are hand-drawn SVGs in this palette: zero credits,
a few KB each, sharp at every size. They can later be replaced by images generated with the prompt below.

| File | Section | Format |
|---|---|---|
| `hero.svg` | Home | 4:3 (560 × 420) |
| `channels.svg` | Multi-network distribution | 9:2 (720 × 160) |
| `download.svg` | Download the code | 9:5 (360 × 200) |
| `signup.svg` | Sign up | 9:5 (360 × 200) |

## Generation prompt (Gemini first, ElevenLabs only with approval)

Frugality rules: reuse an existing visual in R2 (`toodsuite/site/`) first, one generation per visual, no
multiple variants, check ElevenLabs credits beforehand (stop below 20%).

```text
You are the visual director of ToodSuite, an engine that publishes several brands' content to their networks without ever mixing them.

Art direction (follow strictly):
- Flat geometric illustration, solid fills, no gradient, no drop shadow, no 3D effect.
- Exclusive palette: ink #161427, violet #5B3DF5, mint #2DD4A7, very light lavender background #EFECFF, white.
- Shapes: dark central disc, thin curved routes, square tiles with very rounded corners, small mint dots.
- Plenty of negative space; airy composition, readable at small sizes.
- Forbidden: text, letters, numbers, logo, watermark, social network logos, faces, realistic people, robots, brains, neon.

Scene to produce: {scene}
Format: {aspect_ratio}. Reserved negative space: {negative_space}.

Reply with the image only.
```

| Visual | `{scene}` | `{aspect_ratio}` | `{negative_space}` |
|---|---|---|---|
| Home | A dark disc in the center, ringed in violet, with five curved routes leading to five white tiles (an image, a circle, a play button, audio bars, a simplified silhouette); three mint dots on the routes | 4:3 | none |
| Multi-network distribution | A stylized text sheet on the left, linked to a small dark disc, from which three routes lead to an image tile, a vertical video tile and an audio tile | 9:2 | none |
| Download the code | A dark code window with colored lines (violet, mint, faded white), a mint circle with a down arrow at the bottom right | 9:5 | left margin |
| Sign up | Three stepped cards, left to right: a profile, two linked rings (connection), a dark card with a mint check mark | 9:5 | none |
