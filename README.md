# ZEISS LSM Metadata Extractor

A lightweight Python tool for automated extraction of scan metadata and experimental configurations from ZEISS LSM (Laser Scanning Microscope) files. 

This utility is designed for biology and pharmacology research groups to quickly parse microscope metadata (objective, zoom, lasers, pinholes, beam splitters, channels, dimensions, etc.) from `.lsm` files and merge them with external experimental parameters (temperature, pacing rate, fluorescent dyes, buffer solutions, etc.) into clean, structured text templates for downstream analysis.

## Features

- **LSM Metadata Parsing**: Automatically extracts dimensions (pixels & $\mu\text{m}$), channels, zoom level, objective lens, pinhole size, filter wavelength ranges, beam splitters, and laser settings directly from the `.lsm` file header using the `tifffile` engine.
- **Alias Resolution**: Normalizes custom/legacy hardware abbreviations (e.g., mapping beam splitters from `HT` to `MBS` and `HT_InVis` to `MBS_InVis`).
- **Experimental Metadata Overlay**: Integrates manual experimental parameters (e.g., pacing rate, temperature, solutions, and presence of carbon fibers) that are not recorded by the microscope.
- **Batch Processing**: Scans directory structures recursively, generating a `.txt` metadata report adjacent to each `.lsm` file.

## Requirements

- **Python**: `>= 3.13`
- **Dependencies**: `tifffile` (for reading LSM file structures)

This repository uses [`uv`](https://github.com/astral-sh/uv) for fast, reproducible dependency and environment management, but can also be run with standard `pip`.

## Installation

### Using `uv` (Recommended)

If you have `uv` installed, you can sync/install dependencies and compile the CLI entry point:

```bash
# Sync/install dependencies and build package
uv sync
```

This installs the package in editable mode by default, making the `lsm-batch` command available inside your virtual environment.

### Using `pip`

Alternatively, you can install the package locally using `pip`:

```bash
pip install .
```

## Usage

### 1. Batch Directory Processing (CLI)

After installation, run the batch processing script globally or inside your virtual environment via the `lsm-batch` command:

```bash
lsm-batch /path/to/lsm/data [options]
```

Or run it directly with Python if not installed as a package:

```bash
python -m lsm.batch_run /path/to/lsm/data [options]
```

#### Command Line Arguments

You can customize the manual experimental parameters injected into the metadata templates using the following flags:

| Flag | Type | Default | Description |
|---|---|---|---|
| `folder` | Position | *Required* | Path to the directory containing `.lsm` files |
| `--pacing` | Float | `1.0` | Pacing/stimulation rate (in Hz) |
| `--temp` | Float | `36.0` | Temperature (in °C) |
| `--dye` | String | `"Fluo-8"` | Fluorescent dye used (e.g., Fluo-8, Fluo-4) |
| `--drug` | String | `"no (control solution)"` | Additional drug/treatment applied |
| `--target` | String | `"LV"` | Measurement target region (e.g., LV for Left Ventricle, LA for Left Atrium) |
| `--sol` | String | `"NormalTyrode (...)"` | Chemical composition of the buffer/solution |
| `--fibers` | String | `"no"` | Description/use of carbon fibers |
| `--shift` | String | `"without calibrated..."` | Carbon fiber motor-driven shift/calibration parameters |

#### Example

```bash
lsm-batch ./data/Control/20260303 \
  --pacing 2.0 \
  --temp 37.0 \
  --dye "Fluo-4" \
  --target "LA" \
  --drug "Isoproterenol 100 nM"
```

### 2. Programmatic Usage

You can import the module in Python and run it on a specific file:

```python
from lsm import generate_lsm_template, ExperimentConfig

# Configure custom experimental metadata
config = ExperimentConfig(
    pacing_rate_hz=2.0,
    temperature=37.0,
    fluorescent_dye="Fluo-4",
    measurements_target="LA"
)

# Parse metadata and print output
generate_lsm_template("path/to/image.lsm", config=config)
```

## Output Format Example

The generated text files will have the following structure:

```text
Width (pixels): 512
Width (um): 150.32
Height (pixels): 512
Height (um): 150.32
Bit depth: 8
Display range: 0-255
Channel count: 2
Frame count: 1000
Frame scan time (ms): 1.10
Scan mode: timeseries ROI
Zoom: 2.5
Objective: Plan-Apochromat 40x/1.3 Oil DIC
Averaged by (lines/frames): 1
Master gain: Ch1 - 750; T-PMT - 350;
Digital gain: Ch1 - 1.11; T-PMT - 1.00;
Digital offset: Ch1 - 0.00; T-PMT - 0.00;
Pinhole (um): 74
Filter wavelength range: 500-550 nm
Beam splitters: MBS - HT;
Lasers: 488 nm (2.5%)
Carbon fibers: no
Carbon fiber motor-driven shift: without calibrated (10 units per stretch)
Fluorescent dye: Fluo-8
Solution: NormalTyrode (140 mM NaCl, 5.4 mM KCl, 1.8 mM CaCl2 dihydrate)
Extra drug: no (control solution)
Temperature: 36.0 C (new heating chamber used)
Pacing rate: 1.0 Hz
Measurements: LV
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Citation

If you use this script to extract and compile metadata for your published biological or cardiovascular studies, please cite it as follows:

```bibtex
@misc{lsm_extractor_2026,
  author       = {Denis Rukavishnikov and contributors},
  title        = {ZEISS LSM Metadata Extractor: Automated metadata compilation for biological scanning microscopy},
  year         = {2026},
  publisher    = {GitHub},
  journal      = {GitHub repository},
  howpublished = {\url{https://github.com/occasion-2/lsm}}
}
```
