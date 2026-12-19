interface Card {
  title: string;
  description: string;
  when: string;
  prompt: string;
  alt: string;
  image?: string;
}

export const cards: Record<string, Card> = {
  'python-experiment': {
    title: 'Python experiment',
    description: 'A workflow that separates simulation, analysis and plotting.',
    when: 'Use it to compare several analyses of the same recordings without rerunning the simulation.',
    prompt: 'Use Demolab’s Python experiment template to plan a comparison of spike timing at equal firing rates. Separate the simulation, analysis and plots. Show me the proposed measurements and tests before running anything.',
    image: '/python-experiment/assets/figures/timing.svg',
    alt: 'Spike timing patterns from the worked Python experiment.',
  },
  'html-homepage': {
    title: 'Research homepage',
    description: 'A personal research site with a short profile and a catalogue of selected reports.',
    when: 'Use it when you want one address to share with readers as you publish new work.',
    prompt: 'Use Demolab’s homepage template to build a research portfolio. Ask me for my profile and which reports to include. Preserve any existing homepage and show me a local preview. Leave publication to me.',
    alt: 'Example portfolio for fictional researcher Mira Chen.',
  },
  'html-animation': {
    title: 'Animated lesson',
    description: 'A slide deck with diagrams that readers can pause, replay and explore frame by frame.',
    when: 'Use it when the order or timing of events is central to the explanation.',
    prompt: 'Adapt Demolab’s animation example into a short lesson on how a travelling wave arises from local oscillations. Explain each step, label illustrative values and check that replay and reduced motion both work.',
    alt: 'A frame from the lesson on travelling waves.',
  },
  'html-article': {
    title: 'Scientific article',
    description: 'A scrolling report with linked sections, equations, figures and references.',
    when: 'Use it when readers need to move between methods and results at their own pace.',
    prompt: 'Use Demolab’s article template to turn my notes and verified results into a scientific report. Explain the question, methods and findings. Flag missing evidence, keep my sources intact and check the exported article offline.',
    alt: 'Article example with a title, author details and linked contents.',
  },
  'html-slides': {
    title: 'Presentation slides',
    description: 'A fixed layout that scales with the screen and keeps plots and captions aligned.',
    when: 'Use it for a live talk where the audience needs to compare results side by side.',
    prompt: 'Use Demolab’s slides template to turn my report into a ten-minute talk. Give each slide a clear point, keep the original figure labels and units, and check that the deck is readable on a laptop.',
    alt: 'Four scientific panels arranged on a single presentation slide.',
  },
  'matplotlib-figures': {
    title: 'Matplotlib figures',
    description: 'Twelve plot recipes for scientific reports and presentations.',
    when: 'Use them to keep labels, line weights and panel sizes consistent across a set of figures.',
    prompt: 'Use Demolab’s Matplotlib gallery to choose a plot for my analysed data. Copy the recipe into my report, preserve the units and uncertainty, and check the labels at the final display size. Ask if a measurement is missing.',
    image: '/matplotlib/assets/figures/heatmap.png',
    alt: 'A heatmap from the Matplotlib plot gallery.',
  },
};
