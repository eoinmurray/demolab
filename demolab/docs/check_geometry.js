// Run the same browser geometry in QuickJS without a DOM.
const { ease, wave, circle, rotation, step, turn } = geometry;
if (ease(.25) !== .15625 || wave(.5, 0) !== 1 || wave(.5, .5) !== -1)
  throw Error('Timing or phase mismatch');
let [x, y] = [1, 0];
for (let i = 1; i <= 160; i++) {
  [x, y] = step(rotation, x, y, 0, turn / 160);
  const [u, v] = circle(i * turn / 160);
  if (Math.hypot(u-x, v-y) > 1e-6) throw Error('Rotation mismatch');
}
for (const moving of [false, true]) {
    const { points, count, frames, duration } = geometry.sample(moving);
    const field = (x, y, t) => geometry.flow(x, y, t, moving);
    const h = duration / frames / 2;
    let worst = 0;
    for (let i = 0; i < count; i++) {
      let x = points[2*i], y = points[2*i+1];
      for (let j = 1; j <= frames; j++) {
        [x, y] = geometry.step(field, x, y, (2*j-2)*h, h);
        [x, y] = geometry.step(field, x, y, (2*j-1)*h, h);
        const k = 2*(j*count+i);
        const u = points[k], v = points[k+1];
        if (!(u >= 0 && u <= 2 && v >= 0 && v <= 1)) throw Error('Tracer escaped at sample ' + k);
        worst = Math.max(worst, Math.hypot(u-x, v-y));
      }
    }
    if (worst * 430 >= .05) throw Error('Tracer error exceeds 0.05 pixels');
}
