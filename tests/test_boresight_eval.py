import pytest
import os
import sys
import openpyxl
import pandas as pd
from boresight.core.boresight_eval import generate_report
from boresight.core import version as app_version_mod

def test_empty_dataframe_failure_mode():
    """Verifies the graceful failure mode when the input dataframe is empty."""
    empty_df = pd.DataFrame()
    valid_constants = {'target_range': 1000.0, 'focal_length': 420.0, 'eon_focal_length': 504.0}
    success, msg, df_out = generate_report(empty_df, "out.xlsx", valid_constants)
    assert success is False
    assert "No relevant data" in msg
    assert df_out is None

def test_system_constants_parsing(tmp_path):
    """Ensures string inputs from the UI are safely parsed to floats by the engine."""
    mock_constants = {
        'target_range': "3880.75",
        'canvas_width': 3840.0,
        'focal_length': "420",
        'pixel_pitch': "0.01",
        'native_width': "1280",
        'eon_focal_length': "504.0",
        'eon_pixel_pitch': "0.00274"
    }
    
    valid_df = pd.DataFrame({
        "Subfolder ID": ["001"], 
        "EON Mast Center X": [100], 
        "EON Horizon Y": [100], 
        "MWIR Mast Center X": [100], 
        "MWIR Horizon Y": [100], 
        "Status": ["SUCCESS"],
        "EON Opt Center X": [0.5],
        "EON Opt Center Y": [0.5],
        "MWIR Opt Center X": [0.5],
        "MWIR Opt Center Y": [0.5]
    })
    
    out_file = str(tmp_path / "out.xlsx")
        
    try:
        generate_report(valid_df, out_file, mock_constants)
    except TypeError:
        pytest.fail("Engine failed to parse string-based system constants to floats.")

def test_divide_by_zero_constants(tmp_path):
    """Verifies math engine doesn't crash on ZeroDivisionError if constants are 0."""
    valid_df = pd.DataFrame({
        "Subfolder ID": ["001"], 
        "EON Mast Center X": [100], 
        "EON Horizon Y": [100], 
        "MWIR Mast Center X": [100], 
        "MWIR Horizon Y": [100], 
        "Status": ["SUCCESS"],
        "EON Opt Center X": [0.5],
        "EON Opt Center Y": [0.5],
        "MWIR Opt Center X": [0.5],
        "MWIR Opt Center Y": [0.5]
    })
    
    mock_constants = {
        'target_range': 0.0, 
        'canvas_width': 3840.0,
        'focal_length': 0.0,
        'pixel_pitch': 0.0,
        'native_width': 1280.0,
        'eon_focal_length': 0.0,
        'eon_pixel_pitch': 0.0
    }
    
    out_file = str(tmp_path / "out.xlsx")
    
    try:
        success, msg, df_out = generate_report(valid_df, out_file, mock_constants)
        assert isinstance(success, bool)
    except ZeroDivisionError:
        pytest.fail("Math engine crashed with an unhandled ZeroDivisionError.")

def test_corrupted_dataframe_data(tmp_path):
    """Verifies engine handles DataFrames missing required columns."""
    
    # Intentionally missing the required X/Y intersection columns to test rejection logic
    corrupt_df = pd.DataFrame({"Subfolder ID": ["001"], "RandomData": [123], "Notes": ["corrupt"]})
    
    mock_constants = {
        'target_range': 4000.0, 'canvas_width': 3840.0,
        'focal_length': 420.0, 'pixel_pitch': 0.01, 'native_width': 1280.0,
        'eon_focal_length': 504.0, 'eon_pixel_pitch': 0.00274
    }
    
    out_file = str(tmp_path / "out.xlsx")
    
    try:
        success, msg, df_out = generate_report(corrupt_df, out_file, mock_constants, active_systems=["001"])
        assert success is False
        assert "missing required columns" in msg.lower()
    except KeyError as e:
        pytest.fail(f"Engine crashed with an unhandled KeyError on corrupted data: {e}")

def test_weird_image_dimension_scaling(tmp_path):
    """Verifies coordinates accurately scale from non-standard or mismatched image dimensions."""
    
    valid_df = pd.DataFrame({
        "Subfolder ID": ["001"], 
        "EON Mast Center X": [960], 
        "EON Horizon Y": [516],     
        "MWIR Mast Center X": [683], 
        "MWIR Horizon Y": [384],     
        "Status": ["SUCCESS"],
        "EON Opt Center X": [0.5],
        "EON Opt Center Y": [0.5],
        "MWIR Opt Center X": [0.5],
        "MWIR Opt Center Y": [0.5]
    })
    
    mock_constants = {
        'target_range': 4000.0, 
        'canvas_width': 3840.0,
        'focal_length': 420.0, 
        'pixel_pitch': 0.010, 
        'native_width': 1280.0,
        'eon_img_w': 1920.0,
        'eon_img_h': 1032.0,
        'mwir_img_w': 1366.0,
        'mwir_img_h': 768.0,
        'eon_focal_length': 504.0,
        'eon_pixel_pitch': 0.00274
    }
    
    out_file = str(tmp_path / "out_weird.xlsx")
    success, msg, df_out = generate_report(valid_df, out_file, mock_constants, active_systems=["001"])
    
    assert success is True, f"Report generation failed with message: {msg}"
    assert df_out.iloc[0]['Pixel Offset X (px)'] == pytest.approx(0.0, abs=1e-5)
    assert df_out.iloc[0]['Pixel Offset Y (px)'] == pytest.approx(0.0, abs=1e-5)
    assert df_out.iloc[0]['Total Target Misalignment (m)'] == pytest.approx(0.0, abs=1e-5)
    assert 'File name' in df_out.columns


def test_version_detection_from_frozen_exe(monkeypatch):
    """Verifies version resolution from distributed GitHub exe filenames."""
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", r"C:\Users\tester\Downloads\Boresight_MTF_Tool_v1.0.6.exe")
    assert app_version_mod.get_app_version() == "v1.0.6"

    monkeypatch.setattr(sys, "executable", r"C:\Users\tester\Downloads\Boresight_MTF_Tool_v1.2.3 (1).exe")
    assert app_version_mod.get_app_version() == "v1.2.3"

    monkeypatch.setattr(sys, "executable", r"C:\Users\tester\Downloads\Boresight_MTF_Tool.exe")
    fallback = app_version_mod.get_app_version()
    assert fallback.startswith("v") and fallback != "v"


def test_excel_template_layout_and_version(tmp_path, monkeypatch):
    """Verifies exported Excel rows/headers match the updated template and include the exe version."""
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", r"C:\Downloads\Boresight_MTF_Tool_v1.0.6.exe")

    valid_df = pd.DataFrame({
        "Subfolder ID": ["001"],
        "EON Mast Center X": [960],
        "EON Horizon Y": [516],
        "MWIR Mast Center X": [683],
        "MWIR Horizon Y": [384],
        "Status": ["SUCCESS"],
        "EON Opt Center X": [0.5],
        "EON Opt Center Y": [0.5],
        "MWIR Opt Center X": [0.5],
        "MWIR Opt Center Y": [0.5],
    })
    mock_constants = {
        'target_range': 4000.0,
        'focal_length': 420.0,
        'pixel_pitch': 0.010,
        'eon_img_w': 1920.0,
        'eon_img_h': 1032.0,
        'mwir_img_w': 1366.0,
        'mwir_img_h': 768.0,
        'eon_focal_length': 504.0,
        'eon_pixel_pitch': 0.00274,
    }

    out_file = tmp_path / "template_check.xlsx"
    success, msg, _ = generate_report(valid_df, str(out_file), mock_constants, active_systems=["001"])
    assert success is True, msg

    wb = openpyxl.load_workbook(out_file)
    ws = wb["CoBoresight"]

    assert list(ws.merged_cells.ranges) == []
    assert ws.cell(1, 1).value == "1. SOFTWARE"
    assert [ws.cell(2, c).value for c in range(1, 4)] == ["Boresight Tool", "v1.0.6", "version"]
    assert ws.cell(3, 1).value is None

    assert ws.cell(4, 1).value == "2. SYSTEM CONSTANTS"
    assert [ws.cell(5, c).value for c in range(1, 5)] == ["Target Range", 4000.0, "m", "Distance to target"]
    assert [ws.cell(13, c).value for c in range(1, 5)] == ["MWIR Image Height", 768.0, "px", "Thermal Image Height Setting"]
    assert ws.cell(14, 1).value is None

    assert ws.cell(15, 1).value == "3. CO-BORESIGHT DATA EXPORT"
    expected_headers = [
        "File name", "EON Target X (px)", "EON Target Y (px)", "MWIR Target X (px)", "MWIR Target Y (px)",
        "Status", "EON Opt Center X (frac)", "EON Opt Center Y (frac)", "MWIR Opt Center X (frac)",
        "MWIR Opt Center Y (frac)", "Pixel Offset X (px)", "Pixel Offset Y (px)",
        "Target Misalignment X (m)", "Target Misalignment Y (m)", "Total Target Misalignment (m)",
        "Co-Boresight Error X (mrad)", "Co-Boresight Error Y (mrad)", "Total Co-Boresight Error (mrad)",
        "Translation Misalignment X", "Translation Misalignment Y", "Total Translation Misalignment",
        "Angular Misalignment X", "Angular Misalignment Y", "Total Angular Misalignment",
    ]
    assert [ws.cell(16, c).value for c in range(1, 25)] == expected_headers
    assert ws.cell(17, 1).value == "001"