# HTML slides

For animated diagrams, see the [scientific animation guide](../html-animation/README.md).

Use this target for a fixed-canvas scientific presentation. Start with the
[example deck](example/index.html), which explains when and how to use each layout.
Read the shared [foundations](../../design/foundations.md) and [report tools](../../tools/README.md).
Use [Matplotlib figures](../matplotlib-figures/README.md) for plots.

```sh
uv run --no-project tools/create_report.py --target html-slides --out X
```

## Authoring

1. Edit `X/index.html` directly. `template.html`, `slides.css` and `slides.js` are
   authoring sources; generated reports copy their assets and never import Demolab
   paths at runtime. The authoring root contains index.html, figures.py and assets/.
2. Each `section.slide` needs a heading identified by `aria-labelledby`. Keep the
   heading short and descriptive. The example uses layout names so authors can
   request them by name; real reports use scientific headings.
3. Slides have a fixed 1440 × 810 canvas, uniformly scaled to the viewport. Centre the
   title, contents, central text and one- and two-column layouts vertically as complete
   blocks. Other slides start 48 px from the top. Use a
   34 px bold mixed-case heading aligned with the left edge of the content,
   followed by 24 px of space or 6 px before a subtitle. On screen,
   the deck measures each slide on startup and after font loading. It adjusts
   type in half-pixel steps and wraps prose within the available space. The size
   limits below are in canvas pixels. Print retains separate sizes. Split content
   that still overflows at the minimum size.
4. Slides stack vertically, one viewport each. Scroll or swipe to snap to a slide.
   Previous/Next buttons, Left/Right keys and contents links move to the same positions. The white
   bars reserve at least 56 pixels each. The top bar has a muted navigation hint,
   centred serif “Slide X/Y” counter and unboxed arrow controls with 44 px minimum targets. Small screens use
   compact controls.
5. The URL fragment preserves position, for example `#slide-5`. Refreshing restores
   that slide; navigation replaces the history entry. Malformed fragments open
   slide 1, and excessive slide numbers are limited to the last slide.
6. The Demolab version is pinned in the report snapshot and shown at bottom right.
   Use the [shared tools](../../tools/README.md) to create, refresh, validate and export.
   Check the actual desktop/mobile layout, keyboard navigation and print output.
7. Keep the font preloads in the document head. On opening a deck, the browser
   waits up to two seconds for fonts, text fitting and the opening slide's images
   before showing the slides and controls together. The deck prepares figures on
   the current and adjacent slides as you navigate. For the [preview and export tools](../../tools/README.md#report-figures),
   save matching PNGs at least 2560 pixels wide alongside
   dense SVGs to enable smaller previews. For direct local HTML reading, add
   `loading="lazy" decoding="async"` to figure images as in the example.

## Screen typography

| Content | Minimum | Maximum |
| --- | ---: | ---: |
| Central text | 24 | 28 |
| One column | 23 | 24 |
| Two columns | 22 | 22 |
| Three or four columns | 19 | 24 |
| Reference list | 19 | 25 |
| Source links | 20 | 26 |
| Panel captions | 20 | 23 |
| Main caption above a footnote | 20 | 23 |
| Parameter table | 17 | 20 |
| Contents links | 19 | 28 |

Each group shares one size across its columns or panels. Keep body text and
run-in headings inheriting that size. Avoid fixed font sizes in report overrides.
Short passages can leave space at the upper limit. Check long equations and
unbreakable labels at the minimum.

## Layout names

| Name | Markup | Use |
| --- | --- | --- |
| Title | `slide--title`, `title-layout` | Title, lead, author and date |
| Table of Contents | `slide--contents`, `title-contents` | One or two columns of numbered slide links |
| Central Text | `slide--text`, `text-content` | Author-written prose, lists, quotations or equations |
| 2×2 Figure | `slide--figure`, `panel-figure` | Four related panels with captions on the right |
| 1×1 Figure | `slide--figure`, `panel-figure` | One large plot and one caption |
| Figure Only | `slide--figure-only`, `central-figure` | Titled figure without a visible caption |
| Figure + Footnote | `panel-figure--note` | One summary caption and a technical footnote |
| One Column, Two Columns, Three Columns, Four Columns | `slide--methods`, `methods-columns` | Sequential newspaper-style methods columns |
| Table | `slide--parameters`, `parameter-table` | Technical parameter summary |
| List | `slide--references`, `references-columns` | Two central columns of citations or technical links |

## Composition

1. Open with a title slide using `div.title-layout` and `header.title-intro`.
   Write the title as a single `h1`. Allow it to wrap naturally across the
   1080 px reading area. On screen, use 56 px for the title, 28 px for the
   lead and 20 px for the byline and optional provenance row.
   Put `nav.title-contents` on slide 2. Its `ol.title-toc` with `data-title-toc`
   lists the remaining slide headings, including visually hidden ones.
   Use the standard slide heading. Up to six entries share the central text
   layout. Longer lists use two columns. Slide numbers start at 03.
   When splitting an older title slide, update numbered links
   to account for the extra slide.
2. Central text uses `div.text-content` for an 880-pixel reading area, centred
   horizontally and vertically with its heading. Left-align the heading and prose.
   Authors can use paragraphs, subheadings, lists, blockquotes and prerendered
   equations. There are no required content slots beyond the accessible heading.
3. Figure-led slides use `figure.panel-figure`: an image area on the left and a
   396-pixel caption column on the right, with a 48-pixel gap. An optional
   `p.slide-subtitle` follows the slide heading. The image area uses a 900 × 620
   design-pixel envelope; export with a matching aspect ratio and readable labels.
4. Number figures consecutively, independently of slide numbers. Put a visible
   `span.figure-number` above the image at its upper-left edge, inside
   `div.figure-visual`. Retain stable IDs and meaningful alt text. Refer to panels
   as Figure 1A, Figure 1B, etc.; omit a panel letter for a single-panel figure.
5. Captions tell the figure’s story in short, separated sentences. Establish the
   comparison, describe what changes and explain what the evidence supports.
   Give each point its own paragraph when useful. Use one `section.panel-caption`
   per panel; group A/B and C/D in `caption-row` containers. Match panel letters,
   use short bold serif headings and retain semantic series colours. Use whitespace
   between captions rather than horizontal separators.
6. Figure + footnote uses `figure.panel-figure.panel-figure--note`. Put all main
   text in one `section.panel-caption`, followed by `small.caption-footnote` inside
   `figcaption.panel-captions`. The note is pinned to the bottom; the main text is
   vertically centred above it. Use superscript asterisks in the relevant sentence
   and note, with `aria-describedby`. Avoid hash links that change the active slide.
   Keep caveats that change the conclusion in the main caption. Do not fix text heights.
7. Figure Only centres the image block and aligns its heading and number to
   the image’s left edge. Specify image width and height for accurate sizing
   before lazy loading. Keep an accessible hidden caption and explain the figure in adjacent
   slides or spoken delivery.
8. Set `column-count` on `div.methods-columns` for one to four columns. On screen,
   use 720 px for one column or two 552 px columns with a 56 px gutter.
   The heading and text share a centred block of natural height. Use 1.48
   line spacing and 16 px between paragraphs. Aim for 60–70 characters per
   full line in one column and 45–55 in two. For comparisons, keep each short
   section together with `break-inside:avoid` and align paired equations.
   If central text or either reading layout exceeds its space at the minimum
   size, the active slide gets `data-overflow` and a console warning. Shorten
   the prose or split it at a change of topic. Three and four columns flow
   from the top left with adaptive leading. Keep natural word spacing. Use bold
   run-in headings, optional inline `span.method-reference`, and no subtitle.
   Check for overflow, especially in the fixed-height three- and four-column layouts.
9. Number multi-page methods sections explicitly. Prefer
   subsection boundaries; label continuations and preserve equation numbering.
   Prerender [KaTeX equations](../../tools/README.md#equations), define every symbol
   and unit, and keep display maths within the column width.
10. Table uses a numbered table caption, quantity/symbol/condition/unit headers
    and grouped table bodies. Centre the Symbol header and column. Read values
    from the same evidence as the figures. Use two significant figures for
    continuous values and preserve exact identifiers/counts. Put a compact provenance
    note below. Add a connectivity matrix only for an actual network.
11. List uses an ordered list in two central columns, bracketed numbers and
    hanging indents. Keep red links underlined and regular weight. Keep citations together and verify every source. The example
    entries are explicitly fictional citations and technical links; replace them
    with a verified bibliography or real resources.
12. Optional source lists can use `slide--sources` and `source-links`, with one central ordered list of descriptive links and short
    explanations. Distinguish scientific inputs, plotting code, useful exports,
    provenance and presentation configuration. State when examples are synthetic.
