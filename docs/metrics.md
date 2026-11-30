# Quality and rate metrics: what can be compared

| Metric | Definition used | Directly comparable G-PCC vs V-PCC? |
|---|---|---|
| D1 PSNR | point-to-point, symmetric (max of the two directions), 10·log10(3·peak²/MSE), peak = 1023 for 8i vox10 | **yes**, same reference, same tool, same peak |
| D2 PSNR | point-to-plane with reference normals | **yes, with care**: depends on the normals. Use the same normals for both codecs (default: PCA, k = 12) and state it |
| Y / U / V PSNR | nearest-neighbour colour in both directions, BT.709, peak 255, duplicates averaged | **yes**. Y-PSNR is what Graziosi et al. plot in Fig. 20(a) |
| YUV PSNR | (6Y + U + V)/8 | yes (summary only) |
| Reflectance PSNR | same with peak 65535 | only between codecs that both code reflectance; **never** against colour PSNR |
| Exact-match Y-PSNR (legacy) | match by identical position | **only for lossless geometry**; kept as `own_y_psnr_exact` |
| Total bytes, bpp | file size; bits per **input** point | **yes** |
| Geometry / attribute bytes | G-PCC: encoder log; V-PCC: only if the log patterns are configured | **caution**: V-PCC also spends bits on occupancy and patch metadata, which belong to neither part. Compare totals; split only within a codec |
| Mbit/s | only for multi-frame runs with a defined frame rate | single-frame runs: not reported |
| Compression ratio | raw bits/pt (3×bitdepth + 24 for RGB) / coded bpp | yes, for lossless |
| Decoded point count | `decoded_points` | V-PCC can output more points than the input (duplicates); report it |

## Validating your own scripts against `pc_error`

1. Build the official tool: `scripts/build_codecs.sh --with-pcerror` (MPEG metric software
   *mpeg-pcc-dmetric*).
2. Pick one original/decoded pair (e.g. from your colour sweep) and run
   `python -m ecopcc validate-metrics --ref orig.ply --dec dec.ply --pc-error external/bin/pc_error --show-output`.
3. Compare three things:
   - ecopcc vs `pc_error`. Expected differences: D1 equal to about 0.01 dB; D2 differs if the normals differ;
     colour within a few hundredths of a dB.
   - your `d1.py` / `y_psnr.py` on the same pair against both. **4.77 dB** = the factor-3 convention.
4. Record the comparison in your report. If ecopcc and `pc_error` disagree beyond these tolerances, set
   `quality.pc_error.enabled: true` and use `pc_error` values (the figures do so automatically when present).

`pc_error` output wording varies between versions. If the parser misses values, use `--show-output` and set
`quality.pc_error.patterns`.
