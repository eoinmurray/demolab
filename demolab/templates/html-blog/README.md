# Blog post

Use a blog post to explain one idea in a few minutes. The [example](example/index.html)
shows how to introduce a question, compare two patterns and explain an equation. Choose
[slides](../html-slides/README.md) for a talk or an [article](../html-article/README.md)
when readers need to navigate detailed methods, results and references.

```sh
uv run --no-project demolab/tools/create_report.py --target html-blog --out X
```

1. Edit X/index.html. Keep the body’s `data-format="blog"` marker for publishing.
   Match the title and description to the post. Use a headline, a byline and a date in a time element with an ISO datetime.
2. Start the story in `p.lead`. Follow with short paragraphs and a few
   unnumbered headings. Omit the contents page and abstract. End with a
   consequence, limitation or question the reader can take away.
3. Link sources in context. Place data and code links in the relevant caption.
   For inline and displayed maths, follow the [KaTeX workflow](../../tools/README.md#equations). Follow the [foundations](../../design/foundations.md) for
   evidence, captions and mathematics. For a text-only post leave the plotting
   script unused. For a plot copy the example’s figure markup and follow the
   [report tools](../../tools/README.md) to bind evidence and export.
4. Check the single column on a phone, desktop and paper. Reading works offline
   without JavaScript. For catalogue publication use `format: blog` in demolab.yaml.
