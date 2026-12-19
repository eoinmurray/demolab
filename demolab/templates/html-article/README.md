# HTML article

Use this target for a scrolling scientific article with a contemporary journal layout
and classical typography. The [example](example/index.html) is a reference for article sections and layouts. `template.html`
is the starter and `article.css` defines its article-specific styling.
Keep the font preloads and deferred `article.js` in the head. On screen, the
article waits up to 600 ms for fonts before showing the text. Figure links
start loading their target on hover, keyboard focus or touch. Links and
reading still work with JavaScript disabled.
Read [foundations](../../design/foundations.md), [report tools](../../tools/README.md) and
[Matplotlib figures](../matplotlib-figures/README.md) when plotting.

```sh
uv run --no-project demolab/tools/create_report.py --target html-article --out X
```

1. Use white for the article sheet and both side gutters.
   Keep narrow gutters on mobile and remove them when printing. Align the header,
   contents, abstract, prose, figures and tables to the same left edge. Allow
   wide material to extend to the right of the prose.
2. Start with a left-aligned title in `header.article-header`. Let it wrap naturally.
   The header and contents span the full reading area, up to 900 px on a 1040 px sheet.
   Use `div.article-meta` for the author, publication date in a `time` element
   with an ISO datetime, and optional affiliation, update date or article type.
   Add an optional one-sentence `p.article-description` that invites the reader
   into the question. Follow with `nav.article-toc`, then `section.article-abstract`
   for the scientific summary. A thin rule closes the abstract. Link the numbered sections in
   reading order. Where useful add a second list of figures and tables with short,
   descriptive titles as in the example. Keep both lists fully visible on screen. Use `li.table-start` on the first table entry.
   This navigation is omitted in print. Omit the journal masthead, generic
   affiliation line and footer.
3. Put reading content inside `div.article-body`. Computer Modern prose uses one
   left-aligned column, up to 660 pixels wide, shrinking naturally on narrow screens.
   Keep DOM order equal to reading order. Use sentence case for Roman-numbered principal
   headings (24 px) and serif subheadings (19 px). Use 18 px prose with 1.55
   line height and 12 px between paragraphs. Leave 56 px before principal headings,
   32 px before subheadings, 24 px before visuals and 44 px after the caption.
4. Place a figure directly between sections. Choose `figure-standard` for the
   660 px prose measure, `figure-compact` for a 420 px single plot or
   `figure-wide` for up to 900 px. Use a stable figure ID and meaningful alt text.
   Keep the visual and caption together as in this example.

   ```html
   <figure class="figure-compact" id="figure-3">
     <div class="figure-visual">
       <a href="assets/figures/heatmap.svg"><img src="assets/figures/heatmap.svg"
          alt="The field peaks at the centre and fades towards the edges."></a>
     </div>
     <figcaption><p><span class="figure-number">Figure 3.</span>
       <strong>Spatial field.</strong> Darker shades indicate higher values.</p></figcaption>
   </figure>
   ```

5. Begin the muted 15 px caption with the number and a short inline title.
   Explain the comparison, units, window and limitations. Match each panel with
   a `span.panel-letter` in the caption. Older labels above the image still work.
   For a short side caption add `figure-side-caption` to `figure-standard`.
   Below or at 820 px the caption moves underneath.
6. For two or four panels use `figure-visual panel-grid` with one linked SVG
   per panel in reading order. Panels stack at 700 px. Size the plot for its
   actual displayed width. The reference uses 100 CSS pixels per inch of
   Matplotlib canvas, 10 pt labels and 9 pt ticks (about 14 and 12 px).
   Keep panel letters bold and any titles regular. When scaling would make
   labels too small, supply a compact SVG through `picture` as in Figure 2.
   The [preview and export tools](../../tools/README.md#report-figures)
   automatically defer and size local SVG and PNG figures. Link each SVG to
   itself and save a matching high-resolution PNG alongside dense plots.
   Include image width and height in the original aspect ratio to reserve
   space when reading directly from disk. For a figure visible on the first
   screen, set `fetchpriority="high"`.
7. Put parameter tables between prose sections in `div.table-wrap.wide`, with numbered captions, semantic
   column/row headers and centred `.symbol` header/data cells. Start each caption
   with a `span.table-number` matching the figure labels. Use `.numeric` on
   numerical headings and values for right-aligned tabular digits. A shared value spanning multiple columns is centred.
   For the five-column layout in Table 1, use `table.parameter-table` and give
   each data cell a `data-label`, including “Both conditions” on shared values.
   At 420 px and below the quantity becomes a heading above each row. Use thin rules and
   plain backgrounds. Include only settings relevant to the evidence. Follow a
   network parameter summary with a connectivity matrix when applicable.
   For prose comparisons use `table.text-table` with a short row heading and a
   `data-label` on each data cell matching its column header. At 920 px and below
   these labels accompany stacked cells. Keep the semantic header row in the HTML.
8. Use the [shared KaTeX workflow](../../tools/README.md#equations) for mathematics.
   Define symbols and units nearby. Add evidence selection and availability in a
   provenance section and verified citations in `ol.article-references` with
   stable citation anchors.
9. Generated reports contain only index.html, figures.py and assets/. An article
   sharing [a sibling slide generator](../../tools/README.md#paired-reports)
   omits figures.py. Articles copy
   required browser assets and never load Demolab paths at runtime. The pinned
   Demolab version appears subtly at the bottom right and survives offline export.
10. Check desktop/mobile reading, figure labels and actual printed pages. A4 print
    uses one left-aligned prose column with reduced physical typography and Demolab-red links.
    Reading requires no JavaScript. Use the [shared checker and exporter](../../tools/README.md).

## Optional article layouts

Copy the relevant block from the [reference](example/index.html) into the starter.
The starter intentionally includes only the core article structure.

1. Use `ol.steps` for a sequence, `dl.terms` for definitions, `p.definition` for a
   formal statement and `dl.notation-list` for symbols. Keep definitions near first use.
2. Pair a cited blockquote with its attribution in `figure.article-quote`.
   Put a paragraph and its `aside.sidenote` in a direct child `div.wide.annotated`
   of the article body. Each pair gets its own row. Below 1024 px and in print the
   note follows the paragraph. Use a numbered superscript link for longer notes
   and link each entry in `ol.article-footnotes` back to its marker.
3. Use aligned KaTeX inside `.derivation` for intermediate steps. Give appendices
   stable IDs and prefix their equation and table numbers with the appendix letter.
4. Give each `.algorithm` a heading, inputs, outputs and numbered steps. Put runnable
   source in `pre.code-listing > code`. Optional `span.keyword` highlights are static.
5. Add `figure-full` to a wide raster and `figure-stacked` to wide plots sharing
   a time axis. Export aligned axes together. A picture source can select a compact
   rendering of the same data at 700 px and below. For `.figure-wide.figure-asymmetric` put three
   links inside `.figure-visual` in A/B/C order. Use `.figure-compact.figure-schematic` for a diagram.
6. Label both directions of a `.matrix-table`. In `.results-table` define the
   sampling unit and estimator. For `.grouped-table` use column groups and scoped
   headers, with lettered notes in `ol.table-notes`. Give each results or grouped
   data cell a `data-label` that identifies the full column on phones.
7. Regenerate the reference with `uv run python demolab/templates/html-article/example/figures.py`.
   The script records the unrounded Table 4 summary and Table 3 matrix in
   `assets/evidence.json`. Keep the displayed values and Algorithm 1 listing in sync.
