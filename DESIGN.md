# Scholar Pal — reader and motion design

## Design intent

A research reading workspace, not an analytics dashboard. The product is a portable, searchable paper guide with a chaptered lecture. Typography and source evidence have priority over decoration. Preserve the established paper-white and green identity; the reader is designed for long sessions, offline and in a browser, while the film uses the same visual vocabulary at larger scale.

## Visual system

- Paper `#f7f7f2`, surface `#fffefa`, rail `#eeefe8`, ink `#202b25`, muted `#56645b`, accent `#24644c`, selected `#dce8db`, line `#d9ddd3`. Accent identifies actions, navigation and audio state, not decoration.
- Georgia/Times serif for editorial headings and formula display; system sans for prose and controls. No downloaded fonts, runtime libraries, or CDN requests. One readable content column; page citations align with their entry. Dense headings may wrap without squeezing actions.
- Desktop: fixed-height masthead, sticky chapter navigation and contextual outline, reading column, persistent audio transport. Tablets drop the outline; phones use a horizontally scrollable section rail and a two-row transport. Counts are real data, not decorative indices.
- Thin rules separate entries. The finding and the formula each earn a distinct surface; ordinary paragraphs do not. Source pages use a native dialog for the local reader and direct page-specific PDF links for public exports.
- Keyboard focus is explicit. Controls have text or accessible names. Reduced motion disables optional transitions. Search reports matches and empty states. Chapter progress is position within the lecture, not elapsed audio time.

## Demo media

The launch film is original, silent editorial motion graphics using the example guide's actual subject, excerpts, calculations and feature names. It is not footage of a running browser. Its camera is the page: rule reveals, moving typeset excerpts, a sequential numerical example, a research timeline and chapter navigation. The GIF is a compact, silent cut of the same story. Keep explanatory text legible, transitions restrained and the CTA truthful. Generate both via `python tools/render_media.py` (Pillow, FFmpeg, and open-source fonts; see script).
