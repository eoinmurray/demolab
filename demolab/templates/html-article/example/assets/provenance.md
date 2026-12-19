# Synthetic demonstration provenance

1. Figure 1 uses analytic signals over 0–200 ms and eight independent pairs of normal draws (NumPy default_rng, seed 42). Table 4 uses Student intervals with seven degrees of freedom.
2. Figure 2 varies baseline, amplitude, phase and period individually. Tables 1 and 5 describe the analytic curves.
3. Figures 3–4 use exp(−(x²+y²)) over a 41 × 41 grid from −2 to 2 and its central row.
4. Figures 5–6 place one event per cell per cycle (seed 43), with uniform jitter of ±9 ms. See Table B1 for sampling settings.
5. Figure 7 resamples the control at 0.25 ms intervals over [0, 200) ms for peak detection and a mean-centred single-sided amplitude spectrum.
6. Figure 8 and Table 3 use illustrative connection probabilities independent of the events. No simulations or experimental data.
