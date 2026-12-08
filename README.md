# Boresight MTF Evaluation Tool

A Python desktop application built with PySide6 for evaluating EON (visible) and MWIR (thermal) co-boresight misalignment, generating diagnostic overlays, and exporting formatted Excel reports.

## Features

- **Dual-Channel Interactive Viewer**: Load EON and MWIR image pairs via drag-and-drop or directory batch import, with mouse-wheel zoom and click-and-drag panning.
- **Manual & Experimental Auto-Batch Processing**:
  - **Manual Coordinate Selection**: Hold `Ctrl + Left-Click` on each channel image to mark target intersections for queued systems.
  - **Auto Batch Processing (Experimental)**: Automatically detects crosshair overlays (Orange, Green, White) and extracts sub-pixel mast center and horizon elevation features across paired `EON/` and `MWIR/` directories.
- **Optical Center Calibration Support**: Drag and drop `.js` JSON calibration files containing `center_x` and `center_y` normalized optical center coordinates per channel and system.
- **Configurable System Profiles & Settings**: Built-in presets (`Shotover-NZ`, `Shotover-Boulder`, and `User Defined`) plus persistent settings for target range, focal length, pixel pitch, ROI/masking parameters, and camera image dimensions.
- **Post-Processing Diagnostics**: Inspect zoomed side-by-side alignment plots and EON/MWIR crosshair mask diagnostics directly in the app.
- **Formatted Excel Reporting**: Exports `CoBoresight_Misalignment_Report.xlsx` with system constants, pixel offsets, angular co-boresight errors (mrad), translational misalignments (m), and embedded misalignment plots.

---

## Requirements

- **Python** `>= 3.10`
- Core dependencies (managed via `pyproject.toml` / `uv.lock`):
  - `PySide6`, `pandas`, `openpyxl`, `xlsxwriter`, `opencv-python`, `matplotlib`, `numpy`, `scipy`, `pillow`

---

## Installation

### Using `uv` (recommended)

```bash
git clone https://github.com/donaldlau808/Boresight_MTF_Tool.git
cd Boresight_MTF_Tool
uv sync --extra dev
```

### Using `pip`

```bash
git clone https://github.com/donaldlau808/Boresight_MTF_Tool.git
cd Boresight_MTF_Tool
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

> **Prebuilt Windows Executable**: Release builds (`Boresight_MTF_Tool_<version>.exe`) are also generated automatically by GitHub Actions on tagged releases (`v*`) and attached to GitHub Releases.

---

## Running the Application

With `uv`:

```bash
uv run python -m boresight
```

Or with your activated virtual environment:

```bash
python -m boresight
```

---

## Usage Overview

### 1. Manual Queue Workflow (Default)

1. **Configure System Constants**: In **1. Pre-Processing Inputs**, choose a profile (`Shotover-NZ`, `Shotover-Boulder`, or `User Defined`) and click **Settings** if you need to adjust optical constants, ROI/masking thresholds, or image output dimensions.
2. **Load Image Pairs**: Drag and drop an EON image and an MWIR image (`.png`, `.jpg`, `.jpeg`, `.bmp`, `.tif`, `.tiff`) onto their respective viewports. Enter the **System Number** (and optional tag/comment) when prompted.
3. **Load Optical Centers**: Drag and drop each channel's `.js` calibration file (containing `center_x` and `center_y`) onto the corresponding EON/MWIR viewport for that system.
4. **Select Target Coordinates**: Hold `Ctrl` and left-click the target intersection on both the EON and MWIR images.
5. **Process**: Click **Run Manual Processing** and select an empty destination folder. Diagnostic PNGs are saved under `<output_dir>/Boresight_Outputs/`.
6. **Review & Export**: View results in **2. Post-Processing Diagnostics**, then click **Generate Excel Report** to create `<output_dir>/Boresight_Outputs/CoBoresight_Misalignment_Report.xlsx` and preview the table in **3. Data Report Viewer**.

### 2. Auto Batch Processing (Experimental)

1. Check **Auto Batch Processing (Experimental)** in the right sidebar.
2. Click **Browse Input...** and select a root directory organized with matching subfolders under `EON/` and `MWIR/`:
   ```text
   input_root/
   ├── EON/
   │   ├── 001/
   │   │   └── image.png
   │   └── 002/
   │       └── image.png
   └── MWIR/
       ├── 001/
       │   └── image.png
       └── 002/
           └── image.png
   ```
3. Upload the `.js` optical center calibration files for each queued system.
4. Select one or more **Crosshair Colors** (`Orange Crosshair`, `Green Crosshair`, `White Crosshair`) to mask before feature extraction.
5. Click **Run Batch Processing**, choose an empty output directory, and then click **Generate Excel Report**.

---

## Project Structure

```text
Boresight_Dev_Env/
├── .github/workflows/
│   └── build.yml                  # Windows CI/CD test, PyInstaller build, and release workflow
├── src/boresight/
│   ├── __main__.py                # Application entry point
│   ├── core/
│   │   ├── boresight_eval.py      # Misalignment calculations, plots, and Excel report generator
│   │   ├── data_handler.py        # Batch DataFrame aggregation and table formatting
│   │   ├── logger.py              # Qt-integrated application logger
│   │   ├── pixel_scraper.py       # Crosshair masking, edge/horizon detection, and diagnostics
│   │   └── version.py             # Version resolution (exe tag, _version.py, metadata, pyproject)
│   └── ui/
│       ├── main_view.py           # Main QMainWindow layout and tabs
│       ├── main_controller.py     # Application state, drag-and-drop, and workflow controller
│       ├── threads.py             # Background QThreads for batch processing and Excel export
│       └── components/
│           ├── custom_labels.py   # Zoomable/pannable image viewports and Ctrl+Click selection
│           ├── input_tab.py       # Pre-processing constants and channel viewports
│           ├── output_tab.py      # Post-processing diagnostic image tabs
│           ├── report_tab.py      # Report table preview tab
│           ├── settings_dialog.py # Persistent QSettings dialog (Profiles, ROI, Image Dimensions)
│           ├── sidebar.py         # Queue, manual/batch controls, and terminal log viewer
│           └── system_number_dialog.py
├── tests/
│   ├── test_boresight_eval.py
│   ├── test_pixel_scraper.py
│   └── test_ui_workflows.py
├── BoresightTool.spec             # PyInstaller spec for Boresight_MTF_Tool.exe
├── pyproject.toml                 # Package metadata, dependencies, and pytest configuration
└── uv.lock                        # Locked dependency graph for reproducible environments
```

---

## Development & Testing

Run the automated test suite:

```bash
pytest tests/ -v
```

Run linting with Ruff:

```bash
ruff check .
```

### Building the Windows Executable

```bash
pyinstaller BoresightTool.spec --clean
```

The standalone executable will be generated at `dist/Boresight_MTF_Tool.exe`.

### CI/CD Pipeline

The workflow in `.github/workflows/build.yml` runs on pushes and pull requests to `main` as well as `v*` tags:
1. Installs dependencies and runs `pytest tests/ -v` on `windows-latest`.
2. Builds `Boresight_MTF_Tool.exe` with PyInstaller and uploads it as a build artifact.
3. On `v*` tags, embeds the release tag into `src/boresight/_version.py` and publishes a GitHub Release with `Boresight_MTF_Tool_<tag>.exe`.
