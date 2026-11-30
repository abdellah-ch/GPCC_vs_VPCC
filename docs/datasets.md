# Datasets

## Recommended selection

| Dataset / sequence | Why | Download |
|---|---|---|
| 8i VFB v2 **longdress** | your existing frame; textured clothing (hard for colour) | frames individually (~20–25 MB each, ASCII PLY) |
| 8i VFB v2 **soldier** | different geometry (thin parts, equipment) and duller colours; already planned (CTC frame 0690) | same |
| 8i VFB v2 **loot**, **redandblack** (extended) | more content variety; both are MPEG CTC sequences | same |
| KITTI-style LiDAR (optional) | sparse outdoor scans, reflectance instead of colour, G-PCC's other use case in the paper (Ford) | one short drive is enough; a few hundred MB |

The 8i Voxelized Full Bodies v2 dataset (d'Eon et al., 2017) is distributed through the JPEG Pleno
database. Download **only the frames you select**:
- MVE: 3–4 frames per sequence;
- extended: 5;
- V-PCC random access: 32 consecutive frames of one sequence.

That is about 100–200 MB, not the full 80 GB. For KITTI, use one drive's `velodyne_points/data/*.bin`.

The MPEG content used in the paper (`head_00039_vox12`, `ford_01_q1mm`) is distributed to MPEG members. It
is not required here.

## Folder layout expected by `configs/datasets.yaml`

```
~/ecopcc/data/longdress_vox10_1300.ply          (your existing file, mapped via `files:`)
~/ecopcc/data/8iVFBv2/longdress/Ply/longdress_vox10_1051.ply ...
~/ecopcc/data/8iVFBv2/soldier/Ply/soldier_vox10_0536.ply ...
```

If your files are elsewhere, change `root`, `path_pattern` or `files:`. Check with
`python -m ecopcc select-frames configs/benchmark.yaml`.

## Adding a dataset

```yaml
datasets:
  my_dataset:
    root: ~/data/my_dataset
    attribute: rgb              # rgb | reflectance | none
    geometry_bitdepth: 10       # for compression ratio
    frame_rate: 30              # only used for Mbit/s of multi-frame runs
    codecs: [gpcc, vpcc]        # which codecs make sense for this content
    sequences:
      my_seq:
        path_pattern: "my_seq/frame_{frame:04d}.ply"
        frame_range: [0, 99]
        gpcc_cfg_name: <a TMC13 gen-cfg folder with suitable settings>
        vpcc_sequence_cfg: sequence/<a TMC2 sequence cfg with the right bit depth>
        geometry_peak: 1023
```

Then reference it in an experiment's `frames:` list. Input must be voxelised to integers for G-PCC. For
non-voxelised data, use `voxel_step_m` (KITTI `.bin`) or voxelise beforehand, and state that the voxelised
cloud is the quality reference.

## Attributes other than RGB

- LiDAR **reflectance** is coded by G-PCC as a reflectance attribute.
- It is **not** converted to grayscale and is never compared with colour PSNR.
- V-PCC is disabled for the LiDAR dataset: TMC2 targets dense coloured surfaces, and the paper discusses it
  for that use case only.
