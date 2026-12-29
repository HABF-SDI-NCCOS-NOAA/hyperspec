# Hyperspec Project

This repository provides Python scripts for preparing and processing hyperspectral image data. The scripts extract valid pixels from ENVI/Hyperspectral Image (`.hdr`, `.bil`) files, organize the spectra by genus/species, and generate raw, smoothed, normalized, and derivative datasets.

## Prerequisites

- Windows
- Python 3.11
- [uv](https://docs.astral.sh/uv/)
- ENVI-compatible hyperspectral input (`.hdr` with its associated image data)
- Microsoft Excel-compatible `.xlsx` output support

## Set Up the Python Environment with uv

The repository includes `pyproject.toml` and `uv.lock`. From the repository root:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
uv python install 3.11
uv sync --locked
```

If uv is already installed, only the final command is needed:

```bash
uv sync --locked
```

This creates or updates `.venv` and installs the base project dependencies. For scripts that use camera pipelines, pixel extraction, ROI clustering, or boundary visualization, also install the extra scientific packages:

```bash
uv add scipy scikit-learn opencv-python psutil
uv sync --locked
```

`scipy` provides MATLAB and image-processing support, `scikit-learn` enables K-means ROI clustering, `opencv-python` provides optional OpenCV visualization support, and `psutil` reports pipeline resource usage. These scripts will fall back from some optional features when an extra package is unavailable.

Select the uv environment in VS Code:

1. Press `Ctrl+Shift+P`.
2. Choose **Python: Select Interpreter**.
3. Select `.venv\Scripts\python.exe`.

Run scripts through uv so they always use the project environment:

```bash
uv run python --version
uv run python Python_Scripts/hyperspec-cropping-brightest-visible-fixed_batch.py --help
```

To add another Python dependency later:

```bash
uv add <package-name>
uv sync --locked
```

## Recommended Pipeline

There are two supported ways to process data:

1. Use `Interactive-hyperspec-pipeline.py` for the complete four-stage, camera-aware workflow.
2. Use `interactive-hyperspec-pipeline-ROIs` when ROI splitting is required.

For the standalone scripts, use this order:

```text
1. hyperspec-cropping-brightest-visible-fixed_batch.py
                         |
                         v
2. hyperspec_process_nothresh.py
                         |
                         v
3. hyperspec_deriv_auto.py
```

The interactive pipelines are alternatives to the standalone sequence. Do not run both implementations against the same destination unless you intend to create duplicate or competing outputs.

### 1. Crop raw hyperspectral images

```bash
uv run python Python_Scripts/hyperspec-cropping-brightest-visible-fixed_batch.py \
  --input "C:/data/raw" \
  --output-dir "C:/data/cropped" \
  --threshold 0.2 \
  --brightest-percent 70 \
  --remove-brightest 5 \
  --spectral-filter \
  --show-boundaries \
  --skip-existing
```

This script processes one `.hdr` file or a directory of `.hdr` files.

**What it does:**

- Loads hyperspectral data with the Spectral Python library.
- Generates an RGB preview of the input image.
- Detects the sample boundary and creates a spatial mask.
- Keeps the middle brightness range and removes excessive reflections.
- Optionally filters bands to the 400-750 nm range.
- Saves cropped ENVI-compatible `.bil` and `.bil.hdr` files.
- Optionally creates input previews, boundary detection images, and cropped previews.

Use `--help` to list every option. Remove `--spectral-filter` when the full spectral range is required.

### 2. Extract pixel spectra

For a directory:

```bash
uv run python Python_Scripts/hyperspec_process_nothresh.py batch \
  "C:/data/cropped" \
  "C:/data/extracted" \
  --format csv
```

For one file:

```bash
uv run python Python_Scripts/hyperspec_process_nothresh.py single \
  "C:/data/cropped/sample.bil.hdr" \
  "C:/data/extracted/sample" \
  --format csv
```

**What it does:**

- Finds pixels that are valid in the first spectral band.
- Extracts the complete spectrum for every valid pixel.
- Exports row/column coordinates and wavelength metadata when available.
- Supports CSV, NPZ, HDF5, MATLAB `.mat`, and pickle outputs.
- Can process a directory recursively or only one image.

CSV is the most convenient input for `hyperspec_deriv_auto.py`. Use `--no-coordinates` or `--no-metadata` only when those fields are unnecessary.

### 3. Generate raw, smoothed, normalized, and derivative data

```bash
uv run python Python_Scripts/hyperspec_deriv_auto.py \
  --raw-path "C:/data/extracted" \
  --processed-path "C:/data/processed"
```

**What it does:**

- Finds all CSV files in the raw-data directory and processes them recursively.
- Cleans filename suffixes and parses genus/species/concentration/replicate metadata.
- Reorients spectral tables and writes raw mean summaries.
- Applies a weighted moving average to create smoothed data.
- Normalizes the smoothed values.
- Calculates first and second derivatives.
- Creates mean, standard deviation, minimum, and maximum summaries.
- Writes processed CSV and Excel workbooks and creates plots.

The script recreates a genus/species folder structure under `--processed-path`. If band columns contain band numbers instead of wavelengths, add:

```bash
--convert-bands --start-wavelength 400 --wavelength-step 2.7165
```

Use `--force` to reprocess existing files.

**Typical data flow:**

```text
Raw CSV
  -> Raw mean
  -> Smoothed
  -> Normalized
  -> First derivative
  -> Second derivative
  -> Summary Excel workbooks and plots
```

## Interactive Full Pipeline

### `Interactive-hyperspec-pipeline.py`

Run:

```bash
uv run python Python_Scripts/Interactive-hyperspec-pipeline.py
```

This is the recommended full-pipeline implementation for a camera-specific, end-to-end workflow.

**What it does:**

1. Selects a Resonon Pika L or Pika XC camera and its calibrated wavelength table.
2. Lets the user start at spatial/spectral reduction, pixel extraction, spectral processing, or summary generation.
3. Crops or reduces raw ENVI images and applies a 400-800 nm target range with buffer bands.
4. Extracts valid pixel spectra as CSV files.
5. Processes raw, smoothed, normalized, first-derivative, and second-derivative spectra.
6. Combines processed summaries across samples.

The script uses camera-specific directories under `E:\HyperSPEC-LabMethod\...` by default. Update `get_camera_base_dirs()` before running if your data is stored elsewhere.

During execution, the script asks for:

- Camera type
- Starting pipeline step
- Raw `.hdr` input directory
- Threshold and brightness parameters
- Whether to generate figures
- Whether to reprocess existing files

### `interactive-hyperspec-pipeline-ROIs`

Run:

```bash
uv run python Python_Scripts/interactive-hyperspec-pipeline-ROIs
```

This variant adds region-of-interest analysis to the four-stage camera-specific pipeline.

**What it does:**

- Performs the same camera selection, reduction, extraction, transformation, and summary stages.
- Splits reduced spatial data into 4-20 configurable ROIs.
- Uses K-means clustering when scikit-learn is available, with a grid fallback otherwise.
- Extracts separate spectral data for each ROI.
- Generates ROI boundary visualizations and per-ROI statistics.
- Writes ROI-extracted, ROI-processed, and ROI-summary output folders.

Like the non-ROI interactive pipeline, its default output directories are under `E:\HyperSPEC-LabMethod\...`; update `get_camera_base_dirs()` for your local workspace.

## Script Reference

| Script | Primary role | Main input | Main output |
|---|---|---|---|
| `hyperspec-cropping-brightest-visible-fixed_batch.py` | Spatial crop and spectral filtering | Raw `.hdr`/`.bil.hdr` | Cropped `.bil` and `.bil.hdr` |
| `hyperspec_process_nothresh.py` | Pixel extraction | Hyperspectral image | NPZ, HDF5, MAT, CSV, or pickle pixel matrix |
| `hyperspec_deriv_auto.py` | Raw-to-derivative processing | Extracted pixel CSV | Raw/smooth/normalized/derivative CSV and Excel summaries |
| `Interactive-hyperspec-pipeline.py` | Complete interactive camera pipeline | Raw `.hdr` files | Reduced, extracted, processed, and summary datasets |
| `interactive-hyperspec-pipeline-ROIs` | Complete interactive pipeline with ROI splitting | Raw `.hdr` files | Standard and ROI datasets, plots, and summaries |

## Execution Notes

- Run commands from the repository root so relative paths and the `.venv` environment remain predictable.
- Some scripts use absolute `E:\` paths or script-specific defaults. Search for `E:\` and `raw-path`/`processed-path` before the first run and update them to local paths.
- Preserve each stage's output folder; the derivative script expects extracted or reduced pixel CSV input.
- Back up source images before rerunning a cropping or processing operation.
- Use `--help` for scripts with argument parsers.
- The scripts in `.old-scripts\Python_Scripts` are archived versions and are not part of the active `Python_Scripts` workflow.
