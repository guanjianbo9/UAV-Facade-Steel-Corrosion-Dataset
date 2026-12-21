# UAV imagery and bounding-box annotations for facade steel-support corrosion

[中文说明](README_CN.md)

This dataset contains 1,447 UAV photographs from one building, at 4,000 × 2,250 pixels, with paired YOLO-format bounding-box annotations. Its research target is visible surface corrosion on facade steel support components.

## Download the dataset

This GitHub repository contains the labels, category mapping, exact experimental split lists and data integrity metadata. The five image archives are distributed as [GitHub Release assets](../../releases) under tag `v1.0.0`.

| Release asset | Contents |
|---|---|
| `images_train_part1.zip` | First portion of the fixed training images |
| `images_train_part2.zip` | Second portion of the fixed training images |
| `images_train_part3.zip` | Third portion of the fixed training images |
| `images_val.zip` | Fixed validation images |
| `images_test.zip` | Fixed test images |

`asset_manifest.csv` records the exact file sizes and SHA-256 checksums of these archives. All five archives are required to reconstruct the complete 1,447-image dataset.

### Option A. Automatic download and verification

Clone the repository, open its folder and run the following commands. The script uses Python 3.10 or later and only the standard library.

```sh
git clone https://github.com/guanjianbo9/UAV-Facade-Steel-Corrosion-Dataset.git
cd UAV-Facade-Steel-Corrosion-Dataset
python scripts/download_images.py --repo guanjianbo9/UAV-Facade-Steel-Corrosion-Dataset --tag v1.0.0 --verify
```

The script downloads the five release assets into `.dataset_downloads/`, checks each archive's size and SHA-256, extracts its `images/` entries into the repository root, and verifies all paired image and label SHA-256 values when `--verify` is included. Existing valid archives and images can be reused. On Windows, use `py -3` instead of `python` if needed.

### Option B. Manual or offline download

Download all five ZIPs from the [Releases page](../../releases). Each archive already contains an `images/` directory. Extract all five into the repository root so that the final path is `images/Steel_0001.JPG`, not `images/images/Steel_0001.JPG`. Alternatively, let the script verify and extract the already-downloaded ZIPs together:

```sh
python scripts/download_images.py --local-only --archives-dir "PATH_TO_ZIP_FILES" --verify
```

To verify a manually extracted dataset without downloading anything, run `python scripts/download_images.py --verify-only`.

## Image preparation and annotation categories

The JPEG coding data of the primary pictures in the original camera files were retained without image re-encoding. Embedded EXIF/GPS/XMP and related nonessential metadata were removed; secondary pictures in the original MPO containers are excluded. All label files, including empty ones, are byte-identical to the original annotations.

In the original annotation tool, category 0 was named `crack` because the interface did not provide a corrosion category. The dataset author used this category for visible surface corrosion. The release corrects the category name to `corrosion` and preserves its integer category ID and bounding-box coordinates.

| ID | Original name | Release name | Number of boxes | Role |
|---|---|---|---:|---|
| 0 | crack | corrosion | 4,755 | Primary research target: visible surface corrosion |
| 1 | spalling | spalling | 0 | Unused legacy category |
| 2 | hollow | hollow | 0 | Unused legacy category |
| 3 | defect | defect | 6 | Auxiliary legacy labels, training only |
| **Total** | | | **4,761** | |

The six category-3 boxes are all in `Steel_0001.JPG` and remain separate to reproduce the original training protocol. Validation and test annotations belong exclusively to category 0, and the reported corrosion detection metrics concern this category. `class_mapping.csv` maps the legacy and corrected class names.

Each nonempty label line follows the YOLO format `class_id center_x center_y width height`, where coordinates are normalized by image dimensions. There are 273 empty label files; these are part of the original split. The unmatched image `Steel_0500.JPG` is excluded, as in the frozen experiment. A small number of original coordinates show at most approximately 0.001125 pixel of boundary rounding and are preserved.

## Fixed partitions and training budgets

| Partition | Images | Corrosion boxes | Auxiliary defect boxes | Empty label files |
|---|---:|---:|---:|---:|
| Training | 1,159 | 3,745 | 6 | 219 |
| Validation | 144 | 509 | 0 | 27 |
| Test | 144 | 501 | 0 | 27 |
| **Total** | **1,447** | **4,755** | **6** | **273** |

The image identifiers in these partitions do not overlap. The partitions are defined at the image level, and all images come from one building. `fixed_split_manifest.csv` lists every image, its frozen partition and per-category box counts.

`splits/budgets/` provides the 100, 200, 400 and 800-image training subsets with seeds 0–4 and the complete 1,159-image training set. Within each seed, the reduced-budget subsets are nested and entirely within the frozen training partition. The fixed validation and test images are shared across budgets.

## Directory layout after image extraction

```text
dataset/
├── images/                    # 1,447 JPEG images from GitHub Release ZIPs
├── labels/                    # 1,447 paired YOLO label files
├── classes.txt                # Category names in integer-ID order
├── class_mapping.csv          # Original names and release names
├── fixed_split_manifest.csv   # Exact partition and per-image box counts
├── train.txt                  # Training image paths
├── val.txt                    # Validation image paths
├── test.txt                   # Test image paths
├── data.yaml                  # YOLO dataset configuration
├── splits/budgets/            # 20 reduced-budget lists + full training list
├── scripts/download_images.py
├── asset_manifest.csv         # Release ZIP sizes and SHA-256 checksums
├── file_checksums.csv         # Individual image and label SHA-256 checksums
├── image_sanitization_audit.csv
├── release_integrity.json
├── LICENSE.md
├── README.md
└── README_CN.md
```

The image paths in the lists are relative to the individual list file. Pass the absolute path of `data.yaml` to Ultralytics YOLO. Where an installed version requires an explicit dataset root, add `path: <absolute dataset directory>` in a local copy of the YAML. To reproduce a reduced training budget, replace its `train` field with the required `splits/budgets/D*_seed*.txt` file. Reproducing the original training configuration includes retaining the four numeric class IDs; filtering training to class 0 removes the six auxiliary boxes and changes that configuration.

## Integrity

`release_integrity.json` records verification of all original primary JPEG coding streams and label-file bytes. Decoded primary pixels were checked for 26 distributed samples and matched exactly in every sample. All images passed the header, dimension and EXIF/XMP removal checks. `file_checksums.csv` allows verification after downloading and extraction; `image_sanitization_audit.csv` records the image-level checks.

## License and academic research use

The dataset includes images, bounding-box annotations, class mapping and split metadata. Separate steel-structure polygon masks and experimental model outputs are outside this dataset.

The dataset is made available under the [UAV Facade Steel Corrosion Academic Research Dataset License 1.0](LICENSE.md) for noncommercial academic and scientific research on visible surface corrosion, including object detection, localization, model training and evaluation. Attribution and citation are required. Commercial use, service offerings, redistribution, rehosting and sublicensing require prior written authorization. The license prohibits autonomous engineering safety decisions, attempts to reidentify persons, inference of nonpublic identities or locations, and attempts to restore removed metadata.

Internal research processing, including resizing, sampling, cropping and augmentation, is permitted. Noncommercial scientific findings, aggregate statistics, evaluations, code and trained model parameters may be published with attribution provided they do not disclose dataset content or enable substantial reconstruction. Reproducing individual dataset images as illustrative examples requires prior written permission. Material dataset modifications must be disclosed in research reporting.

These terms apply to the authorized public release of the dataset.

## Dataset authors

- Jianbo Guan (first author)
- Yu Xia (second author)

## Citation

When using the dataset in published research, cite its creators, title, release version and actual release URL. Add the associated paper citation if it has been published.

Suggested dataset citation:

```text
Guan, J., and Xia, Y. (2026). UAV imagery and bounding-box annotations for
facade steel-support corrosion. Version 1.0.0. GitHub.
https://github.com/guanjianbo9/UAV-Facade-Steel-Corrosion-Dataset/releases/tag/v1.0.0
```

## Contact

For questions about the dataset and citation, please use the [repository Issues page](https://github.com/guanjianbo9/UAV-Facade-Steel-Corrosion-Dataset/issues). Requests for additional uses require written permission from the dataset copyright holders.
