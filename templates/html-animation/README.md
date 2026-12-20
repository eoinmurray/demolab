# HTML animation

Open [Scientific animation](example/index.html) directly or visit
[the live guide](https://demolab.eoinmurray.info/animation). The title opens straight
into eleven demonstrations. Use the arrow keys to navigate, or focus the
slider and use them to inspect a frame. Each scene plays once. Reduced
motion and print show a complete still.

## Find a technique

| Slides | Heading IDs in index.html | What to try |
| --- | --- | --- |
| 2–3 | path, timing | Scrub to 25% and compare the distances on the two tracks. |
| 4–5 | orbit, components | Change the angle and watch the projections follow the tip. |
| 6–7 | traces, phase | Follow a quarter turn from the circle to the plot. |
| 8–9 | wave, tangent | Track a single point before interpreting the whole pattern. |
| 10 | field | Compare velocities at two distances from the centre. |
| 11–12 | steady, gyre | Pause and compare the marked particle’s history with the local flow. |

## Adapt a scene

1. Copy the example directory. Keep the [HTML slides](../html-slides/README.md)
   navigation and local assets. Edit the heading, short paragraph and canvas
   description in index.html. The heading ID selects the drawing in
   [lesson.js](example/assets/lesson.js). Set data-duration in milliseconds.
2. Draw from the current fraction of playback. Anime.js advances this fraction
   linearly. Reconstruct the scene on every seek. For measured data, map the
   fraction to recorded time before looking up values. Ease only changes in
   layout unless the change in speed is itself the subject.
3. Put fixed TeX in the measurement block, with one span per equation. KaTeX
   typesets it once. Canvas draws changing values, axes and guides in a
   1312 × 500 drawing area. Keep labels meaningful in the last frame.
4. Keep mathematical functions in [geometry.js](example/assets/geometry.js).
   Replace the synthetic evidence description when changing the model.
   Check replay, seeking in both directions, print and the offline export
   using the [report tools](../../tools/README.md).

## How the flow comparison works

The last two slides use a prescribed, dimensionless double gyre. The model
follows the [double-gyre example of Shadden, Lekien and Marsden (2005)](https://doi.org/10.1016/j.physd.2005.10.007).
The rectangle is two units wide and one unit high. The flow amplitude is
0.1. The deformation amplitude is zero for steady flow and 0.25 for changing
flow, with a period of 10 model time units.

A fourth-order Runge–Kutta step advances each particle using velocities
at successive times. The steady example spans 8 model time units and the
changing one spans 12. Each stores 241 positions per particle and interpolates
between them for playback. The red trail uses the marked particle’s previous
positions. The dashed curve holds time fixed while following the local velocity.
These are kinematic illustrations, with no pressure or fluid equations solved.

Anime.js 4.5.0 and KaTeX 0.16.47 are bundled with their licences and WOFF2 fonts.
