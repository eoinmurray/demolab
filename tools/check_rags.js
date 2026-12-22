// Run in DevTools on the rendered report. This read-only check is never shipped.
(async () => {
  await document.fonts.ready;
  const findings = [];
  const blocks = "p, li, blockquote, figcaption";
  for (const block of document.querySelectorAll(blocks)) {
    // Nested blocks are checked separately. Formulae and listings have their own layout.
    if (block.querySelector(blocks + ", pre, .katex, math, br") ||
        block.closest("nav, table, .visually-hidden, [aria-hidden=true]") ||
        block.getClientRects().length !== 1 || getComputedStyle(block).display === "inline") continue;

    const width = block.getBoundingClientRect().width;
    if (!width) continue;
    const lines = [];
    const walker = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
    const range = new Range();
    for (let node; (node = walker.nextNode());) {
      for (const match of node.data.matchAll(/\S+/gu)) {
        range.setStart(node, match.index);
        range.setEnd(node, match.index + match[0].length);
        for (const rect of range.getClientRects()) {
          if (!rect.width) continue;
          let line = lines.at(-1);
          if (!line || rect.top >= line.bottom || rect.bottom <= line.top) {
            line = { left: rect.left, right: rect.left, top: rect.top, bottom: rect.bottom, words: 0 };
            lines.push(line);
          }
          // A word can span adjacent inline elements.
          if (!line.words || rect.left - line.right > rect.height * 0.1) line.words++;
          line.right = Math.max(line.right, rect.right);
        }
      }
    }
    if (lines.length < 2) continue;
    const issues = new Set();
    if (lines.at(-1).words === 1) issues.add("single-word ending");
    const widths = lines.map(line => line.right - line.left);
    // Balanced captions deliberately leave space on every line.
    const measure = getComputedStyle(block).textWrapStyle === "balance" ? Math.max(...widths) : width;
    const full = widths.slice(0, -1).map(w => w / measure);
    if (full.some(w => w < 0.7)) issues.add("short interior line");
    const steps = full.slice(1).map((w, i) => w - full[i]);
    if (steps.some(d => Math.abs(d) > 0.25)) issues.add("abrupt change");
    if (steps.some((d, i) => i >= 2 && steps.slice(i - 2, i + 1)
        .every(step => step * Math.sign(d) > 0.04))) issues.add("staircase");
    if (issues.size) findings.push({ block, issues: [...issues].join(", "), text: block.innerText.slice(0, 60) });
  }
  console.table(findings);
  return findings;
})();
