# Synthetic demonstration provenance

1. These figures are analytic curves and NumPy-generated samples, not simulation results.
2. Samples use NumPy default_rng with seed 42; eight illustrative paired samples are shown.
3. Curves span 0–200 ms; values and units demonstrate presentation only. The heatmap is exp(-(x²+y²)).
4. Regenerate from the repository root: uv run python REPORT/figures.py
5. See assets/design.json for the copied visual tokens. Preserve plotting source and pinned analysis evidence for actual research; use the repository environment.
6. The four-panel slide uses the same curves/samples, a 41 × 21 field over x = −2…2 and y = −1…1, and single-sided Fourier amplitudes of the 200 curve samples excluding the repeated endpoint.
