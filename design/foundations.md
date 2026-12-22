# Foundations

## Visual language

1. Aim for a classic physics paper or newspaper report: white paper, near-black ink, serif reading text and thin neutral rules. Distribute fonts by their roles as specified below. Avoid rounded cards, oversized shadows and decorative colour blocks. Bundled fonts have licences beside them.
2. Use restrained red and blue as distinguishable accents, never the only encoding. Use Demolab red for body links, including captions, citations and references. Keep contents and navigation labels in ink with their own number and hover colours. Keep inline links underlined and preserve visible keyboard focus. Tokens define colours and physical article/slide figure sizes. HTML CSS is generated from tokens by the starter; Python reads the same tokens. Change the tokens rather than making competing colour constants.
3. For neural figures, E/control is ink, I/manipulation is red, and an explicitly identified third condition is blue. If population and condition are separate dimensions, choose one for colour and encode the other through line styles or markers; explain this in a key. Other sciences should assign explicit, stable semantics.
4. Articles have a comfortable reading measure; wide figures/tables may span the content width. Decks stack vertically with one viewport per slide. Scale each 1440 × 810 canvas to fit. Support scrolling and left/right navigation. Shared colours/fonts do not mean identical font sizes: figure dimensions and displayed size must agree.
5. Prefer two or four clearly grouped panels; use other layouts when the scientific comparison requires them. Split a crowded figure before reducing label size. Use neutral axes, outward ticks, no default grid, short frameless legends and uppercase panel letters.

## Typography roles

1. Main prose and figure captions use Computer Modern Roman (CMU Serif), with real serif italics for emphasis.
2. Article, blog and slide titles use Computer Modern Bold, with restrained sizing.
3. Plot axes, ticks and legends use IBM Plex Sans. Panel letters use bold IBM Plex Sans, consistently in plots and HTML captions.
4. Navigation controls and metadata use IBM Plex Sans, including dates and bylines. The slide counter is the deliberate exception: centre it in the top bar in Computer Modern Roman, labelled “Slide X/Y”. The title-page contents are reading text and use the serif body font, with small sans-serif slide numbers. Metadata is upright, not italic or monospaced.
5. Equations use Computer Modern mathematics, including mathematical expressions within plot labels.
6. Code and technical identifiers use JetBrains Mono sparingly. Ordinary numbers and navigation labels are not code.
7. For articles, blogs and slides, balance headings and use native pretty wrapping
   for prose. Aim for roughly 60–75 characters on full lines where space allows.
   Keep narrower slide columns within their layout guidance. Balance short slide
   captions. Check for isolated final words and distracting gaps with the
   [optional rag check](../tools/README.md#inspect-paragraph-edges). Rephrase
   awkward lines where meaning permits. Avoid hard breaks and manual spacing in
   responsive prose.

## Scientific content

1. State question, conditions, measured result and scope. Define every mathematical symbol and all units. Describe limitations and unavailable evidence explicitly.
2. Figures, tables and prose must describe the same selected evidence. Record source paths/run identifiers, analysis code and selection method in the report's provenance section. Do not copy current recipe defaults into historical parameter tables. Do not silently substitute older evidence.
3. Preserve raw scientific values and uncertainty; styling does not authorise smoothing, dropping data or changing scales. Comparable panels need comparable scales. Explain any exceptions.
4. Captions tell the figure’s story: establish the comparison, describe what changes and explain what the evidence supports. Use short, separated sentences, with one clear point per paragraph when useful. Include the panel, measurement window, quantities and supported finding. Use semantic `figure`/`figcaption`, meaningful alt text, table headers and stable reference anchors. Number figures consecutively. Start article captions with the visible figure number. On slides keep the upper-left number above the plot. Retain panel letters and reference panels as Figure 1A, Figure 1B, etc.
5. Summarise relevant parameters, then put the source-to-target connectivity matrix immediately after it when applicable. Distinguish absent pathways from zero weights. Use two significant figures for displayed parameters while preserving exact identifiers and unrounded source data.
6. Examples are labelled synthetic demonstrations, not models or completed experiments. Replace starter placeholders; never present illustrative curves as findings.

## Finish

1. Inspect actual exports at intended display size for clipping, missing glyphs, overlapping labels, misleading scales and unreadable legends.
2. Check narrow screens, left/right keyboard navigation and print preview. Articles and posts remain readable without JavaScript; decks require JavaScript for navigation and show only the first slide without it. Printing includes every slide.
3. Run the supplied checker. It checks local dependencies and anchors, not scientific correctness or complete accessibility. Human or agent visual inspection is still necessary.
