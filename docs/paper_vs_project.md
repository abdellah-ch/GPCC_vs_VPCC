# The reference paper, your existing work, and this framework

Reference: D. Graziosi, O. Nakagami, S. Kuma, A. Zaghetto, T. Suzuki, A. Tabatabai, *An overview of ongoing
point cloud compression standardization activities: video-based (V-PCC) and geometry-based (G-PCC)*,
APSIPA Transactions on Signal and Information Processing, 2020, doi:10.1017/ATSIP.2020.12.

## What the paper actually did (Section V)

- **Software and procedure.** It used TMC2 v8.0 and TMC13 v7.0, following the MPEG common test conditions.
  Distortion was measured with `pc_error`: D1, D2, attribute PSNR, and bitrates.
- **Test set.** The point clouds used (Fig. 17) are Longdress, Red and Black, Soldier, Head and Ford.
- **V-PCC** (Fig. 18). TMC2 v1.0 vs v8.0 on dynamic 8i sequences (10 s, 30 fps, about 1 M points per frame).
  - Results: about 60 % BD-rate savings in D1 and about 40 % in luma for Longdress.
  - Fig. 19 shows rendered Longdress at three bitrates.
- **G-PCC** (Fig. 20). RAHT with and without transform-domain prediction, and the Lifting transform, all with
  **lossless geometry** and lossy attributes.
  - (a) Y-PSNR of `head_00039_vox12` (about 14 M points, cultural heritage): RAHT with prediction is best.
  - (b) Reflectance PSNR of `ford_01_q1mm` (sparse LiDAR, about 80 k points per frame): RAHT beats Lifting,
    and RAHT without prediction is slightly better.
- **Lossless** (Predicting transform). Compression ratios of about 3:1 (Head) and 2:1 (Ford), about 3:1 on
  average over the CTC. Draco reached about 1.6–1.7:1, as reported from another study.
- **What it did not do.** The paper reports **no time, energy or memory**. It does **not** compare G-PCC
  against V-PCC on the same content.

## What you have implemented (technical log)

- **Fig. 20(a)-style comparison.** RAHT ± prediction vs Lifting on **Longdress 1300** (not Head), lossless
  geometry, CTC qp 51…22.
  - Result: prediction saves about 38 % of the colour bytes; Lifting is +5 % BD-rate vs RAHT with
    prediction.
  - This **qualitatively agrees** with the paper's Head result, on different content and a newer TMC13.
- **Lossless.** The ratio was 4.39:1 against 54 bit/point on Longdress 1300. This is not comparable with the
  paper's numbers: different content, TMC13 v23 vs v7, and possibly a different raw-size definition. State
  your definition.
- Encode and decode **time, energy and memory**: the paper has none of these.

## What this framework adds for your study

- the cross-codec comparison (not in the paper), at equal quality, on identical frames;
- multiple frames and sequences, with variability;
- pipeline-stage energy;
- whole-pipeline totals.

## Version consequences

- TMC13 v7 → v23 and TMC2 v8 → v25 add years of coding tools and encoder changes. Expect better RD
  performance than the paper's curves, and different run times.
- CTC configuration names and defaults also changed: your `gen-cfg.sh` output is the reference for *your*
  version, not the paper's settings.
- Do not mix numbers from the paper with yours in one plot. Cite the paper for its *qualitative* findings.
- Always report your codec commits (stored in `environment.json`).

## Other useful references

- S. Schwarz et al., "Emerging MPEG standards for point cloud compression," *IEEE JETCAS*, 2019,
  doi:10.1109/JETCAS.2018.2885981 (description of both standards).
- R. Schöne et al., "Energy Efficiency Aspects of the AMD Zen 2 Architecture," IEEE CLUSTER 2021,
  arXiv:2108.00808 (accuracy of AMD RAPL).
- A. Javaheri et al., arXiv:2006.03714 (2020): analysis and improvement of the MPEG PSNR-based geometry
  metrics D1/D2, useful for discussing their limits.
- G. Bjøntegaard, "Calculation of average PSNR differences between RD-curves," VCEG-M33, 2001 (BD-rate).

## How the paper's codec architecture maps to the measured stages

The probes follow the building blocks with which Graziosi et al. describe each encoder. Every block of
their description gets its own energy measurement:

| Block in the paper's description | Probe stage(s) |
|---|---|
| V-PCC: patch generation (normals, segmentation) | `enc.patch_generation` |
| V-PCC: patch packing | `enc.packing` |
| V-PCC: occupancy map | `enc.occupancy_map`, `enc.video_occupancy` / `dec.video_occupancy` |
| V-PCC: geometry image generation and padding | `enc.geometry_image` |
| V-PCC: attribute (texture) image generation and padding | `enc.attribute_image` |
| V-PCC: video compression of the images (HEVC) | `enc.video_geometry`, `enc.video_attribute` (+ decoder counterparts) |
| V-PCC: geometry reconstruction and smoothing, attribute transfer/smoothing | `enc.geometry_reconstruction`, `enc.postprocess`, `dec.reconstruction` |
| G-PCC: geometry coding (octree) | `enc.geometry`, `dec.geometry` (+ `enc.quantization`) |
| G-PCC: attribute transfer (recolouring) | `enc.recolour` |
| G-PCC: attribute coding (RAHT / Predicting / Lifting) | `enc.attribute`, `dec.attribute` |

The paper gives the rate-distortion behaviour of these blocks. This project adds their time and energy cost.
