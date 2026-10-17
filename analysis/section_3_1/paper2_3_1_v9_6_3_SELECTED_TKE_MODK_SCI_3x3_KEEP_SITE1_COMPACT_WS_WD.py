# -*- coding: utf-8 -*-
# FINAL V8 STRICT AUDIT — MATLAB LEGACY + TKE + NO SILENT DATA LOSS
# - OBS locked to H: for both sites; no cross-drive substitution.
# - WRF vertical interpolation: interpolation only, no extrapolation.
# - Site 1 OBS requires actual DZ/EA/EB clock; no legacy-row fallback.
# - Site 1 10:00-11:00 WRF+Nudging HGT -> data_new\\last\\hgt.txt.
# - WRF TKE uses explicit absolute paths only.
# - Error metrics include all four periods.
# - Paper-ready pairs: S1 10-11 + S2 04-05; S1 15-16 + S2 20-21.
# - Site 2 04-05 mod_k_inflow is an extra independent group with metrics.
# - FIX: save_fig creates nested parent directories before saving.
# - FIX: mod_k_inflow now has BOTH MODE_ALIGNED and LEGACY_MATLAB_ORIGINAL for profiles, time series, metrics, and CSVs.
# - V8: TKE restored to profile figures/exports/MAE-RMSE-r statistics.
# - V8: LEGACY_MATLAB_ORIGINAL uses one MATLAB-legacy TKE/TI definition, not two TI groups.
# - V8: every required read is strict; failures are written to 00_FAILED_DATA_READS.txt.

"""Common utilities embedded into each Paper-2 Section 3.x plotting script.
Generated from the user's supplied MATLAB/Python post-processing logic.
"""

# REVISION SCOPE (confirmed with user)
# - All four evaluation windows are complete 1 h; no first-20-min removal.
# - Site-1 CFD set mapping is explicit; absolute clock is NOT inferred from set/60.
# - Original CFD/OBS readers and Site-2 MATLAB windows are retained.
# - Adds WRF and WRF+Nudging in this SAME file; no external .py, exec(), or dynamic modules.
# - Time series keep native source resolution; OBS has ±1 std.
# - CFD time series are read DIRECTLY from local postProcessing/RADIR*/U files, not from 10-min sets.
# - All four 1-h windows are plotted; three representative heights are used per site.
# - Profiles: 0-250 m and 0-1500 m.
# - MAE/RMSE/R are combined in one 3x3 figure with bar labels.

from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple
import math
import warnings
import re
import atexit
import sys
import traceback
import hashlib

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# =============================================================================
# V9 MODE TKE/TI MATRIX + STRICT DATA-READ AUDIT
# MODE_ALIGNED: Site1 DIRECT_STD 2D/3D only; Site2 DIRECT_STD + 10-min time-series STD, both 2D/3D.
# LEGACY_MATLAB_ORIGINAL remains strict original MATLAB processing.
# V9.1 runtime fix only: self-contained circular STD helper + robust atexit audit path.
# V9.2 runtime/output fix only: short Windows output root; skip incomplete cross-site pair metrics.
# V9.3: missing exact native CFD WS/WD time series is logged and skipped; profiles remain strict.
# V9.4 runtime-only fix: deterministic shortening of overlong Windows figure filenames.
# Confirmed correction: Site1 10–11 WRF+Nudging TKE file is tke2.txt.
# Confirmed exception: Site2 04 ordinary WRF-CFD set 5990 is absent and is
# explicitly logged as OPTIONAL_MISSING, then skipped; no other set gets this exception.
# =============================================================================
# The final workflow must never silently drop a required source.  Every failed
# path/read/set is written to a TXT file even when the program terminates with
# an exception.  A full preflight table is also written before calculations.
V8_READ_FAILURES: List[Dict[str, object]] = []
V8_READ_EVENTS: List[Dict[str, object]] = []
V8_AUDIT_OUTDIR: Optional[Path] = None

# Capture these at import time so the atexit logger does not depend on __file__
# still existing during interpreter teardown.
_V8_SCRIPT_PATH = Path(globals().get("__file__", ".")).resolve()
_V8_SCRIPT_DIR = _V8_SCRIPT_PATH.parent


def _v8_set_audit_outdir(path: Path) -> None:
    global V8_AUDIT_OUTDIR
    V8_AUDIT_OUTDIR = Path(path)
    V8_AUDIT_OUTDIR.mkdir(parents=True, exist_ok=True)


def _v8_log_event(status: str, stage: str, site: str = "", period: str = "",
                  series: str = "", source: str = "", detail: str = "") -> None:
    row = {
        "Status": str(status), "Stage": str(stage), "Site": str(site),
        "Period": str(period), "Series": str(series),
        "Source": str(source), "Detail": str(detail),
    }
    V8_READ_EVENTS.append(row)
    if str(status).upper() == "FAILED":
        V8_READ_FAILURES.append(row.copy())


def _v8_log_failure(stage: str, exc: BaseException, site: str = "",
                    period: str = "", series: str = "", source: str = "") -> None:
    _v8_log_event(
        "FAILED", stage, site, period, series, source,
        f"{type(exc).__name__}: {exc}"
    )


def _v8_flush_read_audits() -> None:
    """Always write readable TXT logs; called both explicitly and via atexit."""
    targets = [_V8_SCRIPT_DIR]
    if V8_AUDIT_OUTDIR is not None:
        targets.append(Path(V8_AUDIT_OUTDIR))
    # de-duplicate while preserving order
    seen = set()
    targets = [p for p in targets if not (str(p) in seen or seen.add(str(p)))]

    for root in targets:
        try:
            root.mkdir(parents=True, exist_ok=True)
            failed_path = root / "00_FAILED_DATA_READS.txt"
            audit_path = root / "00_DATA_READ_AUDIT.txt"

            with failed_path.open("w", encoding="utf-8") as f:
                f.write("Paper 2 Section 3.1 — FAILED DATA READS / MISSING REQUIRED INPUTS\n")
                f.write("=" * 88 + "\n")
                if not V8_READ_FAILURES:
                    f.write("NONE — no failed required reads have been recorded.\n")
                else:
                    for i, r in enumerate(V8_READ_FAILURES, 1):
                        f.write(f"[{i}] Stage   : {r.get('Stage','')}\n")
                        f.write(f"    Site    : {r.get('Site','')}\n")
                        f.write(f"    Period  : {r.get('Period','')}\n")
                        f.write(f"    Series  : {r.get('Series','')}\n")
                        f.write(f"    Source  : {r.get('Source','')}\n")
                        f.write(f"    Detail  : {r.get('Detail','')}\n\n")

            with audit_path.open("w", encoding="utf-8") as f:
                f.write("Paper 2 Section 3.1 — DATA READ AUDIT\n")
                f.write("=" * 88 + "\n")
                if not V8_READ_EVENTS:
                    f.write("No read events recorded yet.\n")
                else:
                    for i, r in enumerate(V8_READ_EVENTS, 1):
                        f.write(
                            f"[{i}] {r.get('Status',''):7s} | {r.get('Stage','')} | "
                            f"{r.get('Site','')} | {r.get('Period','')} | {r.get('Series','')}\n"
                        )
                        f.write(f"    Source: {r.get('Source','')}\n")
                        if r.get('Detail',''):
                            f.write(f"    Detail: {r.get('Detail','')}\n")
        except Exception:
            pass


_V8_OLD_EXCEPTHOOK = sys.excepthook


def _v8_excepthook(exc_type, exc_value, exc_tb):
    try:
        _v8_log_event(
            "FAILED", "UNCAUGHT_EXCEPTION", source=str(_V8_SCRIPT_PATH),
            detail="".join(traceback.format_exception(exc_type, exc_value, exc_tb))[-12000:]
        )
        _v8_flush_read_audits()
    finally:
        _V8_OLD_EXCEPTHOOK(exc_type, exc_value, exc_tb)


sys.excepthook = _v8_excepthook
atexit.register(_v8_flush_read_audits)


# =============================================================================
# STATIC WRF/WRF-NUDGING READER (copied from the user-confirmed Paper-1 logic)
# =============================================================================
# IMPORTANT: This is ordinary Python code in THIS file. There is no import of
# another user script, no exec(), and no dynamic module construction. All names
# are prefixed P1_ to isolate the verified Paper-1 WRF time/vertical mapping.

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple
import math
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
P1_OUTPUT_DIR = Path(__file__).resolve().parent / '03_01_diurnal_variability_only'
P1_SAVE_PNG = True
P1_SAVE_PDF = True
P1_SAVE_SVG = True
P1_PNG_DPI = 1800
P1_COMPARISON_CADENCE_MIN = 10.0
P1_YUSHE_OBS_TIME_SHIFT_H = 0.0
P1_YUSHE_MATLAB_RELATIVE_PLOT_SHIFT_H = -1.0
P1_TEMPORAL_HALF_WINDOW_H = {'WRF-DA': 0.111, 'SRTM-WRF-DA': 0.111}
P1_FIG9_DA_SCHEMES = {'WRF-DA 10 min': {'obs_interval_min': 10.0, 'tau_h': 0.111, 'da_prefix': 'WRF-DA-10min'}, 'WRF-DA 1 h': {'obs_interval_min': 60.0, 'tau_h': 0.666, 'da_prefix': 'WRF-DA-1h'}}
P1_FIG9_GRID_SECONDS = 30
P1_FIG9_EXAMPLE_START = pd.Timestamp('2022-12-22 09:00:00')
P1_FIG9_EXAMPLE_END = pd.Timestamp('2022-12-22 11:00:00')
P1_SITE_HEIGHTS = {'Site 1': [40, 44, 47, 58, 61, 73, 91, 101, 113, 121, 135, 143], 'Site 2': [40, 60, 80, 90, 100, 110, 120, 140, 160, 180, 200, 210]}
P1_MAIN_FIGURE_HEIGHT = {'Site 1': 101, 'Site 2': 100}
P1_REPRESENTATIVE_HEIGHT = P1_MAIN_FIGURE_HEIGHT.copy()
P1_SIMULATION_PERIOD_UTC = {'Site 1': (pd.Timestamp('2022-12-20 00:00:00'), pd.Timestamp('2022-12-23 00:00:00')), 'Site 2': (pd.Timestamp('2023-09-16 00:00:00'), pd.Timestamp('2023-09-19 00:00:00'))}
P1_DA_NAMELIST_START_UTC = {'Site 1': pd.Timestamp('2022-12-20 17:00:00'), 'Site 2': pd.Timestamp('2023-09-16 16:00:00')}
P1_DA_NAMELIST_START_LOCAL_UTC8 = {site: t + pd.Timedelta(hours=8) for site, t in P1_DA_NAMELIST_START_UTC.items()}
P1_MODEL_SPINUP_H = 16
P1_EVALUATION_WINDOWS = {'Site 1': (pd.Timestamp('2022-12-21 00:00:00'), pd.Timestamp('2022-12-23 00:00:00')), 'Site 2': (pd.Timestamp('2023-09-17 00:00:00'), pd.Timestamp('2023-09-18 00:00:00'))}
P1_FIRST_ASSIMILATED_OBS_LOCAL = {'Site 1': P1_DA_NAMELIST_START_LOCAL_UTC8['Site 1'], 'Site 2': P1_DA_NAMELIST_START_LOCAL_UTC8['Site 2']}
P1_ADJUSTMENT_ROLLING_WINDOW = '1h'
P1_ADJUSTMENT_SUSTAINED_H = 1.0
P1_ADJUSTMENT_THRESHOLDS_PCT = (0.0, 10.0, 20.0)
P1_MAIN_ADJUSTMENT_THRESHOLD_PCT = 10.0
P1_SITE1_SHORT_WINDOW = (pd.Timestamp('2022-12-22 10:00:00'), pd.Timestamp('2022-12-22 11:00:00'))
P1_SITE2_SHORT_WINDOW = (pd.Timestamp('2023-09-17 04:00:00'), pd.Timestamp('2023-09-17 05:00:00'))
P1_SITE2_STANDALONE_WINDOWS = [('0200_0300', pd.Timestamp('2023-09-17 02:00:00'), pd.Timestamp('2023-09-17 03:00:00')), ('0400_0500', pd.Timestamp('2023-09-17 04:00:00'), pd.Timestamp('2023-09-17 05:00:00'))]
P1_SHORT_WINDOW_DURATION = '1h'
P1_DETAIL_VARIABILITY_QUANTILE = 0.5
P1_CASE_ORDER = ['WRF', 'WRF-DA', 'SRTM-WRF', 'SRTM-WRF-DA']
P1_CASE_STYLE = {'WRF': dict(color='#0072B2', linestyle='-', linewidth=1.75), 'WRF-DA': dict(color='#E69F00', linestyle='-', linewidth=1.85), 'SRTM-WRF': dict(color='#009E73', linestyle='-', linewidth=1.85), 'SRTM-WRF-DA': dict(color='#CC79A7', linestyle='-', linewidth=2.05)}
P1_OBS_STYLE = dict(color='#000000', linestyle='-', linewidth=2.35)
P1_METRIC_COLORS = {'MAE': '#56B4E9', 'RMSE': '#E69F00', 'WS_r': '#0072B2', 'WD_r': '#CC79A7'}

def P1_case_legend_handles():
    handles = [Line2D([0], [0], label='OBS', **P1_OBS_STYLE)]
    for case in P1_CASE_ORDER:
        handles.append(Line2D([0], [0], label=case, **P1_CASE_STYLE[case]))
    return handles
P1_PATH_RESOLUTION_LOG = []

def P1_choose_existing_path(label: str, candidates: Sequence[Path]) -> Path:
    """Choose the first existing candidate on the user's Windows machine.

    Old MATLAB files use several historical drive letters. The current workstation has
    some of those folders moved between D:/H:/I:. We keep all known exact suffixes and
    resolve the drive automatically rather than silently dropping a case.
    """
    cands = [Path(x) for x in candidates]
    chosen = next((x for x in cands if x.exists()), cands[0])
    P1_PATH_RESOLUTION_LOG.append({'label': label, 'selected_path': str(chosen), 'selected_exists': bool(chosen.exists()), 'all_candidates': ' | '.join(map(str, cands))})
    return chosen

def P1_dash_variants(path_text: str) -> List[Path]:
    vals = [path_text]
    for a, b in [('——', '――'), ('――', '——')]:
        if a in path_text:
            vals.append(path_text.replace(a, b))
    out = []
    seen = set()
    for x in vals:
        if x not in seen:
            seen.add(x)
            out.append(Path(x))
    return out
P1_MILE_CASE_DIRS: Dict[str, Path] = {'WRF': P1_choose_existing_path('Site 2 WRF', [Path('C:\\PAPER2_TOOLS\\tian\\shujuchuli\\GW\\nudging\\mile\\meso\\mile2_USGS_1km_without_nudging\\last1')]), 'WRF-DA': P1_choose_existing_path('Site 2 WRF-DA', [Path('C:\\PAPER2_TOOLS\\tian\\shujuchuli\\GW\\nudging\\mile\\meso\\mile2_USGS_1km_with_nudging\\last1')]), 'SRTM-WRF': P1_choose_existing_path('Site 2 SRTM-WRF', [Path('C:\\PAPER2_TOOLS\\tian\\shujuchuli\\GW\\nudging\\mile\\meso\\mile2_SRTM_200m_without_nudging_test1\\last1')]), 'SRTM-WRF-DA': P1_choose_existing_path('Site 2 SRTM-WRF-DA', [Path('C:\\PAPER2_TOOLS\\tian\\shujuchuli\\GW\\nudging\\mile\\meso\\mile2_SRTM_200m_with_nudging\\last1')])}
P1_MILE_OBS_XLSX = P1_choose_existing_path('Site 2 observations', P1_dash_variants('C:\\PAPER2_DATA\\2022.3\\TIAN\\xinguihua\\复杂地形非定常——金风\\复杂地形下非定常仿真技术预研(1)\\复杂山地项目-云南弥勒\\data\\last\\弥勒20230917.xlsx') + P1_dash_variants('C:\\PAPER2_TOOLS\\2022.3\\TIAN\\xinguihua\\复杂地形非定常——金风\\复杂地形下非定常仿真技术预研(1)\\复杂山地项目-云南弥勒\\data\\last\\弥勒20230917.xlsx') + P1_dash_variants('C:\\PAPER2_DATA\\2022.3\\TIAN\\xinguihua\\复杂地形非定常——金风\\复杂地形下非定常仿真技术预研(1)\\复杂山地项目-云南弥勒\\data\\last\\弥勒20230917.xlsx'))
P1_MILE_OBS_SHEET = '弥勒20230917'
P1_YUSHE_CASE_DIRS: Dict[str, Path] = {'WRF': P1_choose_existing_path('Site 1 WRF', [Path('C:\\PAPER2_TOOLS\\tian\\shujuchuli\\GW\\yushe\\yueshe_withno_nuding\\last')]), 'WRF-DA': P1_choose_existing_path('Site 1 WRF-DA (both days)', [Path('C:\\PAPER2_TOOLS\\tian\\shujuchuli\\GW\\yushe\\yushe_nudging\\data\\last_upper_air_10min_muti_layers')]), 'SRTM-WRF': P1_choose_existing_path('Site 1 SRTM-WRF', [Path('C:\\PAPER2_TOOLS\\tian\\shujuchuli\\GW\\yushe\\yushe_oldmap\\9_3_1_0.33\\new')]), 'SRTM-WRF-DA': P1_choose_existing_path('Site 1 SRTM-WRF-DA', [Path('C:\\PAPER2_TOOLS\\tian\\shujuchuli\\GW\\yushe\\yushe_nudging\\data_new\\last')])}
P1_YUSHE_WRF_DA_1H_DAY1_DIR = P1_choose_existing_path('Site 1 WRF-DA 1h day1', [Path('C:\\PAPER2_TOOLS\\tian\\shujuchuli\\GW\\yushe\\yushe_nudging\\data\\last_upper_air')])
P1_YUSHE_WRF_DA_1H_DAY2_DIR = P1_choose_existing_path('Site 1 WRF-DA 1h day2', [Path('C:\\PAPER2_TOOLS\\tian\\shujuchuli\\GW\\yushe\\yushe_nudging\\data\\last_upper_air_1h')])
P1_CASE_CONFIGURATION_NOTE = {('Site 1', 'WRF'): 'baseline no-DA', ('Site 1', 'WRF-DA'): 'baseline-grid DA', ('Site 1', 'SRTM-WRF'): 'PROVISIONAL refined no-DA case: folder 9_3_1_0.33; not grid-matched to the 0.2 km refined DA case unless later verified', ('Site 1', 'SRTM-WRF-DA'): 'refined DA case from original workflow', ('Site 2', 'WRF'): 'baseline no-DA', ('Site 2', 'WRF-DA'): 'baseline-grid DA', ('Site 2', 'SRTM-WRF'): 'matched 200 m refined no-DA', ('Site 2', 'SRTM-WRF-DA'): 'matched 200 m refined DA'}
P1_YUSHE_OBS_XLSX = {pd.Timestamp('2022-12-21'): P1_choose_existing_path('Site 1 observations 2022-12-21', P1_dash_variants('C:\\PAPER2_DATA\\2022.3\\TIAN\\xinguihua\\复杂地形非定常——金风\\复杂地形下非定常仿真技术预研(1)\\复杂山地项目-山西榆社\\data\\last\\山西榆社20221221.xlsx') + P1_dash_variants('C:\\PAPER2_DATA\\2022.3\\TIAN\\xinguihua\\复杂地形非定常——金风\\复杂地形下非定常仿真技术预研(1)\\复杂山地项目-山西榆社\\data\\last\\山西榆社20221221.xlsx') + P1_dash_variants('C:\\PAPER2_TOOLS\\2022.3\\TIAN\\xinguihua\\复杂地形非定常——金风\\复杂地形下非定常仿真技术预研(1)\\复杂山地项目-山西榆社\\data\\last\\山西榆社20221221.xlsx')), pd.Timestamp('2022-12-22'): P1_choose_existing_path('Site 1 observations 2022-12-22', P1_dash_variants('C:\\PAPER2_DATA\\2022.3\\TIAN\\xinguihua\\复杂地形非定常——金风\\复杂地形下非定常仿真技术预研(1)\\复杂山地项目-山西榆社\\data\\last\\山西榆社20221222.xlsx') + P1_dash_variants('C:\\PAPER2_DATA\\2022.3\\TIAN\\xinguihua\\复杂地形非定常——金风\\复杂地形下非定常仿真技术预研(1)\\复杂山地项目-山西榆社\\data\\last\\山西榆社20221222.xlsx') + P1_dash_variants('C:\\PAPER2_TOOLS\\2022.3\\TIAN\\xinguihua\\复杂地形非定常——金风\\复杂地形下非定常仿真技术预研(1)\\复杂山地项目-山西榆社\\data\\last\\山西榆社20221222.xlsx'))}
P1_YUSHE_OBS_SHEETS = {pd.Timestamp('2022-12-21'): '山西榆社20221221', pd.Timestamp('2022-12-22'): '山西榆社20221222'}
P1_YUSHE_OBS_COLUMNS = {40: {'ws': 'H', 'std': 'I', 'wd': 'L'}, 44: {'ws': 'R', 'std': 'S', 'wd': 'V'}, 47: {'ws': 'AB', 'std': 'AC', 'wd': 'AF'}, 58: {'ws': 'AL', 'std': 'AM', 'wd': 'AP'}, 61: {'ws': 'AV', 'std': 'AW', 'wd': 'AZ'}, 73: {'ws': 'BF', 'std': 'BG', 'wd': 'BJ'}, 91: {'ws': 'BP', 'std': 'BQ', 'wd': 'BT'}, 101: {'ws': 'BZ', 'std': 'CA', 'wd': 'CD'}, 113: {'ws': 'CJ', 'std': 'CK', 'wd': 'CN'}, 121: {'ws': 'CT', 'std': 'CU', 'wd': 'CX'}, 135: {'ws': 'DD', 'std': 'DE', 'wd': 'DH'}, 143: {'ws': 'DN', 'std': 'DO', 'wd': 'DR'}}
P1_YUSHE_TIME_COLUMNS = {'hour': 'DZ', 'minute': 'EA', 'second': 'EB'}
P1_MILE_OBS_COLUMNS = {40: {'ws': 'Q', 'wd': 'R'}, 60: {'ws': 'Y', 'wd': 'Z'}, 80: {'ws': 'AG', 'wd': 'AH'}, 90: {'ws': 'AO', 'wd': 'AP'}, 100: {'ws': 'AW', 'wd': 'AX'}, 110: {'ws': 'BE', 'wd': 'BF'}, 120: {'ws': 'BM', 'wd': 'BN'}, 140: {'ws': 'BU', 'wd': 'BV'}, 160: {'ws': 'CC', 'wd': 'CD'}, 180: {'ws': 'CK', 'wd': 'CL'}, 200: {'ws': 'CS', 'wd': 'CT'}, 210: {'ws': 'DA', 'wd': 'DB'}}
P1_MILE_TIME_COLUMNS = {'hour': 'DI', 'minute': 'DJ', 'second': 'DK'}

@dataclass
class P1_Segment:
    """One MATLAB-defined raw-data segment.

    IMPORTANT:
    - row_start_1based / row_end_1based reproduce MATLAB's time_start:time_end
      selection exactly (inclusive, 1-based).
    - WRF raw time is treated as UTC-based model time. matlab_time_shift_h and
      matlab_time_add_h reproduce the MATLAB expression used to obtain local-hour
      coordinates; those local hours are then anchored to local_day (UTC+8).
    - block_step_rows is the MATLAB ii increment for one nominal 10-min product.
      MATLAB averages ii:ii+block_step_rows (inclusive), so neighboring bins share
      the boundary sample. This script deliberately reproduces that behavior.
    """
    row_start_1based: int
    row_end_1based: int
    local_day: pd.Timestamp
    matlab_time_shift_h: float
    matlab_time_add_h: float
    block_step_rows: int
    source_matlab: str
    base_dir_override: Optional[Path] = None

@dataclass
class P1_CaseConfig:
    site: str
    case: str
    base_dir: Path
    segments: List[P1_Segment] = field(default_factory=list)
P1_MILE_SEGMENTS = {'WRF': [P1_Segment(row_start_1based=(24 - 8) * 1620 * 2, row_end_1based=(48 - 8) * 1620 * 2, local_day=pd.Timestamp('2023-09-17'), matlab_time_shift_h=24 - 8, matlab_time_add_h=0.0, block_step_rows=270 * 2, source_matlab='data_load_v0_org_windshear_timeseries_10min_20230917_new1-wrf.m')], 'WRF-DA': [P1_Segment(row_start_1based=(24 - 8 - 16) * 1620 * 2 + 1, row_end_1based=(48 - 8 - 16) * 1620 * 2 - 1, local_day=pd.Timestamp('2023-09-17'), matlab_time_shift_h=24 - 8, matlab_time_add_h=0.0, block_step_rows=270 * 2, source_matlab='data_load_v0_org_windshear_timeseries_10min_20230917_new2-wrf-da.m')], 'SRTM-WRF': [P1_Segment(row_start_1based=(24 - 8) * 22500, row_end_1based=(48 - 8) * 22500, local_day=pd.Timestamp('2023-09-17'), matlab_time_shift_h=24 - 8, matlab_time_add_h=0.0, block_step_rows=3750, source_matlab='data_load_v0_org_windshear_timeseries_10min_20230917_new3-wrf-srtm.m')], 'SRTM-WRF-DA': [P1_Segment(row_start_1based=(24 - 8 - 16) * 22500 + 1, row_end_1based=(48 - 8 - 16) * 22500 - 1, local_day=pd.Timestamp('2023-09-17'), matlab_time_shift_h=24 - 8, matlab_time_add_h=0.0, block_step_rows=3750, source_matlab='data_load_v0_org_windshear_timeseries_10min_20230917_new4-wrf-srtm-da.m')]}
P1_YUSHE_SEGMENTS = {'WRF': [P1_Segment(row_start_1based=(8 - 8) * 1620 + 1, row_end_1based=(32 - 8) * 1620 + 1, local_day=pd.Timestamp('2022-12-21'), matlab_time_shift_h=8 - 8, matlab_time_add_h=0.0, block_step_rows=270, source_matlab='data_load_v0_org_windshear_timeseries_10min_20221221-3-wrf.m'), P1_Segment(row_start_1based=(32 - 8) * 1620, row_end_1based=int((56 - 8 - 1.5) * 1620), local_day=pd.Timestamp('2022-12-22'), matlab_time_shift_h=32 - 8, matlab_time_add_h=0.0, block_step_rows=270, source_matlab='data_load_v0_org_windshear_timeseries_10min_20221222-4-wrf.m')], 'WRF-DA': [P1_Segment(row_start_1based=(8 - 8) * 1620 + 1, row_end_1based=(32 - 8) * 1620 + 1, local_day=pd.Timestamp('2022-12-21'), matlab_time_shift_h=8 - 8, matlab_time_add_h=1.0, block_step_rows=270, source_matlab='USER_LATEST_20221221-wrf-da.m + DA_namelist_absolute_UTC8'), P1_Segment(row_start_1based=(32 - 8) * 1620, row_end_1based=int((55 - 8 - 1.5) * 1620), local_day=pd.Timestamp('2022-12-22'), matlab_time_shift_h=32 - 8, matlab_time_add_h=1.0, block_step_rows=270, source_matlab='USER_LATEST_20221222-wrf-da.m + DA_namelist_absolute_UTC8')], 'SRTM-WRF': [P1_Segment(row_start_1based=(8 - 8) * 1620 * 2 + 1, row_end_1based=(32 - 8) * 1620 * 2 + 1, local_day=pd.Timestamp('2022-12-21'), matlab_time_shift_h=8 - 8, matlab_time_add_h=0.0, block_step_rows=540, source_matlab='data_load_v0_org_windshear_timeseries_10min_20221221-wrf-srtm.m'), P1_Segment(row_start_1based=(32 - 8) * 1620 * 2, row_end_1based=(56 - 8 - 1) * 1620 * 2, local_day=pd.Timestamp('2022-12-22'), matlab_time_shift_h=32 - 8, matlab_time_add_h=0.0, block_step_rows=540, source_matlab='data_load_v0_org_windshear_timeseries_10min_20221222-wrf-srtm.m')], 'SRTM-WRF-DA': [P1_Segment(row_start_1based=(8 - 8) * 7500 + 1, row_end_1based=(32 - 8) * 7500 + 1, local_day=pd.Timestamp('2022-12-21'), matlab_time_shift_h=8 - 8, matlab_time_add_h=1.0, block_step_rows=1250, source_matlab='data_load_v0_org_windshear_timeseries_10min_20221221_new1-wrf-srtm-da.m'), P1_Segment(row_start_1based=(24 + 7 - 8) * 7500, row_end_1based=int((24 - 1.5 + 7 + 24 - 8) * 7500), local_day=pd.Timestamp('2022-12-22'), matlab_time_shift_h=7 - 8 + 24, matlab_time_add_h=0.0, block_step_rows=1250, source_matlab='data_load_v0_org_windshear_timeseries_10min_20221222_new2-wrf-srtm-da.m')]}
P1_YUSHE_WRF_DA_1H_SEGMENTS = [P1_Segment(row_start_1based=(8 - 8) * 1620 + 1, row_end_1based=(32 - 8) * 1620 + 1, local_day=pd.Timestamp('2022-12-21'), matlab_time_shift_h=8 - 8, matlab_time_add_h=0.0, block_step_rows=270, source_matlab='USER_1H_DA_20221221_last_upper_air.m', base_dir_override=P1_YUSHE_WRF_DA_1H_DAY1_DIR), P1_Segment(row_start_1based=(32 - 8) * 1620, row_end_1based=int((56 - 8 - 1.5) * 1620), local_day=pd.Timestamp('2022-12-22'), matlab_time_shift_h=32 - 8, matlab_time_add_h=0.0, block_step_rows=270, source_matlab='USER_1H_DA_20221222_last_upper_air_1h.m', base_dir_override=P1_YUSHE_WRF_DA_1H_DAY2_DIR)]

def P1_excel_col_to_zero_based(col: str) -> int:
    n = 0
    for c in col.upper().strip():
        if not 'A' <= c <= 'Z':
            raise ValueError(f'Invalid Excel column: {col}')
        n = n * 26 + (ord(c) - ord('A') + 1)
    return n - 1

def P1_read_excel_columns(path: Path, sheet_name: str, columns: Sequence[str], start_row: int, end_row: int) -> pd.DataFrame:
    pairs = sorted(((P1_excel_col_to_zero_based(c), c) for c in set(columns)))
    usecols = [p[0] for p in pairs]
    nrows = end_row - start_row + 1
    df = pd.read_excel(path, sheet_name=sheet_name, header=None, skiprows=start_row - 1, nrows=nrows, usecols=usecols, engine='openpyxl')
    df.columns = [p[1] for p in pairs]
    return df

def P1_clean_numeric(s: pd.Series) -> pd.Series:
    s = pd.to_numeric(s, errors='coerce').astype(float)
    return s.replace([-99999, -9999, -999, 999, 9999, 99999], np.nan)

def P1_clean_ws(s: pd.Series) -> pd.Series:
    s = P1_clean_numeric(s)
    s[(s < 0) | (s > 100)] = np.nan
    return s

def P1_clean_wd(s: pd.Series) -> pd.Series:
    s = P1_clean_numeric(s)
    s[np.abs(s) > 10000.0] = np.nan
    return np.mod(s, 360.0)

def P1_circular_mean_deg(values: Iterable[float]) -> float:
    x = np.asarray(list(values), dtype=float)
    x = x[np.isfinite(x)]
    if x.size == 0:
        return np.nan
    rad = np.deg2rad(x)
    return float(np.rad2deg(np.arctan2(np.mean(np.sin(rad)), np.mean(np.cos(rad)))) % 360.0)

def P1_angular_difference_deg(sim: np.ndarray, obs: np.ndarray) -> np.ndarray:
    return (np.asarray(sim, dtype=float) - np.asarray(obs, dtype=float) + 180.0) % 360.0 - 180.0

def P1_wd_plot_shift_deg(values: np.ndarray, center: str='N') -> np.ndarray:
    """Plot-only direction transform.

    Parameters
    ----------
    center : {"N", "S"}
        Which cardinal direction should appear in the middle of the y-axis.
        ``center="N"`` reproduces the earlier MATLAB-style +180° shift with
        south at the top/bottom edges. ``center="S"`` keeps the physical angle
        unchanged so that south is centered at 180°.
    """
    x = np.asarray(values, dtype=float)
    center = str(center).upper()
    if center == 'N':
        return np.mod(x + 180.0, 360.0)
    if center == 'S':
        return np.mod(x, 360.0)
    raise ValueError(f'Unsupported wind-direction display center: {center}')

def P1_setup_shifted_wd_axis(ax: plt.Axes, center: str='N') -> None:
    ax.set_ylim(0, 360)
    ticks = np.arange(0, 361, 45)
    center = str(center).upper()
    if center == 'N':
        labels = ['S', 'SW', 'W', 'NW', 'N', 'NE', 'E', 'SE', 'S']
    elif center == 'S':
        labels = ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW', 'N']
    else:
        raise ValueError(f'Unsupported wind-direction display center: {center}')
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels)
    ax.set_ylabel('Wind direction')

def P1__plot_obs_line_and_band(ax: plt.Axes, time_index: pd.DatetimeIndex, mean_values: pd.Series, std_values: Optional[pd.Series]=None, *, transform: Optional[Callable[[np.ndarray], np.ndarray]]=None, label: str='OBS', band_alpha: float=0.18) -> None:
    """Plot OBS mean line and, when available, ±1 std shaded uncertainty band."""
    y = np.asarray(mean_values.to_numpy(dtype=float), dtype=float)
    x = pd.DatetimeIndex(time_index)
    if std_values is not None:
        std = np.asarray(std_values.reindex(mean_values.index).to_numpy(dtype=float), dtype=float)
        lower = y - std
        upper = y + std
        if transform is not None:
            y_plot = np.asarray(transform(y), dtype=float)
            lower_plot = np.asarray(transform(lower), dtype=float)
            upper_plot = np.asarray(transform(upper), dtype=float)
            for arr in (lower_plot, upper_plot):
                delta = arr - y_plot
                arr[delta > 180.0] -= 360.0
                arr[delta < -180.0] += 360.0
        else:
            y_plot = y
            lower_plot = lower
            upper_plot = upper
        ok = np.isfinite(y_plot) & np.isfinite(lower_plot) & np.isfinite(upper_plot)
        if np.any(ok):
            ax.fill_between(x, lower_plot, upper_plot, where=ok, color=P1_OBS_STYLE['color'], alpha=band_alpha, linewidth=0.0, zorder=1)
    else:
        y_plot = np.asarray(transform(y), dtype=float) if transform is not None else y
    ax.plot(x, y_plot, label=label, zorder=8, **P1_OBS_STYLE)

def P1_circular_corr_deg(a_deg: np.ndarray, b_deg: np.ndarray) -> float:
    a = np.deg2rad(np.asarray(a_deg, dtype=float))
    b = np.deg2rad(np.asarray(b_deg, dtype=float))
    mask = np.isfinite(a) & np.isfinite(b)
    if mask.sum() < 3:
        return np.nan
    a = a[mask]
    b = b[mask]
    a0 = np.arctan2(np.mean(np.sin(a)), np.mean(np.cos(a)))
    b0 = np.arctan2(np.mean(np.sin(b)), np.mean(np.cos(b)))
    sa = np.sin(a - a0)
    sb = np.sin(b - b0)
    den = math.sqrt(float(np.sum(sa ** 2) * np.sum(sb ** 2)))
    return np.nan if den == 0 else float(np.sum(sa * sb) / den)

def P1_clip_to_evaluation_window(df: pd.DataFrame, site: str) -> pd.DataFrame:
    start, end = P1_EVALUATION_WINDOWS[site]
    return df[(df.index >= start) & (df.index < end)].copy()

def P1_resolve_wrf_file(base_dir: Path, component: str) -> Path:
    candidates = [base_dir / f't0001.d04.{component}', base_dir / f't001.d04.{component}']
    for p in candidates:
        if p.exists():
            return p
    return candidates[0]

def P1__infer_cadence_minutes(index: pd.DatetimeIndex) -> float:
    if len(index) < 2:
        return np.nan
    return float(np.nanmedian(np.diff(index.view('i8'))) / 60000000000.0)

def P1_read_yushe_observations() -> pd.DataFrame:
    """Read exact Yushe OBS rows 2:144 on their REAL local UTC+8 clock.

    OBS is local UTC+8 and is not shifted. The latest pasted WRF-DA MATLAB used
    HH+MM/60+SS/3600-1 only to express the 01:00 LT DA start as relative hour 0.
    For absolute-date plots and exact timestamp matching we therefore use the raw
    Excel HH/MM/SS clock directly. Hour labels in [24, 25) are allowed because the
    MATLAB daily files may use 24.xx to denote the early minutes of the next date.
    """
    frames: List[pd.DataFrame] = []
    needed_cols = list(P1_YUSHE_TIME_COLUMNS.values())
    for d in P1_YUSHE_OBS_COLUMNS.values():
        needed_cols.extend([d['ws'], d['std'], d['wd']])
    for day, path in P1_YUSHE_OBS_XLSX.items():
        sheet = P1_YUSHE_OBS_SHEETS[day]
        df = P1_read_excel_columns(path, sheet, needed_cols, 2, 144)
        hh = P1_clean_numeric(df[P1_YUSHE_TIME_COLUMNS['hour']])
        mm = P1_clean_numeric(df[P1_YUSHE_TIME_COLUMNS['minute']])
        ss = P1_clean_numeric(df[P1_YUSHE_TIME_COLUMNS['second']])
        raw_hour = hh + mm / 60.0 + ss / 3600.0
        valid_clock = mm.between(0, 59) & ss.between(0, 59) & raw_hour.ge(0.0) & raw_hour.lt(25.0)
        local_hour = raw_hour.where(valid_clock)
        t = day + pd.to_timedelta(local_hour, unit='h')
        t = pd.DatetimeIndex(t, name='time').round('1s')
        out = pd.DataFrame(index=t)
        for h, cols in P1_YUSHE_OBS_COLUMNS.items():
            out[f'OBS_WS_{h}'] = P1_clean_ws(df[cols['ws']]).to_numpy()
            out[f'OBS_WS_STD_{h}'] = P1_clean_numeric(df[cols['std']]).to_numpy()
            out[f'OBS_WD_{h}'] = P1_clean_wd(df[cols['wd']]).to_numpy()
        frames.append(out)
    obs = pd.concat(frames).sort_index()
    obs = obs[~obs.index.isna()]
    obs = obs[~obs.index.duplicated(keep='first')]
    return obs

def P1__matlab_obs_block_stats(values: pd.Series, step_rows: int, circular: bool=False) -> Tuple[np.ndarray, np.ndarray]:
    """Reproduce MATLAB's ii:ii+step_rows (inclusive), ii=ii+step_rows grouping."""
    x = pd.to_numeric(values, errors='coerce').to_numpy(dtype=float)
    n_bins = len(x) // int(step_rows)
    means = np.full(n_bins, np.nan, dtype=float)
    stds = np.full(n_bins, np.nan, dtype=float)
    for j in range(n_bins):
        i0 = j * int(step_rows)
        w = x[i0:i0 + int(step_rows) + 1]
        w = w[np.isfinite(w)]
        if w.size == 0:
            continue
        means[j] = P1_circular_mean_deg(w) if circular else float(np.mean(w))
        stds[j] = float(np.std(w, ddof=0))
    return (means, stds)

def P1_read_mile_observations() -> pd.DataFrame:
    """Read Site 2 OBS on the MATLAB row/block support and a nominal 10-min clock.

    MATLAB reads rows 13:86411 and then uses::

        mj = floor(mi/600)
        ii = 1
        mean(ii:ii+600)
        ii = ii + 600

    Hence 86,399 raw ~1-Hz records produce 143 ten-minute products.  The raw
    Excel HH/MM/SS labels are known to contain paired one-second duplicate/skip
    jitter even though the row sequence itself is continuous.  Using the raw
    block-start clock as the aggregated timestamp can therefore turn a nominal
    10-min block into e.g. 10:00:01, which is then incorrectly rejected by an
    exact inner join against the regular WRF 10-min clock.

    To preserve BOTH the MATLAB averaging and strict exact-time comparison:
      * values are still calculated from the original MATLAB ii:ii+600 blocks;
      * no OBS value is interpolated, resampled, padded, or shifted;
      * only the block label is assigned to the nominal 10-min analysis grid
        2023-09-17 00:00, 00:10, ..., 23:40 (143 points).

    This is the appropriate clock for comparison with the 143-point Site-2 DA
    products, which are likewise on the nominal 10-min grid.
    """
    needed_cols = list(P1_MILE_TIME_COLUMNS.values())
    for d in P1_MILE_OBS_COLUMNS.values():
        needed_cols.extend([d['ws'], d['wd']])
    df = P1_read_excel_columns(P1_MILE_OBS_XLSX, P1_MILE_OBS_SHEET, needed_cols, 13, 86411)
    hh = P1_clean_numeric(df[P1_MILE_TIME_COLUMNS['hour']])
    mm = P1_clean_numeric(df[P1_MILE_TIME_COLUMNS['minute']])
    ss = P1_clean_numeric(df[P1_MILE_TIME_COLUMNS['second']])
    valid_clock = hh.between(0, 23) & mm.between(0, 59) & ss.between(0, 59)
    hh = hh.where(valid_clock)
    mm = mm.where(valid_clock)
    ss = ss.where(valid_clock)
    day = pd.Timestamp('2023-09-17')
    raw_time = day + pd.to_timedelta(hh, unit='h') + pd.to_timedelta(mm, unit='m') + pd.to_timedelta(ss, unit='s')
    step = 600
    n_bins = len(df) // step
    if n_bins != 143:
        warnings.warn(f'Site 2 OBS: MATLAB floor(N/600) gives {n_bins} bins; expected 143 for rows 13:86411. Continuing with the actual MATLAB bin count.')
    starts = np.arange(n_bins, dtype=int) * step
    raw_block_start_time = pd.DatetimeIndex(raw_time.iloc[starts], name='raw_block_start_time')
    time = pd.date_range(start=day, periods=n_bins, freq='10min', name='time')
    raw_delta_s = np.full(n_bins, np.nan, dtype=float)
    valid_raw = ~raw_block_start_time.isna()
    if np.any(valid_raw):
        raw_delta_s[valid_raw] = (raw_block_start_time[valid_raw].view('i8') - time[valid_raw].view('i8')) / 1000000000.0
    out = pd.DataFrame(index=time)
    for h, cols in P1_MILE_OBS_COLUMNS.items():
        ws_raw = P1_clean_ws(df[cols['ws']])
        wd_raw = P1_clean_wd(df[cols['wd']])
        ws_mean, ws_std = P1__matlab_obs_block_stats(ws_raw, step_rows=step, circular=False)
        wd_mean, wd_std = P1__matlab_obs_block_stats(wd_raw, step_rows=step, circular=False)
        out[f'OBS_WS_{h}'] = ws_mean
        out[f'OBS_WS_STD_{h}'] = ws_std
        out[f'OBS_WD_{h}'] = wd_mean
        out[f'OBS_WD_STD_{h}'] = wd_std
    expected = pd.date_range(day, periods=n_bins, freq='10min', name='time')
    if not out.index.equals(expected):
        raise RuntimeError('Site 2 OBS nominal 10-min index construction failed QC.')
    if out.index.has_duplicates:
        raise RuntimeError('Site 2 OBS nominal 10-min index contains duplicates.')
    finite_delta = raw_delta_s[np.isfinite(raw_delta_s)]
    out.attrs['site2_obs_raw_rows'] = int(len(df))
    out.attrs['site2_obs_10min_bins'] = int(n_bins)
    out.attrs['site2_obs_nominal_start'] = str(time.min()) if len(time) else ''
    out.attrs['site2_obs_nominal_end'] = str(time.max()) if len(time) else ''
    out.attrs['site2_obs_raw_clock_max_abs_offset_s'] = float(np.max(np.abs(finite_delta))) if finite_delta.size else np.nan
    out.attrs['site2_obs_raw_clock_nonzero_block_labels'] = int(np.sum(np.abs(finite_delta) > 1e-09)) if finite_delta.size else 0
    return out

def P1_build_mile_obs_10min_timestamp_audit() -> pd.DataFrame:
    """Return a block-by-block Site-2 raw-clock vs nominal-clock audit table.

    This table is diagnostic only; it does not participate in the averaging.
    """
    cols = [P1_MILE_TIME_COLUMNS['hour'], P1_MILE_TIME_COLUMNS['minute'], P1_MILE_TIME_COLUMNS['second']]
    df = P1_read_excel_columns(P1_MILE_OBS_XLSX, P1_MILE_OBS_SHEET, cols, 13, 86411)
    hh = P1_clean_numeric(df[P1_MILE_TIME_COLUMNS['hour']])
    mm = P1_clean_numeric(df[P1_MILE_TIME_COLUMNS['minute']])
    ss = P1_clean_numeric(df[P1_MILE_TIME_COLUMNS['second']])
    valid_clock = hh.between(0, 23) & mm.between(0, 59) & ss.between(0, 59)
    hh = hh.where(valid_clock)
    mm = mm.where(valid_clock)
    ss = ss.where(valid_clock)
    day = pd.Timestamp('2023-09-17')
    raw_time = day + pd.to_timedelta(hh, unit='h') + pd.to_timedelta(mm, unit='m') + pd.to_timedelta(ss, unit='s')
    step = 600
    n_bins = len(df) // step
    starts = np.arange(n_bins, dtype=int) * step
    raw_start = pd.DatetimeIndex(raw_time.iloc[starts])
    nominal = pd.date_range(day, periods=n_bins, freq='10min')
    delta = np.full(n_bins, np.nan, dtype=float)
    valid = ~raw_start.isna()
    if np.any(valid):
        delta[valid] = (raw_start[valid].view('i8') - nominal[valid].view('i8')) / 1000000000.0
    return pd.DataFrame({'block_index_1based': np.arange(1, n_bins + 1, dtype=int), 'raw_row_start_1based_within_13_86411': starts + 1, 'raw_excel_block_start_time': raw_start, 'nominal_10min_time_used_for_matching': nominal, 'raw_minus_nominal_seconds': delta, 'raw_clock_exactly_on_nominal_grid': np.isfinite(delta) & (np.abs(delta) < 1e-09)})

def P1__first_data_row_ncols(path: Path) -> int:
    row = np.loadtxt(path, dtype=float, max_rows=1, ndmin=2)
    if row.ndim != 2 or row.shape[1] < 2:
        raise ValueError(f'Unexpected WRF file format: {path}')
    return int(row.shape[1])

def P1_read_agl_heights(base_dir: Path, n_var_levels: int) -> Tuple[np.ndarray, str]:
    """Read AGL heights following the existing MATLAB zz-hgt logic."""
    candidates = [(base_dir / 'zz.txt', base_dir / 'hgt.txt', 'zz_minus_hgt'), (base_dir / 'z_lidar_zz.txt', base_dir / 'z_lidar_hgt.txt', 'z_lidar_zz_minus_hgt')]
    for fz, fh, label in candidates:
        if not (fz.exists() and fh.exists()):
            continue
        zz = np.asarray(np.loadtxt(fz, dtype=float)).reshape(-1)
        hgt = np.asarray(np.loadtxt(fh, dtype=float)).reshape(-1)
        if hgt.size == 1:
            z = zz - float(hgt[0])
        elif hgt.size == zz.size:
            z = zz - hgt
        else:
            continue
        if z.size == n_var_levels:
            return (z.astype(float), label)
        if z.size == n_var_levels + 1:
            return ((0.5 * (z[:-1] + z[1:])).astype(float), label + '_to_mass')
    for name in ('z_lidar_z.txt', 'z_lidar_gmp.txt'):
        p = base_dir / name
        if p.exists():
            z = np.asarray(np.loadtxt(p, dtype=float)).reshape(-1)
            if z.size == n_var_levels:
                return (z.astype(float), name + '_direct')
            if z.size == n_var_levels + 1:
                return ((0.5 * (z[:-1] + z[1:])).astype(float), name + '_to_mass')
    raise FileNotFoundError(f'Cannot determine AGL model heights under {base_dir}; expected zz.txt + hgt.txt (or equivalent) matching {n_var_levels} variable levels.')

def P1_build_vertical_interpolation_plan(z_agl: np.ndarray, target_heights: Sequence[float]) -> Tuple[List[int], Dict[float, Tuple[int, int, float]]]:
    """Build linear interpolation weights without vertical extrapolation."""
    z = np.asarray(z_agl, dtype=float).reshape(-1)
    good = np.isfinite(z)
    original_indices = np.arange(z.size)[good]
    z = z[good]
    if z.size < 2:
        raise ValueError('At least two valid WRF height levels are required for interpolation.')
    order = np.argsort(z)
    z_sorted = z[order]
    idx_sorted = original_indices[order]
    z_unique, unique_pos = np.unique(z_sorted, return_index=True)
    idx_unique = idx_sorted[unique_pos]
    if z_unique.size < 2:
        raise ValueError('WRF AGL heights collapse to fewer than two unique levels.')

    plan: Dict[float, Tuple[int, int, float]] = {}
    needed: List[int] = []
    zmin = float(z_unique[0])
    zmax = float(z_unique[-1])

    for ht in map(float, target_heights):
        if ht < zmin or ht > zmax:
            plan[ht] = (-1, -1, np.nan)
            continue

        if np.isclose(ht, zmax):
            k0, k1 = z_unique.size - 2, z_unique.size - 1
        else:
            k1 = int(np.searchsorted(z_unique, ht, side='right'))
            k1 = min(max(k1, 1), z_unique.size - 1)
            k0 = k1 - 1

        z0, z1 = float(z_unique[k0]), float(z_unique[k1])
        i0, i1 = int(idx_unique[k0]), int(idx_unique[k1])
        alpha = 0.0 if z1 == z0 else (ht - z0) / (z1 - z0)
        plan[ht] = (i0, i1, float(alpha))
        needed.extend([i0, i1])

    return sorted(set(needed)), plan


def P1__load_time_column(path: Path) -> np.ndarray:
    return np.loadtxt(path, dtype=float, usecols=[0], ndmin=1)

def P1__load_selected_profile_columns(path: Path, i0: int, n_rows: int, level_indices: Sequence[int]) -> np.ndarray:
    usecols = [1 + int(i) for i in level_indices]
    arr = np.loadtxt(path, dtype=float, usecols=usecols, skiprows=int(i0), max_rows=int(n_rows), ndmin=2)
    return np.asarray(arr, dtype=float)

def P1__interpolate_selected_levels(data_selected: np.ndarray, selected_level_indices: Sequence[int], plan: Dict[float, Tuple[int, int, float]], target_heights: Sequence[float]) -> np.ndarray:
    pos = {int(idx): j for j, idx in enumerate(selected_level_indices)}
    out = np.full((data_selected.shape[0], len(target_heights)), np.nan, dtype=float)
    for j, ht in enumerate(map(float, target_heights)):
        i0, i1, a = plan[ht]
        if i0 < 0 or i1 < 0 or not np.isfinite(a):
            continue
        x0 = data_selected[:, pos[i0]]
        x1 = data_selected[:, pos[i1]]
        out[:, j] = x0 + a * (x1 - x0)
    return out


def P1__bin_mean_matrix(bin_idx: np.ndarray, values: np.ndarray, n_bins: int) -> np.ndarray:
    values = np.asarray(values, dtype=float)
    out = np.full((n_bins, values.shape[1]), np.nan, dtype=float)
    for j in range(values.shape[1]):
        v = values[:, j]
        ok = np.isfinite(v) & (bin_idx >= 0) & (bin_idx < n_bins)
        if not np.any(ok):
            continue
        sums = np.bincount(bin_idx[ok], weights=v[ok], minlength=n_bins).astype(float)
        cnts = np.bincount(bin_idx[ok], minlength=n_bins).astype(float)
        valid = cnts > 0
        out[valid, j] = sums[valid] / cnts[valid]
    return out

def P1__matlab_overlapping_block_mean_matrix(values: np.ndarray, step_rows: int, n_bins: int) -> np.ndarray:
    """MATLAB mean(ii:ii+step_rows), followed by ii=ii+step_rows."""
    values = np.asarray(values, dtype=float)
    out = np.full((int(n_bins), values.shape[1]), np.nan, dtype=float)
    step = int(step_rows)
    for j in range(int(n_bins)):
        i0 = j * step
        i1 = i0 + step + 1
        w = values[i0:i1, :]
        if w.shape[0] != step + 1:
            raise ValueError(f'MATLAB block {j} is incomplete: expected {step + 1} rows, got {w.shape[0]}')
        out[j, :] = np.nanmean(w, axis=0)
    return out

def P1__segment_base_dir(case_cfg: P1_CaseConfig, seg: P1_Segment) -> Path:
    return seg.base_dir_override if seg.base_dir_override is not None else case_cfg.base_dir

def P1_aggregate_model_segment(case_cfg: P1_CaseConfig, seg: P1_Segment, heights: Sequence[int]) -> pd.DataFrame:
    """Read one model segment using the CURRENT MATLAB row window, then map UTC -> UTC+8."""
    base_dir = P1__segment_base_dir(case_cfg, seg)
    u_path = P1_resolve_wrf_file(base_dir, 'UU')
    v_path = P1_resolve_wrf_file(base_dir, 'VV')
    if not (u_path.exists() and v_path.exists()):
        raise FileNotFoundError(f'Missing WRF U/V file under: {base_dir}')
    ncols_u = P1__first_data_row_ncols(u_path)
    ncols_v = P1__first_data_row_ncols(v_path)
    if ncols_u != ncols_v:
        raise ValueError(f'U/V column counts differ in {base_dir}: {ncols_u} vs {ncols_v}')
    n_levels = ncols_u - 1
    z_agl, z_source = P1_read_agl_heights(base_dir, n_levels)
    selected_levels, interp_plan = P1_build_vertical_interpolation_plan(z_agl, heights)
    t_all = P1__load_time_column(u_path)
    row0 = int(seg.row_start_1based) - 1
    row1_exclusive = int(seg.row_end_1based)
    if row0 < 0 or row1_exclusive <= row0:
        raise ValueError(f'Invalid MATLAB row range {seg.row_start_1based}:{seg.row_end_1based} for {case_cfg.site} {case_cfg.case}')
    if row1_exclusive > len(t_all):
        raise ValueError(f'MATLAB row range {seg.row_start_1based}:{seg.row_end_1based} exceeds {u_path.name} length {len(t_all)} for {case_cfg.site} {case_cfg.case}')
    t = np.asarray(t_all[row0:row1_exclusive], dtype=float)
    n_rows = len(t)
    u_sel = P1__load_selected_profile_columns(u_path, row0, n_rows, selected_levels)
    v_sel = P1__load_selected_profile_columns(v_path, row0, n_rows, selected_levels)
    if len(u_sel) != n_rows or len(v_sel) != n_rows:
        raise ValueError(f'U/V row count mismatch for MATLAB selection {seg.row_start_1based}:{seg.row_end_1based} in {base_dir}')
    u_tgt = P1__interpolate_selected_levels(u_sel, selected_levels, interp_plan, heights)
    v_tgt = P1__interpolate_selected_levels(v_sel, selected_levels, interp_plan, heights)
    speed_tgt = np.sqrt(u_tgt ** 2 + v_tgt ** 2)
    step = int(seg.block_step_rows)
    n_bins = n_rows // step
    if n_bins < 1:
        raise ValueError(f'No complete MATLAB 10-min blocks for {case_cfg.site} {case_cfg.case}')
    last_required = (n_bins - 1) * step + step
    if last_required >= n_rows:
        raise ValueError(f'Last MATLAB averaging block would exceed selected rows for {case_cfg.site} {case_cfg.case}: N={n_rows}, step={step}, n_bins={n_bins}')
    speed_mean = P1__matlab_overlapping_block_mean_matrix(speed_tgt, step, n_bins)
    u_mean = P1__matlab_overlapping_block_mean_matrix(u_tgt, step, n_bins)
    v_mean = P1__matlab_overlapping_block_mean_matrix(v_tgt, step, n_bins)
    wd_mean = (270.0 - np.degrees(np.arctan2(v_mean, u_mean))) % 360.0
    raw_label_h = t[np.arange(n_bins, dtype=int) * step]
    local_hour = raw_label_h - float(seg.matlab_time_shift_h) + float(seg.matlab_time_add_h)
    time = pd.DatetimeIndex(seg.local_day + pd.to_timedelta(local_hour, unit='h'), name='time').round(f'{int(P1_COMPARISON_CADENCE_MIN)}min')
    if time.has_duplicates:
        raise ValueError(f'Duplicate mapped UTC+8 timestamps for {case_cfg.site} {case_cfg.case} from {seg.source_matlab}')
    out = pd.DataFrame(index=time)
    for j, h in enumerate(heights):
        out[f'{case_cfg.case}_WS_{h}'] = speed_mean[:, j]
        out[f'{case_cfg.case}_WD_{h}'] = wd_mean[:, j]
    out.attrs['height_source'] = z_source
    out.attrs['n_model_levels'] = n_levels
    out.attrs['selected_model_levels'] = ','.join(map(str, selected_levels))
    out.attrs['matlab_source'] = seg.source_matlab
    out.attrs['matlab_row_start_1based'] = seg.row_start_1based
    out.attrs['matlab_row_end_1based'] = seg.row_end_1based
    out.attrs['matlab_block_step_rows'] = seg.block_step_rows
    out.attrs['mapped_time_basis'] = 'WRF UTC-based model clock -> MATLAB local-hour expression -> UTC+8'
    return out

def P1_read_case(case_cfg: P1_CaseConfig, heights: Sequence[int]) -> pd.DataFrame:
    frames = [P1_aggregate_model_segment(case_cfg, seg, heights) for seg in case_cfg.segments]
    out = pd.concat(frames).sort_index()
    out = out[~out.index.duplicated(keep='first')]
    return out

def P1_read_raw_model_segment(case_cfg: P1_CaseConfig, seg: P1_Segment, heights: Sequence[int], start_local: Optional[pd.Timestamp]=None, end_local: Optional[pd.Timestamp]=None, output_prefix: Optional[str]=None) -> pd.DataFrame:
    """Read native-resolution U/V without any 10-min averaging.

    This function is intentionally separate from aggregate_model_segment().
    It uses the same MATLAB row windows, height interpolation, and absolute UTC+8
    clock mapping, but every original WRF time sample is retained.
    """
    base_dir = P1__segment_base_dir(case_cfg, seg)
    u_path = P1_resolve_wrf_file(base_dir, 'UU')
    v_path = P1_resolve_wrf_file(base_dir, 'VV')
    if not (u_path.exists() and v_path.exists()):
        raise FileNotFoundError(f'Missing raw WRF U/V file(s): UU={u_path} (exists={u_path.exists()}), VV={v_path} (exists={v_path.exists()})')
    ncols_u = P1__first_data_row_ncols(u_path)
    ncols_v = P1__first_data_row_ncols(v_path)
    if ncols_u != ncols_v:
        raise ValueError(f'U/V column counts differ in {base_dir}: {ncols_u} vs {ncols_v}')
    n_levels = ncols_u - 1
    z_agl, z_source = P1_read_agl_heights(base_dir, n_levels)
    selected_levels, interp_plan = P1_build_vertical_interpolation_plan(z_agl, heights)
    t_all = P1__load_time_column(u_path)
    row0 = int(seg.row_start_1based) - 1
    row1_exclusive = int(seg.row_end_1based)
    if row0 < 0 or row1_exclusive <= row0 or row1_exclusive > len(t_all):
        raise ValueError(f'Invalid raw row window {seg.row_start_1based}:{seg.row_end_1based} for {case_cfg.site} {case_cfg.case}; file length={len(t_all)}')
    t_sel = np.asarray(t_all[row0:row1_exclusive], dtype=float)
    local_hour = t_sel - float(seg.matlab_time_shift_h) + float(seg.matlab_time_add_h)
    time_all = pd.DatetimeIndex(seg.local_day + pd.to_timedelta(local_hour, unit='h'), name='time').round('100ms')
    mask = np.ones(len(time_all), dtype=bool)
    if start_local is not None:
        mask &= time_all >= pd.Timestamp(start_local)
    if end_local is not None:
        mask &= time_all < pd.Timestamp(end_local)
    pos = np.flatnonzero(mask)
    if pos.size == 0:
        return pd.DataFrame(index=pd.DatetimeIndex([], name='time'))
    p0, p1 = (int(pos[0]), int(pos[-1]) + 1)
    n_rows = p1 - p0
    u_sel = P1__load_selected_profile_columns(u_path, row0 + p0, n_rows, selected_levels)
    v_sel = P1__load_selected_profile_columns(v_path, row0 + p0, n_rows, selected_levels)
    keep = mask[p0:p1]
    u_tgt = P1__interpolate_selected_levels(u_sel, selected_levels, interp_plan, heights)[keep]
    v_tgt = P1__interpolate_selected_levels(v_sel, selected_levels, interp_plan, heights)[keep]
    time = time_all[p0:p1][keep]
    prefix = output_prefix or case_cfg.case
    out = pd.DataFrame(index=time)
    for j, h in enumerate(heights):
        u = u_tgt[:, j]
        v = v_tgt[:, j]
        out[f'{prefix}_U_{h}'] = u
        out[f'{prefix}_V_{h}'] = v
        out[f'{prefix}_WS_{h}'] = np.sqrt(u ** 2 + v ** 2)
        out[f'{prefix}_WD_{h}'] = (270.0 - np.degrees(np.arctan2(v, u))) % 360.0
    out = out[~out.index.duplicated(keep='first')].sort_index()
    out.attrs['native_cadence_seconds'] = np.nan if len(out) < 2 else float(np.nanmedian(np.diff(out.index.view('i8'))) / 1000000000.0)
    out.attrs['height_source'] = z_source
    out.attrs['source_matlab'] = seg.source_matlab
    out.attrs['base_dir'] = str(base_dir)
    return out

def P1__segment_nominal_local_bounds(seg: P1_Segment) -> Tuple[pd.Timestamp, pd.Timestamp]:
    """Infer configured native-time support without opening the raw file.

    Every block_step_rows rows correspond to 10 min in the MATLAB averaging loop.
    This is used only to avoid opening an irrelevant daily segment when a selected
    short window lies completely outside that segment.
    """
    n_rows = int(seg.row_end_1based) - int(seg.row_start_1based) + 1
    dt_seconds = 600.0 / float(seg.block_step_rows)
    start = pd.Timestamp(seg.local_day) + pd.to_timedelta(float(seg.matlab_time_add_h), unit='h')
    end_exclusive = start + pd.to_timedelta(max(n_rows, 1) * dt_seconds, unit='s')
    return (start, end_exclusive)

def P1_read_raw_case(case_cfg: P1_CaseConfig, heights: Sequence[int], start_local: Optional[pd.Timestamp]=None, end_local: Optional[pd.Timestamp]=None, output_prefix: Optional[str]=None) -> pd.DataFrame:
    """Read raw segments robustly.

    Important:
    - A selected short window only opens segments whose configured native support
      overlaps that window.
    - If one historical daily segment is unavailable, the other available segment
      is still retained instead of aborting the entire raw diagnostic.
    """
    frames = []
    errors = []
    for seg in case_cfg.segments:
        if start_local is not None or end_local is not None:
            seg_start, seg_end = P1__segment_nominal_local_bounds(seg)
            req_start = pd.Timestamp.min if start_local is None else pd.Timestamp(start_local)
            req_end = pd.Timestamp.max if end_local is None else pd.Timestamp(end_local)
            if seg_end <= req_start or seg_start >= req_end:
                continue
        try:
            d = P1_read_raw_model_segment(case_cfg, seg, heights, start_local=start_local, end_local=end_local, output_prefix=output_prefix)
            if not d.empty:
                frames.append(d)
        except FileNotFoundError as exc:
            errors.append(f'{seg.source_matlab}: {exc}')
            continue
    if not frames:
        if errors:
            raise FileNotFoundError(f'No usable raw segment for {case_cfg.site} {case_cfg.case}. ' + ' | '.join(errors))
        return pd.DataFrame(index=pd.DatetimeIndex([], name='time'))
    if errors:
        warnings.warn(f'{case_cfg.site} {case_cfg.case}: some raw daily segment(s) were unavailable; continuing with available segment(s). ' + ' | '.join(errors))
    out = pd.concat(frames).sort_index()
    out = out[~out.index.duplicated(keep='first')]
    return out

def P1_build_site1_wrf_da_1h_config() -> P1_CaseConfig:
    return P1_CaseConfig(site='Site 1', case='WRF-DA-1h', base_dir=P1_YUSHE_WRF_DA_1H_DAY1_DIR, segments=P1_YUSHE_WRF_DA_1H_SEGMENTS)

def P1_read_mile_observations_raw_window(start_local: pd.Timestamp, end_local: pd.Timestamp, height: int) -> pd.DataFrame:
    """Read the original 1 Hz Site-2 LiDAR samples for Fig. 7 only."""
    cols = [P1_MILE_TIME_COLUMNS['hour'], P1_MILE_TIME_COLUMNS['minute'], P1_MILE_TIME_COLUMNS['second'], P1_MILE_OBS_COLUMNS[height]['ws'], P1_MILE_OBS_COLUMNS[height]['wd']]
    df = P1_read_excel_columns(P1_MILE_OBS_XLSX, P1_MILE_OBS_SHEET, cols, 13, 86411)
    hh = P1_clean_numeric(df[P1_MILE_TIME_COLUMNS['hour']])
    mm = P1_clean_numeric(df[P1_MILE_TIME_COLUMNS['minute']])
    ss = P1_clean_numeric(df[P1_MILE_TIME_COLUMNS['second']])
    valid = hh.between(0, 23) & mm.between(0, 59) & ss.between(0, 59)
    t = pd.Timestamp('2023-09-17') + pd.to_timedelta(hh.where(valid), unit='h') + pd.to_timedelta(mm.where(valid), unit='m') + pd.to_timedelta(ss.where(valid), unit='s')
    out = pd.DataFrame(index=pd.DatetimeIndex(t, name='time').round('1s'))
    out[f'OBS_WS_{height}'] = P1_clean_ws(df[P1_MILE_OBS_COLUMNS[height]['ws']]).to_numpy()
    out[f'OBS_WD_{height}'] = P1_clean_wd(df[P1_MILE_OBS_COLUMNS[height]['wd']]).to_numpy()
    out = out[~out.index.isna()]
    out = out[(out.index >= pd.Timestamp(start_local)) & (out.index < pd.Timestamp(end_local))]
    out = out[~out.index.duplicated(keep='first')].sort_index()
    return out

def P1_validate_da_absolute_clock(case_cfg: P1_CaseConfig, data: pd.DataFrame) -> None:
    """Fail loudly if a DA case does not start at the UTC+8 time implied by its namelist."""
    if case_cfg.case not in ('WRF-DA', 'SRTM-WRF-DA') or data.empty:
        return
    expected = P1_DA_NAMELIST_START_LOCAL_UTC8[case_cfg.site]
    actual = pd.Timestamp(data.index.min())
    delta_min = abs((actual - expected).total_seconds()) / 60.0
    if delta_min > P1_COMPARISON_CADENCE_MIN + 1e-06:
        raise ValueError(f'{case_cfg.site} {case_cfg.case}: absolute UTC+8 start {actual} conflicts with namelist start {expected} (difference {delta_min:.1f} min). Check MATLAB row/time mapping.')

def P1_build_case_configs() -> List[P1_CaseConfig]:
    cfgs: List[P1_CaseConfig] = []
    for case in P1_CASE_ORDER:
        cfgs.append(P1_CaseConfig('Site 1', case, P1_YUSHE_CASE_DIRS[case], P1_YUSHE_SEGMENTS[case]))
    for case in P1_CASE_ORDER:
        cfgs.append(P1_CaseConfig('Site 2', case, P1_MILE_CASE_DIRS[case], P1_MILE_SEGMENTS[case]))
    return cfgs

def P1_enforce_common_time_support(site: str, obs: pd.DataFrame, models: Dict[str, pd.DataFrame], height: int, variable: str) -> pd.DataFrame:
    """Return the EXACT common UTC+8 timestamps used for quantitative comparison.

    No nearest-neighbor/asof matching is allowed here. After the MATLAB-based reading
    and UTC->UTC+8 mapping, OBS and all four cases must share the same timestamp.
    Empty results always retain an empty DatetimeIndex so downstream timestamp
    comparisons cannot fail merely because one case/path is unavailable.
    """

    def _empty_common() -> pd.DataFrame:
        return pd.DataFrame(index=pd.DatetimeIndex([], name='Timestamp_local_UTC8'))
    missing = [case for case in P1_CASE_ORDER if case not in models]
    if missing:
        warnings.warn(f'{site} {variable} {height} m: four-case comparison requires all cases; missing {missing}')
        return _empty_common()
    obs_col = f'OBS_{variable}_{height}'
    if obs_col not in obs.columns:
        return _empty_common()
    base = obs[[obs_col]].rename(columns={obs_col: 'OBS'}).copy().sort_index()
    base = P1_clip_to_evaluation_window(base, site)
    for case in P1_CASE_ORDER:
        col = f'{case}_{variable}_{height}'
        if col not in models[case].columns:
            return _empty_common()
        m = models[case][[col]].rename(columns={col: case}).dropna().sort_index()
        base = base.join(m, how='inner')
    return base.dropna(axis=0, how='any').sort_index()

def P1_ws_metrics(obs: np.ndarray, sim: np.ndarray) -> Dict[str, float]:
    obs = np.asarray(obs, dtype=float)
    sim = np.asarray(sim, dtype=float)
    mask = np.isfinite(obs) & np.isfinite(sim)
    obs, sim = (obs[mask], sim[mask])
    if obs.size == 0:
        return dict(N=0, MAE=np.nan, RMSE=np.nan, MBE=np.nan, r=np.nan)
    e = sim - obs
    r = np.corrcoef(obs, sim)[0, 1] if obs.size >= 3 and np.std(obs) > 0 and (np.std(sim) > 0) else np.nan
    return {'N': int(obs.size), 'MAE': float(np.mean(np.abs(e))), 'RMSE': float(np.sqrt(np.mean(e ** 2))), 'MBE': float(np.mean(e)), 'r': float(r) if np.isfinite(r) else np.nan}

def P1_wd_metrics(obs: np.ndarray, sim: np.ndarray) -> Dict[str, float]:
    obs = np.asarray(obs, dtype=float)
    sim = np.asarray(sim, dtype=float)
    mask = np.isfinite(obs) & np.isfinite(sim)
    obs, sim = (obs[mask], sim[mask])
    if obs.size == 0:
        return dict(N=0, cMAE=np.nan, cRMSE=np.nan, cMBE=np.nan, circular_r=np.nan)
    e = P1_angular_difference_deg(sim, obs)
    return {'N': int(obs.size), 'cMAE': float(np.mean(np.abs(e))), 'cRMSE': float(np.sqrt(np.mean(e ** 2))), 'cMBE': float(np.mean(e)), 'circular_r': P1_circular_corr_deg(obs, sim)}

def P1_compute_metrics(site: str, obs: pd.DataFrame, models: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for h in P1_SITE_HEIGHTS[site]:
        ws = P1_enforce_common_time_support(site, obs, models, h, 'WS')
        wd = P1_enforce_common_time_support(site, obs, models, h, 'WD')
        for case in P1_CASE_ORDER:
            if case not in ws.columns or case not in wd.columns:
                continue
            wm = P1_ws_metrics(ws['OBS'].to_numpy(), ws[case].to_numpy())
            dm = P1_wd_metrics(wd['OBS'].to_numpy(), wd[case].to_numpy())
            rows.append({'site': site, 'height_m': h, 'case': case, 'evaluation_start_local_UTC8': P1_EVALUATION_WINDOWS[site][0], 'evaluation_end_exclusive_local_UTC8': P1_EVALUATION_WINDOWS[site][1], 'WS_N_common': wm['N'], 'WS_MAE_mps': wm['MAE'], 'WS_RMSE_mps': wm['RMSE'], 'WS_MBE_mps': wm['MBE'], 'WS_Pearson_r': wm['r'], 'WD_N_common': dm['N'], 'WD_cMAE_deg': dm['cMAE'], 'WD_cRMSE_deg': dm['cRMSE'], 'WD_cMBE_deg': dm['cMBE'], 'WD_circular_r': dm['circular_r']})
    return pd.DataFrame(rows)

def P1__fisher_mean_r(values: pd.Series) -> float:
    x = pd.to_numeric(values, errors='coerce').to_numpy(float)
    x = x[np.isfinite(x)]
    if x.size == 0:
        return np.nan
    x = np.clip(x, -0.999999, 0.999999)
    return float(np.tanh(np.mean(np.arctanh(x))))

def P1_compute_all_height_summary(metrics: pd.DataFrame) -> pd.DataFrame:
    """Equal-weight summary across height-specific full-period metrics."""
    rows = []
    if metrics.empty:
        return pd.DataFrame()
    metric_cols = ['WS_MAE_mps', 'WS_RMSE_mps', 'WS_MBE_mps', 'WD_cMAE_deg', 'WD_cRMSE_deg', 'WD_cMBE_deg']
    for (site, case), g in metrics.groupby(['site', 'case'], sort=False):
        row = {'site': site, 'case': case, 'n_heights': int(g['height_m'].nunique())}
        for col in metric_cols:
            v = pd.to_numeric(g[col], errors='coerce')
            row[f'{col}_mean_across_heights'] = v.mean()
            row[f'{col}_sd_across_heights'] = v.std(ddof=0)
            row[f'{col}_min_across_heights'] = v.min()
            row[f'{col}_max_across_heights'] = v.max()
        row['WS_Pearson_r_Fisher_mean'] = P1__fisher_mean_r(g['WS_Pearson_r'])
        row['WD_circular_r_Fisher_mean'] = P1__fisher_mean_r(g['WD_circular_r'])
        rows.append(row)
    return pd.DataFrame(rows)

def P1_compute_pooled_all_height_metrics(site: str, obs: pd.DataFrame, models: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Additional pooled height x time diagnostic; main Fig. 5 uses equal-height weighting instead."""
    rows = []
    for case in P1_CASE_ORDER:
        ws_obs, ws_sim, wd_obs, wd_sim = ([], [], [], [])
        for h in P1_SITE_HEIGHTS[site]:
            ws = P1_enforce_common_time_support(site, obs, models, h, 'WS')
            wd = P1_enforce_common_time_support(site, obs, models, h, 'WD')
            if case in ws.columns:
                ws_obs.append(ws['OBS'].to_numpy())
                ws_sim.append(ws[case].to_numpy())
            if case in wd.columns:
                wd_obs.append(wd['OBS'].to_numpy())
                wd_sim.append(wd[case].to_numpy())
        if not ws_obs or not wd_obs:
            continue
        wm = P1_ws_metrics(np.concatenate(ws_obs), np.concatenate(ws_sim))
        dm = P1_wd_metrics(np.concatenate(wd_obs), np.concatenate(wd_sim))
        rows.append({'site': site, 'case': case, 'WS_N_pooled': wm['N'], 'WS_MAE_pooled_mps': wm['MAE'], 'WS_RMSE_pooled_mps': wm['RMSE'], 'WS_MBE_pooled_mps': wm['MBE'], 'WS_r_pooled': wm['r'], 'WD_N_pooled': dm['N'], 'WD_cMAE_pooled_deg': dm['cMAE'], 'WD_cRMSE_pooled_deg': dm['cRMSE'], 'WD_cMBE_pooled_deg': dm['cMBE'], 'WD_circular_r_pooled': dm['circular_r']})
    return pd.DataFrame(rows)

def P1_reduction_pct(reference: float, improved: float) -> float:
    if not np.isfinite(reference) or not np.isfinite(improved) or reference == 0:
        return np.nan
    return 100.0 * (reference - improved) / reference

def P1_compute_da_improvements(metrics: pd.DataFrame) -> pd.DataFrame:
    rows = []
    pairs = [('WRF', 'WRF-DA'), ('SRTM-WRF', 'SRTM-WRF-DA')]
    if metrics.empty:
        return pd.DataFrame()
    for (site, h), g0 in metrics.groupby(['site', 'height_m']):
        g = g0.set_index('case')
        for ref, da in pairs:
            if ref not in g.index or da not in g.index:
                continue
            r, d = (g.loc[ref], g.loc[da])
            rows.append({'site': site, 'height_m': h, 'comparison': f'{ref} -> {da}', 'WS_MAE_reduction_pct': P1_reduction_pct(r['WS_MAE_mps'], d['WS_MAE_mps']), 'WS_RMSE_reduction_pct': P1_reduction_pct(r['WS_RMSE_mps'], d['WS_RMSE_mps']), 'WS_r_change': float(d['WS_Pearson_r'] - r['WS_Pearson_r']), 'WD_cMAE_reduction_pct': P1_reduction_pct(r['WD_cMAE_deg'], d['WD_cMAE_deg']), 'WD_cRMSE_reduction_pct': P1_reduction_pct(r['WD_cRMSE_deg'], d['WD_cRMSE_deg']), 'WD_circular_r_change': float(d['WD_circular_r'] - r['WD_circular_r']), 'clean_DA_only_contrast': not (site == 'Site 1' and ref == 'SRTM-WRF')})
    return pd.DataFrame(rows)

def P1_compute_da_improvement_summary(improve: pd.DataFrame) -> pd.DataFrame:
    if improve.empty:
        return pd.DataFrame()
    rows = []
    cols = [c for c in improve.columns if c.endswith('_reduction_pct') or c.endswith('_change')]
    for (site, comparison), g in improve.groupby(['site', 'comparison'], sort=False):
        row = {'site': site, 'comparison': comparison, 'n_heights': int(g['height_m'].nunique())}
        for col in cols:
            v = pd.to_numeric(g[col], errors='coerce')
            row[f'{col}_mean_across_heights'] = v.mean()
            row[f'{col}_sd_across_heights'] = v.std(ddof=0)
            row[f'{col}_min_across_heights'] = v.min()
            row[f'{col}_max_across_heights'] = v.max()
        row['clean_DA_only_contrast'] = bool(g['clean_DA_only_contrast'].all())
        rows.append(row)
    return pd.DataFrame(rows)

def P1_build_common_support_summary(obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]]) -> pd.DataFrame:
    """Audit exact OBS + four-case timestamps used for every site/height/variable."""
    rows = []
    for site in ('Site 1', 'Site 2'):
        obs = obs_by_site.get(site, pd.DataFrame())
        models = models_by_site.get(site, {})
        if obs.empty:
            continue
        eval_start, eval_end = P1_EVALUATION_WINDOWS[site]
        expected_n = int(round((eval_end - eval_start).total_seconds() / 600.0))
        for h in P1_SITE_HEIGHTS[site]:
            for var in ('WS', 'WD'):
                d = P1_enforce_common_time_support(site, obs, models, h, var)
                rows.append({'site': site, 'height_m': h, 'variable': var, 'evaluation_start_local_UTC8': eval_start, 'evaluation_end_exclusive_local_UTC8': eval_end, 'expected_10min_samples_full_window': expected_n, 'n_common_four_case_samples': int(len(d)), 'common_start_local_UTC8': pd.NaT if d.empty else d.index.min(), 'common_end_local_UTC8': pd.NaT if d.empty else d.index.max(), 'coverage_pct_of_nominal_10min_window': 100.0 * len(d) / expected_n if expected_n else np.nan, 'median_cadence_min': np.nan if d.empty else P1__infer_cadence_minutes(d.index)})
    return pd.DataFrame(rows)

def P1_build_source_time_completeness_audit(obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]]) -> pd.DataFrame:
    """Audit 10-min timestamp completeness for OBS and every WRF case.

    Two notions are deliberately separated:
      1) *internal gaps within a source's own first-to-last support*;
      2) *coverage relative to the nominal full evaluation window*.

    The second quantity is NOT automatically a data-loss flag because some DA
    experiments intentionally start later or end earlier.  The first quantity is
    the clean test for unexpected missing 10-min records inside the available run.
    """
    rows = []
    for site in ('Site 1', 'Site 2'):
        sources = {'OBS': obs_by_site.get(site, pd.DataFrame())}
        sources.update(models_by_site.get(site, {}))
        eval_start, eval_end = P1_EVALUATION_WINDOWS[site]
        full_grid = pd.date_range(eval_start, eval_end - pd.Timedelta(minutes=10), freq='10min')
        for source, d in sources.items():
            if d is None or d.empty:
                rows.append({'site': site, 'source': source, 'n_rows': 0, 'start_local_UTC8': pd.NaT, 'end_local_UTC8': pd.NaT, 'median_cadence_min': np.nan, 'n_expected_within_own_support': 0, 'n_internal_missing_10min_timestamps': np.nan, 'internal_missing_timestamps': '', 'n_nominal_full_window': len(full_grid), 'n_present_on_full_nominal_grid': 0, 'n_not_covered_vs_full_window': len(full_grid)})
                continue
            idx = pd.DatetimeIndex(d.index).sort_values().unique()
            start = pd.Timestamp(idx.min())
            end = pd.Timestamp(idx.max())
            own_grid = pd.date_range(start, end, freq='10min')
            missing_internal = own_grid.difference(idx)
            present_full = full_grid.intersection(idx)
            not_covered = full_grid.difference(idx)
            rows.append({'site': site, 'source': source, 'n_rows': int(len(idx)), 'start_local_UTC8': start, 'end_local_UTC8': end, 'median_cadence_min': P1__infer_cadence_minutes(idx) if len(idx) > 1 else np.nan, 'n_expected_within_own_support': int(len(own_grid)), 'n_internal_missing_10min_timestamps': int(len(missing_internal)), 'internal_missing_timestamps': ';'.join((str(x) for x in missing_internal)), 'n_nominal_full_window': int(len(full_grid)), 'n_present_on_full_nominal_grid': int(len(present_full)), 'n_not_covered_vs_full_window': int(len(not_covered))})
    return pd.DataFrame(rows)

def P1_build_finite_value_completeness_audit(obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]]) -> pd.DataFrame:
    """Count finite WS/WD values at every LiDAR height for both sites and all sources."""
    rows = []
    for site in ('Site 1', 'Site 2'):
        source_map = {'OBS': obs_by_site.get(site, pd.DataFrame())}
        source_map.update(models_by_site.get(site, {}))
        for source, d in source_map.items():
            if d is None or d.empty:
                continue
            n_rows = int(len(d))
            for h in P1_SITE_HEIGHTS[site]:
                for var in ('WS', 'WD'):
                    col = f'OBS_{var}_{h}' if source == 'OBS' else f'{source}_{var}_{h}'
                    if col not in d.columns:
                        rows.append({'site': site, 'source': source, 'height_m': int(h), 'variable': var, 'column_present': False, 'n_source_rows': n_rows, 'n_finite': 0, 'n_missing_or_nonfinite': n_rows, 'finite_pct': 0.0, 'first_finite_time': pd.NaT, 'last_finite_time': pd.NaT})
                        continue
                    s = pd.to_numeric(d[col], errors='coerce')
                    finite = np.isfinite(s.to_numpy(dtype=float))
                    q = s.iloc[np.flatnonzero(finite)] if np.any(finite) else pd.Series(dtype=float)
                    rows.append({'site': site, 'source': source, 'height_m': int(h), 'variable': var, 'column_present': True, 'n_source_rows': n_rows, 'n_finite': int(np.sum(finite)), 'n_missing_or_nonfinite': int(n_rows - np.sum(finite)), 'finite_pct': float(100.0 * np.sum(finite) / n_rows) if n_rows else np.nan, 'first_finite_time': d.index[np.flatnonzero(finite)[0]] if np.any(finite) else pd.NaT, 'last_finite_time': d.index[np.flatnonzero(finite)[-1]] if np.any(finite) else pd.NaT})
    return pd.DataFrame(rows)

def P1_build_exact_common_completeness_audit(obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Audit the exact OBS + four-case common support actually used in metrics.

    For every height and variable, the expected grid is defined only over the
    *mutual first-to-last finite support* of OBS and all four cases.  Missing
    points inside that overlap are therefore genuine holes/time-matching losses,
    not intentional leading/trailing run truncation.

    Returns
    -------
    by_height : one row per site/height/variable
    by_hour   : one row per site/height/variable/calendar-hour
    """
    detail_rows = []
    hourly_rows = []
    for site in ('Site 1', 'Site 2'):
        obs = obs_by_site.get(site, pd.DataFrame())
        models = models_by_site.get(site, {})
        if obs.empty or any((case not in models or models[case].empty for case in P1_CASE_ORDER)):
            continue
        for h in P1_SITE_HEIGHTS[site]:
            for var in ('WS', 'WD'):
                series_map = {}
                ocol = f'OBS_{var}_{h}'
                if ocol not in obs.columns:
                    continue
                series_map['OBS'] = obs[ocol].dropna()
                ok = True
                for case in P1_CASE_ORDER:
                    col = f'{case}_{var}_{h}'
                    if col not in models[case].columns:
                        ok = False
                        break
                    series_map[case] = models[case][col].dropna()
                if not ok or any((s.empty for s in series_map.values())):
                    continue
                overlap_start = max((pd.Timestamp(s.index.min()) for s in series_map.values()))
                overlap_end = min((pd.Timestamp(s.index.max()) for s in series_map.values()))
                if overlap_end < overlap_start:
                    continue
                expected = pd.date_range(overlap_start, overlap_end, freq='10min')
                common_idx = expected
                for s in series_map.values():
                    common_idx = common_idx.intersection(pd.DatetimeIndex(s.index))
                common_idx = pd.DatetimeIndex(common_idx).sort_values()
                missing = expected.difference(common_idx)
                detail_rows.append({'site': site, 'height_m': int(h), 'variable': var, 'overlap_start_local_UTC8': overlap_start, 'overlap_end_local_UTC8': overlap_end, 'n_expected_10min_in_mutual_overlap': int(len(expected)), 'n_exact_common_OBS_plus_4cases': int(len(common_idx)), 'n_missing_inside_mutual_overlap': int(len(missing)), 'common_coverage_pct': 100.0 * len(common_idx) / len(expected) if len(expected) else np.nan, 'missing_timestamps_inside_overlap': ';'.join((str(x) for x in missing))})
                hour_starts = pd.date_range(overlap_start.floor('h'), overlap_end.floor('h'), freq='1h')
                common_set = set(common_idx)
                for hs in hour_starts:
                    he = hs + pd.Timedelta(hours=1)
                    exp_h = expected[(expected >= hs) & (expected < he)]
                    got_h = [t for t in exp_h if t in common_set]
                    miss_h = [t for t in exp_h if t not in common_set]
                    hourly_rows.append({'site': site, 'height_m': int(h), 'variable': var, 'hour_start_local_UTC8': hs, 'n_expected_10min_in_hour_within_overlap': int(len(exp_h)), 'n_exact_common_10min_in_hour': int(len(got_h)), 'n_missing_10min_in_hour': int(len(miss_h)), 'missing_timestamps': ';'.join((str(x) for x in miss_h))})
    return (pd.DataFrame(detail_rows), pd.DataFrame(hourly_rows))

def P1_print_site_data_completeness_summary(source_time: pd.DataFrame, finite_values: pd.DataFrame, common_detail: pd.DataFrame) -> None:
    """Print a concise completeness summary for Site 1 and Site 2."""
    print('\nDATA COMPLETENESS AUDIT (10-min processed data):')
    for site in ('Site 1', 'Site 2'):
        print(f'  [{site}]')
        st = source_time[source_time['site'] == site] if not source_time.empty else pd.DataFrame()
        for _, r in st.iterrows():
            print(f"    {r['source']}: N={int(r['n_rows'])}, support={r['start_local_UTC8']} .. {r['end_local_UTC8']}, internal_missing_10min={(int(r['n_internal_missing_10min_timestamps']) if np.isfinite(r['n_internal_missing_10min_timestamps']) else 'NA')}")
        fv = finite_values[finite_values['site'] == site] if not finite_values.empty else pd.DataFrame()
        if not fv.empty:
            bad = fv[(fv['column_present'] == False) | (fv['n_missing_or_nonfinite'] > 0)]
            if bad.empty:
                print('    finite-value audit: ALL requested WS/WD heights are 100% finite within each source support')
            else:
                print(f'    finite-value audit: {len(bad)} source-height-variable entries contain missing/nonfinite values')
        cd = common_detail[common_detail['site'] == site] if not common_detail.empty else pd.DataFrame()
        if not cd.empty:
            print(f"    exact OBS+4-case mutual-overlap common N: min={int(cd['n_exact_common_OBS_plus_4cases'].min())}, max={int(cd['n_exact_common_OBS_plus_4cases'].max())}; missing-inside-overlap min={int(cd['n_missing_inside_mutual_overlap'].min())}, max={int(cd['n_missing_inside_mutual_overlap'].max())}")

def P1_compute_rolling_errors(site: str, obs: pd.DataFrame, models: Dict[str, pd.DataFrame], height: int, window: str='1h') -> pd.DataFrame:
    pieces = []
    for var in ('WS', 'WD'):
        common = P1_enforce_common_time_support(site, obs, models, height, var)
        if common.empty:
            continue
        cadence = P1__infer_cadence_minutes(common.index)
        minp = max(2, int(round(pd.Timedelta(window).total_seconds() / 60.0 / cadence))) if np.isfinite(cadence) and cadence > 0 else 6
        for case in P1_CASE_ORDER:
            if var == 'WS':
                err = common[case] - common['OBS']
            else:
                err = pd.Series(P1_angular_difference_deg(common[case].to_numpy(), common['OBS'].to_numpy()), index=common.index)
            mae = err.abs().rolling(window=window, min_periods=minp).mean().rename(f'{case}_{var}_rolling_{window}_MAE')
            rmse = np.sqrt((err ** 2).rolling(window=window, min_periods=minp).mean()).rename(f'{case}_{var}_rolling_{window}_RMSE')
            pieces.extend([mae, rmse])
    return pd.concat(pieces, axis=1).sort_index() if pieces else pd.DataFrame()

def P1_compute_rolling_pair_reduction(rolling: pd.DataFrame, metric: str='RMSE', window: str='1h', percent: bool=True) -> pd.DataFrame:
    if rolling.empty:
        return pd.DataFrame()
    out = pd.DataFrame(index=rolling.index)
    for var in ('WS', 'WD'):
        for ref, da in (('WRF', 'WRF-DA'), ('SRTM-WRF', 'SRTM-WRF-DA')):
            a = f'{ref}_{var}_rolling_{window}_{metric}'
            b = f'{da}_{var}_rolling_{window}_{metric}'
            if a not in rolling.columns or b not in rolling.columns:
                continue
            if percent:
                denom = rolling[a].replace(0, np.nan)
                out[f'{ref}_to_{da}_{var}_{metric}_reduction_pct'] = 100.0 * (rolling[a] - rolling[b]) / denom
            else:
                out[f'{ref}_to_{da}_{var}_{metric}_reduction'] = rolling[a] - rolling[b]
    return out

def P1__first_sustained_true(mask: pd.Series, sustain_h: float) -> Optional[pd.Timestamp]:
    mask = mask.dropna().astype(bool)
    if mask.empty:
        return None
    cadence = P1__infer_cadence_minutes(mask.index)
    if not np.isfinite(cadence) or cadence <= 0:
        return None
    n_need = max(1, int(math.ceil(sustain_h * 60.0 / cadence)))
    v = mask.to_numpy(bool)
    for i in range(len(v) - n_need + 1):
        if v[i:i + n_need].all():
            return pd.Timestamp(mask.index[i])
    return None

def P1_estimate_adjustment_times(site: str, rolling: pd.DataFrame) -> pd.DataFrame:
    """Empirical sustained-error-reduction time referenced to the first assimilated LiDAR observation."""
    red = P1_compute_rolling_pair_reduction(rolling, metric='RMSE', window=P1_ADJUSTMENT_ROLLING_WINDOW, percent=True)
    if red.empty:
        return pd.DataFrame()
    reference = P1_FIRST_ASSIMILATED_OBS_LOCAL[site]
    rows = []
    for var in ('WS', 'WD'):
        for ref, da in (('WRF', 'WRF-DA'), ('SRTM-WRF', 'SRTM-WRF-DA')):
            col = f'{ref}_to_{da}_{var}_RMSE_reduction_pct'
            if col not in red.columns:
                continue
            series = red[col].dropna()
            for threshold in P1_ADJUSTMENT_THRESHOLDS_PCT:
                t = P1__first_sustained_true(series >= threshold, P1_ADJUSTMENT_SUSTAINED_H)
                rows.append({'site': site, 'height_m': P1_REPRESENTATIVE_HEIGHT[site], 'variable': var, 'comparison': f'{ref} -> {da}', 'rolling_metric': 'RMSE' if var == 'WS' else 'cRMSE', 'rolling_window': P1_ADJUSTMENT_ROLLING_WINDOW, 'threshold_reduction_pct': float(threshold), 'sustained_duration_h': P1_ADJUSTMENT_SUSTAINED_H, 'first_assimilated_observation_local_UTC8': reference, 'adjustment_diagnostic_timestamp_local_UTC8': pd.NaT if t is None else t, 'hours_after_first_assimilated_observation': np.nan if t is None else (t - reference).total_seconds() / 3600.0, 'clean_DA_only_contrast': not (site == 'Site 1' and ref == 'SRTM-WRF')})
    return pd.DataFrame(rows)
P1_RAW_RESPONSE_SMOOTH_SECONDS = 30.0
P1_RAW_RESPONSE_BASELINE_SECONDS = 60.0
P1_RAW_RESPONSE_MIN_AMPLITUDE_MPS = 0.05
P1_RAW_RESPONSE_MIN_SNR = 6.0

def P1__first_crossing_minutes(series: pd.Series, threshold: float, t0: pd.Timestamp) -> float:
    s = series.dropna()
    if s.empty or not np.isfinite(threshold):
        return np.nan
    hit = s[s >= float(threshold)]
    if hit.empty:
        return np.nan
    return float((pd.Timestamp(hit.index[0]) - pd.Timestamp(t0)).total_seconds() / 60.0)

def P1__raw_uv_effect_frame(ref: pd.DataFrame, da: pd.DataFrame, height: int, ref_prefix: str, da_prefix: str) -> pd.DataFrame:
    cols_ref = [f'{ref_prefix}_U_{height}', f'{ref_prefix}_V_{height}']
    cols_da = [f'{da_prefix}_U_{height}', f'{da_prefix}_V_{height}']
    if any((c not in ref.columns for c in cols_ref)) or any((c not in da.columns for c in cols_da)):
        return pd.DataFrame()
    a = ref[cols_ref].rename(columns={cols_ref[0]: 'U_ref', cols_ref[1]: 'V_ref'})
    b = da[cols_da].rename(columns={cols_da[0]: 'U_da', cols_da[1]: 'V_da'})
    d = a.join(b, how='inner').dropna()
    if d.empty:
        return d
    d['dU'] = d['U_da'] - d['U_ref']
    d['dV'] = d['V_da'] - d['V_ref']
    return d

def P1_compute_raw_da_response_events(ref: pd.DataFrame, da: pd.DataFrame, heights: Sequence[int], *, da_label: str, update_interval_min: float, ref_prefix: str='WRF', da_prefix: str) -> pd.DataFrame:
    """Estimate event-wise T_onset, T50 and T90 from native-resolution U/V.

    Scientific definition:
    - Compare DA and no-DA on the SAME WRF grid and exact native timestamps.
    - For each configured observation-update cycle, compute the DA-minus-noDA
      horizontal wind-vector difference.
    - Remove the pre-update vector offset, so the response is the *incremental*
      change caused during the current DA cycle rather than accumulated history.
    - Response amplitude is |delta(U,V)|.
    - The robust target amplitude A is the median response over the last 20% of
      that update interval.
    - An event is accepted only if A >= max(0.05 m/s, 6 x pre-update RMS noise).
    - T_onset is the first time the trailing-30-s median exceeds
      max(10% A, 3 x noise, 0.03 m/s); T50/T90 are first crossings of 50/90% A.
    """
    rows = []
    if ref.empty or da.empty:
        return pd.DataFrame()
    common_start = max(pd.Timestamp(ref.index.min()), pd.Timestamp(da.index.min()))
    common_end = min(pd.Timestamp(ref.index.max()), pd.Timestamp(da.index.max()))
    t0 = pd.Timestamp(da.index.min())
    if t0 < common_start:
        t0 = common_start
    step = pd.Timedelta(minutes=float(update_interval_min))
    update_times = []
    tt = t0
    while tt + step <= common_end + pd.Timedelta(seconds=1):
        update_times.append(tt)
        tt = tt + step
    for h in heights:
        eff = P1__raw_uv_effect_frame(ref, da, h, ref_prefix, da_prefix)
        if eff.empty:
            continue
        native_dt_s = np.nan if len(eff) < 2 else float(np.nanmedian(np.diff(eff.index.view('i8'))) / 1000000000.0)
        for ievent, event_t0 in enumerate(update_times):
            event_t1 = event_t0 + step
            pre0 = event_t0 - pd.Timedelta(seconds=P1_RAW_RESPONSE_BASELINE_SECONDS)
            pre = eff[(eff.index >= pre0) & (eff.index < event_t0)]
            cur = eff[(eff.index >= event_t0) & (eff.index < event_t1)].copy()
            if len(cur) < 3:
                continue
            if pre.empty:
                du0 = float(cur['dU'].iloc[0])
                dv0 = float(cur['dV'].iloc[0])
                noise_rms = 0.0
                baseline_method = 'first_sample_no_preupdate_data'
            else:
                du0 = float(np.nanmedian(pre['dU']))
                dv0 = float(np.nanmedian(pre['dV']))
                pre_mag = np.sqrt((pre['dU'] - du0) ** 2 + (pre['dV'] - dv0) ** 2)
                noise_rms = float(np.sqrt(np.nanmean(pre_mag.to_numpy(dtype=float) ** 2)))
                baseline_method = '60s_preupdate_median'
            resp = np.sqrt((cur['dU'] - du0) ** 2 + (cur['dV'] - dv0) ** 2)
            resp = pd.Series(resp.to_numpy(dtype=float), index=cur.index, name='response_mps')
            smooth = resp.rolling(f'{int(P1_RAW_RESPONSE_SMOOTH_SECONDS)}s', min_periods=max(2, int(round(P1_RAW_RESPONSE_SMOOTH_SECONDS / native_dt_s))) if np.isfinite(native_dt_s) and native_dt_s > 0 else 2).median()
            late0 = event_t0 + 0.8 * step
            late = smooth[(smooth.index >= late0) & (smooth.index < event_t1)]
            A = float(np.nanmedian(late.to_numpy(dtype=float))) if len(late) else np.nan
            valid = bool(np.isfinite(A) and A >= max(P1_RAW_RESPONSE_MIN_AMPLITUDE_MPS, P1_RAW_RESPONSE_MIN_SNR * max(noise_rms, 0.0)))
            onset_thr = np.nan
            t_onset = t50 = t90 = np.nan
            if valid:
                onset_thr = max(0.1 * A, 3.0 * noise_rms, 0.03)
                t_onset = P1__first_crossing_minutes(smooth, onset_thr, event_t0)
                t50 = P1__first_crossing_minutes(smooth, 0.5 * A, event_t0)
                t90 = P1__first_crossing_minutes(smooth, 0.9 * A, event_t0)
            rows.append({'site': 'Site 1', 'DA_scheme': da_label, 'update_interval_min': float(update_interval_min), 'height_m': int(h), 'event_index': int(ievent), 'update_time_local_UTC8': event_t0, 'native_common_cadence_s': native_dt_s, 'baseline_method': baseline_method, 'preupdate_noise_rms_mps': noise_rms, 'target_response_amplitude_mps': A, 'onset_threshold_mps': onset_thr, 'event_valid': valid, 'T_onset_min': t_onset, 'T50_min': t50, 'T90_min': t90, 'response_definition': 'incremental horizontal wind-vector DA-minus-noDA magnitude', 'smooth_seconds': P1_RAW_RESPONSE_SMOOTH_SECONDS})
    return pd.DataFrame(rows)

def P1_summarize_raw_da_response_events(events: pd.DataFrame) -> pd.DataFrame:
    if events.empty:
        return pd.DataFrame()
    good = events[events['event_valid'] == True].copy()
    if good.empty:
        return pd.DataFrame()
    rows = []
    for (scheme, interval, h), g in good.groupby(['DA_scheme', 'update_interval_min', 'height_m'], sort=False):
        row = {'site': 'Site 1', 'DA_scheme': scheme, 'update_interval_min': interval, 'height_m': h, 'n_valid_events': int(len(g))}
        for col in ('T_onset_min', 'T50_min', 'T90_min', 'target_response_amplitude_mps'):
            v = pd.to_numeric(g[col], errors='coerce').dropna()
            row[f'{col}_median'] = v.median() if len(v) else np.nan
            row[f'{col}_q25'] = v.quantile(0.25) if len(v) else np.nan
            row[f'{col}_q75'] = v.quantile(0.75) if len(v) else np.nan
        rows.append(row)
    return pd.DataFrame(rows)

def P1_build_raw_da_response_composite(ref: pd.DataFrame, da: pd.DataFrame, height: int, *, da_label: str, update_interval_min: float, ref_prefix: str, da_prefix: str) -> pd.DataFrame:
    """Build a normalized, event-centered DA response composite at one height.

    Uses the SAME response definition and event-validity criteria as
    compute_raw_da_response_events(). Events without a true pre-update baseline
    are excluded from this composite.
    """
    eff = P1__raw_uv_effect_frame(ref, da, height, ref_prefix, da_prefix)
    if eff.empty:
        return pd.DataFrame()
    common_start = pd.Timestamp(eff.index.min())
    common_end = pd.Timestamp(eff.index.max())
    t0 = max(pd.Timestamp(da.index.min()), common_start)
    step = pd.Timedelta(minutes=float(update_interval_min))
    native_dt_s = np.nan if len(eff) < 2 else float(np.nanmedian(np.diff(eff.index.view('i8'))) / 1000000000.0)
    min_periods = max(2, int(round(P1_RAW_RESPONSE_SMOOTH_SECONDS / native_dt_s))) if np.isfinite(native_dt_s) and native_dt_s > 0 else 2
    rows = []
    event_index = 0
    event_t0 = t0
    while event_t0 + step <= common_end + pd.Timedelta(seconds=1):
        event_t1 = event_t0 + step
        pre0 = event_t0 - pd.Timedelta(seconds=P1_RAW_RESPONSE_BASELINE_SECONDS)
        pre = eff[(eff.index >= pre0) & (eff.index < event_t0)]
        cur = eff[(eff.index >= event_t0) & (eff.index < event_t1)].copy()
        if len(pre) >= 2 and len(cur) >= 3:
            du0 = float(np.nanmedian(pre['dU']))
            dv0 = float(np.nanmedian(pre['dV']))
            pre_mag = np.sqrt((pre['dU'] - du0) ** 2 + (pre['dV'] - dv0) ** 2)
            noise_rms = float(np.sqrt(np.nanmean(pre_mag.to_numpy(dtype=float) ** 2)))
            resp = np.sqrt((cur['dU'] - du0) ** 2 + (cur['dV'] - dv0) ** 2)
            resp = pd.Series(resp.to_numpy(dtype=float), index=cur.index)
            smooth = resp.rolling(f'{int(P1_RAW_RESPONSE_SMOOTH_SECONDS)}s', min_periods=min_periods).median()
            late0 = event_t0 + 0.8 * step
            late = smooth[(smooth.index >= late0) & (smooth.index < event_t1)]
            A = float(np.nanmedian(late.to_numpy(dtype=float))) if len(late) else np.nan
            valid = bool(np.isfinite(A) and A >= max(P1_RAW_RESPONSE_MIN_AMPLITUDE_MPS, P1_RAW_RESPONSE_MIN_SNR * max(noise_rms, 0.0)))
            if valid and A > 0:
                elapsed_min = (smooth.index - event_t0).total_seconds().to_numpy(dtype=float) / 60.0
                norm = smooth.to_numpy(dtype=float) / A
                for x, y in zip(elapsed_min, norm):
                    if np.isfinite(x) and np.isfinite(y):
                        rows.append({'site': 'Site 1', 'DA_scheme': da_label, 'update_interval_min': float(update_interval_min), 'height_m': int(height), 'event_index': int(event_index), 'elapsed_min': float(np.round(x, 5)), 'normalized_response': float(y)})
        event_index += 1
        event_t0 = event_t0 + step
    long = pd.DataFrame(rows)
    if long.empty:
        return long
    out_rows = []
    for (scheme, interval, h, elapsed), g in long.groupby(['DA_scheme', 'update_interval_min', 'height_m', 'elapsed_min'], sort=True):
        v = pd.to_numeric(g['normalized_response'], errors='coerce').dropna()
        if v.empty:
            continue
        out_rows.append({'site': 'Site 1', 'DA_scheme': scheme, 'update_interval_min': interval, 'height_m': h, 'elapsed_min': elapsed, 'response_median': float(v.median()), 'response_q25': float(v.quantile(0.25)), 'response_q75': float(v.quantile(0.75)), 'n_events': int(g['event_index'].nunique())})
    return pd.DataFrame(out_rows)

def P1_compute_site1_raw_response_diagnostics() -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Read Site-1 WRF/noDA, 10-min-DA and 1-h-DA at native resolution."""
    heights = P1_SITE_HEIGHTS['Site 1']
    rep_h = P1_REPRESENTATIVE_HEIGHT['Site 1']
    wrf_cfg = P1_CaseConfig('Site 1', 'WRF', P1_YUSHE_CASE_DIRS['WRF'], P1_YUSHE_SEGMENTS['WRF'])
    da10_cfg = P1_CaseConfig('Site 1', 'WRF-DA', P1_YUSHE_CASE_DIRS['WRF-DA'], P1_YUSHE_SEGMENTS['WRF-DA'])
    da1_cfg = P1_build_site1_wrf_da_1h_config()
    raw = {}
    for label, cfg, prefix in (('WRF', wrf_cfg, 'WRF'), ('WRF-DA 10min', da10_cfg, 'WRF-DA-10min'), ('WRF-DA 1h', da1_cfg, 'WRF-DA-1h')):
        try:
            raw[label] = P1_read_raw_case(cfg, heights, output_prefix=prefix)
        except Exception as exc:
            warnings.warn(f'Raw response reader failed for {label}: {exc}')
            raw[label] = pd.DataFrame()
    cadence_rows = []
    for label, d in raw.items():
        cadence_rows.append({'site': 'Site 1', 'series': label, 'n_native_samples': int(len(d)), 'start_local_UTC8': pd.NaT if d.empty else d.index.min(), 'end_local_UTC8': pd.NaT if d.empty else d.index.max(), 'native_cadence_s': np.nan if len(d) < 2 else float(np.nanmedian(np.diff(d.index.view('i8'))) / 1000000000.0)})
    cadence = pd.DataFrame(cadence_rows)
    event_frames = []
    composite_frames = []
    if not raw['WRF'].empty and (not raw['WRF-DA 10min'].empty):
        event_frames.append(P1_compute_raw_da_response_events(raw['WRF'], raw['WRF-DA 10min'], heights, da_label='WRF-DA 10 min', update_interval_min=10.0, ref_prefix='WRF', da_prefix='WRF-DA-10min'))
        composite_frames.append(P1_build_raw_da_response_composite(raw['WRF'], raw['WRF-DA 10min'], rep_h, da_label='WRF-DA 10 min', update_interval_min=10.0, ref_prefix='WRF', da_prefix='WRF-DA-10min'))
    if not raw['WRF'].empty and (not raw['WRF-DA 1h'].empty):
        event_frames.append(P1_compute_raw_da_response_events(raw['WRF'], raw['WRF-DA 1h'], heights, da_label='WRF-DA 1 h', update_interval_min=60.0, ref_prefix='WRF', da_prefix='WRF-DA-1h'))
        composite_frames.append(P1_build_raw_da_response_composite(raw['WRF'], raw['WRF-DA 1h'], rep_h, da_label='WRF-DA 1 h', update_interval_min=60.0, ref_prefix='WRF', da_prefix='WRF-DA-1h'))
    events = pd.concat(event_frames, ignore_index=True) if event_frames else pd.DataFrame()
    summary = P1_summarize_raw_da_response_events(events)
    nonempty_composites = [d for d in composite_frames if d is not None and (not d.empty)]
    composite = pd.concat(nonempty_composites, ignore_index=True) if nonempty_composites else pd.DataFrame()
    return (events, summary, cadence, composite)

def P1__window_metrics(common: pd.DataFrame) -> Dict[str, float]:
    obs = common['OBS'].to_numpy(float)
    out = {'OBS_mean_WS_mps': float(np.nanmean(obs)), 'OBS_std_WS_mps': float(np.nanstd(obs, ddof=0)), 'OBS_range_WS_mps': float(np.nanmax(obs) - np.nanmin(obs))}
    for case in P1_CASE_ORDER:
        m = P1_ws_metrics(obs, common[case].to_numpy(float))
        out[f'{case}_MAE_mps'] = m['MAE']
        out[f'{case}_RMSE_mps'] = m['RMSE']
        out[f'{case}_MBE_mps'] = m['MBE']
    out['baseline_pair_DA_improves'] = bool(out['WRF-DA_RMSE_mps'] <= out['WRF_RMSE_mps'])
    out['refined_pair_DA_improves'] = bool(out['SRTM-WRF-DA_RMSE_mps'] <= out['SRTM-WRF_RMSE_mps'])
    out['mean_DA_RMSE_mps'] = float(np.nanmean([out['WRF-DA_RMSE_mps'], out['SRTM-WRF-DA_RMSE_mps']]))
    out['mean_all_case_RMSE_mps'] = float(np.nanmean([out[f'{c}_RMSE_mps'] for c in P1_CASE_ORDER]))
    return out

def P1_candidate_site2_good_hours(obs: pd.DataFrame, models: Dict[str, pd.DataFrame], not_before: pd.Timestamp) -> pd.DataFrame:
    site = 'Site 2'
    h = P1_REPRESENTATIVE_HEIGHT[site]
    common = P1_enforce_common_time_support(site, obs, models, h, 'WS')
    common = common[common.index >= not_before]
    if common.empty:
        return pd.DataFrame()
    cadence = P1__infer_cadence_minutes(common.index)
    if not np.isfinite(cadence) or cadence <= 0:
        return pd.DataFrame()
    n_need = max(2, int(round(60.0 / cadence)))
    rows = []
    for i in range(0, len(common) - n_need + 1):
        w = common.iloc[i:i + n_need]
        expected_end = w.index[0] + pd.Timedelta(minutes=cadence * n_need)
        actual_end = w.index[-1] + pd.Timedelta(minutes=cadence)
        if abs((actual_end - expected_end).total_seconds()) > 1:
            continue
        row = {'site': site, 'height_m': h, 'duration': '1h', 'start_local_UTC8': w.index[0], 'end_exclusive_local_UTC8': actual_end, 'n_10min': len(w)}
        row.update(P1__window_metrics(w))
        rows.append(row)
    return pd.DataFrame(rows)

def P1_select_site2_good_hour(candidates: pd.DataFrame) -> pd.DataFrame:
    if candidates.empty:
        return pd.DataFrame()
    d = candidates.dropna(subset=['OBS_std_WS_mps', 'mean_DA_RMSE_mps']).copy()
    if d.empty:
        return pd.DataFrame()
    q = float(d['OBS_std_WS_mps'].quantile(P1_DETAIL_VARIABILITY_QUANTILE))
    dynamic = d[d['OBS_std_WS_mps'] >= q].copy()
    if dynamic.empty:
        dynamic = d.copy()
    both_improve = dynamic[dynamic['baseline_pair_DA_improves'] & dynamic['refined_pair_DA_improves']].copy()
    if not both_improve.empty:
        pool = both_improve
        rule = f'after adjustment; OBS WS std >= median ({q:.3f} m/s); both DA pairs reduce 1 h RMSE; minimum mean RMSE of the two DA cases'
    else:
        pool = dynamic
        rule = f'after adjustment; OBS WS std >= median ({q:.3f} m/s); no window met both-pair improvement; fallback to minimum mean RMSE of the two DA cases'
    chosen = pool.sort_values(['mean_DA_RMSE_mps', 'mean_all_case_RMSE_mps', 'start_local_UTC8']).head(1).copy()
    chosen['selection_rule'] = rule
    return chosen

def P1_choose_short_windows(obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]], adjustment_times: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    selected_rows = []
    candidate_frames = []
    if 'Site 1' in obs_by_site:
        common1 = P1_enforce_common_time_support('Site 1', obs_by_site['Site 1'], models_by_site.get('Site 1', {}), P1_REPRESENTATIVE_HEIGHT['Site 1'], 'WS')
        s, e = P1_SITE1_SHORT_WINDOW
        if common1.empty:
            w = common1
        else:
            w = common1[(common1.index >= s) & (common1.index < e)]
        if not w.empty:
            row = {'site': 'Site 1', 'height_m': P1_REPRESENTATIVE_HEIGHT['Site 1'], 'duration': '1h', 'start_local_UTC8': s, 'end_exclusive_local_UTC8': e, 'n_10min': len(w), 'selection_rule': 'predefined well-performing hour retained from the earlier manuscript'}
            row.update(P1__window_metrics(w))
            selected_rows.append(row)
    if 'Site 2' in obs_by_site:
        reference = P1_FIRST_ASSIMILATED_OBS_LOCAL['Site 2']
        not_before = reference
        if adjustment_times is not None and (not adjustment_times.empty):
            a = adjustment_times[(adjustment_times['site'] == 'Site 2') & (adjustment_times['variable'] == 'WS') & (adjustment_times['threshold_reduction_pct'] == P1_MAIN_ADJUSTMENT_THRESHOLD_PCT) & (adjustment_times['clean_DA_only_contrast'] == True)]
            vals = pd.to_numeric(a['hours_after_first_assimilated_observation'], errors='coerce').dropna()
            if len(vals):
                not_before = reference + pd.Timedelta(hours=float(vals.max()))
        c = P1_candidate_site2_good_hours(obs_by_site['Site 2'], models_by_site.get('Site 2', {}), not_before)
        if not c.empty:
            c['selection_not_before_local_UTC8'] = not_before
            candidate_frames.append(c)
        common2 = P1_enforce_common_time_support('Site 2', obs_by_site['Site 2'], models_by_site.get('Site 2', {}), P1_REPRESENTATIVE_HEIGHT['Site 2'], 'WS')
        s, e = P1_SITE2_SHORT_WINDOW
        w = common2[(common2.index >= s) & (common2.index < e)] if not common2.empty else common2
        if not w.empty:
            row = {'site': 'Site 2', 'height_m': P1_REPRESENTATIVE_HEIGHT['Site 2'], 'duration': '1h', 'start_local_UTC8': s, 'end_exclusive_local_UTC8': e, 'n_10min': len(w), 'selection_rule': 'predefined representative dynamically varying hour'}
            row.update(P1__window_metrics(w))
            selected_rows.append(row)
    candidates = pd.concat(candidate_frames, ignore_index=True) if candidate_frames else pd.DataFrame()
    selected = pd.DataFrame(selected_rows)
    return (candidates, selected)

def P1_extract_selected_window_common(site: str, obs: pd.DataFrame, models: Dict[str, pd.DataFrame], selected_row: pd.Series, variable: str='WS') -> pd.DataFrame:
    h = P1_REPRESENTATIVE_HEIGHT[site]
    common = P1_enforce_common_time_support(site, obs, models, h, variable)
    start = pd.Timestamp(selected_row['start_local_UTC8'])
    end = pd.Timestamp(selected_row['end_exclusive_local_UTC8'])
    return common[(common.index >= start) & (common.index < end)].copy()

def P1_save_figure(fig: plt.Figure, stem: str) -> None:
    P1_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    kw = dict(bbox_inches='tight', pad_inches=0.08, facecolor='white')
    if P1_SAVE_PNG:
        fig.savefig(P1_OUTPUT_DIR / f'{stem}.png', dpi=P1_PNG_DPI, **kw)
    if P1_SAVE_PDF:
        fig.savefig(P1_OUTPUT_DIR / f'{stem}.pdf', **kw)
    if P1_SAVE_SVG:
        fig.savefig(P1_OUTPUT_DIR / f'{stem}.svg', **kw)
    plt.close(fig)

def P1_setup_time_axis(ax: plt.Axes, minticks: int=4, maxticks: int=8) -> None:
    loc = mdates.AutoDateLocator(minticks=minticks, maxticks=maxticks)
    fmt = mdates.ConciseDateFormatter(loc)
    fmt.offset_formats = ['', '', '', '', '', '']
    ax.xaxis.set_major_locator(loc)
    ax.xaxis.set_major_formatter(fmt)
    ax.xaxis.get_offset_text().set_visible(False)
    ax.grid(True, axis='y', alpha=0.2, linewidth=0.55)
    ax.tick_params(direction='out', length=4.0, width=0.9)

def P1_add_panel_label(ax: plt.Axes, text: str) -> None:
    ax.text(0.012, 0.982, text, transform=ax.transAxes, ha='left', va='top', fontweight='bold', fontsize=13.2, bbox=dict(facecolor='white', edgecolor='none', alpha=0.78, pad=1.5), zorder=20)

def P1__bar_labels(ax: plt.Axes, bars, fmt: str) -> None:
    vals = [b.get_height() for b in bars]
    labels = [fmt.format(v) if np.isfinite(v) else '' for v in vals]
    ax.bar_label(bars, labels=labels, padding=2, fontsize=8.8, rotation=0)

def P1_plot_fig4_full_period_temporal(obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]]) -> None:
    fig, axes = plt.subplots(2, 2, figsize=(12.8, 5.9), sharex='row')
    letters = ['(a)', '(b)', '(c)', '(d)']
    k = 0
    for r, site in enumerate(('Site 1', 'Site 2')):
        h = P1_MAIN_FIGURE_HEIGHT[site]
        obs = obs_by_site.get(site, pd.DataFrame())
        models = models_by_site.get(site, {})
        ax = axes[r, 0]
        obs_ws_col = f'OBS_WS_{h}'
        obs_ws_std_col = f'OBS_WS_STD_{h}'
        if obs.empty or obs_ws_col not in obs.columns:
            ax.text(0.5, 0.5, 'No OBS data', transform=ax.transAxes, ha='center', va='center')
        else:
            obs_cols = [obs_ws_col] + ([obs_ws_std_col] if obs_ws_std_col in obs.columns else [])
            d_obs = P1_clip_to_evaluation_window(obs[obs_cols].dropna(subset=[obs_ws_col]), site)
            s_obs = d_obs[obs_ws_col]
            s_obs_std = d_obs[obs_ws_std_col] if obs_ws_std_col in d_obs.columns else None
            P1__plot_obs_line_and_band(ax, s_obs.index, s_obs, s_obs_std)
            for case in P1_CASE_ORDER:
                dcase = models.get(case, pd.DataFrame())
                col = f'{case}_WS_{h}'
                if col in dcase.columns:
                    s_case = P1_clip_to_evaluation_window(dcase[[col]].dropna(), site)[col]
                    ax.plot(s_case.index, s_case.to_numpy(), label=case, zorder=4, **P1_CASE_STYLE[case])
        ax.set_ylabel('WS (m s$^{-1}$)')
        ax.set_xlim(*P1_EVALUATION_WINDOWS[site])
        P1_setup_time_axis(ax)
        P1_add_panel_label(ax, f'{letters[k]} {site}, {h} m')
        k += 1
        ax = axes[r, 1]
        obs_wd_col = f'OBS_WD_{h}'
        obs_wd_std_col = f'OBS_WD_STD_{h}'
        wd_center = 'S' if site == 'Site 2' else 'N'
        wd_transform = lambda arr, center=wd_center: P1_wd_plot_shift_deg(arr, center=center)
        if obs.empty or obs_wd_col not in obs.columns:
            ax.text(0.5, 0.5, 'No OBS data', transform=ax.transAxes, ha='center', va='center')
        else:
            obs_cols = [obs_wd_col] + ([obs_wd_std_col] if obs_wd_std_col in obs.columns else [])
            d_obs = P1_clip_to_evaluation_window(obs[obs_cols].dropna(subset=[obs_wd_col]), site)
            s_obs = d_obs[obs_wd_col]
            s_obs_std = d_obs[obs_wd_std_col] if obs_wd_std_col in d_obs.columns else None
            P1__plot_obs_line_and_band(ax, s_obs.index, s_obs, s_obs_std, transform=wd_transform)
            for case in P1_CASE_ORDER:
                dcase = models.get(case, pd.DataFrame())
                col = f'{case}_WD_{h}'
                if col in dcase.columns:
                    s_case = P1_clip_to_evaluation_window(dcase[[col]].dropna(), site)[col]
                    ax.plot(s_case.index, wd_transform(s_case.to_numpy()), label=case, zorder=4, **P1_CASE_STYLE[case])
        P1_setup_shifted_wd_axis(ax, center=wd_center)
        ax.set_xlim(*P1_EVALUATION_WINDOWS[site])
        P1_setup_time_axis(ax)
        P1_add_panel_label(ax, f'{letters[k]} {site}, {h} m')
        k += 1
    axes[0, 0].set_title('Wind speed')
    axes[0, 1].set_title('Wind direction')
    axes[-1, 0].set_xlabel('Local time (UTC+8)')
    axes[-1, 1].set_xlabel('Local time (UTC+8)')
    fig.legend(handles=P1_case_legend_handles(), loc='upper center', bbox_to_anchor=(0.5, 0.992), ncol=5, frameon=False, columnspacing=1.25, handlelength=2.25)
    fig.subplots_adjust(left=0.075, right=0.988, bottom=0.11, top=0.86, hspace=0.3, wspace=0.22)
    P1_save_figure(fig, 'Fig_4_full_period_temporal_response')

def P1_plot_site_three_height_temporal_response(site: str, obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]]) -> None:
    """Additional full-period temporal-response figure for one site at 3 heights.

    Rows are the lowest LiDAR height, the representative height used in Fig. 4,
    and the highest LiDAR height. Columns are wind speed and wind direction.
    The original Fig. 4 is intentionally unchanged.
    """
    if site not in P1_SITE_HEIGHTS:
        return
    heights_all = list(P1_SITE_HEIGHTS[site])
    if not heights_all:
        return
    h_low = int(min(heights_all))
    h_mid = int(P1_MAIN_FIGURE_HEIGHT[site])
    h_high = int(max(heights_all))
    heights = [h_low, h_mid, h_high]
    obs = obs_by_site.get(site, pd.DataFrame())
    models = models_by_site.get(site, {})
    ws_max_candidates: List[float] = []
    for h in heights:
        obs_ws_col = f'OBS_WS_{h}'
        obs_ws_std_col = f'OBS_WS_STD_{h}'
        if not obs.empty and obs_ws_col in obs.columns:
            s = pd.to_numeric(obs[obs_ws_col], errors='coerce')
            if obs_ws_std_col in obs.columns:
                sd = pd.to_numeric(obs[obs_ws_std_col], errors='coerce').reindex(s.index)
                upper = s + sd
            else:
                upper = s
            vals = upper.to_numpy(dtype=float)
            if np.isfinite(vals).any():
                ws_max_candidates.append(float(np.nanmax(vals)))
        for case in P1_CASE_ORDER:
            dcase = models.get(case, pd.DataFrame())
            col = f'{case}_WS_{h}'
            if col in dcase.columns:
                vals = pd.to_numeric(dcase[col], errors='coerce').to_numpy(dtype=float)
                if np.isfinite(vals).any():
                    ws_max_candidates.append(float(np.nanmax(vals)))
    if ws_max_candidates:
        raw_ws_max = max(ws_max_candidates)
        padded = max(1.0, raw_ws_max * 1.05)
        step = 2.0 if padded <= 20.0 else 5.0
        ws_ylim = (0.0, float(np.ceil(padded / step) * step))
    else:
        ws_ylim = (0.0, 1.0)
    fig, axes = plt.subplots(3, 2, figsize=(12.8, 8.8), sharex=True, constrained_layout=False)
    letters = [['(a)', '(b)'], ['(c)', '(d)'], ['(e)', '(f)']]
    for r, h in enumerate(heights):
        ax = axes[r, 0]
        obs_ws_col = f'OBS_WS_{h}'
        obs_ws_std_col = f'OBS_WS_STD_{h}'
        if obs.empty or obs_ws_col not in obs.columns:
            ax.text(0.5, 0.5, 'No OBS data', transform=ax.transAxes, ha='center', va='center')
        else:
            obs_cols = [obs_ws_col] + ([obs_ws_std_col] if obs_ws_std_col in obs.columns else [])
            d_obs = P1_clip_to_evaluation_window(obs[obs_cols].dropna(subset=[obs_ws_col]), site)
            s_obs = d_obs[obs_ws_col]
            s_obs_std = d_obs[obs_ws_std_col] if obs_ws_std_col in d_obs.columns else None
            P1__plot_obs_line_and_band(ax, s_obs.index, s_obs, s_obs_std)
            for case in P1_CASE_ORDER:
                dcase = models.get(case, pd.DataFrame())
                col = f'{case}_WS_{h}'
                if col in dcase.columns:
                    s_case = P1_clip_to_evaluation_window(dcase[[col]].dropna(), site)[col]
                    ax.plot(s_case.index, s_case.to_numpy(), label=case, zorder=4, **P1_CASE_STYLE[case])
        ax.set_ylabel('WS (m s$^{-1}$)')
        ax.set_ylim(*ws_ylim)
        ax.set_xlim(*P1_EVALUATION_WINDOWS[site])
        P1_setup_time_axis(ax)
        P1_add_panel_label(ax, f'{letters[r][0]} {h} m')
        ax.grid(True, alpha=0.16, linewidth=0.5)
        ax = axes[r, 1]
        obs_wd_col = f'OBS_WD_{h}'
        obs_wd_std_col = f'OBS_WD_STD_{h}'
        wd_center = 'S' if site == 'Site 2' else 'N'
        wd_transform = lambda arr, center=wd_center: P1_wd_plot_shift_deg(arr, center=center)
        if obs.empty or obs_wd_col not in obs.columns:
            ax.text(0.5, 0.5, 'No OBS data', transform=ax.transAxes, ha='center', va='center')
        else:
            obs_cols = [obs_wd_col] + ([obs_wd_std_col] if obs_wd_std_col in obs.columns else [])
            d_obs = P1_clip_to_evaluation_window(obs[obs_cols].dropna(subset=[obs_wd_col]), site)
            s_obs = d_obs[obs_wd_col]
            s_obs_std = d_obs[obs_wd_std_col] if obs_wd_std_col in d_obs.columns else None
            P1__plot_obs_line_and_band(ax, s_obs.index, s_obs, s_obs_std, transform=wd_transform)
            for case in P1_CASE_ORDER:
                dcase = models.get(case, pd.DataFrame())
                col = f'{case}_WD_{h}'
                if col in dcase.columns:
                    s_case = P1_clip_to_evaluation_window(dcase[[col]].dropna(), site)[col]
                    ax.plot(s_case.index, wd_transform(s_case.to_numpy()), label=case, zorder=4, **P1_CASE_STYLE[case])
        P1_setup_shifted_wd_axis(ax, center=wd_center)
        ax.set_ylim(0.0, 360.0)
        ax.set_xlim(*P1_EVALUATION_WINDOWS[site])
        P1_setup_time_axis(ax)
        P1_add_panel_label(ax, f'{letters[r][1]} {h} m')
        ax.grid(True, alpha=0.16, linewidth=0.5)
    axes[0, 0].set_title('Wind speed')
    axes[0, 1].set_title('Wind direction')
    axes[-1, 0].set_xlabel('Local time (UTC+8)')
    axes[-1, 1].set_xlabel('Local time (UTC+8)')
    fig.suptitle(f'{site}: full-period temporal response at low, representative, and high levels', y=0.965, fontsize=15.2)
    fig.legend(handles=P1_case_legend_handles(), loc='upper center', bbox_to_anchor=(0.5, 0.925), ncol=5, frameon=False, columnspacing=1.25, handlelength=2.25)
    fig.subplots_adjust(left=0.075, right=0.988, bottom=0.075, top=0.84, hspace=0.28, wspace=0.22)
    site_tag = site.replace(' ', '')
    P1_save_figure(fig, f'Fig_4_{site_tag}_three_heights_full_period_temporal_response')

def P1_build_diurnal_error_boxplot_samples(obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]]) -> pd.DataFrame:
    """Build hourly error distributions across LiDAR heights for four cases.

    IMPORTANT IMPLEMENTATION DETAIL
    -------------------------------
    Site 2 OBS values are first placed on the nominal MATLAB 10-min block clock
    (00:00, 00:10, ..., 23:40).  This removes only the known ±1-s instrument
    timestamp-label jitter; it does NOT alter, interpolate, or fill the OBS values.

    The hourly-boxplot logic is:
      1) At EACH height, use enforce_common_time_support(), so OBS + all four model
         cases share exactly the same timestamps at that height (no asof/nearest
         matching and no case-specific support).
      2) Within each local hour, compute one height-specific error metric on those
         exact common timestamps:
            WS -> RMSE
            WD -> circular RMSE (cRMSE)
      3) For each site/hour/case, the boxplot is formed from the height-specific
         hourly RMSE/cRMSE values across all heights that have valid support in
         that hour.

    This preserves four-case fairness at every height while avoiding the false
    whole-profile truncation caused by a global cross-height timestamp intersection.
    No multi-height mean is taken.
    """
    rows = []
    for site in ('Site 1', 'Site 2'):
        if site not in obs_by_site:
            continue
        obs = obs_by_site[site]
        models = models_by_site.get(site, {})
        if not models:
            continue
        heights = [int(h) for h in P1_SITE_HEIGHTS[site]]
        for var in ('WS', 'WD'):
            for h in heights:
                d = P1_enforce_common_time_support(site, obs, models, h, var)
                if d.empty:
                    continue
                required_cols = ['OBS'] + [c for c in P1_CASE_ORDER if c in d.columns]
                d = d.dropna(subset=required_cols).sort_index()
                if d.empty:
                    continue
                obs_v_all = pd.to_numeric(d['OBS'], errors='coerce').to_numpy(dtype=float)
                local_hours = d.index.hour.to_numpy(dtype=int)
                for case in P1_CASE_ORDER:
                    if case not in d.columns:
                        continue
                    sim_v_all = pd.to_numeric(d[case], errors='coerce').to_numpy(dtype=float)
                    if var == 'WS':
                        point_err_all = sim_v_all - obs_v_all
                        metric_name = 'Hourly WS RMSE across exact common 10-min samples'
                        unit = 'm s^-1'
                    else:
                        point_err_all = P1_angular_difference_deg(sim_v_all, obs_v_all)
                        metric_name = 'Hourly WD circular RMSE across exact common 10-min samples'
                        unit = 'deg'
                    for hour in range(24):
                        mask = (local_hours == hour) & np.isfinite(point_err_all)
                        vals = point_err_all[mask]
                        if vals.size == 0:
                            continue
                        hourly_rmse = float(np.sqrt(np.nanmean(vals ** 2)))
                        hour_times = d.index[mask]
                        rows.append({'site': site, 'height_m': int(h), 'variable': var, 'case': case, 'local_hour': int(hour), 'hourly_error': hourly_rmse, 'N_10min_samples': int(vals.size), 'hour_first_timestamp_local_UTC8': hour_times.min(), 'hour_last_timestamp_local_UTC8': hour_times.max(), 'height_common_start_local_UTC8': d.index.min(), 'height_common_end_local_UTC8': d.index.max(), 'N_height_common_timestamps': int(len(d)), 'error_metric': metric_name, 'unit': unit})
    return pd.DataFrame(rows)

def P1_summarize_diurnal_error_boxplot_samples(samples: pd.DataFrame) -> pd.DataFrame:
    """Summary of the hourly distributions across available LiDAR heights."""
    if samples is None or samples.empty:
        return pd.DataFrame()

    def _q25(x):
        return float(np.nanpercentile(np.asarray(x, dtype=float), 25.0))

    def _q75(x):
        return float(np.nanpercentile(np.asarray(x, dtype=float), 75.0))
    return samples.groupby(['site', 'variable', 'case', 'local_hour'], as_index=False).agg(N_heights=('height_m', 'nunique'), median=('hourly_error', 'median'), mean=('hourly_error', 'mean'), q25=('hourly_error', _q25), q75=('hourly_error', _q75), min=('hourly_error', 'min'), max=('hourly_error', 'max'), total_10min_samples=('N_10min_samples', 'sum'), min_10min_samples_per_height=('N_10min_samples', 'min'), max_10min_samples_per_height=('N_10min_samples', 'max'))

def P1_build_diurnal_error_coverage_audit(samples: pd.DataFrame) -> pd.DataFrame:
    """Audit hourly height coverage used by the boxplots.

    Because each height first uses exact OBS+four-case common support, N_heights
    should be identical for the four cases within a site/variable/hour.  The audit
    makes any incomplete hour explicit instead of silently truncating the figure.
    """
    if samples is None or samples.empty:
        return pd.DataFrame()
    rows = []
    for (site, var, hour), g in samples.groupby(['site', 'variable', 'local_hour'], sort=True):
        expected = len(P1_SITE_HEIGHTS[site])
        case_counts = {case: int(g.loc[g['case'] == case, 'height_m'].nunique()) for case in P1_CASE_ORDER}
        heights_union = sorted(set(pd.to_numeric(g['height_m'], errors='coerce').dropna().astype(int)))
        missing = [int(h) for h in P1_SITE_HEIGHTS[site] if int(h) not in heights_union]
        rows.append({'site': site, 'variable': var, 'local_hour': int(hour), 'expected_heights': int(expected), 'WRF_N_heights': case_counts.get('WRF', 0), 'WRF_DA_N_heights': case_counts.get('WRF-DA', 0), 'SRTM_WRF_N_heights': case_counts.get('SRTM-WRF', 0), 'SRTM_WRF_DA_N_heights': case_counts.get('SRTM-WRF-DA', 0), 'all_cases_have_expected_heights': all((v == expected for v in case_counts.values())), 'heights_present_union': ';'.join(map(str, heights_union)), 'missing_heights_union': ';'.join(map(str, missing)), 'min_10min_samples_per_height_case': int(g['N_10min_samples'].min()) if len(g) else 0, 'max_10min_samples_per_height_case': int(g['N_10min_samples'].max()) if len(g) else 0})
    return pd.DataFrame(rows)

def P1__plot_consecutive_hourly_medians(ax, x: list, y: list, *, color: str) -> None:
    """Connect medians only across consecutive hours; never bridge data gaps."""
    if not x:
        return
    x_arr = np.asarray(x, dtype=float)
    y_arr = np.asarray(y, dtype=float)
    order = np.argsort(x_arr)
    x_arr = x_arr[order]
    y_arr = y_arr[order]
    if len(x_arr) == 1:
        ax.plot(x_arr, y_arr, color=color, marker='o', markersize=2.2, linestyle='None', alpha=0.95, zorder=3)
        return
    cuts = np.where(np.diff(x_arr) > 1.01)[0] + 1
    for xx, yy in zip(np.split(x_arr, cuts), np.split(y_arr, cuts)):
        ax.plot(xx, yy, color=color, linewidth=1.2, marker='o', markersize=2.2, alpha=0.95, zorder=3)

def P1_plot_diurnal_error_boxplots(samples: pd.DataFrame) -> None:
    """2x2 hourly boxplots; each box is a distribution across LiDAR heights.

    At each height, OBS + all four cases use exact common timestamps.  The box at
    a given hour contains the height-specific hourly RMSE/cRMSE values available
    for that hour.  Missing height/hour combinations are not fabricated.
    """
    if samples is None or samples.empty:
        warnings.warn('Hourly all-height error boxplot skipped because no samples were available.')
        return
    fig, axes = plt.subplots(2, 2, figsize=(15.0, 8.9), constrained_layout=False)
    panel_map = [('Site 1', 'WS', axes[0, 0], '(a)'), ('Site 1', 'WD', axes[0, 1], '(b)'), ('Site 2', 'WS', axes[1, 0], '(c)'), ('Site 2', 'WD', axes[1, 1], '(d)')]
    offsets = {'WRF': -0.3, 'WRF-DA': -0.1, 'SRTM-WRF': 0.1, 'SRTM-WRF-DA': 0.3}
    box_width = 0.16
    for site, var, ax, letter in panel_map:
        d = samples[(samples['site'] == site) & (samples['variable'] == var)].copy()
        if d.empty:
            ax.text(0.5, 0.5, 'No common-support data', transform=ax.transAxes, ha='center', va='center')
            P1_add_panel_label(ax, letter)
            continue
        expected_heights = len(P1_SITE_HEIGHTS[site])
        incomplete_hours = []
        for hour in range(24):
            gh = d[d['local_hour'] == hour]
            if gh.empty:
                incomplete_hours.append(hour)
                continue
            counts = [int(gh.loc[gh['case'] == case, 'height_m'].nunique()) for case in P1_CASE_ORDER]
            if len(set(counts)) != 1:
                warnings.warn(f'Hourly boxplot {site} {var} {hour:02d}:00 has unequal height counts across cases: {dict(zip(P1_CASE_ORDER, counts))}. The figure uses the available values, but inspect the coverage audit.')
            if min(counts) < expected_heights:
                incomplete_hours.append(hour)
        if incomplete_hours:
            warnings.warn(f'Hourly boxplot {site} {var}: not all {expected_heights} heights are available in hours {sorted(set(incomplete_hours))}. No data are padded; see 3_1_hourly_all_height_coverage_audit.csv.')
        for case in P1_CASE_ORDER:
            color = P1_CASE_STYLE[case]['color']
            positions = []
            data_groups = []
            med_x = []
            med_y = []
            for hour in range(24):
                vals = d[(d['case'] == case) & (d['local_hour'] == hour)]['hourly_error'].to_numpy(dtype=float)
                vals = vals[np.isfinite(vals)]
                if vals.size == 0:
                    continue
                pos = hour + offsets[case]
                positions.append(pos)
                data_groups.append(vals)
                med_x.append(pos)
                med_y.append(float(np.nanmedian(vals)))
            if data_groups:
                bp = ax.boxplot(data_groups, positions=positions, widths=box_width, patch_artist=True, showfliers=False, whis=1.5, manage_ticks=False, zorder=2, medianprops=dict(color='black', linewidth=0.75), whiskerprops=dict(color=color, linewidth=0.75), capprops=dict(color=color, linewidth=0.75), boxprops=dict(edgecolor=color, linewidth=0.85))
                for patch in bp['boxes']:
                    patch.set_facecolor(color)
                    patch.set_alpha(0.3)
                P1__plot_consecutive_hourly_medians(ax, med_x, med_y, color=color)
        ax.set_xlim(-0.7, 23.7)
        ax.set_xticks(np.arange(0, 24, 3))
        ax.set_xticklabels([f'{hh:02d}:00' for hh in range(0, 24, 3)])
        ax.grid(True, axis='y', alpha=0.18, linewidth=0.5)
        ax.grid(True, axis='x', alpha=0.08, linewidth=0.4)
        if var == 'WS':
            ax.set_ylabel('Hourly WS RMSE (m s$^{-1}$)')
            ax.set_title(f'{site} — Wind speed')
        else:
            ax.set_ylabel('Hourly WD cRMSE (°)')
            ax.set_title(f'{site} — Wind direction')
        P1_add_panel_label(ax, letter)
    axes[1, 0].set_xlabel('Local time (UTC+8)')
    axes[1, 1].set_xlabel('Local time (UTC+8)')
    legend_handles = [Patch(facecolor=P1_CASE_STYLE[case]['color'], edgecolor=P1_CASE_STYLE[case]['color'], alpha=0.34, label=case) for case in P1_CASE_ORDER]
    fig.legend(handles=legend_handles, loc='upper center', bbox_to_anchor=(0.5, 0.985), ncol=4, frameon=False, columnspacing=1.5, handlelength=1.8)
    fig.suptitle('Hourly error distributions across LiDAR heights', y=0.995, fontsize=15.0)
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.095, top=0.88, hspace=0.34, wspace=0.25)
    P1_save_figure(fig, 'Fig_6B_hourly_all_height_error_boxplots')

def P1_plot_diurnal_error_continuous(summary: pd.DataFrame) -> None:
    """2x2 continuous diurnal error curves with shaded vertical-range envelopes.

    Uses the SAME hourly height-specific RMSE/cRMSE values as Fig. 6B.
    Solid line = median across LiDAR heights.
    Shaded band = min-max range across LiDAR heights.
    No interpolation or padding across missing hours.
    """
    if summary is None or summary.empty:
        warnings.warn('Continuous hourly all-height error figure skipped because no summary was available.')
        return
    fig, axes = plt.subplots(2, 2, figsize=(15.0, 8.9), constrained_layout=False)
    panel_map = [('Site 1', 'WS', axes[0, 0], '(a)'), ('Site 1', 'WD', axes[0, 1], '(b)'), ('Site 2', 'WS', axes[1, 0], '(c)'), ('Site 2', 'WD', axes[1, 1], '(d)')]
    for site, var, ax, letter in panel_map:
        d = summary[(summary['site'] == site) & (summary['variable'] == var)].copy()
        if d.empty:
            ax.text(0.5, 0.5, 'No common-support data', transform=ax.transAxes, ha='center', va='center')
            P1_add_panel_label(ax, letter)
            continue
        for case in P1_CASE_ORDER:
            g = d[d['case'] == case].copy().sort_values('local_hour')
            if g.empty:
                continue
            x = pd.to_numeric(g['local_hour'], errors='coerce').to_numpy(float)
            y = pd.to_numeric(g['median'], errors='coerce').to_numpy(float)
            lo = pd.to_numeric(g['min'], errors='coerce').to_numpy(float)
            hi = pd.to_numeric(g['max'], errors='coerce').to_numpy(float)
            ok = np.isfinite(x) & np.isfinite(y) & np.isfinite(lo) & np.isfinite(hi)
            x, y, lo, hi = (x[ok], y[ok], lo[ok], hi[ok])
            if x.size == 0:
                continue
            order = np.argsort(x)
            x, y, lo, hi = (x[order], y[order], lo[order], hi[order])
            color = P1_CASE_STYLE[case]['color']
            cuts = np.where(np.diff(x) > 1.01)[0] + 1
            for xs, ys, los, his in zip(np.split(x, cuts), np.split(y, cuts), np.split(lo, cuts), np.split(hi, cuts)):
                ax.fill_between(xs, los, his, color=color, alpha=0.13, linewidth=0.0, zorder=1)
                ax.plot(xs, ys, color=color, linewidth=1.8, marker='o', markersize=3.0, zorder=3)
        ax.set_xlim(0, 23)
        ax.set_xticks(np.arange(0, 24, 3))
        ax.set_xticklabels([f'{hh:02d}:00' for hh in range(0, 24, 3)])
        ax.grid(True, axis='both', alpha=0.16, linewidth=0.5)
        if var == 'WS':
            ax.set_ylabel('Hourly WS RMSE (m s$^{-1}$)')
            ax.set_title(f'{site} — Wind speed')
        else:
            ax.set_ylabel('Hourly WD cRMSE (°)')
            ax.set_title(f'{site} — Wind direction')
        P1_add_panel_label(ax, letter)
    axes[1, 0].set_xlabel('Local time (UTC+8)')
    axes[1, 1].set_xlabel('Local time (UTC+8)')
    legend_handles = [Line2D([0], [0], color=P1_CASE_STYLE[case]['color'], linewidth=1.9, marker='o', markersize=4.0, label=case) for case in P1_CASE_ORDER]
    fig.legend(handles=legend_handles, loc='upper center', bbox_to_anchor=(0.5, 0.985), ncol=4, frameon=False, columnspacing=1.5, handlelength=2.2)
    fig.suptitle('Hourly error evolution across LiDAR heights', y=0.995, fontsize=15.0)
    fig.text(0.5, 0.955, 'Solid line: median across heights; shaded band: min–max range across heights', ha='center', va='top', fontsize=10.5)
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.095, top=0.865, hspace=0.34, wspace=0.25)
    P1_save_figure(fig, 'Fig_6C_hourly_all_height_error_continuous_range')

def P1_plot_fig5_error_metrics_only(summary: pd.DataFrame) -> None:
    """Fig. 5: 2×2 all-height error metrics with correlation merged into each panel.

    Rows: Site 1 / Site 2.
    Columns: wind speed / wind direction.

    In each panel:
      - MAE (or cMAE) and RMSE (or cRMSE) use the left y-axis.
      - Pearson r (WS) or circular r (WD) is shown as a third bar using the right y-axis.
    """
    if summary.empty:
        return
    fig, axes = plt.subplots(2, 2, figsize=(11.8, 7.6), constrained_layout=False)
    letters = [['(a)', '(b)'], ['(c)', '(d)']]
    x = np.arange(len(P1_CASE_ORDER), dtype=float)
    width = 0.23
    for r, site in enumerate(('Site 1', 'Site 2')):
        g = summary[summary['site'] == site].set_index('case').reindex(P1_CASE_ORDER)
        for c, variable in enumerate(('WS', 'WD')):
            ax = axes[r, c]
            ax_r = ax.twinx()
            if variable == 'WS':
                mae_col = 'WS_MAE_mps_mean_across_heights'
                rmse_col = 'WS_RMSE_mps_mean_across_heights'
                mae_sd = 'WS_MAE_mps_sd_across_heights'
                rmse_sd = 'WS_RMSE_mps_sd_across_heights'
                r_col = 'WS_Pearson_r_Fisher_mean'
                ylabel = 'WS error (m s$^{-1}$)'
                title = 'Wind speed'
                err_fmt = '{:.2f}'
                r_color = P1_METRIC_COLORS['WS_r']
            else:
                mae_col = 'WD_cMAE_deg_mean_across_heights'
                rmse_col = 'WD_cRMSE_deg_mean_across_heights'
                mae_sd = 'WD_cMAE_deg_sd_across_heights'
                rmse_sd = 'WD_cRMSE_deg_sd_across_heights'
                r_col = 'WD_circular_r_Fisher_mean'
                ylabel = 'WD circular error (°)'
                title = 'Wind direction'
                err_fmt = '{:.1f}'
                r_color = P1_METRIC_COLORS['WD_r']
            b1 = ax.bar(x - width, g[mae_col], width, yerr=g[mae_sd], capsize=3.0, color=P1_METRIC_COLORS['MAE'], edgecolor='black', linewidth=0.55, zorder=3)
            b2 = ax.bar(x, g[rmse_col], width, yerr=g[rmse_sd], capsize=3.0, color=P1_METRIC_COLORS['RMSE'], edgecolor='black', linewidth=0.55, zorder=3)
            br = ax_r.bar(x + width, g[r_col], width, color=r_color, edgecolor='black', linewidth=0.55, alpha=0.9, zorder=4)
            P1__bar_labels(ax, b1, err_fmt)
            P1__bar_labels(ax, b2, err_fmt)
            r_vals = [bar.get_height() for bar in br]
            r_labels = [f'{v:.2f}' if np.isfinite(v) else '' for v in r_vals]
            ax_r.bar_label(br, labels=r_labels, padding=2, fontsize=8.6)
            ax_r.set_ylim(-1.05, 1.05)
            ax_r.axhline(0.0, color='0.25', linewidth=0.7, zorder=1)
            if c == 1:
                ax_r.set_ylabel('Correlation coefficient')
            ax_r.tick_params(direction='out', length=3.8, width=0.85, colors=r_color)
            ax.set_ylabel(ylabel)
            ax.set_title(title)
            ax.set_xticks(x)
            ax.set_xticklabels(P1_CASE_ORDER, rotation=18, ha='right')
            ax.grid(True, axis='y', alpha=0.2, linewidth=0.55)
            ax.tick_params(direction='out', length=4.0, width=0.9)
            ax.margins(y=0.18)
            P1_add_panel_label(ax, f'{letters[r][c]} {site}')
    handles = [Patch(facecolor=P1_METRIC_COLORS['MAE'], edgecolor='black', label='MAE / cMAE'), Patch(facecolor=P1_METRIC_COLORS['RMSE'], edgecolor='black', label='RMSE / cRMSE'), Patch(facecolor=P1_METRIC_COLORS['WS_r'], edgecolor='black', label='WS Pearson r'), Patch(facecolor=P1_METRIC_COLORS['WD_r'], edgecolor='black', label='WD circular r')]
    fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, 0.992), ncol=4, frameon=False, columnspacing=1.5, handlelength=1.6)
    fig.subplots_adjust(left=0.075, right=0.925, bottom=0.13, top=0.88, hspace=0.42, wspace=0.34)
    P1_save_figure(fig, 'Fig_5_error_metrics_and_correlations_2x2')

def P1_plot_fig5_combined_metrics_and_da_improvement(summary: pd.DataFrame, improvements: pd.DataFrame) -> None:
    """Fig. 5: 2×4 layout.

    Top row: absolute all-height metrics in four 2×2-style panels
             (Site 1 WS, Site 1 WD, Site 2 WS, Site 2 WD), where
             MAE + RMSE stay on the left y-axis and correlation r is
             merged into the same panel as a BAR referenced to the right y-axis.
    Bottom row: height-resolved DA improvement relative to the corresponding no-DA run.
    """
    if summary.empty:
        return
    fig, axes = plt.subplots(2, 4, figsize=(17.4, 7.9), constrained_layout=False)
    letters = iter([f"({chr(ord('a') + i)})" for i in range(8)])
    x = np.arange(len(P1_CASE_ORDER), dtype=float)
    width = 0.23
    pair_specs = [('WRF -> WRF-DA', 'WRF-DA'), ('SRTM-WRF -> SRTM-WRF-DA', 'SRTM-WRF-DA')]
    top_specs = [('Site 1', 'WS'), ('Site 1', 'WD'), ('Site 2', 'WS'), ('Site 2', 'WD')]
    for c, (site, variable) in enumerate(top_specs):
        ax = axes[0, c]
        ax_r = ax.twinx()
        g = summary[summary['site'] == site].set_index('case').reindex(P1_CASE_ORDER)
        if variable == 'WS':
            mae_col = 'WS_MAE_mps_mean_across_heights'
            rmse_col = 'WS_RMSE_mps_mean_across_heights'
            mae_sd = 'WS_MAE_mps_sd_across_heights'
            rmse_sd = 'WS_RMSE_mps_sd_across_heights'
            r_col = 'WS_Pearson_r_Fisher_mean'
            ylabel = 'WS error (m s$^{-1}$)'
            title = f'{site} wind speed'
            err_fmt = '{:.2f}'
            r_color = P1_METRIC_COLORS['WS_r']
            r_label = 'WS Pearson r'
        else:
            mae_col = 'WD_cMAE_deg_mean_across_heights'
            rmse_col = 'WD_cRMSE_deg_mean_across_heights'
            mae_sd = 'WD_cMAE_deg_sd_across_heights'
            rmse_sd = 'WD_cRMSE_deg_sd_across_heights'
            r_col = 'WD_circular_r_Fisher_mean'
            ylabel = 'WD circular error (°)'
            title = f'{site} wind direction'
            err_fmt = '{:.1f}'
            r_color = P1_METRIC_COLORS['WD_r']
            r_label = 'WD circular r'
        if g[[mae_col, rmse_col]].notna().any().any():
            b1 = ax.bar(x - width, g[mae_col], width, yerr=g[mae_sd], capsize=3.0, color=P1_METRIC_COLORS['MAE'], edgecolor='black', linewidth=0.55, zorder=3)
            b2 = ax.bar(x, g[rmse_col], width, yerr=g[rmse_sd], capsize=3.0, color=P1_METRIC_COLORS['RMSE'], edgecolor='black', linewidth=0.55, zorder=3)
            P1__bar_labels(ax, b1, err_fmt)
            P1__bar_labels(ax, b2, err_fmt)
        else:
            ax.text(0.5, 0.5, 'No common four-case data', transform=ax.transAxes, ha='center', va='center')
        if r_col in g.columns and pd.to_numeric(g[r_col], errors='coerce').notna().any():
            b3 = ax_r.bar(x + width, g[r_col], width, color=r_color, edgecolor='black', linewidth=0.55, alpha=0.88, zorder=4)
            vals = [bar.get_height() for bar in b3]
            labels = [f'{v:.2f}' if np.isfinite(v) else '' for v in vals]
            ax_r.bar_label(b3, labels=labels, padding=2, fontsize=8.5)
        ax_r.set_ylim(-0.25, 1.02)
        ax_r.axhline(0.0, color='0.25', linewidth=0.75, zorder=1)
        ax_r.set_ylabel('Correlation coefficient' if c in (1, 3) else '')
        ax_r.tick_params(direction='out', length=3.8, width=0.85, colors=r_color)
        ax.set_ylabel(ylabel)
        ax.set_title(title)
        ax.set_xticks(x)
        ax.set_xticklabels(P1_CASE_ORDER, rotation=18, ha='right')
        ax.grid(True, axis='y', alpha=0.2, linewidth=0.55)
        ax.tick_params(direction='out', length=4.0, width=0.9)
        ax.margins(y=0.18)
        P1_add_panel_label(ax, f'{next(letters)}')
        if c == 0:
            ax.text(0.98, 0.95, r_label, transform=ax.transAxes, ha='right', va='top', fontsize=8.6, color=r_color)
        elif c == 1:
            ax.text(0.98, 0.95, r_label, transform=ax.transAxes, ha='right', va='top', fontsize=8.6, color=r_color)
        elif c == 2:
            ax.text(0.98, 0.95, r_label, transform=ax.transAxes, ha='right', va='top', fontsize=8.6, color=r_color)
        else:
            ax.text(0.98, 0.95, r_label, transform=ax.transAxes, ha='right', va='top', fontsize=8.6, color=r_color)
    bottom_specs = [('Site 1', 'WS_RMSE_reduction_pct', 'WS RMSE reduction (%)', 'Site 1 WS improvement'), ('Site 1', 'WD_cRMSE_reduction_pct', 'WD cRMSE reduction (%)', 'Site 1 WD improvement'), ('Site 2', 'WS_RMSE_reduction_pct', 'WS RMSE reduction (%)', 'Site 2 WS improvement'), ('Site 2', 'WD_cRMSE_reduction_pct', 'WD cRMSE reduction (%)', 'Site 2 WD improvement')]
    for c, (site, metric_col, ylabel, title) in enumerate(bottom_specs):
        ax = axes[1, c]
        gsite = improvements[improvements['site'] == site] if not improvements.empty else pd.DataFrame()
        if gsite.empty or metric_col not in gsite.columns:
            ax.text(0.5, 0.5, 'No DA-improvement data', transform=ax.transAxes, ha='center', va='center')
        else:
            for comparison, da_case in pair_specs:
                g = gsite[gsite['comparison'] == comparison].sort_values('height_m')
                if g.empty:
                    continue
                line_style = dict(P1_CASE_STYLE[da_case])
                line_style.update(marker='o', markersize=5.0, linewidth=1.8)
                ax.plot(g['height_m'], g[metric_col], label=comparison, zorder=4, **line_style)
            ax.axhline(0.0, color='0.35', linewidth=0.9)
        ax.set_title(title)
        ax.set_ylabel(ylabel)
        ax.set_xlabel('LiDAR height (m)')
        ax.grid(True, alpha=0.2, linewidth=0.55)
        ax.tick_params(direction='out', length=4.0, width=0.9)
        P1_add_panel_label(ax, f'{next(letters)}')
    handles = [Patch(facecolor=P1_METRIC_COLORS['MAE'], edgecolor='black', label='MAE / cMAE'), Patch(facecolor=P1_METRIC_COLORS['RMSE'], edgecolor='black', label='RMSE / cRMSE'), Patch(facecolor=P1_METRIC_COLORS['WS_r'], edgecolor='black', label='WS Pearson r'), Patch(facecolor=P1_METRIC_COLORS['WD_r'], edgecolor='black', label='WD circular r'), Line2D([0], [0], label='WRF → WRF-DA improvement', **{**P1_CASE_STYLE['WRF-DA'], 'marker': 'o', 'linewidth': 1.8}), Line2D([0], [0], label='SRTM-WRF → SRTM-WRF-DA improvement', **{**P1_CASE_STYLE['SRTM-WRF-DA'], 'marker': 'o', 'linewidth': 1.8})]
    fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, 0.992), ncol=6, frameon=False, columnspacing=1.2, handlelength=1.9)
    fig.subplots_adjust(left=0.055, right=0.988, bottom=0.09, top=0.84, hspace=0.42, wspace=0.42)
    P1_save_figure(fig, 'Fig_S3_1_combined_metrics_and_DA_improvement_2x4')

def P1_build_raw_selected_hour_data(selected_windows: pd.DataFrame, obs_by_site: Dict[str, pd.DataFrame]) -> Dict[str, Dict[str, pd.DataFrame]]:
    """Read only the selected one-hour interval at each source's ORIGINAL resolution."""
    out: Dict[str, Dict[str, pd.DataFrame]] = {}
    if selected_windows is None or selected_windows.empty:
        return out
    cfg_lookup = {(cfg.site, cfg.case): cfg for cfg in P1_build_case_configs()}
    da1_fig6_cfg = P1_CaseConfig(site='Site 1', case='WRF-DA-1h', base_dir=P1_YUSHE_WRF_DA_1H_DAY2_DIR, segments=[P1_YUSHE_WRF_DA_1H_SEGMENTS[1]])
    for _, row in selected_windows.iterrows():
        site = str(row['site'])
        start = pd.Timestamp(row['start_local_UTC8'])
        end = pd.Timestamp(row['end_exclusive_local_UTC8'])
        h = int(P1_REPRESENTATIVE_HEIGHT[site])
        out[site] = {}
        if site == 'Site 1':
            obs = obs_by_site.get(site, pd.DataFrame())
            if not obs.empty and f'OBS_WS_{h}' in obs.columns:
                out[site]['OBS'] = obs[(obs.index >= start) & (obs.index < end)][[f'OBS_WS_{h}']].copy()
        else:
            try:
                out[site]['OBS'] = P1_read_mile_observations_raw_window(start, end, h)
            except Exception as exc:
                warnings.warn(f'Raw Site-2 OBS selected-hour read failed: {exc}')
        for case in P1_CASE_ORDER:
            cfg = cfg_lookup.get((site, case))
            if cfg is None:
                continue
            try:
                d = P1_read_raw_case(cfg, [h], start_local=start, end_local=end, output_prefix=case)
                if not d.empty:
                    out[site][case] = d
            except Exception as exc:
                warnings.warn(f'Raw selected-hour read failed for {site} {case}: {exc}')
        if site == 'Site 1':
            try:
                d = P1_read_raw_case(da1_fig6_cfg, [h], start_local=start, end_local=end, output_prefix='WRF-DA-1h')
                if not d.empty:
                    out[site]['WRF-DA-1h'] = d
                    cadence_s = np.nan if len(d) < 2 else float(np.nanmedian(np.diff(d.index.view('i8'))) / 1000000000.0)
                    print(f'  Fig.6 Site 1 WRF-DA (1 h) raw: N={len(d)}, time={d.index.min()} .. {d.index.max()}, cadence={cadence_s:.3f} s, dir={P1_YUSHE_WRF_DA_1H_DAY2_DIR}')
                else:
                    warnings.warn(f'Fig.6 Site 1 WRF-DA (1 h) returned zero samples from {P1_YUSHE_WRF_DA_1H_DAY2_DIR} for {start} .. {end}.')
            except Exception as exc:
                warnings.warn(f'Raw selected-hour read failed for Site 1 WRF-DA (1 h), Dec-22 directory={P1_YUSHE_WRF_DA_1H_DAY2_DIR}: {exc}')
    return out

def P1_export_raw_selected_hour_data(raw_selected: Dict[str, Dict[str, pd.DataFrame]]) -> pd.DataFrame:
    audit = []
    for site, series_map in raw_selected.items():
        h = P1_REPRESENTATIVE_HEIGHT[site]
        pieces = []
        for label, d in series_map.items():
            if d.empty:
                continue
            if label == 'OBS':
                col = f'OBS_WS_{h}'
            elif label == 'WRF-DA-1h':
                col = f'WRF-DA-1h_WS_{h}'
            else:
                col = f'{label}_WS_{h}'
            if col not in d.columns:
                continue
            s = d[col].rename(label)
            pieces.append(s)
            audit.append({'site': site, 'series': label, 'height_m': h, 'n_native_samples_in_selected_hour': int(len(s)), 'start_local_UTC8': s.index.min(), 'end_local_UTC8': s.index.max(), 'native_cadence_s': np.nan if len(s) < 2 else float(np.nanmedian(np.diff(s.index.view('i8'))) / 1000000000.0)})
        if pieces:
            joined = pd.concat(pieces, axis=1).sort_index()
            joined.to_csv(P1_OUTPUT_DIR / f"3_1_{site.replace(' ', '')}_selected_1h_RAW_resolution.csv", encoding='utf-8-sig')
    return pd.DataFrame(audit)

def P1_plot_fig7_selected_1h_raw_response(selected_windows: pd.DataFrame, raw_selected: Dict[str, Dict[str, pd.DataFrame]]) -> None:
    """Fig. 7: selected 1 h WS response at each source's native temporal resolution."""
    if selected_windows is None or selected_windows.empty:
        return
    fig, axes = plt.subplots(1, 2, figsize=(13.4, 4.8), constrained_layout=False)
    extra_style = dict(color='#7A3E00', linestyle='--', linewidth=2.0)
    for i, site in enumerate(('Site 1', 'Site 2')):
        ax = axes[i]
        h = P1_REPRESENTATIVE_HEIGHT[site]
        sel = selected_windows[selected_windows['site'] == site]
        if sel.empty or site not in raw_selected:
            ax.text(0.5, 0.5, 'No selected raw-resolution window', transform=ax.transAxes, ha='center', va='center')
            continue
        row = sel.iloc[0]
        start = pd.Timestamp(row['start_local_UTC8'])
        end = pd.Timestamp(row['end_exclusive_local_UTC8'])
        series_map = raw_selected[site]
        if 'OBS' in series_map:
            d = series_map['OBS']
            col = f'OBS_WS_{h}'
            if col in d.columns:
                ax.plot(d.index, d[col], label='OBS', zorder=10, **P1_OBS_STYLE)
        for case in P1_CASE_ORDER:
            d = series_map.get(case, pd.DataFrame())
            col = f'{case}_WS_{h}'
            if not d.empty and col in d.columns:
                label = 'WRF-DA (10 min)' if case == 'WRF-DA' else case
                ax.plot(d.index, d[col], label=label, zorder=4, **P1_CASE_STYLE[case])
        if site == 'Site 1':
            d = series_map.get('WRF-DA-1h', pd.DataFrame())
            col = f'WRF-DA-1h_WS_{h}'
            if not d.empty and col in d.columns:
                ax.plot(d.index, d[col], label='WRF-DA (1 h, Site 1 only)', zorder=6, **extra_style)
        ax.set_xlim(start, end)
        ax.set_ylabel('WS (m s$^{-1}$)')
        ax.set_xlabel('Local time (UTC+8)')
        date_label = start.strftime('%d %b %Y')
        time_label = f"{start.strftime('%H:%M')}–{end.strftime('%H:%M')}"
        ax.set_title(f'{site}, {h} m — {date_label}, {time_label}')
        P1_setup_time_axis(ax, minticks=4, maxticks=7)
        ax.grid(True, alpha=0.18, linewidth=0.5)
        P1_add_panel_label(ax, f"({'ab'[i]})")
    hnd, lbl = axes[0].get_legend_handles_labels()
    h2, l2 = axes[1].get_legend_handles_labels()
    seen = set(lbl)
    for hh, ll in zip(h2, l2):
        if ll not in seen:
            hnd.append(hh)
            lbl.append(ll)
            seen.add(ll)
    if hnd:
        fig.legend(hnd, lbl, loc='upper center', bbox_to_anchor=(0.5, 0.995), ncol=min(6, len(lbl)), frameon=False, columnspacing=1.15, handlelength=2.2)
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.15, top=0.8, wspace=0.22)
    P1_save_figure(fig, 'Fig_7_selected_1h_RAW_resolution_response')

def P1_build_and_plot_site2_standalone_raw_windows(obs_by_site: Dict[str, pd.DataFrame]) -> None:
    """Generate two standalone Site-2 native-resolution WS figures.

    Requested windows:
      * 17 Sep 2023, 02:00-03:00 LT
      * 17 Sep 2023, 04:00-05:00 LT

    This helper deliberately reuses ``build_raw_selected_hour_data`` so the OBS
    and all four model cases are read with exactly the same native-resolution
    logic as the existing selected-hour figure.  No full-period metric or
    selected-window logic is modified.
    """
    if 'Site 2' not in obs_by_site:
        return
    site = 'Site 2'
    h = P1_REPRESENTATIVE_HEIGHT[site]
    for tag, start, end in P1_SITE2_STANDALONE_WINDOWS:
        tmp_selected = pd.DataFrame([{'site': site, 'height_m': h, 'duration': '1h', 'start_local_UTC8': start, 'end_exclusive_local_UTC8': end, 'n_10min': 6, 'selection_rule': 'user-specified standalone Site-2 comparison window'}])
        raw_tmp = P1_build_raw_selected_hour_data(tmp_selected, obs_by_site)
        series_map = raw_tmp.get(site, {})
        if not series_map:
            warnings.warn(f'Site 2 standalone raw window {start} .. {end}: no data available.')
            continue
        pieces = []
        for label, d in series_map.items():
            if d is None or d.empty:
                continue
            if label == 'OBS':
                col = f'OBS_WS_{h}'
            else:
                col = f'{label}_WS_{h}'
            if col in d.columns:
                pieces.append(d[col].rename(label))
        if pieces:
            pd.concat(pieces, axis=1).sort_index().to_csv(P1_OUTPUT_DIR / f'3_1_Site2_{tag}_RAW_resolution.csv', encoding='utf-8-sig')
        fig, ax = plt.subplots(1, 1, figsize=(7.2, 4.8), constrained_layout=False)
        if 'OBS' in series_map:
            d = series_map['OBS']
            col = f'OBS_WS_{h}'
            if col in d.columns:
                ax.plot(d.index, d[col], label='OBS', zorder=10, **P1_OBS_STYLE)
        for case in P1_CASE_ORDER:
            d = series_map.get(case, pd.DataFrame())
            col = f'{case}_WS_{h}'
            if not d.empty and col in d.columns:
                label = 'WRF-DA (10 min)' if case == 'WRF-DA' else case
                ax.plot(d.index, d[col], label=label, zorder=4, **P1_CASE_STYLE[case])
        ax.set_xlim(start, end)
        ax.set_ylabel('WS (m s$^{-1}$)')
        ax.set_xlabel('Local time (UTC+8)')
        date_label = start.strftime('%d %b %Y')
        time_label = f"{start.strftime('%H:%M')}–{end.strftime('%H:%M')}"
        ax.set_title(f'Site 2, {h} m — {date_label}, {time_label}')
        P1_setup_time_axis(ax, minticks=5, maxticks=7)
        ax.grid(True, alpha=0.18, linewidth=0.5)
        hnd, lbl = ax.get_legend_handles_labels()
        if hnd:
            fig.legend(hnd, lbl, loc='upper center', bbox_to_anchor=(0.5, 0.995), ncol=min(5, len(lbl)), frameon=False, columnspacing=1.15, handlelength=2.2)
        fig.subplots_adjust(left=0.12, right=0.985, bottom=0.16, top=0.8)
        P1_save_figure(fig, f'Fig_7_Site2_{tag}_RAW_resolution_response')

def P1_plot_fig8_raw_da_adjustment_times(summary: pd.DataFrame, response_composite: pd.DataFrame) -> None:
    """Fig. 8: native-resolution DA response and adjustment timescale (2×2).

    (a) Event-centered normalized response at the representative Site-1 height.
    (b) T_onset versus height.
    (c) T50 versus height.
    (d) T90 versus height.

    Median curves/points are shown together with Q25–Q75 uncertainty bands.
    """
    if (summary is None or summary.empty) and (response_composite is None or response_composite.empty):
        return
    fig, axes = plt.subplots(2, 2, figsize=(11.3, 8.0), constrained_layout=False)
    scheme_style = {'WRF-DA 10 min': dict(color=P1_CASE_STYLE['WRF-DA']['color'], linestyle='-', marker='o', linewidth=1.9), 'WRF-DA 1 h': dict(color='#7A3E00', linestyle='--', marker='s', linewidth=1.9)}
    ax = axes[0, 0]
    rep_h = P1_REPRESENTATIVE_HEIGHT['Site 1']
    if response_composite is not None and (not response_composite.empty):
        max_t90 = np.nan
        if summary is not None and (not summary.empty):
            grep = summary[summary['height_m'] == rep_h]
            vals = pd.to_numeric(grep.get('T90_min_median', pd.Series(dtype=float)), errors='coerce')
            if vals.notna().any():
                max_t90 = float(vals.max())
        xmax = 12.0
        if np.isfinite(max_t90):
            xmax = min(60.0, max(12.0, 1.25 * max_t90))
        for scheme in ('WRF-DA 10 min', 'WRF-DA 1 h'):
            g = response_composite[response_composite['DA_scheme'] == scheme].sort_values('elapsed_min')
            if g.empty:
                continue
            x = pd.to_numeric(g['elapsed_min'], errors='coerce').to_numpy(dtype=float)
            med = pd.to_numeric(g['response_median'], errors='coerce').to_numpy(dtype=float)
            q25 = pd.to_numeric(g['response_q25'], errors='coerce').to_numpy(dtype=float)
            q75 = pd.to_numeric(g['response_q75'], errors='coerce').to_numpy(dtype=float)
            ok = np.isfinite(x) & np.isfinite(med) & np.isfinite(q25) & np.isfinite(q75)
            if not np.any(ok):
                continue
            st = scheme_style[scheme]
            ax.plot(x[ok], med[ok], color=st['color'], linestyle=st['linestyle'], linewidth=st['linewidth'], label=scheme)
            ax.fill_between(x[ok], q25[ok], q75[ok], color=st['color'], alpha=0.16, linewidth=0)
        ax.axhline(0.5, color='0.45', linestyle='--', linewidth=0.9)
        ax.axhline(0.9, color='0.45', linestyle=':', linewidth=0.9)
        ax.text(0.985, 0.5, '50%', transform=ax.get_yaxis_transform(), ha='right', va='bottom', fontsize=8.6, color='0.35')
        ax.text(0.985, 0.9, '90%', transform=ax.get_yaxis_transform(), ha='right', va='bottom', fontsize=8.6, color='0.35')
        ax.set_xlim(0.0, xmax)
        ax.set_xlabel('Elapsed time after DA update (min)')
        ax.set_ylabel('Normalized DA response')
        ax.set_title(f'Event-centered response, Site 1 ({rep_h} m)')
    else:
        ax.text(0.5, 0.5, 'No valid raw-response composite', transform=ax.transAxes, ha='center', va='center')
        ax.set_xlabel('Elapsed time after DA update (min)')
        ax.set_ylabel('Normalized DA response')
        ax.set_title(f'Event-centered response, Site 1 ({rep_h} m)')
    P1_add_panel_label(ax, '(a)')
    ax.grid(True, alpha=0.18, linewidth=0.5)
    specs = [(axes[0, 1], 'T_onset_min', '$T_{onset}$ (min)', 'Response onset time', '(b)'), (axes[1, 0], 'T50_min', '$T_{50}$ (min)', '50% adjustment time', '(c)'), (axes[1, 1], 'T90_min', '$T_{90}$ (min)', '90% adjustment time', '(d)')]
    if summary is not None and (not summary.empty):
        for ax, base, ylabel, title, panel in specs:
            for scheme in ('WRF-DA 10 min', 'WRF-DA 1 h'):
                g = summary[summary['DA_scheme'] == scheme].sort_values('height_m')
                if g.empty:
                    continue
                x = pd.to_numeric(g['height_m'], errors='coerce').to_numpy(dtype=float)
                med = pd.to_numeric(g[f'{base}_median'], errors='coerce').to_numpy(dtype=float)
                q25 = pd.to_numeric(g[f'{base}_q25'], errors='coerce').to_numpy(dtype=float)
                q75 = pd.to_numeric(g[f'{base}_q75'], errors='coerce').to_numpy(dtype=float)
                ok = np.isfinite(x) & np.isfinite(med) & np.isfinite(q25) & np.isfinite(q75)
                if not np.any(ok):
                    continue
                st = scheme_style[scheme]
                ax.plot(x[ok], med[ok], color=st['color'], linestyle=st['linestyle'], marker=st['marker'], markersize=5.0, linewidth=st['linewidth'], label=scheme)
                ax.fill_between(x[ok], q25[ok], q75[ok], color=st['color'], alpha=0.14, linewidth=0)
            ax.set_xlabel('LiDAR height (m)')
            ax.set_ylabel(ylabel)
            ax.set_title(title)
            ax.grid(True, alpha=0.2, linewidth=0.55)
            ax.tick_params(direction='out', length=4, width=0.9)
            P1_add_panel_label(ax, panel)
    handles = []
    labels = []
    for ax in axes.flat:
        h, l = ax.get_legend_handles_labels()
        for hh, ll in zip(h, l):
            if ll not in labels:
                handles.append(hh)
                labels.append(ll)
    if handles:
        fig.legend(handles, labels, loc='upper center', bbox_to_anchor=(0.5, 0.992), ncol=min(2, len(labels)), frameon=False, columnspacing=2.0, handlelength=2.7)
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.095, top=0.88, hspace=0.34, wspace=0.27)
    P1_save_figure(fig, 'Fig_8_RAW_DA_response_and_adjustment_timescale_2x2')

def P1_plot_fig6_adjustment_and_short_response(rolling_by_site: Dict[str, pd.DataFrame], selected_windows: pd.DataFrame, obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]], adjustment_times: pd.DataFrame) -> None:
    """Simplified main Fig. 6.

    Top row: WS adjustment diagnostic only (one panel per site).
    Bottom row: selected good-performance 1 h WS response (one panel per site).
    WD adjustment is exported separately as a supplementary diagnostic to keep the main
    figure readable.
    """
    fig, axes = plt.subplots(2, 2, figsize=(10.8, 7.2), constrained_layout=False)
    letters = [['(a)', '(b)'], ['(c)', '(d)']]
    pair_specs = [('WRF', 'WRF-DA', 'WRF → WRF-DA'), ('SRTM-WRF', 'SRTM-WRF-DA', 'SRTM-WRF → SRTM-WRF-DA')]
    for c, site in enumerate(('Site 1', 'Site 2')):
        h = P1_REPRESENTATIVE_HEIGHT[site]
        rolling = rolling_by_site.get(site, pd.DataFrame())
        red = P1_compute_rolling_pair_reduction(rolling, metric='RMSE', window='1h', percent=True)
        ax = axes[0, c]
        if red.empty:
            ax.text(0.5, 0.5, 'No common data', transform=ax.transAxes, ha='center', va='center')
        else:
            for ref, da, label in pair_specs:
                col = f'{ref}_to_{da}_WS_RMSE_reduction_pct'
                if col in red.columns:
                    ax.plot(red.index, red[col], label=label, **P1_CASE_STYLE[da])
            ax.axhline(0.0, color='0.35', linewidth=0.9)
            if adjustment_times is not None and (not adjustment_times.empty):
                a = adjustment_times[(adjustment_times['site'] == site) & (adjustment_times['variable'] == 'WS') & (adjustment_times['threshold_reduction_pct'] == P1_MAIN_ADJUSTMENT_THRESHOLD_PCT)]
                for _, rr in a.iterrows():
                    t = rr['adjustment_diagnostic_timestamp_local_UTC8']
                    if pd.notna(t):
                        da_case = 'WRF-DA' if str(rr['comparison']).startswith('WRF ->') else 'SRTM-WRF-DA'
                        ax.axvline(pd.Timestamp(t), linewidth=1.0, color=P1_CASE_STYLE[da_case]['color'], alpha=0.75)
        ax.set_xlim(*P1_EVALUATION_WINDOWS[site])
        ax.set_ylabel('1 h WS RMSE reduction (%)')
        P1_setup_time_axis(ax)
        P1_add_panel_label(ax, f'{letters[0][c]} {site}, {h} m')
        ax = axes[1, c]
        sel = selected_windows[selected_windows['site'] == site] if selected_windows is not None and (not selected_windows.empty) else pd.DataFrame()
        if sel.empty or site not in obs_by_site:
            ax.text(0.5, 0.5, 'No selected 1 h period', transform=ax.transAxes, ha='center', va='center')
        else:
            row = sel.iloc[0]
            d = P1_extract_selected_window_common(site, obs_by_site[site], models_by_site.get(site, {}), row, 'WS')
            if not d.empty:
                ax.plot(d.index, d['OBS'], label='OBS', marker='o', markersize=4.0, zorder=8, **P1_OBS_STYLE)
                for case in P1_CASE_ORDER:
                    ax.plot(d.index, d[case], label=case, marker='o', markersize=3.2, **P1_CASE_STYLE[case])
                ax.set_xlim(pd.Timestamp(row['start_local_UTC8']), pd.Timestamp(row['end_exclusive_local_UTC8']))
            P1_setup_time_axis(ax, minticks=3, maxticks=7)
        ax.set_ylabel('WS (m s$^{-1}$)')
        ax.set_xlabel('Local time (UTC+8)')
        P1_add_panel_label(ax, f'{letters[1][c]} {site}, selected 1 h')
    pair_handles = [Line2D([0], [0], label='WRF → WRF-DA', **P1_CASE_STYLE['WRF-DA']), Line2D([0], [0], label='SRTM-WRF → SRTM-WRF-DA', **P1_CASE_STYLE['SRTM-WRF-DA'])]
    fig.legend(handles=pair_handles, loc='upper center', bbox_to_anchor=(0.5, 0.995), ncol=2, frameon=False, columnspacing=2.2, handlelength=2.6)
    fig.legend(handles=P1_case_legend_handles(), loc='lower center', bbox_to_anchor=(0.5, 0.002), ncol=5, frameon=False, columnspacing=1.15, handlelength=2.3)
    fig.subplots_adjust(left=0.09, right=0.985, bottom=0.105, top=0.91, hspace=0.42, wspace=0.24)
    P1_save_figure(fig, 'Fig_6_WS_adjustment_and_selected_1h_response')

def P1_plot_supplement_wd_adjustment(rolling_by_site: Dict[str, pd.DataFrame], adjustment_times: pd.DataFrame) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(9.6, 6.5), constrained_layout=False)
    pair_specs = [('WRF', 'WRF-DA', 'WRF → WRF-DA'), ('SRTM-WRF', 'SRTM-WRF-DA', 'SRTM-WRF → SRTM-WRF-DA')]
    for i, site in enumerate(('Site 1', 'Site 2')):
        ax = axes[i]
        rolling = rolling_by_site.get(site, pd.DataFrame())
        red = P1_compute_rolling_pair_reduction(rolling, metric='RMSE', window='1h', percent=True)
        if red.empty:
            ax.text(0.5, 0.5, 'No common data', transform=ax.transAxes, ha='center', va='center')
        else:
            for ref, da, label in pair_specs:
                col = f'{ref}_to_{da}_WD_RMSE_reduction_pct'
                if col in red.columns:
                    ax.plot(red.index, red[col], label=label, **P1_CASE_STYLE[da])
            ax.axhline(0.0, color='0.35', linewidth=0.9)
        ax.set_xlim(*P1_EVALUATION_WINDOWS[site])
        ax.set_ylabel(f'{site}\n1 h WD cRMSE reduction (%)')
        P1_setup_time_axis(ax)
    axes[-1].set_xlabel('Local time (UTC+8)')
    fig.legend(handles=[Line2D([0], [0], label='WRF → WRF-DA', **P1_CASE_STYLE['WRF-DA']), Line2D([0], [0], label='SRTM-WRF → SRTM-WRF-DA', **P1_CASE_STYLE['SRTM-WRF-DA'])], loc='upper center', bbox_to_anchor=(0.5, 0.995), ncol=2, frameon=False)
    fig.subplots_adjust(left=0.13, right=0.985, bottom=0.1, top=0.91, hspace=0.36)
    P1_save_figure(fig, 'Fig_S3_1_WD_adjustment_diagnostic')

def P1_plot_fig6_height_resolved_rmse(metrics: pd.DataFrame) -> None:
    """Fig. 6: WS RMSE and WD cRMSE versus LiDAR height (2×2)."""
    if metrics.empty:
        return
    fig, axes = plt.subplots(2, 2, figsize=(10.8, 7.8), sharex='row', constrained_layout=False)
    letters = [['(a)', '(b)'], ['(c)', '(d)']]
    for r, site in enumerate(('Site 1', 'Site 2')):
        gsite = metrics[metrics['site'] == site]
        for case in P1_CASE_ORDER:
            g = gsite[gsite['case'] == case].sort_values('height_m')
            if g.empty:
                continue
            axes[r, 0].plot(g['height_m'], g['WS_RMSE_mps'], marker='o', markersize=5.0, label=case, **P1_CASE_STYLE[case])
            axes[r, 1].plot(g['height_m'], g['WD_cRMSE_deg'], marker='o', markersize=5.0, label=case, **P1_CASE_STYLE[case])
        axes[r, 0].set_ylabel(f'{site}\nWS RMSE (m s$^{{-1}}$)')
        axes[r, 1].set_ylabel(f'{site}\nWD cRMSE (°)')
        P1_add_panel_label(axes[r, 0], letters[r][0])
        P1_add_panel_label(axes[r, 1], letters[r][1])
        for ax in axes[r, :]:
            ax.grid(True, alpha=0.2, linewidth=0.55)
            ax.tick_params(direction='out', length=4.0, width=0.9)
    axes[0, 0].set_title('Wind speed')
    axes[0, 1].set_title('Wind direction')
    axes[-1, 0].set_xlabel('LiDAR height (m)')
    axes[-1, 1].set_xlabel('LiDAR height (m)')
    h, l = axes[0, 0].get_legend_handles_labels()
    if h:
        fig.legend(h, l, loc='upper center', bbox_to_anchor=(0.5, 0.995), ncol=4, frameon=False, columnspacing=1.5, handlelength=2.1)
    fig.subplots_adjust(left=0.1, right=0.985, bottom=0.1, top=0.89, hspace=0.34, wspace=0.25)
    P1_save_figure(fig, 'Fig_6_height_resolved_RMSE_cRMSE_2x2')

def P1_plot_supplement_da_improvement_by_height(improvements: pd.DataFrame) -> None:
    """Supplement: DA improvement relative to each corresponding no-DA run (2×2)."""
    if improvements.empty:
        return
    fig, axes = plt.subplots(2, 2, figsize=(10.8, 7.8), sharex='row', constrained_layout=False)
    letters = [['(a)', '(b)'], ['(c)', '(d)']]
    pair_specs = [('WRF -> WRF-DA', 'WRF-DA', 'WRF → WRF-DA'), ('SRTM-WRF -> SRTM-WRF-DA', 'SRTM-WRF-DA', 'SRTM-WRF → SRTM-WRF-DA')]
    for r, site in enumerate(('Site 1', 'Site 2')):
        gsite = improvements[improvements['site'] == site]
        for comparison, da_case, label in pair_specs:
            g = gsite[gsite['comparison'] == comparison].sort_values('height_m')
            if g.empty:
                continue
            style = dict(P1_CASE_STYLE[da_case])
            style.update(marker='o', markersize=5.0, linewidth=1.8)
            axes[r, 0].plot(g['height_m'], g['WS_RMSE_reduction_pct'], label=label, **style)
            axes[r, 1].plot(g['height_m'], g['WD_cRMSE_reduction_pct'], label=label, **style)
        axes[r, 0].axhline(0.0, color='0.35', linewidth=0.85)
        axes[r, 1].axhline(0.0, color='0.35', linewidth=0.85)
        axes[r, 0].set_ylabel(f'{site}\nWS RMSE reduction (%)')
        axes[r, 1].set_ylabel(f'{site}\nWD cRMSE reduction (%)')
        P1_add_panel_label(axes[r, 0], letters[r][0])
        P1_add_panel_label(axes[r, 1], letters[r][1])
        for ax in axes[r, :]:
            ax.grid(True, alpha=0.2, linewidth=0.55)
            ax.tick_params(direction='out', length=4.0, width=0.9)
    axes[0, 0].set_title('Wind speed DA improvement')
    axes[0, 1].set_title('Wind direction DA improvement')
    axes[-1, 0].set_xlabel('LiDAR height (m)')
    axes[-1, 1].set_xlabel('LiDAR height (m)')
    h, l = axes[0, 0].get_legend_handles_labels()
    if h:
        fig.legend(h, l, loc='upper center', bbox_to_anchor=(0.5, 0.995), ncol=2, frameon=False, columnspacing=2.0, handlelength=2.4)
    fig.subplots_adjust(left=0.1, right=0.985, bottom=0.1, top=0.89, hspace=0.34, wspace=0.25)
    P1_save_figure(fig, 'Fig_S3_1_DA_improvement_by_height_2x2')

def P1_plot_selected_1h_standalone(selected_windows: pd.DataFrame, obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]]) -> None:
    if selected_windows.empty:
        return
    fig, axes = plt.subplots(2, 1, figsize=(9.6, 6.4), constrained_layout=False)
    for i, site in enumerate(('Site 1', 'Site 2')):
        ax = axes[i]
        sel = selected_windows[selected_windows['site'] == site]
        if sel.empty:
            ax.text(0.5, 0.5, 'No data', transform=ax.transAxes, ha='center', va='center')
            continue
        row = sel.iloc[0]
        d = P1_extract_selected_window_common(site, obs_by_site[site], models_by_site.get(site, {}), row, 'WS')
        ax.plot(d.index, d['OBS'], label='OBS', marker='o', markersize=4.3, **P1_OBS_STYLE)
        for case in P1_CASE_ORDER:
            ax.plot(d.index, d[case], label=case, marker='o', markersize=3.4, **P1_CASE_STYLE[case])
        ax.set_ylabel(f'{site}\nWS (m s$^{{-1}}$)')
        ax.set_xlim(pd.Timestamp(row['start_local_UTC8']), pd.Timestamp(row['end_exclusive_local_UTC8']))
        P1_setup_time_axis(ax, minticks=3, maxticks=7)
    axes[-1].set_xlabel('Local time (UTC+8)')
    fig.legend(handles=P1_case_legend_handles(), loc='upper center', bbox_to_anchor=(0.5, 0.995), ncol=5, frameon=False)
    fig.subplots_adjust(left=0.11, right=0.985, bottom=0.11, top=0.91, hspace=0.34)
    P1_save_figure(fig, 'Fig_S3_1_selected_1h_WS_response')

def P1_export_main_timeseries_data(obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]]) -> None:
    for site in ('Site 1', 'Site 2'):
        if site not in obs_by_site:
            continue
        h = P1_MAIN_FIGURE_HEIGHT[site]
        obs = obs_by_site[site]
        models = models_by_site.get(site, {})
        pieces = []
        for var in ('WS', 'WD'):
            ocol = f'OBS_{var}_{h}'
            if ocol in obs.columns:
                pieces.append(P1_clip_to_evaluation_window(obs[[ocol]], site).rename(columns={ocol: f'{var}_OBS'}))
            for case in P1_CASE_ORDER:
                dcase = models.get(case, pd.DataFrame())
                col = f'{case}_{var}_{h}'
                if col in dcase.columns:
                    pieces.append(P1_clip_to_evaluation_window(dcase[[col]], site).rename(columns={col: f'{var}_{case}'}))
        if pieces:
            d = pd.concat(pieces, axis=1).sort_index()
            d.index.name = 'time_local_UTC8'
            d.to_csv(P1_OUTPUT_DIR / f"3_1_{site.replace(' ', '')}_{h}m_Fig4_actual_support_timeseries.csv", encoding='utf-8-sig')
        ws = P1_enforce_common_time_support(site, obs, models, h, 'WS')
        wd = P1_enforce_common_time_support(site, obs, models, h, 'WD')
        if not ws.empty or not wd.empty:
            dc = ws.add_prefix('WS_').join(wd.add_prefix('WD_'), how='outer')
            dc.index.name = 'time_local_UTC8'
            dc.to_csv(P1_OUTPUT_DIR / f"3_1_{site.replace(' ', '')}_{h}m_METRICS_common_support_timeseries.csv", encoding='utf-8-sig')

def P1_export_selected_window_timeseries(selected: pd.DataFrame, obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]]) -> None:
    if selected.empty:
        return
    for _, row in selected.iterrows():
        site = str(row['site'])
        d = P1_extract_selected_window_common(site, obs_by_site[site], models_by_site.get(site, {}), row, 'WS')
        if d.empty:
            continue
        d.index.name = 'time_local_UTC8'
        d.to_csv(P1_OUTPUT_DIR / f"3_1_{site.replace(' ', '')}_selected_1h_WS_timeseries.csv", encoding='utf-8-sig')

def P1_build_run_manifest(obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]]) -> pd.DataFrame:
    rows = []
    for site in ('Site 1', 'Site 2'):
        dirs = P1_YUSHE_CASE_DIRS if site == 'Site 1' else P1_MILE_CASE_DIRS
        for case in P1_CASE_ORDER:
            d = models_by_site.get(site, {}).get(case)
            rows.append({'site': site, 'case': case, 'configured_path': str(dirs[case]), 'case_loaded': bool(d is not None and (not d.empty)), 'broad_bookkeeping_start_UTC': P1_SIMULATION_PERIOD_UTC[site][0], 'broad_bookkeeping_end_UTC': P1_SIMULATION_PERIOD_UTC[site][1], 'model_spinup_h_from_manuscript': P1_MODEL_SPINUP_H, 'DA_namelist_start_UTC': P1_DA_NAMELIST_START_UTC[site] if case in ('WRF-DA', 'SRTM-WRF-DA') else pd.NaT, 'DA_namelist_start_local_UTC8': P1_DA_NAMELIST_START_LOCAL_UTC8[site] if case in ('WRF-DA', 'SRTM-WRF-DA') else pd.NaT, 'evaluation_start_local_UTC8': P1_EVALUATION_WINDOWS[site][0], 'evaluation_end_exclusive_local_UTC8': P1_EVALUATION_WINDOWS[site][1], 'configuration_note': P1_CASE_CONFIGURATION_NOTE[site, case], 'LiDAR_input_interval_min': P1_COMPARISON_CADENCE_MIN if case in ('WRF-DA', 'SRTM-WRF-DA') else np.nan, 'temporal_half_window_h': P1_TEMPORAL_HALF_WINDOW_H.get(case, np.nan), 'temporal_half_window_min': 60.0 * P1_TEMPORAL_HALF_WINDOW_H[case] if case in P1_TEMPORAL_HALF_WINDOW_H else np.nan, 'model_first_time': pd.NaT if d is None or d.empty else d.index.min(), 'model_last_time': pd.NaT if d is None or d.empty else d.index.max(), 'model_n_10min': 0 if d is None else len(d), 'obs_n_rows_after_clip': 0 if site not in obs_by_site else len(obs_by_site[site])})
    return pd.DataFrame(rows)

def P1_write_methodology_consistency_csv() -> None:
    rows = []
    for site in ('Site 1', 'Site 2'):
        start, end = P1_EVALUATION_WINDOWS[site]
        rows.append({'site': site, 'evaluation_start_local_UTC8': start, 'evaluation_end_exclusive_local_UTC8': end, 'evaluation_duration_h': (end - start).total_seconds() / 3600.0, 'model_spinup_h': P1_MODEL_SPINUP_H, 'DA_namelist_start_UTC': P1_DA_NAMELIST_START_UTC[site], 'DA_namelist_start_local_UTC8': P1_DA_NAMELIST_START_LOCAL_UTC8[site], 'first_assimilated_reference_local_UTC8': P1_FIRST_ASSIMILATED_OBS_LOCAL[site], 'LiDAR_input_interval_min': P1_COMPARISON_CADENCE_MIN, 'WRF_DA_temporal_half_window_h': P1_TEMPORAL_HALF_WINDOW_H['WRF-DA'], 'SRTM_WRF_DA_temporal_half_window_h': P1_TEMPORAL_HALF_WINDOW_H['SRTM-WRF-DA'], 'WRF_DA_temporal_half_window_min': 60.0 * P1_TEMPORAL_HALF_WINDOW_H['WRF-DA'], 'SRTM_WRF_DA_temporal_half_window_min': 60.0 * P1_TEMPORAL_HALF_WINDOW_H['SRTM-WRF-DA'], 'main_figure_height_m': P1_MAIN_FIGURE_HEIGHT[site], 'all_LiDAR_heights_m': ';'.join(map(str, P1_SITE_HEIGHTS[site])), 'refined_pair_clean_DA_only_contrast': site != 'Site 1', 'note': 'Site 1 refined no-DA currently uses the user-requested 9/3/1/0.33 km run; do not interpret this refined pair as DA-only until grid matching is verified.' if site == 'Site 1' else 'Site 2 refined no-DA and DA cases use the matched 200 m refined configuration.'})
    pd.DataFrame(rows).to_csv(P1_OUTPUT_DIR / '3_1_methodology_consistency.csv', index=False, encoding='utf-8-sig')

def P1_write_path_resolution_csv() -> None:
    pd.DataFrame(P1_PATH_RESOLUTION_LOG).to_csv(P1_OUTPUT_DIR / '3_1_path_resolution_audit.csv', index=False, encoding='utf-8-sig')

def P1_build_one_hour_alignment_audit() -> pd.DataFrame:
    """Document why MATLAB had a -1 h relative plot shift without applying it to OBS.

    Site 1 DA namelist start: 2022-12-20 17:00 UTC = 2022-12-21 01:00 UTC+8.
    The Python analysis keeps absolute UTC+8 clocks, so OBS shift = 0 h.
    """
    rows = []
    for day, path in P1_YUSHE_OBS_XLSX.items():
        try:
            sheet = P1_YUSHE_OBS_SHEETS[day]
            df = P1_read_excel_columns(path, sheet, list(P1_YUSHE_TIME_COLUMNS.values()), 2, 144)
            hh = P1_clean_numeric(df[P1_YUSHE_TIME_COLUMNS['hour']])
            mm = P1_clean_numeric(df[P1_YUSHE_TIME_COLUMNS['minute']])
            ss = P1_clean_numeric(df[P1_YUSHE_TIME_COLUMNS['second']])
            raw_h_all = hh + mm / 60.0 + ss / 3600.0
            relative_h_all = raw_h_all + float(P1_YUSHE_MATLAB_RELATIVE_PLOT_SHIFT_H)
            ok = mm.between(0, 59) & ss.between(0, 59) & raw_h_all.notna()
            raw_h = raw_h_all[ok].dropna()
            relative_h = relative_h_all[ok].dropna()
            rows.append({'site': 'Site 1', 'local_day': day, 'obs_file': str(path), 'obs_raw_first_clock_h': raw_h.iloc[0] if len(raw_h) else np.nan, 'obs_raw_last_clock_h': raw_h.iloc[-1] if len(raw_h) else np.nan, 'old_matlab_relative_first_h': relative_h.iloc[0] if len(relative_h) else np.nan, 'old_matlab_relative_last_h': relative_h.iloc[-1] if len(relative_h) else np.nan, 'old_matlab_relative_expression': 'HH+MM/60+SS/3600-1', 'applied_python_obs_shift_h': float(P1_YUSHE_OBS_TIME_SHIFT_H), 'DA_namelist_start_UTC': P1_DA_NAMELIST_START_UTC['Site 1'], 'DA_namelist_start_local_UTC8': P1_DA_NAMELIST_START_LOCAL_UTC8['Site 1'], 'UTC_to_local_conversion_h': 8.0, 'note': 'Absolute plots use raw OBS UTC+8. The MATLAB -1 h is a relative-axis convention for a DA run whose local start is 01:00.'})
        except Exception as exc:
            rows.append({'site': 'Site 1', 'local_day': day, 'obs_file': str(path), 'note': f'ERROR: {exc}'})
    return pd.DataFrame(rows)

def P1_build_raw_time_range_audit() -> pd.DataFrame:
    """Audit exact MATLAB row selections and UTC->UTC+8 mapping before statistics."""
    rows = []
    for day, path in P1_YUSHE_OBS_XLSX.items():
        try:
            sheet = P1_YUSHE_OBS_SHEETS[day]
            cols = list(P1_YUSHE_TIME_COLUMNS.values())
            df = P1_read_excel_columns(path, sheet, cols, 2, 144)
            hh = P1_clean_numeric(df[P1_YUSHE_TIME_COLUMNS['hour']])
            mm = P1_clean_numeric(df[P1_YUSHE_TIME_COLUMNS['minute']])
            ss = P1_clean_numeric(df[P1_YUSHE_TIME_COLUMNS['second']])
            raw_hour = hh + mm / 60.0 + ss / 3600.0
            local_hour = raw_hour
            ok = mm.between(0, 59) & ss.between(0, 59) & local_hour.ge(0.0) & local_hour.lt(25.0)
            tt = day + pd.to_timedelta(local_hour[ok], unit='h')
            idx2 = pd.DatetimeIndex(tt).round('1s').sort_values()
            rows.append({'site': 'Site 1', 'source': 'OBS', 'file': str(path), 'time_basis': 'OBS raw Excel HH/MM/SS interpreted directly as local UTC+8; rows 2:144; old MATLAB -1 h used only for relative plotting', 'raw_N': len(idx2), 'raw_time_min': idx2.min() if len(idx2) else pd.NaT, 'raw_time_max': idx2.max() if len(idx2) else pd.NaT, 'raw_cadence_sec': P1__infer_cadence_minutes(idx2) * 60 if len(idx2) > 1 else np.nan, 'matlab_row_start_1based': 2, 'matlab_row_end_1based': 144, 'mapped_local_start': idx2.min() if len(idx2) else pd.NaT, 'mapped_local_end': idx2.max() if len(idx2) else pd.NaT, 'selected_N_in_segment': len(idx2)})
        except Exception as exc:
            rows.append({'site': 'Site 1', 'source': 'OBS', 'file': str(path), 'time_basis': f'ERROR: {exc}'})
    try:
        cols = list(P1_MILE_TIME_COLUMNS.values())
        df = P1_read_excel_columns(P1_MILE_OBS_XLSX, P1_MILE_OBS_SHEET, cols, 13, 86411)
        hh = P1_clean_numeric(df[P1_MILE_TIME_COLUMNS['hour']])
        mm = P1_clean_numeric(df[P1_MILE_TIME_COLUMNS['minute']])
        ss = P1_clean_numeric(df[P1_MILE_TIME_COLUMNS['second']])
        ok = hh.between(0, 23) & mm.between(0, 59) & ss.between(0, 59)
        tt = pd.Timestamp('2023-09-17') + pd.to_timedelta(hh[ok], unit='h') + pd.to_timedelta(mm[ok], unit='m') + pd.to_timedelta(ss[ok], unit='s')
        idx2 = pd.DatetimeIndex(tt).round('1s').sort_values()
        rows.append({'site': 'Site 2', 'source': 'OBS', 'file': str(P1_MILE_OBS_XLSX), 'time_basis': 'OBS clock already UTC+8; MATLAB Excel rows 13:86411; 600-row 10-min steps', 'raw_N': len(idx2), 'raw_time_min': idx2.min() if len(idx2) else pd.NaT, 'raw_time_max': idx2.max() if len(idx2) else pd.NaT, 'raw_cadence_sec': P1__infer_cadence_minutes(idx2) * 60 if len(idx2) > 1 else np.nan, 'matlab_row_start_1based': 13, 'matlab_row_end_1based': 86411, 'mapped_local_start': idx2.min() if len(idx2) else pd.NaT, 'mapped_local_end': idx2.max() if len(idx2) else pd.NaT, 'selected_N_in_segment': len(idx2), 'expected_matlab_10min_bins': len(df) // 600})
    except Exception as exc:
        rows.append({'site': 'Site 2', 'source': 'OBS', 'file': str(P1_MILE_OBS_XLSX), 'time_basis': f'ERROR: {exc}'})
    for cfg in P1_build_case_configs():
        for iseg, seg in enumerate(cfg.segments, start=1):
            base_dir = P1__segment_base_dir(cfg, seg)
            try:
                up = P1_resolve_wrf_file(base_dir, 'UU')
                vp = P1_resolve_wrf_file(base_dir, 'VV')
                tu = P1__load_time_column(up)
                tv = P1__load_time_column(vp)
                finite_u = tu[np.isfinite(tu)]
                finite_v = tv[np.isfinite(tv)]
                raw_dt_sec = float(np.nanmedian(np.diff(finite_u)) * 3600.0) if len(finite_u) > 1 else np.nan
                i0 = int(seg.row_start_1based) - 1
                i1 = int(seg.row_end_1based)
                if i0 < 0 or i1 > len(tu) or i1 <= i0:
                    raise ValueError(f'MATLAB rows {seg.row_start_1based}:{seg.row_end_1based} outside file length {len(tu)}')
                ts = np.asarray(tu[i0:i1], dtype=float)
                local_h = ts - float(seg.matlab_time_shift_h) + float(seg.matlab_time_add_h)
                mapped = pd.DatetimeIndex(seg.local_day + pd.to_timedelta(local_h, unit='h')).round('1s')
                n_bins = len(ts) // int(seg.block_step_rows)
                label_idx = np.arange(n_bins, dtype=int) * int(seg.block_step_rows)
                mapped_10min = pd.DatetimeIndex(mapped[label_idx]).round(f'{int(P1_COMPARISON_CADENCE_MIN)}min')
                rows.append({'site': cfg.site, 'source': cfg.case, 'file': str(up), 'time_basis': 'WRF UTC-based model clock -> current MATLAB time expression -> local UTC+8', 'source_matlab': seg.source_matlab, 'raw_N': len(finite_u), 'raw_time_min': float(np.nanmin(finite_u)) if len(finite_u) else np.nan, 'raw_time_max': float(np.nanmax(finite_u)) if len(finite_u) else np.nan, 'raw_cadence_sec': raw_dt_sec, 'V_raw_N': len(finite_v), 'V_raw_time_min': float(np.nanmin(finite_v)) if len(finite_v) else np.nan, 'V_raw_time_max': float(np.nanmax(finite_v)) if len(finite_v) else np.nan, 'segment_index': iseg, 'matlab_row_start_1based': seg.row_start_1based, 'matlab_row_end_1based': seg.row_end_1based, 'matlab_time_shift_h': seg.matlab_time_shift_h, 'matlab_time_add_h': seg.matlab_time_add_h, 'matlab_block_step_rows': seg.block_step_rows, 'selected_N_in_segment': len(ts), 'processed_10min_N': n_bins, 'mapped_local_start': mapped_10min.min() if len(mapped_10min) else pd.NaT, 'mapped_local_end': mapped_10min.max() if len(mapped_10min) else pd.NaT, 'mapped_utc_start': mapped_10min.min() - pd.Timedelta(hours=8) if len(mapped_10min) else pd.NaT, 'mapped_utc_end': mapped_10min.max() - pd.Timedelta(hours=8) if len(mapped_10min) else pd.NaT})
            except Exception as exc:
                rows.append({'site': cfg.site, 'source': cfg.case, 'file': str(base_dir), 'source_matlab': seg.source_matlab, 'time_basis': f'ERROR: {exc}'})
    return pd.DataFrame(rows)

def P1_print_raw_time_audit(audit: pd.DataFrame) -> None:
    print('\nRAW INPUT TIME-RANGE AUDIT (CURRENT MATLAB row windows; WRF converted to UTC+8):')
    if audit.empty:
        print('  <empty>')
        return
    for _, r in audit.iterrows():
        print(f"  {r.get('site', '')} | {r.get('source', '')} | rows={r.get('matlab_row_start_1based', np.nan)}:{r.get('matlab_row_end_1based', np.nan)} | Nselected={r.get('selected_N_in_segment', np.nan)} | N10min={r.get('processed_10min_N', np.nan)} | local={r.get('mapped_local_start', '')} .. {r.get('mapped_local_end', '')} | UTC={r.get('mapped_utc_start', '')} .. {r.get('mapped_utc_end', '')} | MATLAB={r.get('source_matlab', '')}")

def P1_build_expected_10min_gap_audit(obs_by_site: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []
    for site, obs in obs_by_site.items():
        if obs.empty:
            continue
        start, end = P1_EVALUATION_WINDOWS[site]
        expected = pd.date_range(start, end - pd.Timedelta(minutes=10), freq='10min')
        present = pd.DatetimeIndex(obs.index).round('1s')
        missing = expected.difference(present)
        for t in missing:
            rows.append({'site': site, 'missing_expected_10min_timestamp_local_UTC8': t})
    return pd.DataFrame(rows)

def P1_build_data_sanity_table(obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]]) -> pd.DataFrame:
    rows = []
    for site in ('Site 1', 'Site 2'):
        obs = obs_by_site.get(site, pd.DataFrame())
        for h in P1_SITE_HEIGHTS[site]:
            for var in ('WS', 'WD'):
                ocol = f'OBS_{var}_{h}'
                if ocol in obs.columns:
                    q = obs[ocol].dropna()
                    rows.append({'site': site, 'source': 'OBS', 'height_m': h, 'variable': var, 'N': len(q), 'start': q.index.min() if len(q) else pd.NaT, 'end': q.index.max() if len(q) else pd.NaT, 'cadence_min': P1__infer_cadence_minutes(q.index) if len(q) > 1 else np.nan, 'mean': P1_circular_mean_deg(q.to_numpy()) if var == 'WD' and len(q) else q.mean() if len(q) else np.nan, 'std': q.std(ddof=0) if len(q) else np.nan, 'min': q.min() if len(q) else np.nan, 'max': q.max() if len(q) else np.nan})
                for case in P1_CASE_ORDER:
                    d = models_by_site.get(site, {}).get(case, pd.DataFrame())
                    col = f'{case}_{var}_{h}'
                    if col in d.columns:
                        q = d[col].dropna()
                        rows.append({'site': site, 'source': case, 'height_m': h, 'variable': var, 'N': len(q), 'start': q.index.min() if len(q) else pd.NaT, 'end': q.index.max() if len(q) else pd.NaT, 'cadence_min': P1__infer_cadence_minutes(q.index) if len(q) > 1 else np.nan, 'mean': P1_circular_mean_deg(q.to_numpy()) if var == 'WD' and len(q) else q.mean() if len(q) else np.nan, 'std': q.std(ddof=0) if len(q) else np.nan, 'min': q.min() if len(q) else np.nan, 'max': q.max() if len(q) else np.nan})
    return pd.DataFrame(rows)

def P1__met_wind_to_uv(ws: np.ndarray, wd_deg: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Convert meteorological wind direction (from-direction) to U/V."""
    th = np.deg2rad(np.asarray(wd_deg, dtype=float))
    spd = np.asarray(ws, dtype=float)
    u = -spd * np.sin(th)
    v = -spd * np.cos(th)
    return (u, v)

def P1__obs_temporal_weight(delta_min: np.ndarray, tau_min: float) -> np.ndarray:
    """WRF observation-nudging trapezoidal temporal weight for one observation.

    W=1 for |dt| <= tau/2;
    W decreases linearly to zero from tau/2 to tau;
    W=0 outside |dt| >= tau.
    """
    a = np.abs(np.asarray(delta_min, dtype=float))
    w = np.zeros_like(a, dtype=float)
    core = a <= 0.5 * tau_min
    ramp = (a > 0.5 * tau_min) & (a < tau_min)
    w[core] = 1.0
    w[ramp] = 2.0 * (1.0 - a[ramp] / tau_min)
    return np.clip(w, 0.0, 1.0)

def P1__interp_numeric_time(index: pd.DatetimeIndex, values: np.ndarray, target: pd.DatetimeIndex) -> np.ndarray:
    """Linear interpolation on datetime nanoseconds, ignoring NaNs."""
    x = index.view('i8').astype(float)
    y = np.asarray(values, dtype=float)
    xt = target.view('i8').astype(float)
    ok = np.isfinite(x) & np.isfinite(y)
    if np.sum(ok) < 2:
        return np.full(len(target), np.nan, dtype=float)
    xok = x[ok]
    yok = y[ok]
    order = np.argsort(xok)
    xok = xok[order]
    yok = yok[order]
    out = np.interp(xt, xok, yok, left=np.nan, right=np.nan)
    return out

def P1__select_obs_schedule(obs: pd.DataFrame, height: int, interval_min: float) -> pd.DataFrame:
    """Select Site-1 LiDAR observations that represent each DA input schedule."""
    ws_col = f'OBS_WS_{height}'
    wd_col = f'OBS_WD_{height}'
    if ws_col not in obs.columns or wd_col not in obs.columns:
        return pd.DataFrame()
    d = obs[[ws_col, wd_col]].dropna().copy()
    if d.empty:
        return d
    if interval_min <= 10.0 + 1e-06:
        return d
    hourly = d[(d.index.minute == 0) & (d.index.second == 0)].copy()
    if not hourly.empty:
        return hourly
    stride = max(1, int(round(interval_min / 10.0)))
    return d.iloc[::stride].copy()

def P1_build_temporal_innovation_proxy(obs: pd.DataFrame, ref_raw: pd.DataFrame, height: int, *, obs_interval_min: float, tau_h: float, start: pd.Timestamp, end: pd.Timestamp, grid_seconds: int=P1_FIG9_GRID_SECONDS) -> pd.DataFrame:
    """Construct a temporal-only observation-nudging forcing proxy.

    The temporal part follows the WRF observation-nudging weighting form:

        proxy_q(t) = sum[ W_i(t)^2 * innovation_i ] / sum[ W_i(t) ]

    where innovation_i = OBS_i - WRF_noDA_i.

    This is still deliberately called a *proxy*, rather than the actual nudging
    tendency, because the true WRF tendency also contains the nudging coefficient,
    horizontal/vertical influence weights, and model-internal details.
    """
    tau_min = float(tau_h) * 60.0
    grid = pd.date_range(pd.Timestamp(start), pd.Timestamp(end), freq=f'{int(grid_seconds)}s', inclusive='left', name='time')
    if len(grid) == 0:
        return pd.DataFrame(index=grid)
    sched = P1__select_obs_schedule(obs, height, obs_interval_min)
    if sched.empty:
        return pd.DataFrame(index=grid)
    support0 = pd.Timestamp(start) - pd.Timedelta(minutes=tau_min)
    support1 = pd.Timestamp(end) + pd.Timedelta(minutes=tau_min)
    sched = sched[(sched.index >= support0) & (sched.index <= support1)].copy()
    if sched.empty:
        return pd.DataFrame(index=grid)
    ws = sched[f'OBS_WS_{height}'].to_numpy(dtype=float)
    wd = sched[f'OBS_WD_{height}'].to_numpy(dtype=float)
    u_obs, v_obs = P1__met_wind_to_uv(ws, wd)
    u_ref_col = f'WRF_U_{height}'
    v_ref_col = f'WRF_V_{height}'
    if u_ref_col not in ref_raw.columns or v_ref_col not in ref_raw.columns:
        return pd.DataFrame(index=grid)
    u_ref_obs = P1__interp_numeric_time(ref_raw.index, ref_raw[u_ref_col].to_numpy(dtype=float), sched.index)
    v_ref_obs = P1__interp_numeric_time(ref_raw.index, ref_raw[v_ref_col].to_numpy(dtype=float), sched.index)
    innov_u = u_obs - u_ref_obs
    innov_v = v_obs - v_ref_obs
    grid_ns = grid.view('i8').astype(float)
    num_u = np.zeros(len(grid), dtype=float)
    num_v = np.zeros(len(grid), dtype=float)
    den = np.zeros(len(grid), dtype=float)
    for t_obs, du, dv in zip(sched.index, innov_u, innov_v):
        if not (np.isfinite(du) and np.isfinite(dv)):
            continue
        delta_min = (grid_ns - float(pd.Timestamp(t_obs).value)) / 60000000000.0
        w = P1__obs_temporal_weight(delta_min, tau_min)
        num_u += w ** 2 * du
        num_v += w ** 2 * dv
        den += w
    with np.errstate(invalid='ignore', divide='ignore'):
        fu = np.where(den > 0.0, num_u / den, np.nan)
        fv = np.where(den > 0.0, num_v / den, np.nan)
    out = pd.DataFrame(index=grid)
    out['forcing_proxy_U'] = fu
    out['forcing_proxy_V'] = fv
    out['forcing_proxy_mag'] = np.sqrt(fu ** 2 + fv ** 2)
    out['temporal_weight_sum'] = den
    return out

def P1_build_temporal_innovation_proxy_dynamic(obs: pd.DataFrame, ref_raw: pd.DataFrame, height: int, *, obs_interval_min: float, tau_h: float, start: pd.Timestamp, end: pd.Timestamp, grid_seconds: int=P1_FIG9_GRID_SECONDS) -> pd.DataFrame:
    """Construct a temporal-only forcing proxy using *current-time* No-DA state.

    This follows the same WRF-consistent temporal weighting form as Fig. 9,
    but updates the innovation at every model-analysis time t instead of fixing
    it at each observation timestamp t_i:

        proxy_q(t) = sum[ W_i(t)^2 * (OBS_i - WRF_noDA(t)) ] / sum[ W_i(t) ]

    The result is still a *proxy*, not the exact WRF nudging tendency, because
    the real tendency also includes the nudging coefficient plus spatial
    influence weights and model-internal details.
    """
    tau_min = float(tau_h) * 60.0
    grid = pd.date_range(pd.Timestamp(start), pd.Timestamp(end), freq=f'{int(grid_seconds)}s', inclusive='left', name='time')
    if len(grid) == 0:
        return pd.DataFrame(index=grid)
    sched = P1__select_obs_schedule(obs, height, obs_interval_min)
    if sched.empty:
        return pd.DataFrame(index=grid)
    support0 = pd.Timestamp(start) - pd.Timedelta(minutes=tau_min)
    support1 = pd.Timestamp(end) + pd.Timedelta(minutes=tau_min)
    sched = sched[(sched.index >= support0) & (sched.index <= support1)].copy()
    if sched.empty:
        return pd.DataFrame(index=grid)
    ws = sched[f'OBS_WS_{height}'].to_numpy(dtype=float)
    wd = sched[f'OBS_WD_{height}'].to_numpy(dtype=float)
    u_obs, v_obs = P1__met_wind_to_uv(ws, wd)
    u_ref_col = f'WRF_U_{height}'
    v_ref_col = f'WRF_V_{height}'
    if u_ref_col not in ref_raw.columns or v_ref_col not in ref_raw.columns:
        return pd.DataFrame(index=grid)
    u_ref_grid = P1__interp_numeric_time(ref_raw.index, ref_raw[u_ref_col].to_numpy(dtype=float), grid)
    v_ref_grid = P1__interp_numeric_time(ref_raw.index, ref_raw[v_ref_col].to_numpy(dtype=float), grid)
    grid_ns = grid.view('i8').astype(float)
    num_u = np.zeros(len(grid), dtype=float)
    num_v = np.zeros(len(grid), dtype=float)
    den = np.zeros(len(grid), dtype=float)
    for t_obs, uo, vo in zip(sched.index, u_obs, v_obs):
        if not (np.isfinite(uo) and np.isfinite(vo)):
            continue
        delta_min = (grid_ns - float(pd.Timestamp(t_obs).value)) / 60000000000.0
        w = P1__obs_temporal_weight(delta_min, tau_min)
        num_u += w ** 2 * (uo - u_ref_grid)
        num_v += w ** 2 * (vo - v_ref_grid)
        den += w
    with np.errstate(invalid='ignore', divide='ignore'):
        fu = np.where(den > 0.0, num_u / den, np.nan)
        fv = np.where(den > 0.0, num_v / den, np.nan)
    out = pd.DataFrame(index=grid)
    out['forcing_proxy_U'] = fu
    out['forcing_proxy_V'] = fv
    out['forcing_proxy_mag'] = np.sqrt(fu ** 2 + fv ** 2)
    out['temporal_weight_sum'] = den
    return out

def P1_build_da_minus_noda_response_on_grid(ref_raw: pd.DataFrame, da_raw: pd.DataFrame, height: int, grid: pd.DatetimeIndex, *, ref_prefix: str='WRF', da_prefix: str) -> pd.DataFrame:
    """Interpolate DA-minus-noDA U/V response onto one uniform grid."""
    cols = [f'{ref_prefix}_U_{height}', f'{ref_prefix}_V_{height}', f'{da_prefix}_U_{height}', f'{da_prefix}_V_{height}']
    if cols[0] not in ref_raw.columns or cols[1] not in ref_raw.columns or cols[2] not in da_raw.columns or (cols[3] not in da_raw.columns):
        return pd.DataFrame(index=grid)
    u_ref = P1__interp_numeric_time(ref_raw.index, ref_raw[cols[0]].to_numpy(dtype=float), grid)
    v_ref = P1__interp_numeric_time(ref_raw.index, ref_raw[cols[1]].to_numpy(dtype=float), grid)
    u_da = P1__interp_numeric_time(da_raw.index, da_raw[cols[2]].to_numpy(dtype=float), grid)
    v_da = P1__interp_numeric_time(da_raw.index, da_raw[cols[3]].to_numpy(dtype=float), grid)
    du = u_da - u_ref
    dv = v_da - v_ref
    out = pd.DataFrame(index=grid)
    out['response_U'] = du
    out['response_V'] = dv
    out['response_mag'] = np.sqrt(du ** 2 + dv ** 2)
    return out

def P1__vector_lag_correlation(forcing: pd.DataFrame, response: pd.DataFrame, *, tau_min: float, max_lag_min: Optional[float]=None, grid_seconds: int=P1_FIG9_GRID_SECONDS) -> Tuple[float, float, pd.DataFrame]:
    """Find the positive lag maximizing vector-component forcing/response correlation.

    By default the search remains 0..tau_min (legacy/Fig.10 behavior).  Fig.9 now
    explicitly passes max_lag_min=observation interval so the diagnostic is not
    artificially capped at T_lag/tau <= 1.
    """
    d = forcing[['forcing_proxy_U', 'forcing_proxy_V']].join(response[['response_U', 'response_V']], how='inner').dropna()
    if len(d) < 20:
        return (np.nan, np.nan, pd.DataFrame())
    arr = d.to_numpy(dtype=float)
    for j in range(arr.shape[1]):
        mu = np.nanmean(arr[:, j])
        sd = np.nanstd(arr[:, j])
        if not np.isfinite(sd) or sd <= 0:
            arr[:, j] = np.nan
        else:
            arr[:, j] = (arr[:, j] - mu) / sd
    search_max_lag_min = float(tau_min) if max_lag_min is None else float(max_lag_min)
    if not np.isfinite(search_max_lag_min) or search_max_lag_min <= 0:
        search_max_lag_min = float(tau_min)
    max_steps = max(1, int(round(search_max_lag_min * 60.0 / float(grid_seconds))))
    rows = []
    for k in range(max_steps + 1):
        if k == 0:
            f = arr[:, 0:2]
            r = arr[:, 2:4]
        else:
            f = arr[:-k, 0:2]
            r = arr[k:, 2:4]
        valid = np.isfinite(f).all(axis=1) & np.isfinite(r).all(axis=1)
        if np.sum(valid) < 20:
            corr = np.nan
        else:
            xf = f[valid].reshape(-1)
            yr = r[valid].reshape(-1)
            if np.nanstd(xf) <= 0 or np.nanstd(yr) <= 0:
                corr = np.nan
            else:
                corr = float(np.corrcoef(xf, yr)[0, 1])
        rows.append({'lag_min': k * float(grid_seconds) / 60.0, 'correlation': corr})
    curve = pd.DataFrame(rows)
    good = curve.dropna(subset=['correlation'])
    if good.empty:
        return (np.nan, np.nan, curve)
    ibest = good['correlation'].idxmax()
    tlag = float(good.loc[ibest, 'lag_min'])
    peak = float(good.loc[ibest, 'correlation'])
    return (tlag, peak, curve)

def P1__robust_unit_scale(values: pd.Series) -> np.ndarray:
    """Robust 0-1 scaling for mechanism-panel visualization only."""
    x = pd.to_numeric(values, errors='coerce').to_numpy(dtype=float)
    ok = np.isfinite(x)
    out = np.full_like(x, np.nan, dtype=float)
    if np.sum(ok) < 2:
        return out
    lo = float(np.nanpercentile(x[ok], 5.0))
    hi = float(np.nanpercentile(x[ok], 95.0))
    if not np.isfinite(hi - lo) or hi <= lo:
        return out
    out[ok] = (x[ok] - lo) / (hi - lo)
    return np.clip(out, -0.1, 1.2)

def P1_compute_fig9_temporal_forcing_response(obs_by_site: Dict[str, pd.DataFrame]) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, pd.DataFrame]]:
    """Compute Fig. 9 using the fixed-observation-innovation W^2 proxy.

    Panel (b) remains a clean Site-1 WRF-DA frequency comparison (10 min vs 1 h).
    Panels (c,d) use Site 1 only: WRF-DA (10 min), SRTM-WRF-DA (10 min),
    and WRF-DA (1 h).  This avoids mixing the Site-2 10-min observation stream
    into the mechanism diagnostic while retaining the Site-1 terrain-refined DA case.
    """
    lag_rows = []
    corr_curves: Dict[str, pd.DataFrame] = {}
    representative_rows = []
    analysis_specs = []
    if 'Site 1' in obs_by_site and (not obs_by_site['Site 1'].empty):
        obs1 = obs_by_site['Site 1']
        analysis_specs.extend([dict(site='Site 1', obs=obs1, label='Site 1 WRF-DA (10 min)', rep_label='WRF-DA 10 min', ref_cfg=P1_CaseConfig('Site 1', 'WRF', P1_YUSHE_CASE_DIRS['WRF'], P1_YUSHE_SEGMENTS['WRF']), da_cfg=P1_CaseConfig('Site 1', 'WRF-DA', P1_YUSHE_CASE_DIRS['WRF-DA'], P1_YUSHE_SEGMENTS['WRF-DA']), heights=P1_SITE_HEIGHTS['Site 1'], ref_prefix='WRF', da_prefix='WRF-DA-10min', obs_interval_min=10.0, tau_h=0.111, include_representative=True), dict(site='Site 1', obs=obs1, label='Site 1 SRTM-WRF-DA (10 min)', rep_label=None, ref_cfg=P1_CaseConfig('Site 1', 'SRTM-WRF', P1_YUSHE_CASE_DIRS['SRTM-WRF'], P1_YUSHE_SEGMENTS['SRTM-WRF']), da_cfg=P1_CaseConfig('Site 1', 'SRTM-WRF-DA', P1_YUSHE_CASE_DIRS['SRTM-WRF-DA'], P1_YUSHE_SEGMENTS['SRTM-WRF-DA']), heights=P1_SITE_HEIGHTS['Site 1'], ref_prefix='WRF', da_prefix='SRTM-WRF-DA-10min', obs_interval_min=10.0, tau_h=0.111, include_representative=False), dict(site='Site 1', obs=obs1, label='Site 1 WRF-DA (1 h)', rep_label='WRF-DA 1 h', ref_cfg=P1_CaseConfig('Site 1', 'WRF', P1_YUSHE_CASE_DIRS['WRF'], P1_YUSHE_SEGMENTS['WRF']), da_cfg=P1_build_site1_wrf_da_1h_config(), heights=P1_SITE_HEIGHTS['Site 1'], ref_prefix='WRF', da_prefix='WRF-DA-1h', obs_interval_min=60.0, tau_h=0.666, include_representative=True)])
    raw_cache = {}

    def _read_cached(cfg: P1_CaseConfig, heights, prefix: str) -> pd.DataFrame:
        key = (cfg.site, cfg.case, prefix)
        if key not in raw_cache:
            raw_cache[key] = P1_read_raw_case(cfg, heights, output_prefix=prefix)
        return raw_cache[key]
    for spec in analysis_specs:
        site = spec['site']
        obs = spec['obs']
        heights = spec['heights']
        tau_h = float(spec['tau_h'])
        tau_min = tau_h * 60.0
        interval = float(spec['obs_interval_min'])
        label = str(spec['label'])
        rep_label = spec['rep_label']
        try:
            raw_ref = _read_cached(spec['ref_cfg'], heights, 'WRF')
        except Exception as exc:
            warnings.warn(f'Fig.9 raw no-DA read failed for {label}: {exc}')
            continue
        try:
            raw_da = _read_cached(spec['da_cfg'], heights, str(spec['da_prefix']))
        except Exception as exc:
            warnings.warn(f'Fig.9 raw DA read failed for {label}: {exc}')
            continue
        if raw_ref.empty or raw_da.empty:
            continue
        common_start = max(pd.Timestamp(raw_ref.index.min()), pd.Timestamp(raw_da.index.min()), pd.Timestamp(obs.index.min()))
        common_end = min(pd.Timestamp(raw_ref.index.max()), pd.Timestamp(raw_da.index.max()), pd.Timestamp(obs.index.max()))
        if site == 'Site 1':
            common_start = max(common_start, pd.Timestamp('2022-12-22 01:00:00'))
            common_end = min(common_end, pd.Timestamp('2022-12-22 22:20:00'))
        if common_end <= common_start:
            continue
        for h in heights:
            forcing = P1_build_temporal_innovation_proxy(obs, raw_ref, h, obs_interval_min=interval, tau_h=tau_h, start=common_start, end=common_end)
            if forcing.empty:
                continue
            response = P1_build_da_minus_noda_response_on_grid(raw_ref, raw_da, h, forcing.index, ref_prefix='WRF', da_prefix=str(spec['da_prefix']))
            tlag, peak_corr, curve = P1__vector_lag_correlation(forcing, response, tau_min=tau_min, max_lag_min=interval)
            corr_join = forcing[['forcing_proxy_U', 'forcing_proxy_V']].join(response[['response_U', 'response_V']], how='inner').dropna()
            n_common_grid = int(len(corr_join))
            lag_tol = float(P1_FIG9_GRID_SECONDS) / 60.0 + 1e-09
            peak_at_boundary = bool(np.isfinite(tlag) and abs(float(tlag) - float(interval)) <= lag_tol)
            if peak_at_boundary:
                warnings.warn(f'Fig.9 {label} at {h} m: correlation peak occurs at the search boundary ({interval:.1f} min); true lag may be longer.')
            lag_rows.append({'site': site, 'DA_scheme': label, 'height_m': int(h), 'obs_interval_min': interval, 'tau_h': tau_h, 'tau_min': tau_min, 'tau_over_obs_interval': tau_min / interval, 'T_lag_min': tlag, 'T_lag_over_tau': tlag / tau_min if np.isfinite(tlag) and tau_min > 0 else np.nan, 'peak_vector_correlation': peak_corr, 'search_max_lag_min': interval, 'peak_at_search_boundary': peak_at_boundary, 'N_common_grid_samples': n_common_grid, 'analysis_start_local_UTC8': common_start, 'analysis_end_local_UTC8': common_end, 'grid_seconds': P1_FIG9_GRID_SECONDS, 'forcing_definition': 'sum(W_t^2 * (OBS-WRF_noDA)) / sum(W_t), temporal-only U/V innovation proxy', 'response_definition': 'DA-minus-noDA U/V response against the matched no-DA reference'})
            if rep_label is not None and h == P1_REPRESENTATIVE_HEIGHT['Site 1']:
                c = curve.copy()
                if not c.empty:
                    c['DA_scheme'] = rep_label
                    c['height_m'] = h
                    c['tau_min'] = tau_min
                    corr_curves[rep_label] = c
        if rep_label is not None and spec.get('include_representative', False):
            h = P1_REPRESENTATIVE_HEIGHT['Site 1']
            seg_start = max(pd.Timestamp(P1_FIG9_EXAMPLE_START), common_start)
            seg_end = min(pd.Timestamp(P1_FIG9_EXAMPLE_END), common_end)
            if seg_end > seg_start:
                forcing = P1_build_temporal_innovation_proxy(obs, raw_ref, h, obs_interval_min=interval, tau_h=tau_h, start=seg_start, end=seg_end)
                response = P1_build_da_minus_noda_response_on_grid(raw_ref, raw_da, h, forcing.index, ref_prefix='WRF', da_prefix=str(spec['da_prefix']))
                d = forcing[['forcing_proxy_mag']].join(response[['response_mag']], how='inner')
                if not d.empty:
                    fscaled = P1__robust_unit_scale(d['forcing_proxy_mag'])
                    rscaled = P1__robust_unit_scale(d['response_mag'])
                    for tt, fs, rs in zip(d.index, fscaled, rscaled):
                        representative_rows.append({'time_local_UTC8': tt, 'DA_scheme': rep_label, 'height_m': h, 'forcing_proxy_normalized': fs, 'response_DA_minus_noDA_normalized': rs, 'forcing_proxy_mag_mps': float(d.loc[tt, 'forcing_proxy_mag']) if np.isfinite(d.loc[tt, 'forcing_proxy_mag']) else np.nan, 'response_mag_mps': float(d.loc[tt, 'response_mag']) if np.isfinite(d.loc[tt, 'response_mag']) else np.nan})
    lag_table = pd.DataFrame(lag_rows)
    representative = pd.DataFrame(representative_rows)
    return (lag_table, representative, corr_curves)

def P1_compute_fig10_temporal_forcing_response(obs_site1: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, pd.DataFrame]]:
    """Compute Fig. 10 using the current-time innovation forcing proxy.

    Fig. 9 is retained as the fixed-observation-innovation W^2 proxy;
    Fig. 10 recomputes the mechanism diagnostic with

        sum[W_t^2 * (OBS_i - WRF_noDA(t))] / sum[W_t].
    """
    heights = P1_SITE_HEIGHTS['Site 1']
    wrf_cfg = P1_CaseConfig('Site 1', 'WRF', P1_YUSHE_CASE_DIRS['WRF'], P1_YUSHE_SEGMENTS['WRF'])
    da10_cfg = P1_CaseConfig('Site 1', 'WRF-DA', P1_YUSHE_CASE_DIRS['WRF-DA'], P1_YUSHE_SEGMENTS['WRF-DA'])
    da1_cfg = P1_build_site1_wrf_da_1h_config()
    raw_ref = P1_read_raw_case(wrf_cfg, heights, output_prefix='WRF')
    raw_da = {}
    try:
        raw_da['WRF-DA 10 min'] = P1_read_raw_case(da10_cfg, heights, output_prefix='WRF-DA-10min')
    except Exception as exc:
        warnings.warn(f'Fig.10 10-min DA raw read failed: {exc}')
        raw_da['WRF-DA 10 min'] = pd.DataFrame()
    try:
        raw_da['WRF-DA 1 h'] = P1_read_raw_case(da1_cfg, heights, output_prefix='WRF-DA-1h')
    except Exception as exc:
        warnings.warn(f'Fig.10 1-h DA raw read failed: {exc}')
        raw_da['WRF-DA 1 h'] = pd.DataFrame()
    lag_rows = []
    corr_curves: Dict[str, pd.DataFrame] = {}
    representative_rows = []
    for scheme, cfg in P1_FIG9_DA_SCHEMES.items():
        da = raw_da.get(scheme, pd.DataFrame())
        if raw_ref.empty or da.empty:
            continue
        tau_min = float(cfg['tau_h']) * 60.0
        interval = float(cfg['obs_interval_min'])
        da_prefix = str(cfg['da_prefix'])
        common_start = max(pd.Timestamp(raw_ref.index.min()), pd.Timestamp(da.index.min()), pd.Timestamp(obs_site1.index.min()))
        common_end = min(pd.Timestamp(raw_ref.index.max()), pd.Timestamp(da.index.max()), pd.Timestamp(obs_site1.index.max()))
        if common_end <= common_start:
            continue
        for h in heights:
            forcing = P1_build_temporal_innovation_proxy_dynamic(obs_site1, raw_ref, h, obs_interval_min=interval, tau_h=float(cfg['tau_h']), start=common_start, end=common_end)
            if forcing.empty:
                continue
            response = P1_build_da_minus_noda_response_on_grid(raw_ref, da, h, forcing.index, ref_prefix='WRF', da_prefix=da_prefix)
            tlag, peak_corr, curve = P1__vector_lag_correlation(forcing, response, tau_min=tau_min)
            lag_rows.append({'site': 'Site 1', 'DA_scheme': scheme, 'height_m': int(h), 'obs_interval_min': interval, 'tau_h': float(cfg['tau_h']), 'tau_min': tau_min, 'tau_over_obs_interval': tau_min / interval, 'T_lag_min': tlag, 'T_lag_over_tau': tlag / tau_min if np.isfinite(tlag) and tau_min > 0 else np.nan, 'peak_vector_correlation': peak_corr, 'analysis_start_local_UTC8': common_start, 'analysis_end_local_UTC8': common_end, 'grid_seconds': P1_FIG9_GRID_SECONDS, 'forcing_definition': 'sum(W_t^2 * (OBS_i-WRF_noDA(t))) / sum(W_t), temporal-only U/V innovation proxy', 'response_definition': 'DA-minus-noDA WRF U/V'})
            if h == P1_REPRESENTATIVE_HEIGHT['Site 1']:
                c = curve.copy()
                if not c.empty:
                    c['DA_scheme'] = scheme
                    c['height_m'] = h
                    c['tau_min'] = tau_min
                    corr_curves[scheme] = c
        h = P1_REPRESENTATIVE_HEIGHT['Site 1']
        seg_start = max(pd.Timestamp(P1_FIG9_EXAMPLE_START), common_start)
        seg_end = min(pd.Timestamp(P1_FIG9_EXAMPLE_END), common_end)
        if seg_end > seg_start:
            forcing = P1_build_temporal_innovation_proxy_dynamic(obs_site1, raw_ref, h, obs_interval_min=interval, tau_h=float(cfg['tau_h']), start=seg_start, end=seg_end)
            response = P1_build_da_minus_noda_response_on_grid(raw_ref, da, h, forcing.index, ref_prefix='WRF', da_prefix=da_prefix)
            d = forcing[['forcing_proxy_mag']].join(response[['response_mag']], how='inner')
            if not d.empty:
                fscaled = P1__robust_unit_scale(d['forcing_proxy_mag'])
                rscaled = P1__robust_unit_scale(d['response_mag'])
                for tt, fs, rs in zip(d.index, fscaled, rscaled):
                    representative_rows.append({'time_local_UTC8': tt, 'DA_scheme': scheme, 'height_m': h, 'forcing_proxy_normalized': fs, 'response_DA_minus_noDA_normalized': rs, 'forcing_proxy_mag_mps': float(d.loc[tt, 'forcing_proxy_mag']) if np.isfinite(d.loc[tt, 'forcing_proxy_mag']) else np.nan, 'response_mag_mps': float(d.loc[tt, 'response_mag']) if np.isfinite(d.loc[tt, 'response_mag']) else np.nan})
    lag_table = pd.DataFrame(lag_rows)
    representative = pd.DataFrame(representative_rows)
    return (lag_table, representative, corr_curves)

def P1_plot_fig10_temporal_forcing_and_response(lag_table: pd.DataFrame, representative: pd.DataFrame) -> None:
    """Fig. 10: temporal-weighting/forcing-response diagnostic using current-time innovation."""
    if lag_table is None or lag_table.empty:
        warnings.warn('Fig.10 skipped because no forcing-response lag diagnostics were available.')
        return
    fig, axes = plt.subplots(2, 2, figsize=(11.6, 8.2), constrained_layout=False)
    scheme_style = {'WRF-DA 10 min': dict(color=P1_CASE_STYLE['WRF-DA']['color'], marker='o'), 'WRF-DA 1 h': dict(color='#7A3E00', marker='s')}

    def _annotate_extrema(ax, x, y, scheme: str, value_fmt: str='{:.1f}') -> None:
        """Annotate Fig.10(c,d) extrema into the central blank space.

        Placement rule requested for readability:
          - lower 10-min DA curve: labels always above the curve;
          - upper 1-h DA curve: labels always below the curve.
        Horizontal offsets are adjusted near the left/right edges so labels stay inside.
        """
        x_arr = np.asarray(pd.Series(x), dtype=float)
        y_arr = np.asarray(pd.Series(y), dtype=float)
        valid = np.isfinite(x_arr) & np.isfinite(y_arr)
        if valid.sum() == 0:
            return
        x_arr = x_arr[valid]
        y_arr = y_arr[valid]
        idx_min = int(np.argmin(y_arr))
        idx_max = int(np.argmax(y_arr))
        x_mid = float(np.nanmedian(x_arr))
        if scheme == 'WRF-DA 10 min':
            dy = 12
            va = 'bottom'
        else:
            dy = -12
            va = 'top'
        for kind, idx in (('min', idx_min), ('max', idx_max)):
            xx = float(x_arr[idx])
            yy = float(y_arr[idx])
            if xx >= x_mid:
                dx = -8
                ha = 'right'
            else:
                dx = 8
                ha = 'left'
            label = f'{kind}=' + value_fmt.format(yy)
            ax.annotate(label, xy=(xx, yy), xytext=(dx, dy), textcoords='offset points', ha=ha, va=va, fontsize=8.8, color=scheme_style[scheme]['color'], bbox=dict(facecolor='white', edgecolor='none', alpha=0.82, pad=0.18), arrowprops=dict(arrowstyle='-', color=scheme_style[scheme]['color'], lw=0.8, alpha=0.75, shrinkA=0, shrinkB=0), zorder=6)
    ax = axes[0, 0]
    xnorm = np.linspace(-1.8, 1.8, 1000)
    tau_ratio = 0.111 * 60.0 / 10.0
    individual = []
    for center in (-1.0, 0.0, 1.0):
        delta_norm = xnorm - center
        a = np.abs(delta_norm)
        w = np.zeros_like(a)
        w[a <= tau_ratio / 2.0] = 1.0
        ramp = (a > tau_ratio / 2.0) & (a < tau_ratio)
        w[ramp] = 2.0 * (1.0 - a[ramp] / tau_ratio)
        individual.append(w)
        ax.plot(xnorm, w, color='0.68', linewidth=1.0, linestyle='-', alpha=0.85)
    total = np.sum(np.vstack(individual), axis=0)
    ax.plot(xnorm, total, color='black', linewidth=2.0)
    ax.text(0.03, 0.15, 'Grey: individual temporal weights\nBlack: combined temporal weight', transform=ax.transAxes, ha='left', va='bottom', fontsize=8.8, bbox=dict(facecolor='white', edgecolor='0.82', alpha=0.88, boxstyle='round,pad=0.25'))
    for center in (-1.0, 0.0, 1.0):
        ax.axvline(center, color='0.82', linewidth=0.7)
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-0.03, max(1.18, np.nanmax(total) * 1.08))
    ax.set_xlabel('Normalized time, $(t-t_0)/\\Delta t_{obs}$')
    ax.set_ylabel('Temporal weight, $W_t$')
    ax.set_title('Prescribed temporal weighting')
    ax.text(0.1, 0.96, '10-min DA: $\tau$=6.66 min 1-h DA: $\tau$=39.96 min\n$\\tau/\\Delta t_{obs}$=0.666 for both', transform=ax.transAxes, ha='left', va='top', fontsize=9.1)
    P1_add_panel_label(ax, '(a)')
    ax.grid(True, alpha=0.16, linewidth=0.5)
    ax = axes[0, 1]
    if representative is not None and (not representative.empty):
        for scheme in ('WRF-DA 10 min', 'WRF-DA 1 h'):
            g = representative[representative['DA_scheme'] == scheme].sort_values('time_local_UTC8')
            if g.empty:
                continue
            st = scheme_style[scheme]
            ax.plot(g['time_local_UTC8'], g['forcing_proxy_normalized'], color=st['color'], linestyle=':', linewidth=1.45, alpha=0.92)
            ax.plot(g['time_local_UTC8'], g['response_DA_minus_noDA_normalized'], color=st['color'], linestyle='-', linewidth=2.05)
        ax.set_ylim(-0.1, 1.2)
        ax.set_xlabel('Local time (UTC+8)')
        ax.set_ylabel('Normalized magnitude')
        ax.set_title(f"Current-time innovation proxy and DA response, Site 1 ({P1_REPRESENTATIVE_HEIGHT['Site 1']} m)")
        P1_setup_time_axis(ax, minticks=4, maxticks=6)
    else:
        ax.text(0.5, 0.5, 'No representative forcing-response series', transform=ax.transAxes, ha='center', va='center')
    P1_add_panel_label(ax, '(b)')
    ax.grid(True, alpha=0.16, linewidth=0.5)
    ax = axes[1, 0]
    for scheme in ('WRF-DA 10 min', 'WRF-DA 1 h'):
        g = lag_table[lag_table['DA_scheme'] == scheme].sort_values('height_m')
        if g.empty:
            continue
        st = scheme_style[scheme]
        ax.plot(g['height_m'], g['T_lag_min'], color=st['color'], linestyle='-', marker=st['marker'], markersize=5.2, linewidth=1.9, label=scheme)
    for scheme in ('WRF-DA 10 min', 'WRF-DA 1 h'):
        g = lag_table[lag_table['DA_scheme'] == scheme].sort_values('height_m')
        if g.empty:
            continue
        _annotate_extrema(ax, g['height_m'], g['T_lag_min'], scheme, value_fmt='{:.1f}')
    ax.set_xlabel('LiDAR height (m)')
    ax.set_ylabel('$T_{lag}$ (min)')
    ax.set_title('Forcing-response lag')
    P1_add_panel_label(ax, '(c)')
    ax.grid(True, alpha=0.2, linewidth=0.55)
    ax = axes[1, 1]
    for scheme in ('WRF-DA 10 min', 'WRF-DA 1 h'):
        g = lag_table[lag_table['DA_scheme'] == scheme].sort_values('height_m')
        if g.empty:
            continue
        st = scheme_style[scheme]
        ax.plot(g['height_m'], g['T_lag_over_tau'], color=st['color'], linestyle='-', marker=st['marker'], markersize=5.2, linewidth=1.9, label=scheme)
    ax.axhline(1.0, color='0.45', linestyle=':', linewidth=0.9, label='$T_{lag}/\tau=1$')
    for scheme in ('WRF-DA 10 min', 'WRF-DA 1 h'):
        g = lag_table[lag_table['DA_scheme'] == scheme].sort_values('height_m')
        if g.empty:
            continue
        _annotate_extrema(ax, g['height_m'], g['T_lag_over_tau'], scheme, value_fmt='{:.2f}')
    ax.set_xlabel('LiDAR height (m)')
    ax.set_ylabel('$T_{lag}/\tau$')
    ax.set_title('Lag normalized by temporal half window')
    P1_add_panel_label(ax, '(d)')
    ax.grid(True, alpha=0.2, linewidth=0.55)
    from matplotlib.lines import Line2D as _L2D
    legend_handles = [_L2D([], [], linestyle='None', marker=None, label='DA frequency:'), _L2D([0], [0], color=scheme_style['WRF-DA 10 min']['color'], linestyle='-', marker='o', markersize=6.0, linewidth=1.9, label='WRF-DA (10 min)'), _L2D([0], [0], color=scheme_style['WRF-DA 1 h']['color'], linestyle='-', marker='s', markersize=6.0, linewidth=1.9, label='WRF-DA (1 h)'), _L2D([], [], linestyle='None', marker=None, label='Line type:'), _L2D([0], [0], color='0.20', linestyle='-', linewidth=2.0, label='Actual model response'), _L2D([0], [0], color='0.20', linestyle=':', linewidth=2.0, label='Temporal forcing proxy')]
    fig.legend(handles=legend_handles, loc='upper center', bbox_to_anchor=(0.5, 0.995), ncol=3, frameon=False, columnspacing=1.55, handlelength=2.6, handletextpad=0.55, borderaxespad=0.0)
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.095, top=0.855, hspace=0.34, wspace=0.27)
    P1_save_figure(fig, 'Fig_10_temporal_weighting_forcing_response_lag_2x2_dynamic_proxy')

def P1_plot_fig9_temporal_forcing_and_response(lag_table: pd.DataFrame, representative: pd.DataFrame) -> None:
    """Fig. 9: Site-1 temporal weighting and forcing-response lag diagnostic (2×2).

    Panel (b): Site-1 WRF-DA frequency comparison (10 min vs 1 h).
    Panels (c,d): Site 1 only, with three clearly separated curves:
      - WRF-DA (10 min)
      - SRTM-WRF-DA (10 min)
      - WRF-DA (1 h)
    Min/max values are intentionally NOT annotated on the figure; they are
    exported to a dedicated CSV table instead.
    """
    if lag_table is None or lag_table.empty:
        warnings.warn('Fig.9 skipped because no forcing-response lag diagnostics were available.')
        return
    lag_table = lag_table[lag_table['site'] == 'Site 1'].copy()
    if lag_table.empty:
        warnings.warn('Fig.9 skipped because no Site-1 lag diagnostics were available.')
        return
    fig, axes = plt.subplots(2, 2, figsize=(11.8, 8.4), constrained_layout=False)
    COL_10 = '#E69F00'
    COL_SRTM10 = '#CC79A7'
    COL_1H = '#0072B2'
    panel_b_style = {'WRF-DA 10 min': dict(color=COL_10), 'WRF-DA 1 h': dict(color=COL_1H)}
    panel_cd_style = {'Site 1 WRF-DA (10 min)': dict(color=COL_10, marker='o'), 'Site 1 SRTM-WRF-DA (10 min)': dict(color=COL_SRTM10, marker='D'), 'Site 1 WRF-DA (1 h)': dict(color=COL_1H, marker='s')}
    ordered_cd = ['Site 1 WRF-DA (10 min)', 'Site 1 SRTM-WRF-DA (10 min)', 'Site 1 WRF-DA (1 h)']
    ax = axes[0, 0]
    xnorm = np.linspace(-1.8, 1.8, 1000)
    tau_ratio = 0.111 * 60.0 / 10.0
    individual = []
    for center in (-1.0, 0.0, 1.0):
        delta_norm = xnorm - center
        a = np.abs(delta_norm)
        w = np.zeros_like(a)
        w[a <= tau_ratio / 2.0] = 1.0
        ramp = (a > tau_ratio / 2.0) & (a < tau_ratio)
        w[ramp] = 2.0 * (1.0 - a[ramp] / tau_ratio)
        individual.append(w)
        ax.plot(xnorm, w, color='0.72', linewidth=1.0, linestyle='-', alpha=0.9)
    total = np.sum(np.vstack(individual), axis=0)
    ax.plot(xnorm, total, color='black', linewidth=2.0)
    ax.text(0.03, 0.15, 'Grey: individual temporal weights\nBlack: combined temporal weight', transform=ax.transAxes, ha='left', va='bottom', fontsize=12.8, bbox=dict(facecolor='white', edgecolor='0.82', alpha=0.88, boxstyle='round,pad=0.25'))
    for center in (-1.0, 0.0, 1.0):
        ax.axvline(center, color='0.82', linewidth=0.7)
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-0.03, max(1.18, np.nanmax(total) * 1.08))
    ax.set_xlabel('Normalized time, $(t-t_0)/\\Delta t_{obs}$')
    ax.set_ylabel('Temporal weight, $W_t$')
    ax.set_title('Prescribed temporal weighting')
    ax.text(0.03, 0.96, '10-min DA: $\\tau$=6.66 min\n1-h DA: $\\tau$=39.96 min\n$\\tau/\\Delta t_{obs}$=0.666 for both', transform=ax.transAxes, ha='left', va='top', fontsize=9.1)
    P1_add_panel_label(ax, '(a)')
    ax.grid(True, alpha=0.16, linewidth=0.5)
    ax = axes[0, 1]
    if representative is not None and (not representative.empty):
        for scheme in ('WRF-DA 10 min', 'WRF-DA 1 h'):
            g = representative[representative['DA_scheme'] == scheme].sort_values('time_local_UTC8')
            if g.empty:
                continue
            st = panel_b_style[scheme]
            ax.plot(g['time_local_UTC8'], g['forcing_proxy_normalized'], color=st['color'], linestyle=':', linewidth=1.45, alpha=0.95)
            ax.plot(g['time_local_UTC8'], g['response_DA_minus_noDA_normalized'], color=st['color'], linestyle='-', linewidth=2.05)
        ax.set_ylim(-0.1, 1.2)
        ax.set_xlabel('Local time (UTC+8)')
        ax.set_ylabel('Normalized magnitude')
        ax.set_title(f"Forcing proxy and DA response, Site 1 ({P1_REPRESENTATIVE_HEIGHT['Site 1']} m)")
        P1_setup_time_axis(ax, minticks=4, maxticks=6)
    else:
        ax.text(0.5, 0.5, 'No representative forcing-response series', transform=ax.transAxes, ha='center', va='center')
    P1_add_panel_label(ax, '(b)')
    ax.grid(True, alpha=0.16, linewidth=0.5)
    ax = axes[1, 0]
    x_all = []
    for scheme in ordered_cd:
        g = lag_table[lag_table['DA_scheme'] == scheme].sort_values('height_m')
        if g.empty:
            continue
        st = panel_cd_style[scheme]
        x_all.extend(list(pd.to_numeric(g['height_m'], errors='coerce').dropna().to_numpy()))
        ax.plot(g['height_m'], g['T_lag_min'], color=st['color'], linestyle='-', marker=st['marker'], markersize=5.3, linewidth=2.0, label=scheme)
    if x_all:
        ax.set_xlim(min(x_all) - 5, max(x_all) + 5)
    ax.set_xlabel('LiDAR height (m)')
    ax.set_ylabel('$T_{lag}$ (min)')
    ax.set_title('Forcing-response lag, Site 1')
    P1_add_panel_label(ax, '(c)')
    ax.grid(True, alpha=0.2, linewidth=0.55)
    ax = axes[1, 1]
    x_all = []
    for scheme in ordered_cd:
        g = lag_table[lag_table['DA_scheme'] == scheme].sort_values('height_m')
        if g.empty:
            continue
        st = panel_cd_style[scheme]
        x_all.extend(list(pd.to_numeric(g['height_m'], errors='coerce').dropna().to_numpy()))
        ax.plot(g['height_m'], g['T_lag_over_tau'], color=st['color'], linestyle='-', marker=st['marker'], markersize=5.3, linewidth=2.0, label=scheme)
    ax.axhline(1.0, color='0.45', linestyle=':', linewidth=0.9)
    if x_all:
        ax.set_xlim(min(x_all) - 5, max(x_all) + 5)
    ax.set_xlabel('LiDAR height (m)')
    ax.set_ylabel('$T_{lag}/\\tau$')
    ax.set_title('Lag normalized by temporal half window, Site 1')
    P1_add_panel_label(ax, '(d)')
    ax.grid(True, alpha=0.2, linewidth=0.55)
    from matplotlib.lines import Line2D as _L2D
    legend_handles = [_L2D([], [], linestyle='None', marker=None, label='Panel (b):'), _L2D([0], [0], color=COL_10, linestyle='-', linewidth=2.0, label='WRF-DA (10 min)'), _L2D([0], [0], color=COL_1H, linestyle='-', linewidth=2.0, label='WRF-DA (1 h)'), _L2D([0], [0], color='0.20', linestyle='-', linewidth=2.0, label='Actual model response'), _L2D([0], [0], color='0.20', linestyle=':', linewidth=2.0, label='Temporal forcing proxy'), _L2D([], [], linestyle='None', marker=None, label='Panels (c,d):'), _L2D([0], [0], color=COL_10, marker='o', linestyle='-', linewidth=2.0, markersize=5.8, label='WRF-DA (10 min)'), _L2D([0], [0], color=COL_SRTM10, marker='D', linestyle='-', linewidth=2.0, markersize=5.4, label='SRTM-WRF-DA (10 min)'), _L2D([0], [0], color=COL_1H, marker='s', linestyle='-', linewidth=2.0, markersize=5.8, label='WRF-DA (1 h)')]
    fig.legend(handles=legend_handles, loc='upper center', bbox_to_anchor=(0.5, 0.995), ncol=4, frameon=False, columnspacing=1.35, handlelength=2.4, handletextpad=0.5, borderaxespad=0.0, fontsize=10.3)
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.095, top=0.84, hspace=0.34, wspace=0.28)
    P1_save_figure(fig, 'Fig_9_temporal_weighting_forcing_response_lag_2x2_W2_proxy')

def P1_build_hourly_da_improvement_by_height(hourly_error_samples: pd.DataFrame) -> pd.DataFrame:
    """Compute hourly DA improvement (%) at each LiDAR height.

    This uses exactly the SAME height-specific hourly RMSE/cRMSE values already
    used by the hourly boxplot and continuous-error figures.  Therefore no new
    timestamp matching, interpolation, or averaging is introduced here.

    Pair definitions
    ----------------
    WRF -> WRF-DA
    SRTM-WRF -> SRTM-WRF-DA

    Improvement is defined as::

        100 * (Error_noDA - Error_DA) / Error_noDA

    Positive values indicate error reduction (improvement); negative values
    indicate degradation.  A value is left NaN if the no-DA error is zero or
    non-finite.
    """
    if hourly_error_samples is None or hourly_error_samples.empty:
        return pd.DataFrame()
    pairs = [('WRF', 'WRF-DA', 'WRF -> WRF-DA'), ('SRTM-WRF', 'SRTM-WRF-DA', 'SRTM-WRF -> SRTM-WRF-DA')]
    key_cols = ['site', 'height_m', 'variable', 'local_hour']
    rows = []
    for no_da, da, pair_name in pairs:
        a = hourly_error_samples[hourly_error_samples['case'] == no_da].copy()
        b = hourly_error_samples[hourly_error_samples['case'] == da].copy()
        if a.empty or b.empty:
            continue
        a = a[key_cols + ['hourly_error', 'N_10min_samples']].rename(columns={'hourly_error': 'error_noDA', 'N_10min_samples': 'N_noDA'})
        b = b[key_cols + ['hourly_error', 'N_10min_samples']].rename(columns={'hourly_error': 'error_DA', 'N_10min_samples': 'N_DA'})
        m = a.merge(b, on=key_cols, how='inner', validate='one_to_one')
        if m.empty:
            continue
        den = pd.to_numeric(m['error_noDA'], errors='coerce').to_numpy(float)
        num_da = pd.to_numeric(m['error_DA'], errors='coerce').to_numpy(float)
        improvement = np.full(len(m), np.nan, dtype=float)
        ok = np.isfinite(den) & np.isfinite(num_da) & (np.abs(den) > 1e-12)
        improvement[ok] = 100.0 * (den[ok] - num_da[ok]) / den[ok]
        m['pair'] = pair_name
        m['noDA_case'] = no_da
        m['DA_case'] = da
        m['improvement_pct'] = improvement
        m['N_10min_samples_pair'] = np.minimum(pd.to_numeric(m['N_noDA'], errors='coerce'), pd.to_numeric(m['N_DA'], errors='coerce'))
        rows.append(m)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()

def P1_summarize_hourly_da_improvement(hourly_improvement: pd.DataFrame) -> pd.DataFrame:
    """Summarize hourly DA improvement distributions across LiDAR heights."""
    if hourly_improvement is None or hourly_improvement.empty:
        return pd.DataFrame()

    def q25(x):
        return float(np.nanpercentile(np.asarray(x, dtype=float), 25.0))

    def q75(x):
        return float(np.nanpercentile(np.asarray(x, dtype=float), 75.0))
    return hourly_improvement.groupby(['site', 'variable', 'pair', 'local_hour'], as_index=False).agg(N_heights=('height_m', 'nunique'), median_improvement_pct=('improvement_pct', 'median'), mean_improvement_pct=('improvement_pct', 'mean'), q25_improvement_pct=('improvement_pct', q25), q75_improvement_pct=('improvement_pct', q75), min_improvement_pct=('improvement_pct', 'min'), max_improvement_pct=('improvement_pct', 'max'), min_10min_samples_per_height=('N_10min_samples_pair', 'min'), max_10min_samples_per_height=('N_10min_samples_pair', 'max'))

def P1_plot_hourly_da_improvement_continuous(summary: pd.DataFrame) -> None:
    """Plot diurnal DA improvement: median across heights with min-max shading.

    Rows are Site 1 / Site 2; columns are WS / WD.  The orange curve is
    WRF -> WRF-DA and the magenta curve is SRTM-WRF -> SRTM-WRF-DA, matching
    the DA colors used throughout the paper.  Positive values mean DA reduces
    hourly RMSE/cRMSE relative to its matched no-DA case.
    """
    if summary is None or summary.empty:
        warnings.warn('Hourly DA-improvement figure skipped because no summary was available.')
        return
    fig, axes = plt.subplots(2, 2, figsize=(15.0, 8.9), constrained_layout=False)
    panel_map = [('Site 1', 'WS', axes[0, 0], '(a)'), ('Site 1', 'WD', axes[0, 1], '(b)'), ('Site 2', 'WS', axes[1, 0], '(c)'), ('Site 2', 'WD', axes[1, 1], '(d)')]
    pair_style = {'WRF -> WRF-DA': dict(color=P1_CASE_STYLE['WRF-DA']['color'], marker='o'), 'SRTM-WRF -> SRTM-WRF-DA': dict(color=P1_CASE_STYLE['SRTM-WRF-DA']['color'], marker='o')}
    for site, var, ax, letter in panel_map:
        d = summary[(summary['site'] == site) & (summary['variable'] == var)].copy()
        if d.empty:
            ax.text(0.5, 0.5, 'No common-support data', transform=ax.transAxes, ha='center', va='center')
            P1_add_panel_label(ax, letter)
            continue
        for pair, sty in pair_style.items():
            g = d[d['pair'] == pair].sort_values('local_hour').copy()
            if g.empty:
                continue
            x = pd.to_numeric(g['local_hour'], errors='coerce').to_numpy(float)
            y = pd.to_numeric(g['median_improvement_pct'], errors='coerce').to_numpy(float)
            lo = pd.to_numeric(g['min_improvement_pct'], errors='coerce').to_numpy(float)
            hi = pd.to_numeric(g['max_improvement_pct'], errors='coerce').to_numpy(float)
            ok = np.isfinite(x) & np.isfinite(y) & np.isfinite(lo) & np.isfinite(hi)
            x, y, lo, hi = (x[ok], y[ok], lo[ok], hi[ok])
            if x.size == 0:
                continue
            order = np.argsort(x)
            x, y, lo, hi = (x[order], y[order], lo[order], hi[order])
            cuts = np.where(np.diff(x) > 1.01)[0] + 1
            for xs, ys, los, his in zip(np.split(x, cuts), np.split(y, cuts), np.split(lo, cuts), np.split(hi, cuts)):
                ax.fill_between(xs, los, his, color=sty['color'], alpha=0.13, linewidth=0.0, zorder=1)
                ax.plot(xs, ys, color=sty['color'], linewidth=1.9, marker=sty['marker'], markersize=3.2, zorder=3)
        ax.axhline(0.0, color='0.35', linewidth=0.9, linestyle='--', zorder=2)
        ax.set_xlim(0, 23)
        ax.set_xticks(np.arange(0, 24, 3))
        ax.set_xticklabels([f'{hh:02d}:00' for hh in range(0, 24, 3)])
        ax.grid(True, axis='both', alpha=0.16, linewidth=0.5)
        ax.set_ylabel('DA error reduction (%)')
        ax.set_title(f"{site} — {('Wind speed' if var == 'WS' else 'Wind direction')}")
        P1_add_panel_label(ax, letter)
    axes[1, 0].set_xlabel('Local time (UTC+8)')
    axes[1, 1].set_xlabel('Local time (UTC+8)')
    handles = [Line2D([0], [0], color=pair_style[p]['color'], linewidth=1.9, marker='o', markersize=4.0, label=p) for p in pair_style]
    fig.legend(handles=handles, loc='upper center', bbox_to_anchor=(0.5, 0.985), ncol=2, frameon=False, columnspacing=1.8, handlelength=2.3)
    fig.suptitle('Hourly DA improvement across LiDAR heights', y=0.995, fontsize=15.0)
    fig.text(0.5, 0.955, 'Solid line: median across heights; shaded band: min–max range; positive = DA improvement', ha='center', va='top', fontsize=10.5)
    fig.subplots_adjust(left=0.075, right=0.985, bottom=0.095, top=0.865, hspace=0.34, wspace=0.25)
    P1_save_figure(fig, 'Fig_3_1_hourly_DA_improvement_continuous_range')

def P1_export_three_height_temporal_data(site: str, obs_by_site: Dict[str, pd.DataFrame], models_by_site: Dict[str, Dict[str, pd.DataFrame]]) -> pd.DataFrame:
    """Export exactly the three heights shown in the site full-period figure."""
    if site not in P1_SITE_HEIGHTS or site not in obs_by_site:
        return pd.DataFrame()
    heights = [int(min(P1_SITE_HEIGHTS[site])), int(P1_MAIN_FIGURE_HEIGHT[site]), int(max(P1_SITE_HEIGHTS[site]))]
    parts = []
    obs = obs_by_site[site]
    models = models_by_site.get(site, {})
    for h in heights:
        cols = {}
        for base in (f'OBS_WS_{h}', f'OBS_WS_STD_{h}', f'OBS_WD_{h}', f'OBS_WD_STD_{h}'):
            if base in obs.columns:
                cols[base] = P1_clip_to_evaluation_window(obs[[base]], site)[base]
        for case in P1_CASE_ORDER:
            d = models.get(case, pd.DataFrame())
            for var in ('WS', 'WD'):
                c = f'{case}_{var}_{h}'
                if c in d.columns:
                    cols[c] = P1_clip_to_evaluation_window(d[[c]], site)[c]
        if not cols:
            continue
        frame = pd.concat(cols, axis=1).sort_index()
        frame.insert(0, 'height_m', h)
        frame.insert(0, 'time_local_UTC8', frame.index)
        frame = frame.reset_index(drop=True)
        parts.append(frame)
    return pd.concat(parts, ignore_index=True, sort=False) if parts else pd.DataFrame()

def P1_main() -> None:
    """Section 3.1 standalone workflow: only the requested diurnal-variability figures/statistics."""
    P1_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    P1_write_path_resolution_csv()
    print('Resolved input paths:')
    for row in P1_PATH_RESOLUTION_LOG:
        print(f"  {row['label']}: {row['selected_path']} | exists={row['selected_exists']}")
    warnings.warn('Site 1 SRTM-WRF currently uses the user-requested 9/3/1/0.33 km no-DA run. Its comparison with the refined DA run is flagged as non-clean until grid matching is verified.')
    print('[1/4] Reading observations ...')
    obs_by_site: Dict[str, pd.DataFrame] = {}
    try:
        obs_by_site['Site 1'] = P1_clip_to_evaluation_window(P1_read_yushe_observations(), 'Site 1')
        print('  OK Site 1 observations:', len(obs_by_site['Site 1']))
    except Exception as exc:
        warnings.warn(f'Site 1 observation read failed: {exc}')
    try:
        obs_by_site['Site 2'] = P1_clip_to_evaluation_window(P1_read_mile_observations(), 'Site 2')
        print('  OK Site 2 observations:', len(obs_by_site['Site 2']))
    except Exception as exc:
        warnings.warn(f'Site 2 observation read failed: {exc}')
    print('[2/4] Reading four WRF cases and interpolating to LiDAR heights ...')
    models_by_site: Dict[str, Dict[str, pd.DataFrame]] = {'Site 1': {}, 'Site 2': {}}
    for cfg in P1_build_case_configs():
        missing_dirs = sorted({str(P1__segment_base_dir(cfg, seg)) for seg in cfg.segments if not P1__segment_base_dir(cfg, seg).exists()})
        if missing_dirs:
            warnings.warn(f"Missing path(s): {cfg.site} | {cfg.case} | {' | '.join(missing_dirs)}")
            continue
        try:
            d = P1_clip_to_evaluation_window(P1_read_case(cfg, P1_SITE_HEIGHTS[cfg.site]), cfg.site)
            P1_validate_da_absolute_clock(cfg, d)
            models_by_site[cfg.site][cfg.case] = d
            print(f'  OK {cfg.site} | {cfg.case} | n_processed={len(d)}')
        except Exception as exc:
            warnings.warn(f'Failed {cfg.site} | {cfg.case}: {exc}')
    print('[3/4] Computing full-period and hourly statistics ...')
    metric_frames = []
    pooled_frames = []
    for site, obs in obs_by_site.items():
        models = models_by_site.get(site, {})
        if not models:
            continue
        metric_frames.append(P1_compute_metrics(site, obs, models))
        pooled_frames.append(P1_compute_pooled_all_height_metrics(site, obs, models))
    metrics = pd.concat(metric_frames, ignore_index=True) if metric_frames else pd.DataFrame()
    all_height_summary = P1_compute_all_height_summary(metrics)
    pooled = pd.concat(pooled_frames, ignore_index=True) if pooled_frames else pd.DataFrame()
    hourly_samples = P1_build_diurnal_error_boxplot_samples(obs_by_site, models_by_site)
    hourly_summary = P1_summarize_diurnal_error_boxplot_samples(hourly_samples)
    hourly_coverage = P1_build_diurnal_error_coverage_audit(hourly_samples)
    hourly_da_improvement = P1_build_hourly_da_improvement_by_height(hourly_samples)
    hourly_da_improvement_summary = P1_summarize_hourly_da_improvement(hourly_da_improvement)
    common_support = P1_build_common_support_summary(obs_by_site, models_by_site)
    exact_common_audit, exact_common_hourly_audit = P1_build_exact_common_completeness_audit(obs_by_site, models_by_site)
    for site in ('Site 1', 'Site 2'):
        d = P1_export_three_height_temporal_data(site, obs_by_site, models_by_site)
        d.to_csv(P1_OUTPUT_DIR / f"3_1_{site.replace(' ', '')}_three_height_full_period_timeseries.csv", index=False, encoding='utf-8-sig')
    metrics.to_csv(P1_OUTPUT_DIR / '3_1_metrics_by_height_full_period.csv', index=False, encoding='utf-8-sig')
    all_height_summary.to_csv(P1_OUTPUT_DIR / '3_1_full_period_all_height_summary_equal_weight.csv', index=False, encoding='utf-8-sig')
    pooled.to_csv(P1_OUTPUT_DIR / '3_1_full_period_all_height_pooled_diagnostic.csv', index=False, encoding='utf-8-sig')
    hourly_samples.to_csv(P1_OUTPUT_DIR / '3_1_hourly_all_height_error_values.csv', index=False, encoding='utf-8-sig')
    hourly_summary.to_csv(P1_OUTPUT_DIR / '3_1_hourly_all_height_error_summary.csv', index=False, encoding='utf-8-sig')
    hourly_coverage.to_csv(P1_OUTPUT_DIR / '3_1_hourly_all_height_coverage_audit.csv', index=False, encoding='utf-8-sig')
    hourly_da_improvement.to_csv(P1_OUTPUT_DIR / '3_1_hourly_DA_improvement_by_height.csv', index=False, encoding='utf-8-sig')
    hourly_da_improvement_summary.to_csv(P1_OUTPUT_DIR / '3_1_hourly_DA_improvement_summary_across_heights.csv', index=False, encoding='utf-8-sig')
    common_support.to_csv(P1_OUTPUT_DIR / '3_1_common_four_case_time_support_by_height.csv', index=False, encoding='utf-8-sig')
    exact_common_audit.to_csv(P1_OUTPUT_DIR / '00_exact_common_support_by_height.csv', index=False, encoding='utf-8-sig')
    exact_common_hourly_audit.to_csv(P1_OUTPUT_DIR / '00_exact_common_support_by_calendar_hour.csv', index=False, encoding='utf-8-sig')
    print('[4/4] Plotting Section 3.1 figures only ...')
    P1_plot_site_three_height_temporal_response('Site 1', obs_by_site, models_by_site)
    P1_plot_site_three_height_temporal_response('Site 2', obs_by_site, models_by_site)
    P1_plot_fig5_error_metrics_only(all_height_summary)
    P1_plot_diurnal_error_boxplots(hourly_samples)
    P1_plot_diurnal_error_continuous(hourly_summary)
    P1_plot_hourly_da_improvement_continuous(hourly_da_improvement_summary)
    print('Complete. Output directory:', P1_OUTPUT_DIR)

# =============================================================================
# PAPER-2 SECTION 3.1 SETTINGS
# =============================================================================
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    # SCI-oriented sizing: enlarged, but still compact enough for multi-panel figures.
    "font.size": 13.5,
    "axes.labelsize": 14.5,
    "axes.titlesize": 14.5,
    "figure.titlesize": 15.0,
    "legend.fontsize": 9.5,
    "xtick.labelsize": 12.5,
    "ytick.labelsize": 12.5,
    "axes.linewidth": 1.1,
    "lines.linewidth": 2.0,
    "xtick.major.width": 1.0,
    "ytick.major.width": 1.0,
    "xtick.major.size": 4.0,
    "ytick.major.size": 4.0,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

SAVE_DPI = 1200
SITE1_HEIGHTS = np.array([40, 44, 47, 58, 61, 73, 91, 101, 113, 121, 135, 143], float)
SITE2_HEIGHTS = np.array([40, 60, 80, 90, 100, 110, 120, 140, 160, 180, 200, 210], float)

SITE1_OBS_CANDIDATES = [
    r"C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx",
]
SITE1_OBS_SHEET = "山西榆社20221222"

SITE2_OBS_CANDIDATES = [
    r"C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx",
]
SITE2_OBS_SHEET = "弥勒20230917"


def drive_variants(path_text: str) -> List[Path]:
    """FINAL policy: only use the explicitly configured path; no drive substitution."""
    return [Path(str(path_text))]


def resolve_path(candidates: Sequence[str | Path], kind: str = "path", required: bool = True) -> Optional[Path]:
    expanded: List[Path] = []
    for c in candidates:
        expanded.extend(drive_variants(str(c)))
    for p in expanded:
        if p.exists():
            return p
    if required:
        msg = f"Cannot find {kind}. Tried:\n" + "\n".join(f"  - {p}" for p in expanded)
        raise FileNotFoundError(msg)
    return None


def safe_mkdir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def circular_mean_deg(a: np.ndarray, axis=0) -> np.ndarray:
    a = np.asarray(a, float)
    rad = np.deg2rad(a)
    s = np.nanmean(np.sin(rad), axis=axis)
    c = np.nanmean(np.cos(rad), axis=axis)
    return np.mod(np.rad2deg(np.arctan2(s, c)), 360.0)


def angle_diff_deg(pred: np.ndarray, obs: np.ndarray) -> np.ndarray:
    return (np.asarray(pred) - np.asarray(obs) + 180.0) % 360.0 - 180.0


def calc_metrics(pred: np.ndarray, obs: np.ndarray, circular: bool = False) -> Dict[str, float]:
    pred = np.asarray(pred, float).ravel()
    obs = np.asarray(obs, float).ravel()
    ok = np.isfinite(pred) & np.isfinite(obs)
    pred, obs = pred[ok], obs[ok]
    n = pred.size
    if n == 0:
        return dict(MBE=np.nan, MAE=np.nan, RMSE=np.nan, R=np.nan, R2=np.nan, N=0)
    if circular:
        e = angle_diff_deg(pred, obs)
        r = float(np.nanmean(np.cos(np.deg2rad(e))))  # matches supplied MATLAB diagnostic
    else:
        e = pred - obs
        if n >= 2 and np.nanstd(pred) > 0 and np.nanstd(obs) > 0:
            r = float(np.corrcoef(pred, obs)[0, 1])
        else:
            r = np.nan
    return {
        "MBE": float(np.nanmean(e)),
        "MAE": float(np.nanmean(np.abs(e))),
        "RMSE": float(np.sqrt(np.nanmean(e ** 2))),
        "R": r,
        "R2": r ** 2 if np.isfinite(r) else np.nan,
        "N": int(n),
    }


def uv_from_ws_wd(ws: np.ndarray, wd_deg: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Inverse of WD = 270 - atan2(v,u) used in the supplied scripts."""
    ws = np.asarray(ws, float)
    th = np.deg2rad(np.asarray(wd_deg, float))
    return -ws * np.sin(th), -ws * np.cos(th)


def vector_mismatch(ws_a, wd_a, ws_b, wd_b) -> np.ndarray:
    ua, va = uv_from_ws_wd(ws_a, wd_a)
    ub, vb = uv_from_ws_wd(ws_b, wd_b)
    return np.hypot(ua - ub, va - vb)


def read_les_set_profile(set_dir: Path) -> pd.DataFrame:
    uf = set_dir / "radir_U_UMean.csv"
    rf = set_dir / "radir_RMean_uuMean_uuRTotal.csv"
    if not uf.exists() or not rf.exists():
        raise FileNotFoundError(f"Missing U/R profile in {set_dir}")
    udat = np.loadtxt(uf, delimiter=",", skiprows=1)
    rdat = np.loadtxt(rf, delimiter=",", skiprows=1)
    z = udat[:, 0] - udat[0, 0]
    ux, vy = udat[:, 4], udat[:, 5]
    ws = np.hypot(ux, vy)
    wd = np.mod(270.0 - np.rad2deg(np.arctan2(vy, ux)), 360.0)
    uuR, vvR, wwR = rdat[:, 13], rdat[:, 16], rdat[:, 18]
    # Unified Paper-2 comparison quantity: horizontal turbulent kinetic energy.
    # OBS and LES are both evaluated with the same two horizontal components.
    tke = 0.5 * (uuR + vvR)
    ti = np.sqrt(np.maximum(uuR + vvR, 0.0) / np.maximum(ws ** 2, 1e-12) / 2.0)
    return pd.DataFrame({"z": z, "WS": ws, "WD": wd, "TKE": tke, "TI": ti})


def discover_numeric_sets(root: Path) -> List[str]:
    if not root.exists():
        return []
    vals = []
    for p in root.iterdir():
        if p.is_dir():
            try:
                float(p.name)
                vals.append(p.name)
            except Exception:
                pass
    return sorted(vals, key=lambda x: float(x))


def choose_set_ids(root: Path, preferred: Optional[Sequence[str]] = None, fallback_last_n: int = 4) -> List[str]:
    if preferred:
        good = [str(x) for x in preferred if (root / str(x)).exists()]
        if good:
            return good
    found = discover_numeric_sets(root)
    if not found:
        return []
    if fallback_last_n and len(found) > fallback_last_n:
        warnings.warn(
            f"No preferred set IDs found in {root}; using the last {fallback_last_n} numeric sets: {found[-fallback_last_n:]}. "
            "Please verify that these correspond to the intended evaluation window."
        )
        return found[-fallback_last_n:]
    return found


def mean_les_profile(root_candidates: Sequence[str | Path], preferred_set_ids: Optional[Sequence[str]] = None,
                     fallback_last_n: int = 4, required: bool = True) -> Tuple[Optional[pd.DataFrame], str, List[str]]:
    root = resolve_path(root_candidates, kind="LES sets root", required=required)
    if root is None:
        return None, "", []
    ids = choose_set_ids(root, preferred_set_ids, fallback_last_n=fallback_last_n)
    profs = []
    used = []
    for sid in ids:
        try:
            profs.append(read_les_set_profile(root / str(sid)))
            used.append(str(sid))
        except Exception as e:
            warnings.warn(str(e))
    if not profs:
        if required:
            raise RuntimeError(f"No readable LES profiles in {root}")
        return None, str(root), []
    zref = profs[0]["z"].to_numpy(float)
    ws_list, wd_list, tke_list, ti_list = [], [], [], []
    for p in profs:
        z = p["z"].to_numpy(float)
        ws_list.append(np.interp(zref, z, p["WS"], left=np.nan, right=np.nan))
        # interpolate wind direction via vector components to avoid 0/360 artifacts
        uu, vv = uv_from_ws_wd(p["WS"].to_numpy(float), p["WD"].to_numpy(float))
        ui = np.interp(zref, z, uu, left=np.nan, right=np.nan)
        vi = np.interp(zref, z, vv, left=np.nan, right=np.nan)
        wd_list.append(np.mod(270.0 - np.rad2deg(np.arctan2(vi, ui)), 360.0))
        tke_list.append(np.interp(zref, z, p["TKE"], left=np.nan, right=np.nan))
        ti_list.append(np.interp(zref, z, p["TI"], left=np.nan, right=np.nan))
    out = pd.DataFrame({
        "z": zref,
        "WS": np.nanmean(np.vstack(ws_list), axis=0),
        "WD": circular_mean_deg(np.vstack(wd_list), axis=0),
        "TKE": np.nanmean(np.vstack(tke_list), axis=0),
        "TI": np.nanmean(np.vstack(ti_list), axis=0),
    })
    return out, str(root), used


def interp_profile(profile: pd.DataFrame, heights: np.ndarray) -> pd.DataFrame:
    z = profile["z"].to_numpy(float)
    out = {"z": np.asarray(heights, float)}
    for var in ["WS", "TKE", "TI"]:
        out[var] = np.interp(heights, z, profile[var], left=np.nan, right=np.nan)
    u, v = uv_from_ws_wd(profile["WS"].to_numpy(float), profile["WD"].to_numpy(float))
    ui = np.interp(heights, z, u, left=np.nan, right=np.nan)
    vi = np.interp(heights, z, v, left=np.nan, right=np.nan)
    out["WD"] = np.mod(270.0 - np.rad2deg(np.arctan2(vi, ui)), 360.0)
    return pd.DataFrame(out)


def _excel_col_to_num(label: str) -> int:
    n = 0
    for ch in label.upper():
        if ch.isalpha():
            n = n * 26 + (ord(ch) - 64)
    return n


def read_site1_obs_profile(period: str) -> pd.DataFrame:
    """Replicate the Site-1 Excel mapping in the supplied MATLAB scripts.

    period='10' -> 10:20-11:00 mean (bins 63:66, MATLAB 1-based)
    period='15' -> 15:20-16:00 mean (bins 93:96, MATLAB 1-based)
    """
    f = resolve_path(SITE1_OBS_CANDIDATES, kind="Site-1 observation workbook")
    raw = pd.read_excel(f, sheet_name=SITE1_OBS_SHEET, header=None, skiprows=1, nrows=144, usecols="H:DT", engine="openpyxl")
    base = _excel_col_to_num("H")
    def c(letter: str) -> np.ndarray:
        j = _excel_col_to_num(letter) - base
        return pd.to_numeric(raw.iloc[:, j], errors="coerce").to_numpy(float)
    speed_cols = ["H","R","AB","AL","AV","BF","BP","BZ","CJ","CT","DD","DN"]
    ustd_cols  = ["I","S","AC","AM","AW","BG","BQ","CA","CK","CU","DE","DO"]
    dir_cols   = ["L","V","AF","AP","AZ","BJ","BT","CD","CN","CX","DH","DR"]
    vstd_cols  = ["N","X","AH","AR","BB","BL","BV","CF","CP","CZ","DJ","DT"]
    ws = np.column_stack([c(x) for x in speed_cols])
    us = np.column_stack([c(x) for x in ustd_cols])
    wd = np.column_stack([c(x) for x in dir_cols])
    vs = np.column_stack([c(x) for x in vstd_cols])
    # Section 3.1 now uses full 1-h windows for profile/statistics.
    # The workbook has 144 10-min rows per day.
    if str(period).startswith("10"):
        idx = np.arange(60, 66)  # 10:00-11:00: six 10-min bins
    elif str(period).startswith("15"):
        idx = np.arange(90, 96)  # 15:00-16:00: six 10-min bins
    else:
        raise ValueError("Site-1 period must be '10' or '15'.")
    ws_m = np.nanmean(ws[idx], axis=0)
    wd_m = circular_mean_deg(wd[idx], axis=0)
    us_m = np.nanmean(us[idx], axis=0)
    vs_m = np.nanmean(vs[idx], axis=0)
    tke = 0.5 * (us_m ** 2 + vs_m ** 2)  # follows Site-1 legacy scripts (no w-std column used)
    ti = np.sqrt((us_m ** 2 + vs_m ** 2) / np.maximum(ws_m ** 2, 1e-12) / 3.0)
    return pd.DataFrame({"z": SITE1_HEIGHTS, "WS": ws_m, "WD": wd_m, "TKE": tke, "TI": ti})


def read_site2_obs_profile(hour: int, use_w_for_tke: bool = False) -> pd.DataFrame:
    """Read Site-2 LiDAR observations on the exact MATLAB row support.

    The supplied MATLAB post-processing reads Excel rows 13:86411 and then uses
    fixed 1-based array windows for the two Paper-2 periods:
      04:00-05:00 -> 14400:18000
      20:00-21:00 -> 71999:75599
    These windows are reproduced exactly here.  For another hour, the function
    falls back to the instrument HH/MM/SS columns.

    Main-paper TKE is horizontal TKE_h = 0.5*(sigma_u^2 + sigma_v^2).
    """
    f = resolve_path(SITE2_OBS_CANDIDATES, kind="Site-2 observation workbook")
    q0 = _excel_col_to_num("Q") - 1
    needed_abs = []
    for j in range(12):
        b = q0 + 8*j
        needed_abs.extend([b+0, b+1, b+2, b+3, b+4])
    needed_abs += [_excel_col_to_num("DI")-1, _excel_col_to_num("DJ")-1, _excel_col_to_num("DK")-1]
    needed_abs = sorted(set(needed_abs))
    df = pd.read_excel(f, sheet_name=SITE2_OBS_SHEET, header=None, skiprows=12, nrows=86399,
                       usecols=needed_abs, engine="openpyxl")
    pos = {src: i for i, src in enumerate(needed_abs)}

    matlab_windows = {
        4: (14400, 18000),   # MATLAB inclusive 1-based indices
        20: (71999, 75599),  # MATLAB inclusive 1-based indices
    }
    if int(hour) in matlab_windows:
        i1_m, i2_m = matlab_windows[int(hour)]
        sel = np.arange(i1_m - 1, i2_m, dtype=int)
        sel = sel[(sel >= 0) & (sel < len(df))]
    else:
        hh = pd.to_numeric(df.iloc[:, pos[_excel_col_to_num("DI")-1]], errors="coerce").to_numpy(float)
        mm = pd.to_numeric(df.iloc[:, pos[_excel_col_to_num("DJ")-1]], errors="coerce").to_numpy(float)
        ss = pd.to_numeric(df.iloc[:, pos[_excel_col_to_num("DK")-1]], errors="coerce").to_numpy(float)
        m = np.isfinite(hh) & (hh.astype(int) == int(hour)) & np.isfinite(mm) & np.isfinite(ss)
        sel = np.flatnonzero(m)
    if sel.size < 100:
        raise RuntimeError(f"Too few Site-2 observations for hour {hour}: N={sel.size}")

    ws_all, wd_all, ux_all, uy_all, uz_all = [], [], [], [], []
    for j in range(12):
        b = q0 + 8*j
        vals=[]
        for off in range(5):
            col = pd.to_numeric(df.iloc[:, pos[b+off]], errors="coerce").to_numpy(float)
            vals.append(col[sel])
        ws_all.append(vals[0]); wd_all.append(vals[1]); ux_all.append(vals[2]); uy_all.append(vals[3]); uz_all.append(vals[4])

    ws_m, wd_m, tke, ti = [], [], [], []
    for ws, wd, ux, uy, uz in zip(ws_all, wd_all, ux_all, uy_all, uz_all):
        ws_mean = float(np.nanmean(ws))
        ws_m.append(ws_mean)
        wd_m.append(float(circular_mean_deg(wd)))
        su, sv, sw = float(np.nanstd(ux, ddof=0)), float(np.nanstd(uy, ddof=0)), float(np.nanstd(uz, ddof=0))
        if use_w_for_tke:
            t = 0.5*(su**2 + sv**2 + sw**2)
            ti_val = math.sqrt((su**2 + sv**2 + sw**2) / max(ws_mean**2, 1e-12) / 3.0)
        else:
            t = 0.5*(su**2 + sv**2)
            ti_val = math.sqrt((su**2 + sv**2) / max(ws_mean**2, 1e-12) / 2.0)
        tke.append(t); ti.append(ti_val)
    return pd.DataFrame({"z": SITE2_HEIGHTS, "WS": ws_m, "WD": wd_m, "TKE": tke, "TI": ti})


# =============================================================================
# Section 3.1 time-series support (added with minimal changes)
# =============================================================================
# Keep the original profile/statistics workflow unchanged.
# CFD time series are read directly from LOCAL native RADIR time-series data.
# Existing case-root RADIR*.csv files are preferred; raw postProcessing/RADIR*/U
# is only a fallback. They are NOT reconstructed from 10-min profile sets.
# Three low/middle/high LiDAR levels are plotted per site.
TIMESERIES_HEIGHTS = {
    "Site 1": np.array([40, 101, 143], float),
    "Site 2": np.array([40, 100, 210], float),
}


def _period_time_labels(site: str, period: str, n: int) -> List[str]:
    """Return 10-min local-time labels matching the selected LES sets.

    Site 1 profile statistics retain the original 40-min windows, but the
    representative 15:00-16:00 time series uses six 10-min samples.
    Site 2 uses full 1-h windows (6 samples).  All labels are local time.
    """
    if site == "Site 1":
        if period.startswith("10"):
            start_h, start_m = 10, 20
        elif period.startswith("15:00"):
            start_h, start_m = 15, 0
        elif period.startswith("15"):
            start_h, start_m = 15, 20
        else:
            raise ValueError(f"Unsupported Site 1 period: {period}")
    else:
        if period.startswith("04"):
            start_h, start_m = 4, 0
        elif period.startswith("20"):
            start_h, start_m = 20, 0
        else:
            raise ValueError(f"Unsupported Site 2 period: {period}")
    labels = []
    total0 = start_h * 60 + start_m
    for i in range(n):
        total = total0 + 10 * i
        labels.append(f"{(total // 60) % 24:02d}:{total % 60:02d}")
    return labels


def read_site1_obs_timeseries(period: str, heights: np.ndarray) -> pd.DataFrame:
    """Site-1 OBS at its native 10-min resolution, with variability bands."""
    f = resolve_path(SITE1_OBS_CANDIDATES, kind="Site-1 observation workbook")
    raw = pd.read_excel(f, sheet_name=SITE1_OBS_SHEET, header=None, skiprows=1,
                        nrows=144, usecols="H:DT", engine="openpyxl")
    base = _excel_col_to_num("H")

    def c(letter: str) -> np.ndarray:
        j = _excel_col_to_num(letter) - base
        return pd.to_numeric(raw.iloc[:, j], errors="coerce").to_numpy(float)

    speed_cols = ["H","R","AB","AL","AV","BF","BP","BZ","CJ","CT","DD","DN"]
    ustd_cols  = ["I","S","AC","AM","AW","BG","BQ","CA","CK","CU","DE","DO"]
    dir_cols   = ["L","V","AF","AP","AZ","BJ","BT","CD","CN","CX","DH","DR"]
    vstd_cols  = ["N","X","AH","AR","BB","BL","BV","CF","CP","CZ","DJ","DT"]

    ws = np.column_stack([c(x) for x in speed_cols])
    us = np.column_stack([c(x) for x in ustd_cols])
    wd = np.column_stack([c(x) for x in dir_cols])
    vs = np.column_stack([c(x) for x in vstd_cols])

    if str(period).startswith("10"):
        idx = np.arange(60, 66)
    elif str(period).startswith("15"):
        idx = np.arange(90, 96)
    else:
        raise ValueError("Unsupported Site-1 time-series period.")

    rows = []
    minutes = np.arange(len(idx), dtype=float) * 10.0
    for it, ii in enumerate(idx):
        for h in np.asarray(heights, float):
            j = int(np.argmin(np.abs(SITE1_HEIGHTS - h)))
            sigma_h = float(np.sqrt(max(us[ii, j]**2 + vs[ii, j]**2, 0.0)))
            ws_std = sigma_h / np.sqrt(2.0)
            wd_std = float(np.rad2deg(np.arctan2(sigma_h, max(abs(ws[ii, j]), 1e-12))))
            rows.append({
                "Minute": minutes[it], "Height": float(SITE1_HEIGHTS[j]),
                "WS": float(ws[ii, j]), "WS_STD": ws_std,
                "WD": float(wd[ii, j]) % 360.0, "WD_STD": wd_std,
                "TKE": float(0.5 * (us[ii, j] ** 2 + vs[ii, j] ** 2)),
            })
    return pd.DataFrame(rows)


def read_site2_obs_timeseries(hour: int, heights: np.ndarray) -> pd.DataFrame:
    """Site-2 OBS at native 1-Hz resolution with 10-min rolling ±1 std bands."""
    f = resolve_path(SITE2_OBS_CANDIDATES, kind="Site-2 observation workbook")
    q0 = _excel_col_to_num("Q") - 1
    needed_abs = []
    for j in range(12):
        b = q0 + 8*j
        needed_abs.extend([b+0, b+1, b+2, b+3, b+4])
    needed_abs += [_excel_col_to_num("DI")-1, _excel_col_to_num("DJ")-1, _excel_col_to_num("DK")-1]
    needed_abs = sorted(set(needed_abs))
    df = pd.read_excel(f, sheet_name=SITE2_OBS_SHEET, header=None, skiprows=12, nrows=86399,
                       usecols=needed_abs, engine="openpyxl")
    pos = {src: i for i, src in enumerate(needed_abs)}

    matlab_windows = {4: (14400, 18000), 20: (71999, 75599)}
    if int(hour) not in matlab_windows:
        raise ValueError("Paper-2 Site-2 time series is defined for 04:00-05:00 or 20:00-21:00.")
    i1_m, i2_m = matlab_windows[int(hour)]
    sel = np.arange(i1_m - 1, i2_m, dtype=int)
    sel = sel[(sel >= 0) & (sel < len(df))][:3600]
    if sel.size < 3600:
        raise RuntimeError(f"Too few Site-2 samples for hourly time series: {sel.size}")

    minute = np.arange(sel.size, dtype=float) / 60.0
    chosen_js = [int(np.argmin(np.abs(SITE2_HEIGHTS - h))) for h in np.asarray(heights, float)]
    rows = []
    for j in chosen_js:
        b = q0 + 8*j
        vals = []
        for off in range(5):
            col = pd.to_numeric(df.iloc[:, pos[b+off]], errors="coerce").to_numpy(float)
            vals.append(col[sel])
        ws, wd, ux, uy, uz = vals
        # Rolling 10-min variability band, but keep the line itself at native 1-Hz resolution.
        ws_std = pd.Series(ws).rolling(600, center=True, min_periods=60).std(ddof=0).to_numpy(float)
        wd_unwrap = np.rad2deg(np.unwrap(np.deg2rad(wd)))
        wd_std = pd.Series(wd_unwrap).rolling(600, center=True, min_periods=60).std(ddof=0).to_numpy(float)
        for k in range(sel.size):
            rows.append({
                "Minute": float(minute[k]), "Height": float(SITE2_HEIGHTS[j]),
                "WS": float(ws[k]), "WS_STD": float(ws_std[k]) if np.isfinite(ws_std[k]) else np.nan,
                "WD": float(wd[k]) % 360.0, "WD_STD": float(wd_std[k]) if np.isfinite(wd_std[k]) else np.nan,
                "TKE": np.nan,
            })
    return pd.DataFrame(rows)


def les_timeseries_from_sets(root_candidates: Sequence[str | Path], set_ids: Sequence[str],
                              site: str, period: str, heights: np.ndarray,
                              time_minutes: Optional[Sequence[float]] = None) -> Tuple[pd.DataFrame, str, List[str]]:
    """Read LES profiles at their native output times; do not resample."""
    root = resolve_path(root_candidates, kind="LES sets root", required=False)
    if root is None:
        return pd.DataFrame(), "", []
    rows, used = [], []
    if time_minutes is None:
        time_minutes = np.arange(len(set_ids), dtype=float) * 10.0
    for it, sid in enumerate(set_ids):
        try:
            p = read_les_set_profile(root / str(sid))
            q = interp_profile(p, np.asarray(heights, float))
            for _, r in q.iterrows():
                rows.append({"Minute": float(time_minutes[it]), "Height": float(r["z"]),
                             "WS": float(r["WS"]), "WD": float(r["WD"]),
                             "TKE": float(r["TKE"])})
            used.append(str(sid))
        except Exception as e:
            warnings.warn(f"Skip time-series set {root / str(sid)}: {e}")
    return pd.DataFrame(rows), str(root), used



# =============================================================================
# Direct LOCAL OpenFOAM CFD native time-series reader
# =============================================================================
# The CFD profile workflow still uses ``sets``.  ONLY the CFD time-series source
# is changed here: it is read from postProcessing/RADIR*/<restart-time>/U.
# This avoids the artificial 10-min cadence that results from using profile sets.

_OPENFOAM_FLOAT_RE = re.compile(r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?")


def _read_singleprobe_U_file(path: Path) -> pd.DataFrame:
    """Read one OpenFOAM single-point vector-probe U file.

    Expected data rows are of the form::

        time  (Ux Uy Uz)

    Header/comment/blank rows are ignored.  This reader intentionally does not
    depend on ``probe_231_format_singlepoint.py`` and therefore also tolerates
    restart blocks that previously produced 1-D/2-D concatenation errors.
    """
    rows = []
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            s = line.strip()
            if (not s) or s.startswith("#"):
                continue

            # Prefer explicit vector parentheses, which is the normal OpenFOAM
            # probes format for a single vector probe.
            if "(" in s and ")" in s:
                left, rest = s.split("(", 1)
                vec = rest.split(")", 1)[0]
                tnums = _OPENFOAM_FLOAT_RE.findall(left)
                vnums = _OPENFOAM_FLOAT_RE.findall(vec)
                if len(tnums) >= 1 and len(vnums) >= 3:
                    try:
                        rows.append((float(tnums[0]), float(vnums[0]), float(vnums[1]), float(vnums[2])))
                    except Exception:
                        pass
                    continue

            # Conservative fallback for simple whitespace-formatted rows.
            nums = _OPENFOAM_FLOAT_RE.findall(s)
            if len(nums) >= 4:
                try:
                    rows.append(tuple(map(float, nums[:4])))
                except Exception:
                    pass

    if not rows:
        return pd.DataFrame(columns=["SolverTime", "Ux", "Uy", "Uz"])
    return pd.DataFrame(rows, columns=["SolverTime", "Ux", "Uy", "Uz"])


def _numeric_dir_key(p: Path) -> float:
    try:
        return float(p.name)
    except Exception:
        return float("inf")


def read_cfd_native_probe_dir(probe_dir: Path) -> pd.DataFrame:
    """Read and merge every native/restart U block in one RADIR probe folder."""
    files: List[Path] = []

    # Rare layout: U directly inside RADIRxx.
    if (probe_dir / "U").is_file():
        files.append(probe_dir / "U")

    # Normal OpenFOAM layout: RADIRxx/<restart-time>/U.
    try:
        subdirs = sorted(
            [p for p in probe_dir.iterdir() if p.is_dir()],
            key=_numeric_dir_key,
        )
    except Exception:
        subdirs = []
    for d in subdirs:
        uf = d / "U"
        if uf.is_file():
            files.append(uf)

    parts = []
    for uf in files:
        q = _read_singleprobe_U_file(uf)
        if not q.empty:
            q["SourceFile"] = str(uf)
            parts.append(q)

    if not parts:
        return pd.DataFrame(columns=["SolverTime", "Ux", "Uy", "Uz", "WS", "WD"])

    out = pd.concat(parts, ignore_index=True)
    out = out.sort_values("SolverTime")
    # Restart files can overlap.  Keep the last occurrence at an identical solver time.
    out = out.drop_duplicates(subset=["SolverTime"], keep="last").reset_index(drop=True)
    out["WS"] = np.hypot(out["Ux"].to_numpy(float), out["Uy"].to_numpy(float))
    out["WD"] = (270.0 - np.degrees(np.arctan2(out["Uy"].to_numpy(float), out["Ux"].to_numpy(float)))) % 360.0
    return out


def _read_existing_radir_csv(path: Path) -> pd.DataFrame:
    """Read an already-extracted RADIRxx.csv file (preferred local source).

    Expected columns are t, Ux, Uy, Uz as produced by the user's existing
    Probe.to_csv workflow. A few common spelling variants are accepted.
    """
    df = pd.read_csv(path)
    if df.empty:
        return pd.DataFrame(columns=["SolverTime", "Ux", "Uy", "Uz", "WS", "WD"])

    # Case/spacing-insensitive alias lookup.
    norm = {str(c).strip().lower().replace(" ", ""): c for c in df.columns}
    aliases = {
        "t": ["t", "time", "solvertime"],
        "ux": ["ux", "u_x", "u0"],
        "uy": ["uy", "u_y", "u1"],
        "uz": ["uz", "u_z", "u2"],
    }

    def pick(keys):
        for k in keys:
            kk = k.lower().replace(" ", "")
            if kk in norm:
                return norm[kk]
        return None

    ct = pick(aliases["t"])
    cx = pick(aliases["ux"])
    cy = pick(aliases["uy"])
    cz = pick(aliases["uz"])
    if None in (ct, cx, cy, cz):
        raise ValueError(
            f"{path} must contain t/Ux/Uy/Uz columns; found {list(df.columns)}"
        )

    out = pd.DataFrame({
        "SolverTime": pd.to_numeric(df[ct], errors="coerce"),
        "Ux": pd.to_numeric(df[cx], errors="coerce"),
        "Uy": pd.to_numeric(df[cy], errors="coerce"),
        "Uz": pd.to_numeric(df[cz], errors="coerce"),
    }).dropna(subset=["SolverTime"]).copy()
    out = out.sort_values("SolverTime").drop_duplicates("SolverTime", keep="last")
    out["WS"] = np.hypot(out["Ux"].to_numpy(float), out["Uy"].to_numpy(float))
    out["WD"] = (
        270.0 - np.degrees(np.arctan2(out["Uy"].to_numpy(float), out["Ux"].to_numpy(float)))
    ) % 360.0
    return out.reset_index(drop=True)


def read_cfd_native_timeseries(case_root_candidates: Sequence[str | Path],
                               heights: Sequence[float], solver_t0: float,
                               window_seconds: float = 3600.0) -> Tuple[pd.DataFrame, str, Dict[float, int]]:
    """Read one CFD case at native cadence for exactly one 1-h window.

    Priority for each RADIR height:
      1) <case_root>/RADIRxx.csv  (the user's already-extracted native series)
      2) <case_root>/RADIR_M1_M4_csv_new/RADIRxx.csv
      3) <case_root>/RADIR_M1_M4_csv/RADIRxx.csv
      4) raw <case_root>/postProcessing/RADIRxx/<restart>/U fallback

    ``solver_t0`` is the confirmed solver-time anchor for the beginning of the
    local evaluation hour.  Clock time is never inferred from set_id/60.
    """
    root = resolve_path(case_root_candidates, kind="CFD case root", required=True)

    rows = []
    counts: Dict[float, int] = {}
    for h in np.asarray(heights, float):
        hh = int(round(h))
        csv_candidates = [
            root / f"RADIR{hh}.csv",
            root / "RADIR_M1_M4_csv_new" / f"RADIR{hh}.csv",
            root / "RADIR_M1_M4_csv" / f"RADIR{hh}.csv",
        ]
        csv_path = next((p for p in csv_candidates if p.is_file()), None)

        q = pd.DataFrame()
        source_label = ""
        if csv_path is not None:
            try:
                q = _read_existing_radir_csv(csv_path)
                source_label = str(csv_path)
            except Exception as exc:
                _v8_log_event("FALLBACK", "CFD_NATIVE_CSV", source=str(csv_path),
                              detail=f"{type(exc).__name__}: {exc}; trying raw probe of SAME case/height")
                # Raw probe fallback is still allowed only because it is another
                # representation of the SAME case/height, never another case.

        if q.empty:
            probe_dir = root / "postProcessing" / f"RADIR{hh}"
            if probe_dir.exists():
                q = read_cfd_native_probe_dir(probe_dir)
                source_label = str(probe_dir)
            else:
                exc = FileNotFoundError(
                    f"Missing CFD time series for {root}: neither RADIR{hh}.csv nor {probe_dir} exists."
                )
                _v8_log_failure("CFD_NATIVE_TS", exc, source=str(root), series=f"{hh}m")

        if q.empty:
            counts[float(h)] = 0
            _v8_flush_read_audits()
            raise RuntimeError(f"Required CFD native time series is empty: case={root}, height={hh} m")

        t = pd.to_numeric(q["SolverTime"], errors="coerce").to_numpy(float)
        keep = np.isfinite(t) & (t >= float(solver_t0)) & (t < float(solver_t0) + float(window_seconds))
        q = q.loc[keep].copy()
        if q.empty:
            exc = RuntimeError(
                f"No CFD native samples for {source_label} in solver-time window "
                f"[{solver_t0}, {solver_t0 + window_seconds})"
            )
            _v8_log_failure("CFD_NATIVE_TS_WINDOW", exc, source=source_label, series=f"{hh}m")
            counts[float(h)] = 0
            _v8_flush_read_audits()
            raise exc

        q["Minute"] = (q["SolverTime"].to_numpy(float) - float(solver_t0)) / 60.0
        q["Height"] = float(h)
        q["TKE"] = np.nan
        q["NativeSource"] = source_label
        rows.append(q[["Minute", "Height", "SolverTime", "WS", "WD", "TKE", "NativeSource"]])
        counts[float(h)] = int(len(q))

    if not rows:
        return pd.DataFrame(), str(root), counts
    out = pd.concat(rows, ignore_index=True)
    out = out.sort_values(["Height", "Minute"]).reset_index(drop=True)
    return out, str(root), counts

def _native_cadence_seconds(d: pd.DataFrame) -> float:
    if d is None or d.empty or "SolverTime" not in d.columns:
        return np.nan
    vals = []
    for _, g in d.groupby("Height"):
        t = np.sort(pd.to_numeric(g["SolverTime"], errors="coerce").dropna().to_numpy(float))
        dt = np.diff(t)
        dt = dt[np.isfinite(dt) & (dt > 0)]
        if dt.size:
            vals.extend(dt.tolist())
    return float(np.nanmedian(vals)) if vals else np.nan


def _format_local_time_ticks(ax: plt.Axes, start_hour: int):
    ticks = np.arange(0, 61, 10, dtype=float)
    labels = []
    for m in ticks:
        total = start_hour*60 + int(m)
        labels.append(f"{(total//60)%24:02d}:{total%60:02d}")
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels)
    ax.set_xlim(0, 60)


def plot_timeseries_multilevel(site: str, period: str, obs: pd.DataFrame,
                               cases: Dict[str, pd.DataFrame], out: Path):
    """WS/WD time series using each source at its native temporal resolution.

    OBS is shown with a ±1 std band; model curves are not temporally resampled.
    """
    heights = TIMESERIES_HEIGHTS[site]
    start_hour = 15 if (site == "Site 1" and period.startswith("15")) else (10 if site == "Site 1" else (20 if period.startswith("20") else 4))
    fig, axes = plt.subplots(len(heights), 2, figsize=(12.2, 2.65*len(heights)), squeeze=False, sharex=True)
    for i, h in enumerate(heights):
        for j, (var, ylabel) in enumerate([("WS", "Wind speed (m s$^{-1}$)"),
                                           ("WD", "Wind direction (°)")]):
            ax = axes[i, j]
            oo = obs[np.isclose(obs["Height"], h)].sort_values("Minute").copy()
            xobs = oo["Minute"].to_numpy(float)
            yobs = oo[var].to_numpy(float)
            std_col = f"{var}_STD"
            ax.plot(xobs, yobs, linewidth=1.7, label="OBS", zorder=4)
            if std_col in oo.columns:
                sd = oo[std_col].to_numpy(float)
                good = np.isfinite(xobs) & np.isfinite(yobs) & np.isfinite(sd)
                if np.any(good):
                    ax.fill_between(xobs[good], yobs[good]-sd[good], yobs[good]+sd[good],
                                    alpha=0.18, linewidth=0, label="OBS ±1 std" if (i == 0 and j == 1) else None)
            for label, d in cases.items():
                qq = d[np.isclose(d["Height"], h)].sort_values("Minute").copy()
                marker = "o" if len(qq) <= 20 else None
                ax.plot(qq["Minute"], qq[var], marker=marker, markersize=3.8, label=label, zorder=5)
            ax.grid(True, alpha=0.25)
            ax.set_ylabel(f"{h:.0f} m\n{ylabel}")
            _format_local_time_ticks(ax, start_hour)
            if i == len(heights)-1:
                ax.set_xlabel("Local time (UTC+8)")
            if i == 0 and j == 1:
                ax.legend(loc="best")
    fig.suptitle(f"Section 3.1 — {site}, {period}: mesoscale-forcing time series")
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    save_fig(fig, out)


def _circular_mean_deg(values: Sequence[float]) -> float:
    a = np.asarray(values, float)
    a = a[np.isfinite(a)]
    if a.size == 0:
        return np.nan
    z = np.nanmean(np.exp(1j * np.deg2rad(a)))
    if not np.isfinite(z.real) or not np.isfinite(z.imag):
        return np.nan
    return float(np.rad2deg(np.angle(z)) % 360.0)


def timeseries_summary_rows(site: str, period: str, source: str,
                            d: pd.DataFrame, heights: Sequence[float]) -> List[Dict[str, object]]:
    """Native-cadence descriptive statistics; no temporal resampling is applied."""
    rows: List[Dict[str, object]] = []
    if d is None or d.empty:
        return rows
    for h in np.asarray(heights, float):
        q = d[np.isclose(pd.to_numeric(d["Height"], errors="coerce"), h)].copy()
        if q.empty:
            continue
        ws = pd.to_numeric(q.get("WS"), errors="coerce").to_numpy(float)
        wd = pd.to_numeric(q.get("WD"), errors="coerce").to_numpy(float)
        tke = pd.to_numeric(q.get("TKE", pd.Series(np.nan, index=q.index)), errors="coerce").to_numpy(float)
        rows.append({
            "Site": site,
            "Period": period,
            "Source": source,
            "Height_m": float(h),
            "N_native": int(len(q)),
            "Minute_min": float(pd.to_numeric(q["Minute"], errors="coerce").min()),
            "Minute_max": float(pd.to_numeric(q["Minute"], errors="coerce").max()),
            "WS_mean": float(np.nanmean(ws)) if np.isfinite(ws).any() else np.nan,
            "WS_std": float(np.nanstd(ws, ddof=0)) if np.isfinite(ws).any() else np.nan,
            "WS_min": float(np.nanmin(ws)) if np.isfinite(ws).any() else np.nan,
            "WS_max": float(np.nanmax(ws)) if np.isfinite(ws).any() else np.nan,
            "WD_circular_mean_deg": _circular_mean_deg(wd),
            "TKE_mean": float(np.nanmean(tke)) if np.isfinite(tke).any() else np.nan,
        })
    return rows


def profile_metrics_rows(site: str, period: str, case: str, model: pd.DataFrame, obs: pd.DataFrame,
                         groups: Optional[Dict[str, Sequence[float]]] = None) -> List[Dict[str, object]]:
    m = interp_profile(model, obs["z"].to_numpy(float))
    if not groups:
        groups = {"All heights": obs["z"].to_numpy(float)}
    rows: List[Dict[str, object]] = []
    for gname, gheights in groups.items():
        mask = np.isin(obs["z"].to_numpy(float), np.asarray(gheights, float))
        for var in ["WS", "WD", "TKE"]:
            met = calc_metrics(m.loc[mask, var].to_numpy(), obs.loc[mask, var].to_numpy(), circular=(var == "WD"))
            rows.append({"Site": site, "Period": period, "Case": case, "Group": gname, "Variable": var, **met})
    return rows


def save_table(rows: List[Dict[str, object]], path: Path) -> pd.DataFrame:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return df


def _v94_shorten_output_file(path: Path, suffix: str, max_chars: int = 235) -> Path:
    """Keep Windows output paths safely below the classic MAX_PATH limit.

    Only the FILE NAME is shortened; the scientific output directory structure
    and all processing logic stay unchanged.  The shortened name keeps both the
    beginning and end of the original stem plus an 8-character SHA1 tag, so it
    remains readable and collision-resistant.
    """
    path = Path(path)
    full = path.with_suffix(suffix)

    # On non-Windows this guard is harmless; on Windows it prevents PIL/
    # Matplotlib builtins.open() from failing on >260-character paths.
    if len(str(full)) <= max_chars:
        return full

    parent = path.parent
    stem = path.name
    digest = hashlib.sha1(stem.encode("utf-8")).hexdigest()[:8]

    # Space available for the filename stem after parent + separator + suffix.
    budget = max_chars - len(str(parent)) - 1 - len(suffix)
    if budget < 24:
        # This should not occur with the current output tree.  Fail loudly
        # rather than silently moving a figure elsewhere.
        raise RuntimeError(
            f"Output directory itself is too long for safe Windows saving: "
            f"{parent} (len={len(str(parent))})"
        )

    tag = f"__{digest}__"
    remaining = max(budget - len(tag), 8)
    head_n = max(4, remaining // 2)
    tail_n = max(4, remaining - head_n)
    short_stem = f"{stem[:head_n]}{tag}{stem[-tail_n:]}"
    short = parent / f"{short_stem}{suffix}"

    print(
        f"[OUTPUT_NAME_SHORTENED] {full.name} -> {short.name} "
        f"(full path {len(str(full))} -> {len(str(short))} chars)"
    )
    return short


def save_fig(fig, path: Path):
    """Save PNG/PDF, creating directories and guarding Windows path length."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    png_path = _v94_shorten_output_file(path, ".png")
    pdf_path = _v94_shorten_output_file(path, ".pdf")

    fig.savefig(png_path, dpi=SAVE_DPI, bbox_inches="tight")
    fig.savefig(pdf_path, bbox_inches="tight")
    plt.close(fig)


def plot_profile_panels(obs: pd.DataFrame, cases: Dict[str, pd.DataFrame], title: str, out: Path,
                        mark_heights: Optional[Sequence[float]] = None):
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 5.0), sharey=True)
    varspec = [("WS", "Wind speed (m s$^{-1}$)"), ("WD", "Wind direction (°)"), ("TKE", "TKE (m$^2$ s$^{-2}$)")]
    for ax, (var, xlabel) in zip(axes, varspec):
        ax.plot(obs[var], obs["z"], marker="o", label="OBS", linewidth=2.1)
        for label, p in cases.items():
            ax.plot(p[var], p["z"], label=label)
        if mark_heights:
            for h in mark_heights:
                ax.axhline(h, linewidth=0.7, linestyle=":", alpha=0.6)
        ax.set_xlabel(xlabel)
        ax.grid(True, alpha=0.25)
    axes[0].set_ylabel("Height AGL (m)")
    axes[0].legend(loc="best")
    fig.suptitle(title)
    fig.tight_layout(pad=1.25, w_pad=1.45, h_pad=1.55)
    save_fig(fig, out)


def plot_two_site_profiles(site_blocks: Sequence[Tuple[str, pd.DataFrame, Dict[str, pd.DataFrame]]], title: str, out: Path):
    fig, axes = plt.subplots(len(site_blocks), 3, figsize=(12.4, 8.0), squeeze=False)
    varspec = [("WS", "Wind speed (m s$^{-1}$)"), ("WD", "Wind direction (°)"), ("TKE", "TKE (m$^2$ s$^{-2}$)")]
    for i, (row_title, obs, cases) in enumerate(site_blocks):
        for j, (var, xlabel) in enumerate(varspec):
            ax = axes[i, j]
            ax.plot(obs[var], obs["z"], marker="o", label="OBS", linewidth=2.1)
            for label, p in cases.items():
                ax.plot(p[var], p["z"], label=label)
            ax.set_xlabel(xlabel)
            ax.grid(True, alpha=0.25)
            if j == 0:
                ax.set_ylabel(f"{row_title}\nHeight AGL (m)")
            if i == 0 and j == 0:
                ax.legend(loc="best")
    fig.suptitle(title)
    fig.tight_layout(pad=1.25, w_pad=1.45, h_pad=1.55)
    save_fig(fig, out)


def _bar_value_labels(ax: plt.Axes, bars, metric: str) -> None:
    """Put compact numerical values above/below bars with lighter labels and extra clearance."""
    for b in bars:
        h = b.get_height()
        if not np.isfinite(h):
            continue
        txt = f"{h:.2f}"
        va = "bottom" if h >= 0 else "top"
        dy = 4.0 if h >= 0 else -4.0
        ax.annotate(
            txt,
            (b.get_x() + b.get_width()/2, h),
            xytext=(0, dy),
            textcoords="offset points",
            ha="center",
            va=va,
            fontsize=11.0,
            fontweight="normal",
            clip_on=False,
        )


def plot_metric_combined(df: pd.DataFrame, category_col: str, series_col: str, title: str, out: Path,
                         group_filter: str = "All heights"):
    """One 3x3 figure: MAE, RMSE and R for WS/WD/TKE, with bar values."""
    d = df[df["Group"] == group_filter].copy() if "Group" in df.columns else df.copy()
    variables = [v for v in ["WS", "WD", "TKE"] if v in set(d["Variable"])]
    metrics = ["MAE", "RMSE", "R"]
    fig, axes = plt.subplots(3, len(variables), figsize=(13.8, 10.2), squeeze=False)
    categories = list(dict.fromkeys(d[category_col].astype(str)))
    preferred_series = ["WRF", "WRF+Nudging", "WRF-CFD", "WRF-Nudge-CFD"]
    present_series = list(dict.fromkeys(d[series_col].astype(str)))
    series = [s for s in preferred_series if s in present_series] + [s for s in present_series if s not in preferred_series]
    x = np.arange(len(categories), dtype=float)
    width = 0.8 / max(len(series), 1)

    for ri, metric in enumerate(metrics):
        for ci, var in enumerate(variables):
            ax = axes[ri, ci]
            all_vals = []
            for si, ser in enumerate(series):
                vals = []
                for cat in categories:
                    q = d[(d[category_col].astype(str) == cat) &
                          (d[series_col].astype(str) == ser) &
                          (d["Variable"] == var)]
                    vals.append(float(q.iloc[0][metric]) if len(q) else np.nan)
                bars = ax.bar(x + (si-(len(series)-1)/2)*width, vals, width=width, label=ser)
                _bar_value_labels(ax, bars, metric)
                all_vals.extend([v for v in vals if np.isfinite(v)])

            if metric == "R":
                ax.axhline(0, linewidth=0.8)
                ax.set_ylabel("R / circular agreement" if ci == 0 else "")
                if all_vals:
                    lo = min(-0.12, min(all_vals)-0.10)
                    hi = max(1.05, max(all_vals)+0.08)
                    ax.set_ylim(lo, hi)
            else:
                if ci == 0:
                    ax.set_ylabel(metric)
                if all_vals:
                    ax.set_ylim(0, max(all_vals)*1.18 + 1e-12)

            ax.set_xticks(x)
            ax.set_xticklabels(categories, rotation=20, ha="right")
            ax.set_title(f"{var} {metric}")
            ax.grid(axis="y", alpha=0.22)
            if ri == 0 and ci == len(variables)-1:
                ax.legend(loc="best")

    fig.suptitle(title)
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    save_fig(fig, out)


def plot_two_site_profiles_range(site_blocks: Sequence[Tuple[str, pd.DataFrame, Dict[str, pd.DataFrame]]],
                                 title: str, out: Path, zmax: float):
    """Plot full LES model profiles, with OBS points where observations exist."""
    fig_h = max(4.4, 3.15 * len(site_blocks))
    fig, axes = plt.subplots(len(site_blocks), 3, figsize=(12.7, fig_h), squeeze=False, sharey=False)
    varspec = [("WS", "Wind speed (m s$^{-1}$)"),
               ("WD", "Wind direction (°)"),
               ("TKE", "TKE (m$^2$ s$^{-2}$)")]
    for i, (row_title, obs, cases) in enumerate(site_blocks):
        for j, (var, xlabel) in enumerate(varspec):
            ax = axes[i, j]
            # Model full vertical profile first.
            for label, prof in cases.items():
                m = prof[(prof["z"] >= 0) & (prof["z"] <= zmax)]
                if var not in m.columns or not np.isfinite(pd.to_numeric(m[var], errors="coerce")).any():
                    continue
                ax.plot(m[var], m["z"], label=label, linewidth=1.8)
            # OBS only exists at measured LiDAR heights.
            oo = obs[(obs["z"] >= 0) & (obs["z"] <= zmax)]
            ax.plot(oo[var], oo["z"], marker="o", markersize=4.2, linewidth=1.6, label="OBS")
            ax.set_ylim(0, zmax)
            ax.set_xlabel(xlabel)
            ax.grid(True, alpha=0.25)
            if j == 0:
                ax.set_ylabel(f"{row_title}\nHeight AGL (m)")
            if i == 0 and j == 0:
                ax.legend(loc="best")
    fig.suptitle(title)
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    save_fig(fig, out)


def audit_case(rows: List[Dict[str, object]], site: str, period: str, case: str, root: str, sets: Sequence[str], note: str = ""):
    rows.append({"Site": site, "Period": period, "Case": case, "LES_root": root, "Set_IDs_used": ";".join(sets), "Note": note})

# =============================================================================
# Section 3.1 — Effect of Mesoscale Forcing on LES
# Purpose:
#   1) Show vertical profiles for ALL FOUR selected 1-h windows.
#   2) Summarize error metrics for ALL FOUR site × period combinations.
#   3) Show native-cadence time series for ALL FOUR windows at three heights.
#   4) Compare OBS / WRF / WRF+Nudging / WRF-CFD / WRF-Nudge-CFD.
# =============================================================================

OUTDIR = safe_mkdir(Path(__file__).resolve().parent / "paper2_3_1_outputs")

# IMPORTANT DATA RULE:
# Every LES root and set selection below follows the user's MATLAB workflow.
# Site 1 Case 1A/3A and Case 1B/3B use the exact MATLAB set selections.
# Site 2 uses the exact unshifted profile sets used by the corresponding MATLAB scripts.
# No lag-corrected profile is used in the main 3.1 profiles or error statistics.
# TKE means horizontal TKE: TKE_h = 0.5*(uuR + vvR) for LES and
# 0.5*(sigma_u^2 + sigma_v^2) for observations.

CASE_CFG = {
    # Every CFD case is now read directly from LOCAL storage.  For profile/metric
    # calculations, try postProcessing/sets first and legacy case_root/sets second.
    ("Site 1", "10:00–11:00", "WRF-CFD"): dict(
        roots=[
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_09_without_nudging_k_les\postProcessing\sets",
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_09_without_nudging_k_les\sets",
        ],
        set_ids=["11390", "11990", "12590", "13190", "13790", "14390"],
        obs_period="10",
        note="Case 1A; full 10:00-11:00 profile mean. Local sets; original confirmed set mapping retained.",
    ),
    ("Site 1", "10:00–11:00", "WRF-Nudge-CFD"): dict(
        roots=[
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_09_with_nudging_new_k_les\postProcessing\sets",
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_09_with_nudging_new_k_les\sets",
        ],
        set_ids=["11390", "11990", "12590", "13190", "13790", "14400"],
        obs_period="10",
        note="Case 3A; full 10:00-11:00 profile mean. Local sets; original confirmed set mapping retained.",
    ),
    ("Site 1", "15:00–16:00", "WRF-CFD"): dict(
        roots=[
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_without_nudging_k_les\postProcessing\sets",
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_without_nudging_k_les\sets",
        ],
        set_ids=["590", "1190", "1790", "2390", "2990", "3600"],
        obs_period="15",
        note="Case 1B; full 15:00-16:00 profile mean. Local sets.",
    ),
    ("Site 1", "15:00–16:00", "WRF-Nudge-CFD"): dict(
        roots=[
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les\postProcessing\sets",
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les\sets",
        ],
        set_ids=["590", "1190", "1790", "2390", "2990", "3600"],
        obs_period="15",
        note="Case 3B; full 15:00-16:00 profile mean. Local sets.",
    ),
    ("Site 2", "04:00–05:00", "WRF-CFD"): dict(
        roots=[
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_04_LES_k_new_method_suc_without_nudging_wrf\postProcessing\sets",
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_04_LES_k_new_method_suc_without_nudging_wrf\sets",
        ],
        set_ids=["4190", "4790", "5390", "5990", "6590", "7190"],
        obs_hour=4,
        note="Baseline WRF forcing; exact unshifted profile-set mapping retained. Local sets.",
    ),
    ("Site 2", "04:00–05:00", "WRF-Nudge-CFD"): dict(
        roots=[
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_04_LES_k_new_method_suc_with_nudging_wrf\postProcessing\sets",
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_04_LES_k_new_method_suc_with_nudging_wrf\sets",
        ],
        set_ids=["4100", "4700", "5300", "5900", "6500", "7100"],
        obs_hour=4,
        note="WRF-nudged forcing; exact unshifted profile-set mapping retained. Local sets.",
    ),
    ("Site 2", "20:00–21:00", "WRF-CFD"): dict(
        roots=[
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_without_nudging_wrf\postProcessing\sets",
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_without_nudging_wrf\sets",
        ],
        set_ids=["4190", "4790", "5390", "5990", "6590", "7190"],
        obs_hour=20,
        note="Baseline WRF forcing; unshifted 20:00-21:00 profile-set mapping retained. Local sets.",
    ),
    ("Site 2", "20:00–21:00", "WRF-Nudge-CFD"): dict(
        roots=[
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf\postProcessing\sets",
            r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf\sets",
        ],
        set_ids=["4190", "4790", "5390", "5990", "6590", "7190"],
        obs_hour=20,
        note="WRF-nudged forcing; unshifted 20:00-21:00 profile-set mapping retained. Local sets.",
    ),
}

# Profile figures are intentionally generated for ALL FOUR selected 1-h windows.
# The user will inspect all four first and decide later which windows belong in the paper.
ALL_PROFILE_WINDOWS = [
    ("Site 1", "10:00–11:00"),
    ("Site 1", "15:00–16:00"),
    ("Site 2", "04:00–05:00"),
    ("Site 2", "20:00–21:00"),
]


# =============================================================================
# Standalone WRF / WRF+Nudging integration (static, same-file only)
# =============================================================================
# The P1_ helpers above preserve the user-confirmed Paper-1 MATLAB row windows,
# absolute UTC+8 clock mapping, and U/V-first vertical interpolation.

PERIOD_BOUNDS = {
    ("Site 1", "10:00–11:00"): (pd.Timestamp("2022-12-22 10:00:00"), pd.Timestamp("2022-12-22 11:00:00")),
    ("Site 1", "15:00–16:00"): (pd.Timestamp("2022-12-22 15:00:00"), pd.Timestamp("2022-12-22 16:00:00")),
    ("Site 2", "04:00–05:00"): (pd.Timestamp("2023-09-17 04:00:00"), pd.Timestamp("2023-09-17 05:00:00")),
    ("Site 2", "20:00–21:00"): (pd.Timestamp("2023-09-17 20:00:00"), pd.Timestamp("2023-09-17 21:00:00")),
}

# LOCAL CFD case roots for native RADIR time series.  The solver-time anchors
# below are the already-confirmed beginnings of the four local 1-h windows;
# absolute clock time is not inferred from solver-time/set values.
CFD_NATIVE_CFG = {
    ("Site 1", "10:00–11:00", "WRF-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_09_without_nudging_k_les"],
        solver_t0=11390.0,
    ),
    ("Site 1", "10:00–11:00", "WRF-Nudge-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_09_with_nudging_new_k_les"],
        solver_t0=11390.0,
    ),
    ("Site 1", "15:00–16:00", "WRF-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_without_nudging_k_les"],
        solver_t0=590.0,
    ),
    ("Site 1", "15:00–16:00", "WRF-Nudge-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les"],
        solver_t0=590.0,
    ),
    ("Site 2", "04:00–05:00", "WRF-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_04_LES_k_new_method_suc_without_nudging_wrf"],
        solver_t0=4190.0,
    ),
    ("Site 2", "04:00–05:00", "WRF-Nudge-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_04_LES_k_new_method_suc_with_nudging_wrf"],
        solver_t0=4100.0,
    ),
    ("Site 2", "20:00–21:00", "WRF-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_without_nudging_wrf"],
        solver_t0=4190.0,
    ),
    ("Site 2", "20:00–21:00", "WRF-Nudge-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf"],
        solver_t0=4190.0,
    ),
}


WRF_DISPLAY_TO_REF = {"WRF": "WRF", "WRF+Nudging": "WRF-DA"}
WRF_PROFILE_GRID = np.arange(0.0, 1500.0 + 10.0, 10.0)
MODEL_SERIES_ORDER = ["WRF", "WRF+Nudging", "WRF-CFD", "WRF-Nudge-CFD"]


def p1_cfg_lookup():
    return {(cfg.site, cfg.case): cfg for cfg in P1_build_case_configs()}


def read_wrf_raw_window(cfg_lookup, site: str, display_case: str,
                        heights: Sequence[float], start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    ref_case = WRF_DISPLAY_TO_REF[display_case]
    cfg = cfg_lookup[(site, ref_case)]
    prefix = "P2WRF" if display_case == "WRF" else "P2WRFN"
    d = P1_read_raw_case(cfg, list(map(float, heights)), start_local=start, end_local=end,
                         output_prefix=prefix)
    d.attrs["paper2_prefix"] = prefix
    d.attrs["display_case"] = display_case
    return d


def mean_wrf_profile_from_reference(cfg_lookup, site: str, display_case: str,
                                    period: str, heights: Sequence[float]) -> pd.DataFrame:
    start, end = PERIOD_BOUNDS[(site, period)]
    d = read_wrf_raw_window(cfg_lookup, site, display_case, heights, start, end)
    if d.empty:
        raise RuntimeError(f"No raw WRF samples for {site} {period} {display_case}")
    prefix = d.attrs["paper2_prefix"]
    z = np.asarray(heights, float)
    ws, wd = [], []
    for h in z:
        hs = f"{float(h):g}"
        candidates_u = [f"{prefix}_U_{h}", f"{prefix}_U_{int(round(h))}", f"{prefix}_U_{hs}"]
        candidates_v = [f"{prefix}_V_{h}", f"{prefix}_V_{int(round(h))}", f"{prefix}_V_{hs}"]
        cu = next((c for c in candidates_u if c in d.columns), None)
        cv = next((c for c in candidates_v if c in d.columns), None)
        if cu is None or cv is None:
            ws.append(np.nan); wd.append(np.nan); continue
        u = pd.to_numeric(d[cu], errors="coerce").to_numpy(float)
        v = pd.to_numeric(d[cv], errors="coerce").to_numpy(float)
        # 1-h mean profile: average U/V over exactly the selected hour, then derive WD.
        um, vm = float(np.nanmean(u)), float(np.nanmean(v))
        ws.append(float(np.nanmean(np.hypot(u, v))))
        wd.append(float((270.0 - np.rad2deg(np.arctan2(vm, um))) % 360.0))
    # No directly comparable horizontal Reynolds-stress TKE_h is present in these
    # Paper-1 mean-wind UU/VV files, so WRF TKE is deliberately N/A rather than invented.
    return pd.DataFrame({"z": z, "WS": ws, "WD": wd,
                         "TKE": np.full(len(z), np.nan), "TI": np.full(len(z), np.nan)})


def wrf_raw_to_minute_frame(d: pd.DataFrame, display_case: str, heights: Sequence[float],
                            start: pd.Timestamp) -> pd.DataFrame:
    if d.empty:
        return pd.DataFrame(columns=["Minute", "Height", "WS", "WD", "TKE"])
    prefix = d.attrs["paper2_prefix"]
    minute = (pd.DatetimeIndex(d.index) - pd.Timestamp(start)).total_seconds() / 60.0
    rows = []
    for h in np.asarray(heights, float):
        candidates_ws = [f"{prefix}_WS_{h}", f"{prefix}_WS_{int(round(h))}", f"{prefix}_WS_{float(h):g}"]
        candidates_wd = [f"{prefix}_WD_{h}", f"{prefix}_WD_{int(round(h))}", f"{prefix}_WD_{float(h):g}"]
        cw = next((c for c in candidates_ws if c in d.columns), None)
        cd = next((c for c in candidates_wd if c in d.columns), None)
        if cw is None or cd is None:
            continue
        wsv = pd.to_numeric(d[cw], errors="coerce").to_numpy(float)
        wdv = pd.to_numeric(d[cd], errors="coerce").to_numpy(float)
        for k in range(len(d)):
            rows.append({"Minute": float(minute[k]), "Height": float(h),
                         "WS": float(wsv[k]), "WD": float(wdv[k]), "TKE": np.nan})
    return pd.DataFrame(rows)


# Time-series configuration for ALL four 1-h periods.  CFD set-to-clock mapping follows
# the MATLAB/Python mapping confirmed in the discussion: the first listed set is the
# start of the local one-hour window and successive sets are +600 s (=10 min).
TIMESERIES_CFG = {
    ("Site 1", "10:00–11:00"): dict(obs_period="10:00–11:00"),
    ("Site 1", "15:00–16:00"): dict(obs_period="15:00–16:00"),
    ("Site 2", "04:00–05:00"): dict(obs_hour=4),
    ("Site 2", "20:00–21:00"): dict(obs_hour=20),
}


def load_obs(site: str, cfg: dict) -> pd.DataFrame:
    return read_site1_obs_profile(cfg["obs_period"]) if site == "Site 1" else read_site2_obs_profile(cfg["obs_hour"])


def main():
    ref_cfg = p1_cfg_lookup()
    print("WRF/WRF+Nudging reader: static same-file Paper-1 MATLAB/UTC+8 logic")

    profile_cache: Dict[Tuple[str, str, str], pd.DataFrame] = {}
    obs_cache: Dict[Tuple[str, str], pd.DataFrame] = {}
    metric_rows: List[Dict[str, object]] = []
    audit_rows: List[Dict[str, object]] = []

    # ------------------------------------------------------------------
    # 1) CFD 1-h profiles and metrics (all four site-period combinations)
    # ------------------------------------------------------------------
    for key, cfg in CASE_CFG.items():
        site, period, case = key
        try:
            p, root, used = mean_les_profile(cfg["roots"], cfg.get("set_ids"), fallback_last_n=6, required=False)
            if p is None:
                warnings.warn(f"Skip {site} {period} {case}: LES root not found.")
                continue
            profile_cache[key] = p
            obs_key = (site, period)
            if obs_key not in obs_cache:
                obs_cache[obs_key] = load_obs(site, cfg)
            metric_rows += profile_metrics_rows(site, period, case, p, obs_cache[obs_key])
            audit_case(audit_rows, site, period, case, root, used, cfg.get("note", ""))
        except Exception as e:
            warnings.warn(f"Skip {site} {period} {case}: {e}")

    # ------------------------------------------------------------------
    # 2) Standalone WRF + WRF+Nudging, using Paper-1's confirmed MATLAB clock
    # ------------------------------------------------------------------
    wrf_full_profile_cache: Dict[Tuple[str, str, str], pd.DataFrame] = {}
    for site, period in PERIOD_BOUNDS:
        obs_key = (site, period)
        # Build OBS if the CFD reader above could not do so because a LES path was missing.
        if obs_key not in obs_cache:
            cfg0 = CASE_CFG[(site, period, "WRF-CFD")]
            obs_cache[obs_key] = load_obs(site, cfg0)
        obs = obs_cache[obs_key]
        for display_case in ["WRF", "WRF+Nudging"]:
            try:
                # exact LiDAR heights for quantitative profile errors
                p_metric = mean_wrf_profile_from_reference(
                    ref_cfg, site, display_case, period, obs["z"].to_numpy(float))
                metric_rows += profile_metrics_rows(site, period, display_case, p_metric, obs)

                # smooth model-height presentation grid for the 0-1500/0-250 profile figures
                p_full = mean_wrf_profile_from_reference(
                    ref_cfg, site, display_case, period, WRF_PROFILE_GRID)
                wrf_full_profile_cache[(site, period, display_case)] = p_full
                audit_rows.append({
                    "Site": site, "Period": period, "Case": display_case,
                    "LES_root": "", "Set_IDs_used": "",
                    "Note": "WRF data/time mapping uses the statically embedded, user-confirmed Paper-1 MATLAB-based UTC+8 reader in this same file."
                })
            except Exception as e:
                warnings.warn(f"Skip {site} {period} {display_case}: {e}")

    metrics = save_table(metric_rows, OUTDIR / "section_3_1_profile_metrics_1h_ALL4MODELS.csv")
    save_table(audit_rows, OUTDIR / "section_3_1_case_audit_1h.csv")

    # ------------------------------------------------------------------
    # 3) ERROR METRICS — ALL FOUR 1-h windows
    # ------------------------------------------------------------------
    # Combined 3×3 figure: four site-period categories × four model stages.
    # WRF/WRF+Nudging TKE remains N/A because no directly comparable TKE_h is
    # present in the Paper-1 mean-wind files; it is never invented.
    if not metrics.empty:
        metrics["SitePeriod"] = metrics["Site"] + "\n" + metrics["Period"]
        plot_metric_combined(
            metrics, "SitePeriod", "Case",
            "Section 3.1 — profile error metrics for all four 1-h windows",
            OUTDIR / "Fig_3_1_profile_metrics_ALL4periods_combined_4x3"
        )

        # Also draw one 3×3 error-metric figure per period so the user can choose later.
        for site, period in ALL_PROFILE_WINDOWS:
            sub = metrics[(metrics["Site"] == site) & (metrics["Period"] == period)].copy()
            if sub.empty:
                continue
            sub["SitePeriod"] = f"{site}\n{period}"
            safe_period = period.replace(":", "").replace("–", "_")
            plot_metric_combined(
                sub, "SitePeriod", "Case",
                f"Section 3.1 — {site}, {period}: profile error metrics",
                OUTDIR / f"Fig_3_1_profile_metrics_{site.replace(' ', '')}_{safe_period}_4x3"
            )

    # ------------------------------------------------------------------
    # 4) PROFILES — ALL FOUR 1-h windows
    # ------------------------------------------------------------------
    blocks = []
    profile_export_rows: List[pd.DataFrame] = []

    for site, period in ALL_PROFILE_WINDOWS:
        obs = obs_cache.get((site, period))
        if obs is None:
            continue

        cases: Dict[str, pd.DataFrame] = {}
        for display_case in ["WRF", "WRF+Nudging"]:
            p = wrf_full_profile_cache.get((site, period, display_case))
            if p is not None:
                cases[display_case] = p
        for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
            p = profile_cache.get((site, period, cfd_case))
            if p is not None:
                cases[cfd_case] = p

        # Export every plotted profile value for audit/replotting.
        qobs = obs.copy()
        qobs.insert(0, "Source", "OBS")
        qobs.insert(0, "Period", period)
        qobs.insert(0, "Site", site)
        profile_export_rows.append(qobs)
        for label, prof in cases.items():
            q = prof.copy()
            q.insert(0, "Source", label)
            q.insert(0, "Period", period)
            q.insert(0, "Site", site)
            profile_export_rows.append(q)

        if cases:
            blocks.append((f"{site}, {period}", obs, cases))

            # Individual figures for each window — generate now, choose later.
            safe_period = period.replace(":", "").replace("–", "_")
            one_block = [(f"{site}, {period}", obs, cases)]
            plot_two_site_profiles_range(
                one_block,
                f"Section 3.1 — {site}, {period}: 1-h mean vertical profiles (0–1500 m)",
                OUTDIR / f"Fig_3_1_profiles_{site.replace(' ', '')}_{safe_period}_0_1500m",
                zmax=1500.0,
            )
            plot_two_site_profiles_range(
                one_block,
                f"Section 3.1 — {site}, {period}: 1-h mean vertical profiles (0–250 m)",
                OUTDIR / f"Fig_3_1_profiles_{site.replace(' ', '')}_{safe_period}_0_250m",
                zmax=250.0,
            )

    if profile_export_rows:
        pd.concat(profile_export_rows, ignore_index=True, sort=False).to_csv(
            OUTDIR / "section_3_1_profiles_ALL4periods_ALL5sources.csv",
            index=False, encoding="utf-8-sig"
        )

    # Combined 4×3 figures: one row for each selected 1-h window.
    if blocks:
        plot_two_site_profiles_range(
            blocks,
            "Section 3.1 — all four 1-h mean vertical profiles (0–1500 m)",
            OUTDIR / "Fig_3_1_profiles_ALL4periods_1h_0_1500m",
            zmax=1500.0,
        )
        plot_two_site_profiles_range(
            blocks,
            "Section 3.1 — all four 1-h mean vertical profiles (0–250 m)",
            OUTDIR / "Fig_3_1_profiles_ALL4periods_1h_0_250m",
            zmax=250.0,
        )

    # ------------------------------------------------------------------
    # 5) TIME SERIES — ALL FOUR one-hour windows at each source's native cadence
    #    OBS: native (Site 1 10 min; Site 2 1 Hz)
    #    WRF / WRF+Nudging: native raw Paper-1 model cadence
    #    CFD: DIRECT local OpenFOAM RADIR probe cadence from postProcessing,
    #         NOT the 10-min profile sets.
    #    Three representative heights are plotted at each site.
    # ------------------------------------------------------------------
    ts_audit = []
    ts_summary_rows: List[Dict[str, object]] = []
    for (site, period), tcfg in TIMESERIES_CFG.items():
        heights = TIMESERIES_HEIGHTS[site]
        start, end = PERIOD_BOUNDS[(site, period)]
        print(f"\n[TIME SERIES] {site} {period} | heights={list(map(int, heights))}")
        try:
            if site == "Site 1":
                obs_ts = read_site1_obs_timeseries(tcfg["obs_period"], heights)
            else:
                obs_ts = read_site2_obs_timeseries(tcfg["obs_hour"], heights)

            cases_ts: Dict[str, pd.DataFrame] = {}

            # WRF / WRF+Nudging at native raw cadence.
            for display_case in ["WRF", "WRF+Nudging"]:
                d_raw = read_wrf_raw_window(ref_cfg, site, display_case, heights, start, end)
                d_min = wrf_raw_to_minute_frame(d_raw, display_case, heights, start)
                if not d_min.empty:
                    cases_ts[display_case] = d_min
                    ts_audit.append({
                        "Site": site, "Period": period, "Source": display_case,
                        "N_per_height": int(len(d_raw)),
                        "Start": str(d_raw.index.min()), "End": str(d_raw.index.max()),
                        "Native_cadence_s": d_raw.attrs.get("native_cadence_seconds", np.nan),
                        "Data_root": "Paper-1 raw WRF reader",
                    })

            # WRF-CFD / WRF-Nudge-CFD directly from LOCAL native RADIR probe output.
            for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
                ccfg = CFD_NATIVE_CFG[(site, period, cfd_case)]
                d_cfd, cfd_root, height_counts = read_cfd_native_timeseries(
                    ccfg["roots"], heights, ccfg["solver_t0"], window_seconds=3600.0)
                if not d_cfd.empty:
                    cases_ts[cfd_case] = d_cfd
                    cadence = _native_cadence_seconds(d_cfd)
                    ts_audit.append({
                        "Site": site, "Period": period, "Source": cfd_case,
                        "N_per_height": ";".join(f"{int(h)}m:{height_counts.get(float(h),0)}" for h in heights),
                        "Start": float(d_cfd["Minute"].min()),
                        "End": float(d_cfd["Minute"].max()),
                        "Native_cadence_s": cadence,
                        "Data_root": cfd_root,
                    })
                    print(
                        f"  {cfd_case}: native RADIR OK | root={cfd_root} | "
                        f"median dt={cadence:.6g} s | counts={height_counts}"
                    )
                else:
                    warnings.warn(f"No native CFD time-series data: {site} {period} {cfd_case}")

            # Native-cadence descriptive statistics for the exact plotted data.
            ts_summary_rows += timeseries_summary_rows(site, period, "OBS", obs_ts, heights)
            for label in MODEL_SERIES_ORDER:
                if label in cases_ts:
                    ts_summary_rows += timeseries_summary_rows(site, period, label, cases_ts[label], heights)

            plot_timeseries_multilevel(
                site, period, obs_ts, cases_ts,
                OUTDIR / f"Fig_3_1_timeseries_{site.replace(' ', '')}_{period.replace(':','').replace('–','_')}"
            )

            # Export the exact plotted values for visual/time audit.
            out_csv = []
            q = obs_ts.copy(); q.insert(0, "Source", "OBS"); out_csv.append(q)
            for label in MODEL_SERIES_ORDER:
                if label in cases_ts:
                    q = cases_ts[label].copy(); q.insert(0, "Source", label); out_csv.append(q)
            if out_csv:
                pd.concat(out_csv, ignore_index=True, sort=False).to_csv(
                    OUTDIR / f"section_3_1_timeseries_{site.replace(' ', '')}_{period.replace(':','').replace('–','_')}.csv",
                    index=False, encoding="utf-8-sig")

            print(f"  -> figure completed for {site} {period}")
        except Exception as e:
            warnings.warn(f"Skip {site} {period} time series: {e}")
    pd.DataFrame(ts_audit).to_csv(OUTDIR / "section_3_1_timeseries_native_cadence_audit.csv",
                                  index=False, encoding="utf-8-sig")
    pd.DataFrame(ts_summary_rows).to_csv(
        OUTDIR / "section_3_1_timeseries_summary_statistics_ALL4periods_3heights.csv",
        index=False, encoding="utf-8-sig")

    print(f"Done. Outputs: {OUTDIR}")
    print("All profile/statistics windows are currently FULL 1 h. No first-20-min trimming is applied.")
    print("WRF and WRF+Nudging time mapping comes directly from the confirmed Paper-1 MATLAB-based reader.")
    print("CFD time series prefer existing LOCAL case-root RADIR*.csv files; raw postProcessing/RADIR*/U is only a fallback.")
    print("Profiles, error metrics, and time series are all produced for ALL FOUR selected 1-h windows.")
    if audit_rows:
        print("\nCase/set audit:")
        print(pd.DataFrame(audit_rows).to_string(index=False))




# =============================================================================
# V10 OVERRIDES — SIX ANALYSIS MODES, LAG DIAGNOSIS, TI, COMPASS WD AXES
# =============================================================================
#
# Six analysis modes are produced for ALL FOUR selected periods:
#   1) raw_full_1h                    : original full 1-h window
#   2) lag_diagnosed                 : CFD shifted earlier by a DIAGNOSED unified lag
#                                      (one lag per site-period; NOT manually fixed yet)
#   3) lag_fixed10                   : CFD shifted earlier by a FIXED 10-min lag
#   4) trim_first20                  : no lag shift; first 20 min removed
#   5) trim_first10                  : no lag shift; first 10 min removed
#   6) lag_fixed10+trim_first10      : CFD shifted earlier by 10 min, then the first
#                                      10 min of the lag-corrected common window removed
#                                      (common plotted/model-profile support = 10–50 min).
#
# Profile-OBS rule requested for Paper 2:
#   - OBS profiles ALWAYS use the complete original 1-h observation window in ALL six modes.
#   - Time-series OBS handling is NOT changed and remains mode-specific.
#
# Important lag rule:
#   - lag is diagnosed from WS fluctuations at the three displayed heights,
#     for BOTH CFD forcings.
#   - positive lag means CFD/LES is delayed relative to OBS.
#   - one unified diagnosed lag is selected per site-period as the median of
#     reliable per-height/per-case estimates.
#   - the SAME selected lag is then used for both CFD cases, for time-series
#     shifting and profile-set selection; OBS/WRF use the common overlapped
#     interval [0, 60-lag].
#   - diagnostic tables are always saved so this lag can later be replaced by
#     a user-fixed value without changing the workflow.
#
# Main turbulence comparison remains HORIZONTAL, consistent with the current
# Section-3.1 direct comparison:
#   TKE_h = 0.5 * (uuR + vvR)
#   TI_h  = sqrt((uuR + vvR)/(2*WS^2))
#
# For CFD, full 3-D values are ALSO retained in the profile data:
#   TKE_3D = 0.5 * (uuR + vvR + wwR)
#   TI_3D  = sqrt((uuR + vvR + wwR)/(3*WS^2))
#
# Site-2 OBS has U/V/W and therefore both horizontal and 3-D diagnostics can
# be formed. Site-1 observation files do not provide the corresponding W
# standard deviation in the legacy workbook workflow, so the main cross-source
# figures remain horizontal.
# =============================================================================

ANALYSIS_MODE_ORDER = ["raw_full_1h", "lag_diagnosed", "lag_fixed10", "trim_first20", "trim_first10", "lag_fixed10+trim_first10"]

MODE_LABELS = {
    "raw_full_1h": "Raw full 1 h",
    "lag_diagnosed": "Lag-corrected (diagnosed lag)",
    "lag_fixed10": "Lag-corrected (fixed 10 min)",
    "trim_first20": "First 20 min removed",
    "trim_first10": "First 10 min removed",
    "lag_fixed10+trim_first10": "Lag-corrected (fixed 10 min) + first 10 min removed",
}

TURBULENCE_MODE = "horizontal"   # main direct comparison
TRIM_FIRST_MIN = 20.0
TRIM_FIRST10_MIN = 10.0
FIXED_LAG_10MIN_SEC = 600.0

LAG_SEARCH_MAX_SEC = 1800.0
LAG_SMOOTH_SEC = 60.0
LAG_MIN_OVERLAP_RATIO = 0.50
LAG_MIN_RELIABLE_R = 0.30
LAG_STEP_SEC = {"Site 1": 60.0, "Site 2": 10.0}

# Easy future switch: if later you decide to impose fixed lags, change
# LAG_USE_DIAGNOSED to False and fill FIXED_LAG_MIN.
LAG_USE_DIAGNOSED = True
FIXED_LAG_MIN = {
    ("Site 1", "10:00–11:00"): None,
    ("Site 1", "15:00–16:00"): None,
    ("Site 2", "04:00–05:00"): None,
    ("Site 2", "20:00–21:00"): None,
}


# -----------------------------------------------------------------------------
# Correct native CFD solver-time anchors.
# These are CLOCK anchors for RADIR*.csv, not profile-set IDs.
# Site 2 follows the supplied MATLAB workflow: solver t=3600 is the beginning
# of the selected local hour. Site 1 follows the confirmed set-block mapping:
# 10:00 window starts at solver t=10800; 15:00 window starts at t=0.
# -----------------------------------------------------------------------------
CFD_NATIVE_CFG = {
    ("Site 1", "10:00–11:00", "WRF-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_09_without_nudging_k_les"],
        solver_t0=10800.0,
    ),
    ("Site 1", "10:00–11:00", "WRF-Nudge-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_09_with_nudging_new_k_les"],
        solver_t0=10800.0,
    ),
    ("Site 1", "15:00–16:00", "WRF-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_without_nudging_k_les"],
        solver_t0=0.0,
    ),
    ("Site 1", "15:00–16:00", "WRF-Nudge-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les"],
        solver_t0=0.0,
    ),
    ("Site 2", "04:00–05:00", "WRF-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_04_LES_k_new_method_suc_without_nudging_wrf"],
        solver_t0=3600.0,
    ),
    ("Site 2", "04:00–05:00", "WRF-Nudge-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_04_LES_k_new_method_suc_with_nudging_wrf"],
        solver_t0=3600.0,
    ),
    ("Site 2", "20:00–21:00", "WRF-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_without_nudging_wrf"],
        solver_t0=3600.0,
    ),
    ("Site 2", "20:00–21:00", "WRF-Nudge-CFD"): dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf"],
        solver_t0=3600.0,
    ),
}


# =============================================================================
# V10 TURBULENCE / PROFILE READERS
# =============================================================================

def read_les_set_profile_v10(set_dir: Path) -> pd.DataFrame:
    """Read one CFD 10-min profile set and retain horizontal + 3-D turbulence."""
    uf = set_dir / "radir_U_UMean.csv"
    rf = set_dir / "radir_RMean_uuMean_uuRTotal.csv"
    if not uf.exists() or not rf.exists():
        raise FileNotFoundError(f"Missing U/R profile in {set_dir}")

    udat = np.atleast_2d(np.loadtxt(uf, delimiter=",", skiprows=1))
    rdat = np.atleast_2d(np.loadtxt(rf, delimiter=",", skiprows=1))
    n = min(len(udat), len(rdat))
    if n == 0:
        raise RuntimeError(f"Empty U/R profile in {set_dir}")
    udat = udat[:n]
    rdat = rdat[:n]

    z = udat[:, 0] - udat[0, 0]
    ux, vy = udat[:, 4], udat[:, 5]
    ws = np.hypot(ux, vy)
    wd = np.mod(270.0 - np.rad2deg(np.arctan2(vy, ux)), 360.0)

    uuR = rdat[:, 13]
    vvR = rdat[:, 16]
    wwR = rdat[:, 18]

    tke_h = 0.5 * (uuR + vvR)
    ti_h = np.sqrt(np.maximum(uuR + vvR, 0.0) /
                   np.maximum(2.0 * ws ** 2, 1e-12))

    tke_3d = 0.5 * (uuR + vvR + wwR)
    ti_3d = np.sqrt(np.maximum(uuR + vvR + wwR, 0.0) /
                    np.maximum(3.0 * ws ** 2, 1e-12))

    if TURBULENCE_MODE == "3d":
        tke, ti = tke_3d, ti_3d
    else:
        tke, ti = tke_h, ti_h

    return pd.DataFrame({
        "z": z,
        "WS": ws,
        "WD": wd,
        "TKE": tke,
        "TI": ti,
        "TKE_h": tke_h,
        "TI_h": ti_h,
        "TKE_3D": tke_3d,
        "TI_3D": ti_3d,
    })


# Override the earlier reader so all existing helpers also see TI/TKE correctly.
read_les_set_profile = read_les_set_profile_v10


def _interp_scalar(z_src, y_src, z_new):
    return np.interp(np.asarray(z_new, float), np.asarray(z_src, float),
                     np.asarray(y_src, float), left=np.nan, right=np.nan)


def _mean_cfd_profiles(profs: List[pd.DataFrame]) -> pd.DataFrame:
    if not profs:
        return pd.DataFrame()
    zref = profs[0]["z"].to_numpy(float)

    stack = {k: [] for k in ["WS", "TKE", "TI", "TKE_h", "TI_h", "TKE_3D", "TI_3D"]}
    wd_stack = []
    for p in profs:
        z = p["z"].to_numpy(float)
        for k in stack:
            stack[k].append(_interp_scalar(z, p[k], zref))
        u, v = uv_from_ws_wd(p["WS"].to_numpy(float), p["WD"].to_numpy(float))
        ui = _interp_scalar(z, u, zref)
        vi = _interp_scalar(z, v, zref)
        wd_stack.append((270.0 - np.rad2deg(np.arctan2(vi, ui))) % 360.0)

    out = {"z": zref}
    for k, arrs in stack.items():
        out[k] = np.nanmean(np.vstack(arrs), axis=0)
    out["WD"] = circular_mean_deg(np.vstack(wd_stack), axis=0)
    return pd.DataFrame(out)


def mean_les_profile_v10(case_cfg: dict, mode: str, lag_sec: float = 0.0
                         ) -> Tuple[pd.DataFrame, str, List[str], List[float]]:
    """Mode-aware CFD profile mean from the configured six 10-min set slots.

    Slot centers are 5, 15, 25, 35, 45, 55 min relative to the selected hour.
    Every selected set is REQUIRED; missing data are logged and raise immediately.
    """
    root = resolve_path(case_cfg["roots"], kind="LES sets root", required=True)

    ids = [str(x) for x in case_cfg["set_ids"]]
    centers = 5.0 + 10.0 * np.arange(len(ids), dtype=float)

    if mode == "raw_full_1h":
        keep_slot = np.ones(len(ids), dtype=bool)
    elif mode == "trim_first20":
        keep_slot = centers >= TRIM_FIRST_MIN
    elif mode == "trim_first10":
        keep_slot = centers >= TRIM_FIRST10_MIN
    elif mode in ("lag_diagnosed", "lag_fixed10", "lag_fixed10+trim_first10"):
        shifted = centers - float(lag_sec) / 60.0
        overlap_end = max(0.0, 60.0 - float(lag_sec) / 60.0)
        overlap_start = TRIM_FIRST10_MIN if mode == "lag_fixed10+trim_first10" else 0.0
        keep_slot = (shifted >= overlap_start) & (shifted <= overlap_end)
    else:
        raise ValueError(mode)

    profs, used, used_centers = [], [], []
    for sid, center, keep in zip(ids, centers, keep_slot):
        if not keep:
            continue
        set_dir = root / sid
        try:
            p = read_les_set_profile_v10(set_dir)
            if p is None or p.empty:
                raise RuntimeError(f"Empty CFD profile set: {set_dir}")
            profs.append(p)
            used.append(sid)
            used_centers.append(float(center))
            _v8_log_event("OK", "CFD_PROFILE_SET", source=str(set_dir), detail=f"mode={mode}")
        except Exception as exc:
            if _v8_is_confirmed_optional_cfd_set(root, sid):
                _v8_log_optional_missing_set(
                    "Site 2", "04:00–05:00", "WRF-CFD", set_dir,
                    f"Confirmed by user: set 5990 is absent and skipped in {mode}. "
                    f"Original read error: {type(exc).__name__}: {exc}"
                )
                continue
            _v8_log_failure("CFD_PROFILE_SET", exc, source=str(set_dir))
            _v8_flush_read_audits()
            raise

    requested_selected = [sid for sid, keep in zip(ids, keep_slot) if keep]
    expected_used = [
        sid for sid in requested_selected
        if not (_v8_is_confirmed_optional_cfd_set(root, sid) and not (root / sid).exists())
    ]
    if used != expected_used:
        raise RuntimeError(
            f"CFD selected-set mismatch after optional-set policy: "
            f"requested_selected={requested_selected}, expected_used={expected_used}, used={used}"
        )
    if not profs:
        raise RuntimeError(f"No valid CFD profile sets remained under {root}")
    return _mean_cfd_profiles(profs), str(root), used, used_centers


# =============================================================================
# V10 OBS TIME SERIES / MODE-SPECIFIC OBS PROFILES
# =============================================================================

def read_site1_obs_timeseries_v10(period: str, heights: np.ndarray) -> pd.DataFrame:
    """Site-1 10-min OBS with WS/WD/TKE_h/TI_h and uncertainty fields."""
    f = resolve_path(SITE1_OBS_CANDIDATES, kind="Site-1 observation workbook")
    raw = pd.read_excel(f, sheet_name=SITE1_OBS_SHEET, header=None, skiprows=1,
                        nrows=144, usecols="H:DT", engine="openpyxl")
    base = _excel_col_to_num("H")

    def c(letter: str) -> np.ndarray:
        j = _excel_col_to_num(letter) - base
        return pd.to_numeric(raw.iloc[:, j], errors="coerce").to_numpy(float)

    speed_cols = ["H","R","AB","AL","AV","BF","BP","BZ","CJ","CT","DD","DN"]
    ustd_cols  = ["I","S","AC","AM","AW","BG","BQ","CA","CK","CU","DE","DO"]
    dir_cols   = ["L","V","AF","AP","AZ","BJ","BT","CD","CN","CX","DH","DR"]
    vstd_cols  = ["N","X","AH","AR","BB","BL","BV","CF","CP","CZ","DJ","DT"]

    ws = np.column_stack([c(x) for x in speed_cols])
    us = np.column_stack([c(x) for x in ustd_cols])
    wd = np.column_stack([c(x) for x in dir_cols])
    vs = np.column_stack([c(x) for x in vstd_cols])

    if str(period).startswith("10"):
        idx = np.arange(60, 66)
    elif str(period).startswith("15"):
        idx = np.arange(90, 96)
    else:
        raise ValueError("Unsupported Site-1 period.")

    rows = []
    for it, ii in enumerate(idx):
        minute = float(it * 10.0)
        for h in np.asarray(heights, float):
            j = int(np.argmin(np.abs(SITE1_HEIGHTS - h)))
            var_h = float(max(us[ii, j]**2 + vs[ii, j]**2, 0.0))
            tke_h = 0.5 * var_h
            ti_h = float(np.sqrt(var_h / max(2.0 * ws[ii, j]**2, 1e-12)))
            sigma_h = np.sqrt(var_h)
            rows.append({
                "Minute": minute,
                "Height": float(SITE1_HEIGHTS[j]),
                "WS": float(ws[ii, j]),
                "WS_STD": float(sigma_h / np.sqrt(2.0)),
                "WD": float(wd[ii, j]) % 360.0,
                "WD_STD": float(np.rad2deg(np.arctan2(sigma_h, max(abs(ws[ii, j]), 1e-12)))),
                "TKE": tke_h,
                "TI": ti_h,
                "TKE_h": tke_h,
                "TI_h": ti_h,
                "TKE_3D": np.nan,
                "TI_3D": np.nan,
            })
    return pd.DataFrame(rows)


def read_site2_obs_timeseries_v10(hour: int, heights: np.ndarray) -> pd.DataFrame:
    """Site-2 native 1-Hz OBS retaining U/V/W for mode-specific TKE/TI."""
    f = resolve_path(SITE2_OBS_CANDIDATES, kind="Site-2 observation workbook")
    q0 = _excel_col_to_num("Q") - 1
    needed_abs = []
    for j in range(12):
        b = q0 + 8*j
        needed_abs.extend([b+0, b+1, b+2, b+3, b+4])
    needed_abs += [_excel_col_to_num("DI")-1, _excel_col_to_num("DJ")-1, _excel_col_to_num("DK")-1]
    needed_abs = sorted(set(needed_abs))
    df = pd.read_excel(f, sheet_name=SITE2_OBS_SHEET, header=None, skiprows=12, nrows=86399,
                       usecols=needed_abs, engine="openpyxl")
    pos = {src: i for i, src in enumerate(needed_abs)}

    matlab_windows = {4: (14400, 18000), 20: (71999, 75599)}
    if int(hour) not in matlab_windows:
        raise ValueError("Site-2 period must be 04:00-05:00 or 20:00-21:00.")
    i1_m, i2_m = matlab_windows[int(hour)]
    sel = np.arange(i1_m - 1, i2_m, dtype=int)
    sel = sel[(sel >= 0) & (sel < len(df))][:3600]
    if sel.size < 3000:
        raise RuntimeError(f"Too few Site-2 samples: {sel.size}")

    minute = np.arange(sel.size, dtype=float) / 60.0
    rows = []
    for h in np.asarray(heights, float):
        j = int(np.argmin(np.abs(SITE2_HEIGHTS - h)))
        b = q0 + 8*j
        vals = []
        for off in range(5):
            col = pd.to_numeric(df.iloc[:, pos[b+off]], errors="coerce").to_numpy(float)
            vals.append(col[sel])
        ws, wd, ux, uy, uz = vals

        ws_std = pd.Series(ws).rolling(600, center=True, min_periods=60).std(ddof=0).to_numpy(float)
        wd_unwrap = np.rad2deg(np.unwrap(np.deg2rad(wd)))
        wd_std = pd.Series(wd_unwrap).rolling(600, center=True, min_periods=60).std(ddof=0).to_numpy(float)

        # Native line remains native; rolling TKE/TI are diagnostic time-series values.
        su2 = pd.Series(ux).rolling(600, center=True, min_periods=60).var(ddof=0).to_numpy(float)
        sv2 = pd.Series(uy).rolling(600, center=True, min_periods=60).var(ddof=0).to_numpy(float)
        sw2 = pd.Series(uz).rolling(600, center=True, min_periods=60).var(ddof=0).to_numpy(float)
        tke_h = 0.5 * (su2 + sv2)
        ti_h = np.sqrt(np.maximum(su2 + sv2, 0.0) / np.maximum(2.0 * ws**2, 1e-12))
        tke_3d = 0.5 * (su2 + sv2 + sw2)
        ti_3d = np.sqrt(np.maximum(su2 + sv2 + sw2, 0.0) / np.maximum(3.0 * ws**2, 1e-12))

        main_tke = tke_3d if TURBULENCE_MODE == "3d" else tke_h
        main_ti = ti_3d if TURBULENCE_MODE == "3d" else ti_h

        for k in range(sel.size):
            rows.append({
                "Minute": float(minute[k]),
                "Height": float(SITE2_HEIGHTS[j]),
                "WS": float(ws[k]),
                "WS_STD": float(ws_std[k]) if np.isfinite(ws_std[k]) else np.nan,
                "WD": float(wd[k]) % 360.0,
                "WD_STD": float(wd_std[k]) if np.isfinite(wd_std[k]) else np.nan,
                "Ux": float(ux[k]), "Uy": float(uy[k]), "Uz": float(uz[k]),
                "TKE": float(main_tke[k]) if np.isfinite(main_tke[k]) else np.nan,
                "TI": float(main_ti[k]) if np.isfinite(main_ti[k]) else np.nan,
                "TKE_h": float(tke_h[k]) if np.isfinite(tke_h[k]) else np.nan,
                "TI_h": float(ti_h[k]) if np.isfinite(ti_h[k]) else np.nan,
                "TKE_3D": float(tke_3d[k]) if np.isfinite(tke_3d[k]) else np.nan,
                "TI_3D": float(ti_3d[k]) if np.isfinite(ti_3d[k]) else np.nan,
            })
    return pd.DataFrame(rows)


# Override the earlier readers.
read_site1_obs_timeseries = read_site1_obs_timeseries_v10
read_site2_obs_timeseries = read_site2_obs_timeseries_v10


def _clip_minute(d: pd.DataFrame, lo: float, hi: float, include_hi: bool = False) -> pd.DataFrame:
    if d is None or d.empty:
        return pd.DataFrame()
    m = pd.to_numeric(d["Minute"], errors="coerce")
    mask = (m >= lo) & ((m <= hi) if include_hi else (m < hi))
    return d.loc[mask].copy()


def obs_profile_from_ts(site: str, d: pd.DataFrame, lo: float, hi: float) -> pd.DataFrame:
    """Build an OBS profile from exactly the mode-specific temporal support."""
    q = _clip_minute(d, lo, hi)
    rows = []
    heights = SITE1_HEIGHTS if site == "Site 1" else SITE2_HEIGHTS

    for h in heights:
        g = q[np.isclose(pd.to_numeric(q["Height"], errors="coerce"), float(h))].copy()
        if g.empty:
            continue

        ws = pd.to_numeric(g["WS"], errors="coerce").to_numpy(float)
        wd = pd.to_numeric(g["WD"], errors="coerce").to_numpy(float)
        ws_m = float(np.nanmean(ws))
        wd_m = _circular_mean_deg(wd)

        if site == "Site 2" and all(c in g.columns for c in ["Ux", "Uy", "Uz"]):
            ux = pd.to_numeric(g["Ux"], errors="coerce").to_numpy(float)
            uy = pd.to_numeric(g["Uy"], errors="coerce").to_numpy(float)
            uz = pd.to_numeric(g["Uz"], errors="coerce").to_numpy(float)
            su2, sv2, sw2 = np.nanvar(ux), np.nanvar(uy), np.nanvar(uz)
            tke_h = 0.5 * (su2 + sv2)
            ti_h = np.sqrt(max(su2 + sv2, 0.0) / max(2.0 * ws_m**2, 1e-12))
            tke_3d = 0.5 * (su2 + sv2 + sw2)
            ti_3d = np.sqrt(max(su2 + sv2 + sw2, 0.0) / max(3.0 * ws_m**2, 1e-12))
        else:
            # Site 1: use the supplied 10-min component-variance diagnostics.
            tke_h = float(np.nanmean(pd.to_numeric(g["TKE_h"], errors="coerce")))
            ti_h = float(np.nanmean(pd.to_numeric(g["TI_h"], errors="coerce")))
            tke_3d, ti_3d = np.nan, np.nan

        tke = tke_3d if TURBULENCE_MODE == "3d" else tke_h
        ti = ti_3d if TURBULENCE_MODE == "3d" else ti_h
        rows.append({
            "z": float(h), "WS": ws_m, "WD": wd_m,
            "TKE": tke, "TI": ti,
            "TKE_h": tke_h, "TI_h": ti_h,
            "TKE_3D": tke_3d, "TI_3D": ti_3d,
        })
    return pd.DataFrame(rows)


# =============================================================================
# V10 WRF MODE-SPECIFIC PROFILES
# =============================================================================

def mean_wrf_profile_window_v10(cfg_lookup, site: str, display_case: str,
                                start: pd.Timestamp, end: pd.Timestamp,
                                heights: Sequence[float]) -> pd.DataFrame:
    d = read_wrf_raw_window(cfg_lookup, site, display_case, heights, start, end)
    if d.empty:
        return pd.DataFrame()

    prefix = d.attrs["paper2_prefix"]
    rows = []
    for h in np.asarray(heights, float):
        hs = f"{float(h):g}"
        cu = next((c for c in [
            f"{prefix}_U_{h}", f"{prefix}_U_{int(round(h))}", f"{prefix}_U_{hs}"
        ] if c in d.columns), None)
        cv = next((c for c in [
            f"{prefix}_V_{h}", f"{prefix}_V_{int(round(h))}", f"{prefix}_V_{hs}"
        ] if c in d.columns), None)
        if cu is None or cv is None:
            continue
        u = pd.to_numeric(d[cu], errors="coerce").to_numpy(float)
        v = pd.to_numeric(d[cv], errors="coerce").to_numpy(float)
        um, vm = np.nanmean(u), np.nanmean(v)
        rows.append({
            "z": float(h),
            "WS": float(np.nanmean(np.hypot(u, v))),
            "WD": float((270.0 - np.rad2deg(np.arctan2(vm, um))) % 360.0),
            # No directly equivalent Reynolds-stress TKE/TI is supplied by the
            # embedded Paper-1 mean-wind reader. Keep N/A rather than invent.
            "TKE": np.nan, "TI": np.nan,
            "TKE_h": np.nan, "TI_h": np.nan,
            "TKE_3D": np.nan, "TI_3D": np.nan,
        })
    return pd.DataFrame(rows)


# =============================================================================
# V10 LAG DIAGNOSIS
# =============================================================================

def _linear_detrend(y: np.ndarray) -> np.ndarray:
    y = np.asarray(y, float)
    x = np.arange(len(y), dtype=float)
    ok = np.isfinite(y)
    if ok.sum() < 3:
        return y - np.nanmean(y)
    coef = np.polyfit(x[ok], y[ok], 1)
    return y - np.polyval(coef, x)


def _rolling_mean_numpy(y: np.ndarray, n: int) -> np.ndarray:
    if n <= 1:
        return np.asarray(y, float)
    return pd.Series(np.asarray(y, float)).rolling(
        n, center=True, min_periods=max(2, n//3)
    ).mean().to_numpy(float)


def diagnose_lag_one(obs_h: pd.DataFrame, cfd_h: pd.DataFrame, site: str,
                     case_label: str, height: float) -> Tuple[Dict[str, object], pd.DataFrame]:
    """Positive lag = CFD delayed; compare OBS(t) with CFD(t + lag)."""
    dt = float(LAG_STEP_SEC[site])
    max_lag = float(LAG_SEARCH_MAX_SEC)

    if obs_h.empty or cfd_h.empty:
        return ({
            "Case": case_label, "Height_m": height,
            "Lag_sec": np.nan, "Lag_min": np.nan, "R": np.nan,
            "RMSE_anomaly": np.nan, "N": 0, "Reliable": False,
            "At_search_boundary": False,
        }, pd.DataFrame())

    tobs = pd.to_numeric(obs_h["Minute"], errors="coerce").to_numpy(float) * 60.0
    yobs = pd.to_numeric(obs_h["WS"], errors="coerce").to_numpy(float)
    tcfd = pd.to_numeric(cfd_h["Minute"], errors="coerce").to_numpy(float) * 60.0
    ycfd = pd.to_numeric(cfd_h["WS"], errors="coerce").to_numpy(float)

    ok_o = np.isfinite(tobs) & np.isfinite(yobs)
    ok_c = np.isfinite(tcfd) & np.isfinite(ycfd)
    tobs, yobs = tobs[ok_o], yobs[ok_o]
    tcfd, ycfd = tcfd[ok_c], ycfd[ok_c]
    if len(tobs) < 3 or len(tcfd) < 3:
        return ({
            "Case": case_label, "Height_m": height,
            "Lag_sec": np.nan, "Lag_min": np.nan, "R": np.nan,
            "RMSE_anomaly": np.nan, "N": 0, "Reliable": False,
            "At_search_boundary": False,
        }, pd.DataFrame())

    # Diagnostic regular grid. Site-1 OBS is only 10-min, so use a 60-s grid;
    # Site-2 native OBS permits a 10-s grid.
    grid_end = min(np.nanmax(tobs), 3600.0)
    grid = np.arange(max(0.0, np.nanmin(tobs)), grid_end + 1e-9, dt)
    obs_grid = np.interp(grid, tobs, yobs)

    smooth_n = max(1, int(round(LAG_SMOOTH_SEC / dt)))
    obs_sm = _rolling_mean_numpy(obs_grid, smooth_n)

    scan_rows = []
    for lag in np.arange(0.0, max_lag + 0.5*dt, dt):
        # corrected CFD at time t = raw CFD at t + lag
        raw_t = grid + lag
        valid = (
            (raw_t >= np.nanmin(tcfd)) &
            (raw_t <= np.nanmax(tcfd)) &
            np.isfinite(obs_sm)
        )
        overlap = valid.sum() / max(len(grid), 1)
        if overlap < LAG_MIN_OVERLAP_RATIO or valid.sum() < 3:
            continue

        cfd_grid = np.full_like(grid, np.nan, dtype=float)
        cfd_grid[valid] = np.interp(raw_t[valid], tcfd, ycfd)
        cfd_sm = _rolling_mean_numpy(cfd_grid, smooth_n)

        ok = valid & np.isfinite(cfd_sm) & np.isfinite(obs_sm)
        if ok.sum() < 3:
            continue

        ao = _linear_detrend(obs_sm[ok])
        ac = _linear_detrend(cfd_sm[ok])

        if np.nanstd(ao) <= 1e-12 or np.nanstd(ac) <= 1e-12:
            r = np.nan
        else:
            r = float(np.corrcoef(ao, ac)[0, 1])
        rmse = float(np.sqrt(np.nanmean((ac - ao)**2)))
        scan_rows.append({
            "Case": case_label,
            "Height_m": float(height),
            "Lag_sec": float(lag),
            "Lag_min": float(lag/60.0),
            "R": r,
            "RMSE_anomaly": rmse,
            "N": int(ok.sum()),
            "Overlap_ratio": float(overlap),
        })

    scan = pd.DataFrame(scan_rows)
    if scan.empty or not np.isfinite(pd.to_numeric(scan["R"], errors="coerce")).any():
        best = {
            "Case": case_label, "Height_m": height,
            "Lag_sec": np.nan, "Lag_min": np.nan, "R": np.nan,
            "RMSE_anomaly": np.nan, "N": 0, "Reliable": False,
            "At_search_boundary": False,
        }
        return best, scan

    # Highest correlation; RMSE breaks ties.
    ss = scan.copy()
    ss["_Rsort"] = pd.to_numeric(ss["R"], errors="coerce").fillna(-999.0)
    ss = ss.sort_values(["_Rsort", "RMSE_anomaly"], ascending=[False, True])
    b = ss.iloc[0]
    at_boundary = bool(abs(float(b["Lag_sec"]) - max_lag) < 0.5*dt)
    min_n = 4 if site == "Site 1" else 60
    reliable = bool(
        np.isfinite(b["R"]) and float(b["R"]) >= LAG_MIN_RELIABLE_R
        and int(b["N"]) >= min_n and not at_boundary
    )
    best = {
        "Case": case_label,
        "Height_m": float(height),
        "Lag_sec": float(b["Lag_sec"]),
        "Lag_min": float(b["Lag_min"]),
        "R": float(b["R"]),
        "RMSE_anomaly": float(b["RMSE_anomaly"]),
        "N": int(b["N"]),
        "Reliable": reliable,
        "At_search_boundary": at_boundary,
    }
    return best, scan.drop(columns=["_Rsort"], errors="ignore")


def diagnose_unified_lag(site: str, period: str, obs_ts: pd.DataFrame,
                         cfd_ts: Dict[str, pd.DataFrame]
                         ) -> Tuple[float, pd.DataFrame, pd.DataFrame, str]:
    """Diagnose one unified lag per site-period from both CFD cases and 3 heights."""
    best_rows, scans = [], []
    for case_label in ["WRF-CFD", "WRF-Nudge-CFD"]:
        d = cfd_ts.get(case_label, pd.DataFrame())
        for h in TIMESERIES_HEIGHTS[site]:
            oo = obs_ts[np.isclose(obs_ts["Height"], h)].copy()
            cc = d[np.isclose(d["Height"], h)].copy() if not d.empty else pd.DataFrame()
            best, scan = diagnose_lag_one(oo, cc, site, case_label, float(h))
            best_rows.append(best)
            if not scan.empty:
                scan.insert(0, "Period", period)
                scan.insert(0, "Site", site)
                scans.append(scan)

    best_df = pd.DataFrame(best_rows)
    if not best_df.empty:
        best_df.insert(0, "Period", period)
        best_df.insert(0, "Site", site)

    reliable = best_df[
        best_df["Reliable"].fillna(False).astype(bool)
        & np.isfinite(pd.to_numeric(best_df["Lag_sec"], errors="coerce"))
    ] if not best_df.empty else pd.DataFrame()

    finite = best_df[
        np.isfinite(pd.to_numeric(best_df["Lag_sec"], errors="coerce"))
    ] if not best_df.empty else pd.DataFrame()

    if not reliable.empty:
        lag_sec = float(np.nanmedian(pd.to_numeric(reliable["Lag_sec"], errors="coerce")))
        basis = f"median of {len(reliable)} reliable case-height estimates"
    elif not finite.empty:
        lag_sec = float(np.nanmedian(pd.to_numeric(finite["Lag_sec"], errors="coerce")))
        basis = f"fallback median of {len(finite)} finite estimates (no reliable subset)"
    else:
        lag_sec = 0.0
        basis = "fallback 0 min (no finite lag estimate)"

    scan_df = pd.concat(scans, ignore_index=True) if scans else pd.DataFrame()
    return lag_sec, best_df, scan_df, basis


def plot_lag_scan(site: str, period: str, scan_df: pd.DataFrame,
                  selected_lag_sec: float, out: Path):
    if scan_df is None or scan_df.empty:
        return
    fig, ax = plt.subplots(figsize=(9.2, 5.4))
    for (case, h), g in scan_df.groupby(["Case", "Height_m"]):
        ax.plot(g["Lag_min"], g["R"], linewidth=1.2, label=f"{case}, {h:g} m")
    ax.axvline(selected_lag_sec/60.0, linestyle="--", linewidth=1.4,
               label=f"selected = {selected_lag_sec/60.0:.1f} min")
    ax.set_xlabel("Candidate lag (min); positive = CFD delayed")
    ax.set_ylabel("WS anomaly correlation, R")
    ax.set_title(f"Lag diagnosis — {site}, {period}")
    ax.grid(True, alpha=0.25)
    ax.legend(fontsize=8, ncol=2)
    fig.tight_layout(pad=1.25, w_pad=1.45, h_pad=1.55)
    save_fig(fig, out)


# =============================================================================
# V10 WIND-DIRECTION DISPLAY — COMPASS LABELS, BRANCH CUT AWAY FROM DATA
# =============================================================================

_COMPASS = {
    0: "N", 45: "NE", 90: "E", 135: "SE",
    180: "S", 225: "SW", 270: "W", 315: "NW",
}


def _wd_center_from_values(values: Sequence[float]) -> float:
    vals = np.asarray(values, float)
    vals = vals[np.isfinite(vals)]
    if vals.size == 0:
        return 0.0
    cm = _circular_mean_deg(vals)
    # Put nearest 45° compass direction in the middle of the axis.
    return float((45.0 * np.round(cm / 45.0)) % 360.0)


def _wd_relative(values: Sequence[float], center_deg: float) -> np.ndarray:
    a = np.asarray(values, float)
    return ((a - center_deg + 180.0) % 360.0) - 180.0


def _setup_compass_axis(ax: plt.Axes, center_deg: float):
    ticks = np.arange(-180, 181, 45, dtype=float)
    labels = []
    for t in ticks:
        absolute = (center_deg + t) % 360.0
        key = int((45 * round(absolute / 45.0)) % 360)
        labels.append(_COMPASS[key])
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels)
    ax.set_xlim(-180, 180)
    ax.set_xlabel("Wind direction")


def _collect_wd_for_panel(obs: pd.DataFrame, cases: Dict[str, pd.DataFrame],
                          zmax: Optional[float] = None,
                          height: Optional[float] = None) -> List[float]:
    vals = []
    frames = [obs] + list(cases.values())
    for d in frames:
        if d is None or d.empty or "WD" not in d.columns:
            continue
        q = d
        if zmax is not None and "z" in q.columns:
            q = q[(q["z"] >= 0) & (q["z"] <= zmax)]
        if height is not None and "Height" in q.columns:
            q = q[np.isclose(pd.to_numeric(q["Height"], errors="coerce"), height)]
        vals.extend(pd.to_numeric(q["WD"], errors="coerce").dropna().tolist())
    return vals


# =============================================================================
# V10 MODE HELPERS
# =============================================================================

def _mode_window_minutes(mode: str, lag_sec: float) -> Tuple[float, float]:
    if mode == "raw_full_1h":
        return 0.0, 60.0
    if mode == "trim_first20":
        return TRIM_FIRST_MIN, 60.0
    if mode == "trim_first10":
        return TRIM_FIRST10_MIN, 60.0
    if mode in ("lag_diagnosed", "lag_fixed10"):
        return 0.0, max(0.0, 60.0 - float(lag_sec)/60.0)
    if mode == "lag_fixed10+trim_first10":
        return TRIM_FIRST10_MIN, max(TRIM_FIRST10_MIN, 60.0 - float(lag_sec)/60.0)
    raise ValueError(mode)


def apply_mode_to_timeseries(source: str, d: pd.DataFrame, mode: str,
                             lag_sec: float) -> pd.DataFrame:
    if d is None or d.empty:
        return pd.DataFrame()
    q = d.copy()

    if mode in ("lag_diagnosed", "lag_fixed10", "lag_fixed10+trim_first10") and source in ("WRF-CFD", "WRF-Nudge-CFD"):
        q["Minute"] = pd.to_numeric(q["Minute"], errors="coerce") - float(lag_sec)/60.0

    lo, hi = _mode_window_minutes(mode, lag_sec)
    return _clip_minute(q, lo, hi)


def _period_start_hour(site: str, period: str) -> int:
    if site == "Site 1":
        return 10 if period.startswith("10") else 15
    return 4 if period.startswith("04") else 20


def _format_local_time_ticks_mode(ax: plt.Axes, site: str, period: str,
                                  mode: str, lag_sec: float):
    start_h = _period_start_hour(site, period)
    lo, hi = _mode_window_minutes(mode, lag_sec)
    first = int(np.ceil(lo / 10.0) * 10)
    last = int(np.floor(hi / 10.0) * 10)
    ticks = np.arange(first, last + 1, 10, dtype=float)
    if ticks.size == 0:
        ticks = np.array([lo, hi])
    labels = []
    for m in ticks:
        total = start_h*60 + int(round(m))
        labels.append(f"{(total//60)%24:02d}:{total%60:02d}")
    ax.set_xticks(ticks)
    ax.set_xticklabels(labels)
    ax.set_xlim(lo, hi)


# =============================================================================
# V10 PLOTTING
# =============================================================================

def plot_timeseries_multilevel_v10(site: str, period: str, obs: pd.DataFrame,
                                   cases: Dict[str, pd.DataFrame], out: Path,
                                   mode: str, lag_sec: float):
    heights = TIMESERIES_HEIGHTS[site]
    fig, axes = plt.subplots(
        len(heights), 2,
        figsize=(12.4, 2.75*len(heights)),
        squeeze=False, sharex=True
    )

    for i, h in enumerate(heights):
        # WS
        ax = axes[i, 0]
        oo = obs[np.isclose(obs["Height"], h)].sort_values("Minute").copy()
        ax.plot(oo["Minute"], oo["WS"], linewidth=1.7, label="OBS", zorder=4)
        if "WS_STD" in oo.columns:
            x = pd.to_numeric(oo["Minute"], errors="coerce").to_numpy(float)
            y = pd.to_numeric(oo["WS"], errors="coerce").to_numpy(float)
            s = pd.to_numeric(oo["WS_STD"], errors="coerce").to_numpy(float)
            good = np.isfinite(x) & np.isfinite(y) & np.isfinite(s)
            if good.any():
                ax.fill_between(x[good], y[good]-s[good], y[good]+s[good],
                                alpha=0.18, linewidth=0, label="OBS ±1 std" if i == 0 else None)
        for label in MODEL_SERIES_ORDER:
            d = cases.get(label, pd.DataFrame())
            if d.empty:
                continue
            qq = d[np.isclose(d["Height"], h)].sort_values("Minute")
            if qq.empty:
                continue
            marker = "o" if len(qq) <= 20 else None
            ax.plot(qq["Minute"], qq["WS"], marker=marker, markersize=3.4,
                    linewidth=1.35, label=label)
        ax.set_ylabel(f"{h:.0f} m\nWind speed (m s$^{{-1}}$)")
        ax.grid(True, alpha=0.24)
        _format_local_time_ticks_mode(ax, site, period, mode, lag_sec)

        # WD with panel-specific centered compass axis.
        ax = axes[i, 1]
        wd_vals = _collect_wd_for_panel(obs, cases, height=float(h))
        center = _wd_center_from_values(wd_vals)

        owd = _wd_relative(pd.to_numeric(oo["WD"], errors="coerce"), center)
        ax.plot(oo["Minute"], owd, linewidth=1.7, label="OBS", zorder=4)
        if "WD_STD" in oo.columns:
            x = pd.to_numeric(oo["Minute"], errors="coerce").to_numpy(float)
            s = pd.to_numeric(oo["WD_STD"], errors="coerce").to_numpy(float)
            good = np.isfinite(x) & np.isfinite(owd) & np.isfinite(s)
            if good.any():
                ax.fill_between(x[good], owd[good]-s[good], owd[good]+s[good],
                                alpha=0.18, linewidth=0)

        for label in MODEL_SERIES_ORDER:
            d = cases.get(label, pd.DataFrame())
            if d.empty:
                continue
            qq = d[np.isclose(d["Height"], h)].sort_values("Minute")
            if qq.empty:
                continue
            y = _wd_relative(pd.to_numeric(qq["WD"], errors="coerce"), center)
            marker = "o" if len(qq) <= 20 else None
            ax.plot(qq["Minute"], y, marker=marker, markersize=3.4,
                    linewidth=1.35, label=label)

        ax.set_ylabel(f"{h:.0f} m\nWind direction")
        ticks = np.arange(-180, 181, 45, dtype=float)
        labels = []
        for t in ticks:
            key = int((45 * round(((center+t) % 360.0)/45.0)) % 360)
            labels.append(_COMPASS[key])
        ax.set_yticks(ticks)
        ax.set_yticklabels(labels)
        ax.set_ylim(-180, 180)
        ax.grid(True, alpha=0.24)
        _format_local_time_ticks_mode(ax, site, period, mode, lag_sec)

        if i == 0:
            ax.legend(loc="best", fontsize=8.5)

    for ax in axes[-1, :]:
        ax.set_xlabel("Local time (UTC+8)")

    if mode == "lag_diagnosed":
        lag_txt = f"; diagnosed lag={lag_sec/60.0:.1f} min"
    elif mode == "lag_fixed10":
        lag_txt = "; fixed lag=10.0 min"
    elif mode == "lag_fixed10+trim_first10":
        lag_txt = "; fixed lag=10.0 min; first 10 min removed"
    else:
        lag_txt = ""
    fig.suptitle(f"Section 3.1 — {site}, {period} — {MODE_LABELS[mode]}{lag_txt}")
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    save_fig(fig, out)


def plot_profiles_v10(blocks, title: str, out: Path, zmax: float):
    """4-column profile figure: WS, WD, TKE, TI."""
    nrow = len(blocks)
    fig_h = max(4.5, 3.0*nrow)
    fig, axes = plt.subplots(nrow, 4, figsize=(16.0, fig_h), squeeze=False)

    vars_ = [
        ("WS", "Wind speed (m s$^{-1}$)"),
        ("WD", "Wind direction"),
        ("TKE", "TKE (m$^2$ s$^{-2}$)"),
        ("TI", "Turbulence intensity, $TI_h$"),
    ]

    for i, (row_title, obs, cases) in enumerate(blocks):
        for j, (var, xlabel) in enumerate(vars_):
            ax = axes[i, j]

            if var == "WD":
                vals = _collect_wd_for_panel(obs, cases, zmax=zmax)
                center = _wd_center_from_values(vals)

                for label in MODEL_SERIES_ORDER:
                    p = cases.get(label, pd.DataFrame())
                    if p.empty or "WD" not in p:
                        continue
                    m = p[(p["z"] >= 0) & (p["z"] <= zmax)]
                    y = pd.to_numeric(m["z"], errors="coerce")
                    x = _wd_relative(pd.to_numeric(m["WD"], errors="coerce"), center)
                    good = np.isfinite(x) & np.isfinite(y)
                    if good.any():
                        ax.plot(x[good], y[good], label=label, linewidth=1.8)

                oo = obs[(obs["z"] >= 0) & (obs["z"] <= zmax)]
                if not oo.empty:
                    x = _wd_relative(pd.to_numeric(oo["WD"], errors="coerce"), center)
                    ax.plot(x, oo["z"], marker="o", label="OBS", linewidth=1.8)

                _setup_compass_axis(ax, center)
            else:
                for label in MODEL_SERIES_ORDER:
                    p = cases.get(label, pd.DataFrame())
                    if p.empty or var not in p.columns:
                        continue
                    m = p[(p["z"] >= 0) & (p["z"] <= zmax)]
                    xx = pd.to_numeric(m[var], errors="coerce")
                    yy = pd.to_numeric(m["z"], errors="coerce")
                    good = np.isfinite(xx) & np.isfinite(yy)
                    if good.any():
                        ax.plot(xx[good], yy[good], label=label, linewidth=1.8)

                oo = obs[(obs["z"] >= 0) & (obs["z"] <= zmax)]
                if var in oo.columns and np.isfinite(pd.to_numeric(oo[var], errors="coerce")).any():
                    ax.plot(oo[var], oo["z"], marker="o", label="OBS", linewidth=1.8)

                ax.set_xlabel(xlabel)

            ax.set_ylim(0, zmax)
            ax.grid(True, alpha=0.23)
            if j == 0:
                ax.set_ylabel(f"{row_title}\nHeight AGL (m)")
            if i == 0 and j == 0:
                ax.legend(loc="best", fontsize=8.6)

    fig.suptitle(title)
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    save_fig(fig, out)



def plot_metric_combined_v10(df: pd.DataFrame, title: str, out: Path):
    """Profile metric figures.

    The original 3x4 figure remains, with Mile TKE/TI using the
    component-STD OBS reference as the definition-consistent primary line.

    When Mile dual OBS metrics are present, an additional 3x2 figure is saved
    beside the original one, showing BOTH speed-STD and component-STD
    references for TKE and TI.
    """
    d = df[df["Group"] == "All heights"].copy()
    variables = ["WS", "WD", "TKE", "TI"]
    metrics = ["MAE", "RMSE", "R"]

    cats = list(dict.fromkeys(d["SitePeriod"].astype(str)))
    series = [s for s in MODEL_SERIES_ORDER if s in set(d["Case"].astype(str))]
    x = np.arange(len(cats), dtype=float)
    width = 0.8/max(len(series), 1)

    fig, axes = plt.subplots(3, 4, figsize=(17.0, 10.2), squeeze=False)
    for ri, metric in enumerate(metrics):
        for ci, var in enumerate(variables):
            ax = axes[ri, ci]
            vals_all = []
            for si, ser in enumerate(series):
                vals = []
                for cat in cats:
                    q = d[
                        (d["SitePeriod"] == cat)
                        & (d["Case"] == ser)
                        & (d["Variable"] == var)
                    ].copy()

                    # For the legacy/main summary figure, the Mile turbulence
                    # metric uses the component-STD OBS reference because this
                    # is exactly definition-consistent with horizontal CFD/WRF.
                    if (
                        var in ("TKE", "TI")
                        and "OBS_Method" in q.columns
                        and len(q)
                    ):
                        qc = q[q["OBS_Method"].astype(str) == "component_std"]
                        if len(qc):
                            q = qc

                    vals.append(float(q.iloc[0][metric]) if len(q) else np.nan)

                bars = ax.bar(
                    x + (si-(len(series)-1)/2)*width, vals,
                    width=width, label=ser
                )
                _bar_value_labels(ax, bars, metric)
                vals_all.extend([v for v in vals if np.isfinite(v)])

            ax.set_xticks(x)
            ax.set_xticklabels(cats, rotation=20, ha="right")
            suffix = ""
            if var in ("TKE", "TI") and "OBS_Method" in d.columns:
                suffix = " (component-STD OBS for Mile)"
            ax.set_title(f"{var} {metric}{suffix}")
            ax.grid(axis="y", alpha=0.22)

            if metric == "R":
                ax.axhline(0, linewidth=0.8)
                if vals_all:
                    ax.set_ylim(min(-0.12, min(vals_all)-0.1),
                                max(1.05, max(vals_all)+0.08))
            elif vals_all:
                ax.set_ylim(0, max(vals_all)*1.18 + 1e-12)

            if ci == 0:
                ax.set_ylabel(metric)
            if ri == 0 and ci == 3:
                ax.legend(loc="best", fontsize=8.5)

    fig.suptitle(title)
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    save_fig(fig, out)

    # ------------------------------------------------------------------
    # Additional Mile-only dual-OBS TKE/TI metric figure.
    # ------------------------------------------------------------------
    if "OBS_Method" not in d.columns:
        return

    dm = d[
        (d["Site"].astype(str) == "Site 2")
        & (d["Variable"].isin(["TKE", "TI"]))
        & (d["OBS_Method"].astype(str).isin(["speed_std", "component_std"]))
    ].copy()
    if dm.empty:
        return

    mile_cats = list(dict.fromkeys(dm["SitePeriod"].astype(str)))
    x2 = np.arange(len(mile_cats), dtype=float)

    combos = []
    for ser in series:
        for method in ["speed_std", "component_std"]:
            if len(dm[(dm["Case"] == ser) & (dm["OBS_Method"] == method)]):
                combos.append((ser, method))
    if not combos:
        return

    width2 = 0.82 / len(combos)
    fig2, axes2 = plt.subplots(3, 2, figsize=(14.8, 10.0), squeeze=False)

    for ri, metric in enumerate(metrics):
        for ci, var in enumerate(["TKE", "TI"]):
            ax = axes2[ri, ci]
            vals_all = []

            for ki, (ser, method) in enumerate(combos):
                vals = []
                for cat in mile_cats:
                    q = dm[
                        (dm["SitePeriod"] == cat)
                        & (dm["Case"] == ser)
                        & (dm["Variable"] == var)
                        & (dm["OBS_Method"] == method)
                    ]
                    vals.append(float(q.iloc[0][metric]) if len(q) else np.nan)

                label_method = "speed-STD" if method == "speed_std" else "component-STD"
                bars = ax.bar(
                    x2 + (ki-(len(combos)-1)/2)*width2,
                    vals, width=width2,
                    label=f"{ser} | {label_method}"
                )
                _bar_value_labels(ax, bars, metric)
                vals_all.extend([v for v in vals if np.isfinite(v)])

            ax.set_xticks(x2)
            ax.set_xticklabels(mile_cats, rotation=18, ha="right")
            ax.set_title(f"Mile {var} {metric} — two OBS references")
            ax.grid(axis="y", alpha=0.22)

            if metric == "R":
                ax.axhline(0, linewidth=0.8)
                if vals_all:
                    ax.set_ylim(min(-0.12, min(vals_all)-0.1),
                                max(1.05, max(vals_all)+0.08))
            elif vals_all:
                ax.set_ylim(0, max(vals_all)*1.20 + 1e-12)

            if ci == 0:
                ax.set_ylabel(metric)
            if ri == 0 and ci == 1:
                ax.legend(loc="best", fontsize=7.2)

    fig2.suptitle(
        title
        + "\nMile TKE/TI: speed-STD OBS vs component-STD OBS"
    )
    fig2.tight_layout(rect=(0, 0, 1, 0.965))
    out2 = Path(str(out) + "_Mile_dualOBS_TKE_TI")
    save_fig(fig2, out2)

def profile_metrics_rows_v10(site: str, period: str, case: str,
                             model: pd.DataFrame, obs: pd.DataFrame,
                             mode: str) -> List[Dict[str, object]]:
    """Profile metrics.

    Site 1 / Yushe: unchanged single OBS reference.
    Site 2 / Mile:
      - WS/WD retain the single OBS reference.
      - TKE/TI are evaluated against BOTH Mile OBS methods:
          speed_std      -> scalar WS standard deviation route
          component_std  -> horizontal U/V component standard deviations
        so each model has two independent TKE/TI error-metric records.
    """
    if model is None or model.empty or obs is None or obs.empty:
        return []

    m = interp_profile(model, obs["z"].to_numpy(float))
    rows = []

    # WS and WD remain exactly one-reference metrics for both sites.
    for var in ["WS", "WD"]:
        if var not in m.columns or var not in obs.columns:
            continue
        met = calc_metrics(
            m[var].to_numpy(float),
            obs[var].to_numpy(float),
            circular=(var == "WD")
        )
        row = {
            "Mode": mode, "Site": site, "Period": period,
            "Case": case, "Group": "All heights", "Variable": var, **met
        }
        if site == "Site 2":
            row["OBS_Method"] = "single"
        rows.append(row)

    # Site 1 / Yushe: preserve the original TKE/TI metric path unchanged.
    if site != "Site 2":
        for var in ["TKE", "TI"]:
            if var not in m.columns or var not in obs.columns:
                continue
            met = calc_metrics(
                m[var].to_numpy(float),
                obs[var].to_numpy(float),
                circular=False
            )
            rows.append({
                "Mode": mode, "Site": site, "Period": period,
                "Case": case, "Group": "All heights", "Variable": var, **met
            })
        return rows

    # Mile / Site 2: TWO independent OBS references for TKE and TI.
    dual_map = {
        "TKE": [
            ("speed_std", "TKE_OBS_speedSTD"),
            ("component_std", "TKE_OBS_componentSTD"),
        ],
        "TI": [
            ("speed_std", "TI_OBS_speedSTD"),
            ("component_std", "TI_OBS_componentSTD"),
        ],
    }

    for var, refs in dual_map.items():
        if var not in m.columns:
            continue
        pred = m[var].to_numpy(float)
        for method, obs_col in refs:
            if obs_col not in obs.columns:
                continue
            ref = pd.to_numeric(obs[obs_col], errors="coerce").to_numpy(float)
            met = calc_metrics(pred, ref, circular=False)
            rows.append({
                "Mode": mode, "Site": site, "Period": period,
                "Case": case, "Group": "All heights", "Variable": var,
                "OBS_Method": method,
                "OBS_Reference_Column": obs_col,
                **met
            })

    return rows

def _interp_direction_to_times(t_src, wd_src, t_new):
    t_src = np.asarray(t_src, float)
    wd_src = np.asarray(wd_src, float)
    t_new = np.asarray(t_new, float)
    ok = np.isfinite(t_src) & np.isfinite(wd_src)
    if ok.sum() < 2:
        return np.full(len(t_new), np.nan)
    order = np.argsort(t_src[ok])
    t = t_src[ok][order]
    a = np.deg2rad(wd_src[ok][order])
    c = np.interp(t_new, t, np.cos(a), left=np.nan, right=np.nan)
    s = np.interp(t_new, t, np.sin(a), left=np.nan, right=np.nan)
    return np.rad2deg(np.arctan2(s, c)) % 360.0


def timeseries_error_rows_v10(site: str, period: str, source: str,
                              model: pd.DataFrame, obs: pd.DataFrame,
                              mode: str) -> List[Dict[str, object]]:
    """WS/WD time-series error metrics at the 3 displayed heights.

    Each model is interpolated only onto OBS timestamps inside the selected
    support. No nearest-time matching is used.
    """
    rows = []
    if model is None or model.empty or obs is None or obs.empty:
        return rows

    for h in TIMESERIES_HEIGHTS[site]:
        oo = obs[np.isclose(obs["Height"], h)].sort_values("Minute")
        mm = model[np.isclose(model["Height"], h)].sort_values("Minute")
        if oo.empty or mm.empty:
            continue

        to = pd.to_numeric(oo["Minute"], errors="coerce").to_numpy(float)
        tm = pd.to_numeric(mm["Minute"], errors="coerce").to_numpy(float)
        if np.isfinite(tm).sum() < 2:
            continue

        for var in ["WS", "WD"]:
            yo = pd.to_numeric(oo[var], errors="coerce").to_numpy(float)
            ym = pd.to_numeric(mm[var], errors="coerce").to_numpy(float)
            if var == "WD":
                yi = _interp_direction_to_times(tm, ym, to)
            else:
                ok = np.isfinite(tm) & np.isfinite(ym)
                if ok.sum() < 2:
                    continue
                order = np.argsort(tm[ok])
                yi = np.interp(to, tm[ok][order], ym[ok][order],
                               left=np.nan, right=np.nan)
            met = calc_metrics(yi, yo, circular=(var == "WD"))
            rows.append({
                "Mode": mode, "Site": site, "Period": period,
                "Height_m": float(h), "Case": source,
                "Variable": var, **met
            })
    return rows


# =============================================================================
# V10 MAIN
# =============================================================================

def main_v10():
    ref_cfg = p1_cfg_lookup()
    outroot = safe_mkdir(Path(__file__).resolve().parent / "paper2_3_1_outputs_v18_1_profile_errorbars_tsmetrics")

    print("="*96)
    print("Paper 2 Section 3.1 — V17 SIX-MODE ANALYSIS + MILE DUAL-OBS TKE/TI")
    print("Modes: raw_full_1h | lag_diagnosed | lag_fixed10 | trim_first20 | trim_first10 | lag_fixed10+trim_first10")
    print("Lag is DIAGNOSED first; it is NOT manually fixed in this version.")
    print(f"Main turbulence comparison: {TURBULENCE_MODE}")
    print("="*96)

    # ------------------------------------------------------------------
    # A. Read/cache RAW observations and RAW native CFD time series first.
    #    These are the only inputs used for lag diagnosis.
    # ------------------------------------------------------------------
    obs_ts_all = {}
    cfd_ts_raw = {}
    native_audit = []

    for site, period in ALL_PROFILE_WINDOWS:
        heights_all = SITE1_HEIGHTS if site == "Site 1" else SITE2_HEIGHTS
        tcfg = TIMESERIES_CFG[(site, period)]

        if site == "Site 1":
            obs_ts = read_site1_obs_timeseries_v10(tcfg["obs_period"], np.asarray(heights_all, float))
        else:
            obs_ts = read_site2_obs_timeseries_v10(tcfg["obs_hour"], np.asarray(heights_all, float))
        obs_ts_all[(site, period)] = obs_ts

        for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
            ccfg = CFD_NATIVE_CFG[(site, period, cfd_case)]
            d, root, counts = read_cfd_native_timeseries(
                ccfg["roots"], heights_all, ccfg["solver_t0"], window_seconds=3600.0
            )
            cfd_ts_raw[(site, period, cfd_case)] = d
            native_audit.append({
                "Site": site, "Period": period, "Case": cfd_case,
                "Root": root, "Solver_t0": ccfg["solver_t0"],
                "N_total": len(d),
                "Height_counts": ";".join(f"{int(h)}m:{counts.get(float(h),0)}" for h in heights_all)
            })

    pd.DataFrame(native_audit).to_csv(
        outroot / "native_CFD_timeseries_audit.csv", index=False, encoding="utf-8-sig"
    )

    # ------------------------------------------------------------------
    # B. Diagnose ONE unified lag per site-period.
    # ------------------------------------------------------------------
    lag_selected = {}
    lag_best_all = []
    lag_scan_all = []

    lag_dir = safe_mkdir(outroot / "00_lag_diagnosis")

    for site, period in ALL_PROFILE_WINDOWS:
        obs3 = obs_ts_all[(site, period)]
        cfd3 = {
            c: cfd_ts_raw.get((site, period, c), pd.DataFrame())
            for c in ["WRF-CFD", "WRF-Nudge-CFD"]
        }

        diagnosed_sec, best_df, scan_df, basis = diagnose_unified_lag(
            site, period, obs3, cfd3
        )

        if LAG_USE_DIAGNOSED:
            selected_sec = diagnosed_sec
            applied_basis = basis
        else:
            fixed = FIXED_LAG_MIN.get((site, period))
            selected_sec = 60.0 * float(fixed or 0.0)
            applied_basis = f"fixed by user = {float(fixed or 0.0):.2f} min"

        lag_selected[(site, period)] = selected_sec

        if not best_df.empty:
            best_df["Selected_unified_lag_sec"] = selected_sec
            best_df["Selected_unified_lag_min"] = selected_sec/60.0
            best_df["Selection_basis"] = applied_basis
            lag_best_all.append(best_df)
        if not scan_df.empty:
            lag_scan_all.append(scan_df)
            plot_lag_scan(
                site, period, scan_df, selected_sec,
                lag_dir / f"lag_scan_{site.replace(' ','')}_{period.replace(':','').replace('–','_')}"
            )

        print(f"[LAG] {site} {period}: selected {selected_sec/60.0:.2f} min | {applied_basis}")

    lag_best_df = pd.concat(lag_best_all, ignore_index=True) if lag_best_all else pd.DataFrame()
    lag_scan_df = pd.concat(lag_scan_all, ignore_index=True) if lag_scan_all else pd.DataFrame()
    lag_best_df.to_csv(lag_dir / "lag_diagnostic_best_per_case_height.csv",
                       index=False, encoding="utf-8-sig")
    lag_scan_df.to_csv(lag_dir / "lag_diagnostic_full_scan.csv",
                       index=False, encoding="utf-8-sig")

    selected_rows = []
    for site, period in ALL_PROFILE_WINDOWS:
        selected_rows.append({
            "Site": site, "Period": period,
            "Selected_lag_sec": lag_selected[(site, period)],
            "Selected_lag_min": lag_selected[(site, period)]/60.0,
            "Application": "diagnosed" if LAG_USE_DIAGNOSED else "fixed",
        })
    pd.DataFrame(selected_rows).to_csv(
        lag_dir / "lag_selected_unified_per_period.csv", index=False, encoding="utf-8-sig"
    )

    # ------------------------------------------------------------------
    # C. Run all SIX analysis modes.
    # ------------------------------------------------------------------
    master_profile_metrics = []
    master_ts_metrics = []
    master_profile_exports = []
    master_ts_exports = []
    master_set_audit = []

    for mode in ANALYSIS_MODE_ORDER:
        mode_dir = safe_mkdir(outroot / mode)
        prof_dir = safe_mkdir(mode_dir / "profiles")
        ts_dir = safe_mkdir(mode_dir / "timeseries")
        metric_dir = safe_mkdir(mode_dir / "metrics")

        blocks_250 = []
        blocks_1500 = []
        mode_profile_metric_rows = []
        mode_ts_metric_rows = []

        for site, period in ALL_PROFILE_WINDOWS:
            if mode == "lag_diagnosed":
                lag_sec = lag_selected[(site, period)]
            elif mode in ("lag_fixed10", "lag_fixed10+trim_first10"):
                lag_sec = FIXED_LAG_10MIN_SEC
            else:
                lag_sec = 0.0
            lo_min, hi_min = _mode_window_minutes(mode, lag_sec)

            # --------------------------
            # OBS time series / profile
            # --------------------------
            obs_raw = obs_ts_all[(site, period)]
            # Time-series OBS remains mode-specific (unchanged).
            obs_mode = apply_mode_to_timeseries("OBS", obs_raw, mode, lag_sec)
            # Requested Paper-2 rule: EVERY profile mode uses the SAME full 1-h OBS profile.
            # Only model/CFD profiles follow the mode-specific [lo_min, hi_min] support.
            obs_prof = obs_profile_from_ts(site, obs_raw, 0.0, 60.0)

            # --------------------------
            # WRF time series / profile
            # --------------------------
            start_abs, end_abs = PERIOD_BOUNDS[(site, period)]
            start_mode = start_abs + pd.Timedelta(minutes=float(lo_min))
            end_mode = start_abs + pd.Timedelta(minutes=float(hi_min))

            wrf_profiles = {}
            wrf_ts = {}
            for display_case in ["WRF", "WRF+Nudging"]:
                grid = WRF_PROFILE_GRID
                p = mean_wrf_profile_window_v10(
                    ref_cfg, site, display_case, start_mode, end_mode, grid
                )
                if not p.empty:
                    wrf_profiles[display_case] = p

                # Read the full original hour, then apply the same mode support.
                d_raw = read_wrf_raw_window(
                    ref_cfg, site, display_case,
                    TIMESERIES_HEIGHTS[site], start_abs, end_abs
                )
                d_min = wrf_raw_to_minute_frame(
                    d_raw, display_case, TIMESERIES_HEIGHTS[site], start_abs
                )
                wrf_ts[display_case] = apply_mode_to_timeseries(
                    display_case, d_min, mode, lag_sec
                )

            # --------------------------
            # CFD time series / profile
            # --------------------------
            cfd_profiles = {}
            cfd_ts = {}
            for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
                cfg = CASE_CFG[(site, period, cfd_case)]
                p, root, used_ids, used_centers = mean_les_profile_v10(
                    cfg, mode, lag_sec
                )
                if not p.empty:
                    cfd_profiles[cfd_case] = p

                master_set_audit.append({
                    "Mode": mode, "Site": site, "Period": period, "Case": cfd_case,
                    "Lag_min": lag_sec/60.0 if mode in ("lag_diagnosed", "lag_fixed10", "lag_fixed10+trim_first10") else 0.0,
                    "Sets_root": root,
                    "Set_IDs_used": ";".join(used_ids),
                    "Nominal_centers_min": ";".join(f"{x:g}" for x in used_centers),
                    "N_sets_used": len(used_ids),
                    "Finite_TKE_points": int(np.isfinite(pd.to_numeric(p.get("TKE", pd.Series(dtype=float)), errors="coerce")).sum()) if not p.empty else 0,
                    "Finite_TI_points": int(np.isfinite(pd.to_numeric(p.get("TI", pd.Series(dtype=float)), errors="coerce")).sum()) if not p.empty else 0,
                })

                raw_native = cfd_ts_raw.get((site, period, cfd_case), pd.DataFrame())
                cfd_ts[cfd_case] = apply_mode_to_timeseries(
                    cfd_case, raw_native, mode, lag_sec
                )

            cases_prof = {}
            cases_prof.update(wrf_profiles)
            cases_prof.update(cfd_profiles)

            cases_ts = {}
            cases_ts.update(wrf_ts)
            cases_ts.update(cfd_ts)

            # --------------------------
            # Export exact plotted values
            # --------------------------
            q = obs_prof.copy()
            q.insert(0, "Source", "OBS"); q.insert(0, "Period", period)
            q.insert(0, "Site", site); q.insert(0, "Mode", mode)
            master_profile_exports.append(q)
            for label in MODEL_SERIES_ORDER:
                p = cases_prof.get(label, pd.DataFrame())
                if p.empty:
                    continue
                q = p.copy()
                q.insert(0, "Source", label); q.insert(0, "Period", period)
                q.insert(0, "Site", site); q.insert(0, "Mode", mode)
                master_profile_exports.append(q)

            q = obs_mode.copy()
            q.insert(0, "Source", "OBS"); q.insert(0, "Period", period)
            q.insert(0, "Site", site); q.insert(0, "Mode", mode)
            master_ts_exports.append(q)
            for label in MODEL_SERIES_ORDER:
                d = cases_ts.get(label, pd.DataFrame())
                if d.empty:
                    continue
                q = d.copy()
                q.insert(0, "Source", label); q.insert(0, "Period", period)
                q.insert(0, "Site", site); q.insert(0, "Mode", mode)
                master_ts_exports.append(q)

            # --------------------------
            # Profile metrics
            # --------------------------
            for label in MODEL_SERIES_ORDER:
                p = cases_prof.get(label, pd.DataFrame())
                if p.empty:
                    continue
                rows = profile_metrics_rows_v10(site, period, label, p, obs_prof, mode)
                mode_profile_metric_rows.extend(rows)
                master_profile_metrics.extend(rows)

            # --------------------------
            # Time-series metrics (WS/WD)
            # --------------------------
            for label in MODEL_SERIES_ORDER:
                d = cases_ts.get(label, pd.DataFrame())
                if d.empty:
                    continue
                rows = timeseries_error_rows_v10(
                    site, period, label, d, obs_mode, mode
                )
                mode_ts_metric_rows.extend(rows)
                master_ts_metrics.extend(rows)

            # --------------------------
            # Time-series figure
            # --------------------------
            safe = f"{site.replace(' ','')}_{period.replace(':','').replace('–','_')}"
            plot_timeseries_multilevel_v10(
                site, period, obs_mode, cases_ts,
                ts_dir / f"Fig_3_1_timeseries_{safe}_{mode}",
                mode, lag_sec
            )

            row_title = f"{site}, {period}"
            if mode == "lag_diagnosed":
                row_title += f"\ndiagnosed lag={lag_sec/60.0:.1f} min"
            elif mode == "lag_fixed10":
                row_title += "\nfixed lag=10.0 min"
            elif mode == "trim_first20":
                row_title += "\nfirst 20 min removed"
            elif mode == "trim_first10":
                row_title += "\nfirst 10 min removed"
            elif mode == "lag_fixed10+trim_first10":
                row_title += "\nfixed lag=10.0 min + first 10 min removed"
            blocks_250.append((row_title, obs_prof, cases_prof))
            blocks_1500.append((row_title, obs_prof, cases_prof))

            # Individual profile figures too, so the user can choose later.
            plot_profiles_v10(
                [(row_title, obs_prof, cases_prof)],
                f"Section 3.1 — {row_title} — {MODE_LABELS[mode]} (0–250 m)",
                prof_dir / f"Fig_3_1_profile_{safe}_{mode}_0_250m",
                250.0
            )
            plot_profiles_v10(
                [(row_title, obs_prof, cases_prof)],
                f"Section 3.1 — {row_title} — {MODE_LABELS[mode]} (0–1500 m)",
                prof_dir / f"Fig_3_1_profile_{safe}_{mode}_0_1500m",
                1500.0
            )

        # Combined 4-period profile figures.
        plot_profiles_v10(
            blocks_250,
            f"Section 3.1 — all four periods — {MODE_LABELS[mode]} (0–250 m)",
            prof_dir / f"Fig_3_1_profiles_ALL4_{mode}_0_250m",
            250.0
        )
        plot_profiles_v10(
            blocks_1500,
            f"Section 3.1 — all four periods — {MODE_LABELS[mode]} (0–1500 m)",
            prof_dir / f"Fig_3_1_profiles_ALL4_{mode}_0_1500m",
            1500.0
        )

        # Mode metrics CSV + 3x4 profile-metric figure.
        pm = pd.DataFrame(mode_profile_metric_rows)
        if not pm.empty:
            pm["SitePeriod"] = pm["Site"] + "\n" + pm["Period"]
            pm.to_csv(metric_dir / f"profile_error_metrics_{mode}.csv",
                      index=False, encoding="utf-8-sig")
            plot_metric_combined_v10(
                pm,
                f"Section 3.1 — profile error metrics — {MODE_LABELS[mode]}",
                metric_dir / f"Fig_3_1_profile_metrics_ALL4_{mode}_3x4"
            )

        tm = pd.DataFrame(mode_ts_metric_rows)
        tm.to_csv(metric_dir / f"timeseries_error_metrics_WS_WD_{mode}.csv",
                  index=False, encoding="utf-8-sig")
        if not tm.empty:
            plot_timeseries_metric_figures_v18(
                tm,
                f"Section 3.1 — time-series error metrics — {MODE_LABELS[mode]}",
                metric_dir,
                mode,
            )

    # ------------------------------------------------------------------
    # D. Master exports across all modes.
    # ------------------------------------------------------------------
    pd.DataFrame(master_profile_metrics).to_csv(
        outroot / "ALL_MODES_profile_error_metrics.csv",
        index=False, encoding="utf-8-sig"
    )
    pd.DataFrame(master_ts_metrics).to_csv(
        outroot / "ALL_MODES_timeseries_error_metrics_WS_WD.csv",
        index=False, encoding="utf-8-sig"
    )
    pd.DataFrame(master_set_audit).to_csv(
        outroot / "ALL_MODES_CFD_set_TKE_TI_audit.csv",
        index=False, encoding="utf-8-sig"
    )

    if master_profile_exports:
        pd.concat(master_profile_exports, ignore_index=True, sort=False).to_csv(
            outroot / "ALL_MODES_profiles_exact_values.csv",
            index=False, encoding="utf-8-sig"
        )
    if master_ts_exports:
        pd.concat(master_ts_exports, ignore_index=True, sort=False).to_csv(
            outroot / "ALL_MODES_timeseries_exact_values.csv",
            index=False, encoding="utf-8-sig"
        )

    (outroot / "TKE_SCOPE_AND_DEFINITION.txt").write_text(
        "TKE is included in all PROFILE plots, exports and MAE/RMSE/r statistics.\n"
        "MODE_ALIGNED: TKE is paired with the selected TI group (3D or anisotropy-projected horizontal).\n"
        "LEGACY_MATLAB_ORIGINAL: one MATLAB-legacy TKE/TI definition only.\n"
        "Main native time-series plots remain WS/WD only because the validated CFD RADIR time-series reader does not provide Reynolds-stress TKE; no TKE time series is fabricated.\n",
        encoding="utf-8"
    )
    _v8_flush_read_audits()

    print("\nDONE.")
    print(f"Outputs: {outroot}")
    print("Lag times are diagnostic in this version. Inspect 00_lag_diagnosis before fixing them.")
    print("Profile figures now include WS / WD / TKE / TI.")
    print("WD axes use compass labels and a panel-centered branch convention to avoid 0/360 jumps.")


# Use the V10 main.
main = main_v10




# =============================================================================
# V11 OVERRIDES — CONSISTENT SOURCE COLORS + OBS PROFILE ERROR BARS
# =============================================================================
# Fixes:
# 1) Every source uses one fixed style in EVERY subplot.  In V10 matplotlib's
#    automatic color cycle restarted in each panel; because WRF TKE/TI are N/A,
#    WRF-CFD/WRF-Nudge-CFD were accidentally drawn blue/orange in those panels.
# 2) OBS profile error bars are restored.  They represent +/-1 temporal standard
#    deviation over the exact analysis window used by each mode.
#    WD uses circular standard deviation.
# 3) TKE/TI profile error bars are also shown as temporal variability of the
#    mode-specific OBS diagnostic values.  These are variability bars, not
#    instrument-accuracy uncertainty bounds.
# =============================================================================

P2_STYLE = {
    "WRF": dict(color="#1f77b4", linestyle="-", linewidth=1.8),
    "WRF+Nudging": dict(color="#ff7f0e", linestyle="-", linewidth=1.8),
    "WRF-CFD": dict(color="#2ca02c", linestyle="-", linewidth=1.9),
    "WRF-Nudge-CFD": dict(color="#d62728", linestyle="-", linewidth=1.9),
    "OBS": dict(color="#9467bd", linestyle="-", linewidth=1.8),
}
P2_OBS_ERR_KW = dict(ecolor="#9467bd", elinewidth=1.0, capsize=2.5, alpha=0.72)


def circular_std_deg_v11(values) -> float:
    a = np.asarray(values, float)
    a = a[np.isfinite(a)]
    if a.size < 2:
        return np.nan
    rad = np.deg2rad(a)
    c = np.mean(np.cos(rad))
    s = np.mean(np.sin(rad))
    R = float(np.hypot(c, s))
    R = min(max(R, 1e-12), 1.0)
    return float(np.rad2deg(np.sqrt(max(-2.0*np.log(R), 0.0))))



def obs_profile_from_ts_v11(site: str, d: pd.DataFrame, lo: float, hi: float) -> pd.DataFrame:
    """OBS mean profile + temporal variability bars on the exact mode support.

    Mile / Site 2 additionally retains TWO observation turbulence references:
      1) speed-STD method (the MATLAB TI_mag route):
           sigma_WS = std(WS(t))
           TI_speedSTD = sigma_WS / mean(WS)
           TKE_speedSTD_equiv = sigma_WS^2
         The TKE expression is the horizontal-equivalent value consistent with
         the current Paper-2 two-component definition, for which
           TI_h = sqrt(TKE_h) / mean(WS).

      2) component-STD method (the MATLAB TI_comp route, restricted to U/V to
         match the current CFD/WRF main comparison):
           TKE_componentSTD = 0.5*(sigma_u^2 + sigma_v^2)
           TI_componentSTD  = sqrt((sigma_u^2 + sigma_v^2) /
                                   (2*mean(WS)^2))

    Site 1 / Yushe behavior is unchanged.
    """
    q = _clip_minute(d, lo, hi)
    rows = []
    heights = SITE1_HEIGHTS if site == "Site 1" else SITE2_HEIGHTS

    for h in heights:
        g = q[np.isclose(pd.to_numeric(q["Height"], errors="coerce"), float(h))].copy()
        if g.empty:
            continue

        ws = pd.to_numeric(g["WS"], errors="coerce").to_numpy(float)
        wd = pd.to_numeric(g["WD"], errors="coerce").to_numpy(float)

        ws_m = float(np.nanmean(ws))
        wd_m = _circular_mean_deg(wd)
        ws_sd = float(np.nanstd(ws, ddof=0)) if np.isfinite(ws).sum() >= 2 else np.nan
        wd_sd = circular_std_deg_v11(wd)

        # Defaults: keep legacy/main columns available for every site.
        tke_speed_std = np.nan
        ti_speed_std = np.nan
        tke_component_std = np.nan
        ti_component_std = np.nan

        if site == "Site 2" and all(c in g.columns for c in ["Ux", "Uy", "Uz"]):
            ux = pd.to_numeric(g["Ux"], errors="coerce").to_numpy(float)
            uy = pd.to_numeric(g["Uy"], errors="coerce").to_numpy(float)
            uz = pd.to_numeric(g["Uz"], errors="coerce").to_numpy(float)

            su2, sv2, sw2 = np.nanvar(ux), np.nanvar(uy), np.nanvar(uz)

            # Current Paper-2 main comparison is HORIZONTAL (U/V), consistent
            # with CFD Reynolds-stress TKE_h and WRF U/V fluctuation TKE_h.
            tke_h = 0.5 * (su2 + sv2)
            ti_h = np.sqrt(max(su2 + sv2, 0.0) / max(2.0 * ws_m**2, 1e-12))
            tke_3d = 0.5 * (su2 + sv2 + sw2)
            ti_3d = np.sqrt(max(su2 + sv2 + sw2, 0.0) / max(3.0 * ws_m**2, 1e-12))

            # Two Mile OBS methods requested by the user.
            # A) scalar horizontal-speed standard deviation (MATLAB TI_mag route)
            ti_speed_std = (
                ws_sd / ws_m
                if np.isfinite(ws_sd) and np.isfinite(ws_m) and abs(ws_m) > 1e-12
                else np.nan
            )
            # Horizontal-equivalent TKE paired algebraically with TI_speedSTD:
            # TI_h = sqrt(TKE_h)/U  ->  TKE_h = (TI*U)^2 = sigma_WS^2.
            tke_speed_std = ws_sd**2 if np.isfinite(ws_sd) else np.nan

            # B) U/V component standard deviations (MATLAB component route,
            # using 2 components here to match CFD/WRF main comparison).
            tke_component_std = tke_h
            ti_component_std = ti_h
        else:
            # Site 1 / Yushe: unchanged legacy behavior.
            tke_h = float(np.nanmean(pd.to_numeric(g["TKE_h"], errors="coerce")))
            ti_h = float(np.nanmean(pd.to_numeric(g["TI_h"], errors="coerce")))
            tke_3d, ti_3d = np.nan, np.nan

        tke = tke_3d if TURBULENCE_MODE == "3d" else tke_h
        ti = ti_3d if TURBULENCE_MODE == "3d" else ti_h

        # Temporal variability of the already mode-specific TKE/TI diagnostic.
        tke_series = pd.to_numeric(g["TKE"], errors="coerce").to_numpy(float) if "TKE" in g else np.array([])
        ti_series = pd.to_numeric(g["TI"], errors="coerce").to_numpy(float) if "TI" in g else np.array([])
        tke_sd = float(np.nanstd(tke_series, ddof=0)) if np.isfinite(tke_series).sum() >= 2 else np.nan
        ti_sd = float(np.nanstd(ti_series, ddof=0)) if np.isfinite(ti_series).sum() >= 2 else np.nan

        rows.append({
            "z": float(h),
            "WS": ws_m, "WD": wd_m,
            # Preserve the existing main columns. For Mile these remain the
            # definition-consistent component-STD horizontal reference.
            "TKE": tke, "TI": ti,
            "TKE_h": tke_h, "TI_h": ti_h,
            "TKE_3D": tke_3d, "TI_3D": ti_3d,

            # Mile-only dual OBS turbulence references.
            "TKE_OBS_speedSTD": tke_speed_std,
            "TI_OBS_speedSTD": ti_speed_std,
            "TKE_OBS_componentSTD": tke_component_std,
            "TI_OBS_componentSTD": ti_component_std,

            "WS_STD_PROFILE": ws_sd,
            "WD_STD_PROFILE": wd_sd,
            "TKE_STD_PROFILE": tke_sd,
            "TI_STD_PROFILE": ti_sd,
        })

    return pd.DataFrame(rows)

def _obs_profile_errorbar(ax, oo: pd.DataFrame, var: str, center_deg=None):
    if oo is None or oo.empty or var not in oo.columns:
        return
    y = pd.to_numeric(oo["z"], errors="coerce").to_numpy(float)

    if var == "WD":
        x_raw = pd.to_numeric(oo["WD"], errors="coerce").to_numpy(float)
        x = _wd_relative(x_raw, center_deg)
        err_col = "WD_STD_PROFILE"
    else:
        x = pd.to_numeric(oo[var], errors="coerce").to_numpy(float)
        err_col = {
            "WS": "WS_STD_PROFILE",
            "TKE": "TKE_STD_PROFILE",
            "TI": "TI_STD_PROFILE",
        }.get(var)

    xerr = None
    if err_col is not None and err_col in oo.columns:
        e = pd.to_numeric(oo[err_col], errors="coerce").to_numpy(float)
        if np.isfinite(e).any():
            xerr = e

    ok = np.isfinite(x) & np.isfinite(y)
    if not ok.any():
        return

    if xerr is not None:
        xe = np.asarray(xerr, float)
        xe = np.where(np.isfinite(xe), xe, 0.0)
        ax.errorbar(
            x[ok], y[ok], xerr=xe[ok],
            fmt="o-", markersize=5.0,
            color=P2_STYLE["OBS"]["color"],
            linewidth=P2_STYLE["OBS"]["linewidth"],
            label="OBS ±1 std",
            zorder=7,
            **P2_OBS_ERR_KW
        )
    else:
        ax.plot(
            x[ok], y[ok], marker="o", markersize=5.0,
            label="OBS",
            zorder=7,
            **P2_STYLE["OBS"]
        )


def plot_timeseries_multilevel_v11(site: str, period: str, obs: pd.DataFrame,
                                   cases: Dict[str, pd.DataFrame], out: Path,
                                   mode: str, lag_sec: float):
    heights = TIMESERIES_HEIGHTS[site]
    fig, axes = plt.subplots(
        len(heights), 2,
        figsize=(12.4, 2.75*len(heights)),
        squeeze=False, sharex=True
    )

    for i, h in enumerate(heights):
        # WS
        ax = axes[i, 0]
        oo = obs[np.isclose(obs["Height"], h)].sort_values("Minute").copy()
        ax.plot(
            oo["Minute"], oo["WS"],
            label="OBS", zorder=5,
            color=P2_STYLE["OBS"]["color"],
            linewidth=P2_STYLE["OBS"]["linewidth"]
        )
        if "WS_STD" in oo.columns:
            x = pd.to_numeric(oo["Minute"], errors="coerce").to_numpy(float)
            y = pd.to_numeric(oo["WS"], errors="coerce").to_numpy(float)
            s = pd.to_numeric(oo["WS_STD"], errors="coerce").to_numpy(float)
            good = np.isfinite(x) & np.isfinite(y) & np.isfinite(s)
            if good.any():
                ax.fill_between(
                    x[good], y[good]-s[good], y[good]+s[good],
                    color=P2_STYLE["OBS"]["color"], alpha=0.15, linewidth=0,
                    label="OBS ±1 std" if i == 0 else None, zorder=1
                )

        for label in MODEL_SERIES_ORDER:
            d = cases.get(label, pd.DataFrame())
            if d.empty:
                continue
            qq = d[np.isclose(d["Height"], h)].sort_values("Minute")
            if qq.empty:
                continue
            marker = "o" if len(qq) <= 20 else None
            st = P2_STYLE[label]
            ax.plot(
                qq["Minute"], qq["WS"],
                marker=marker, markersize=3.4,
                color=st["color"], linestyle=st["linestyle"],
                linewidth=st["linewidth"], label=label
            )
        ax.set_ylabel(f"{h:.0f} m\nWind speed (m s$^{{-1}}$)")
        ax.grid(True, alpha=0.24)
        _format_local_time_ticks_mode(ax, site, period, mode, lag_sec)

        # WD
        ax = axes[i, 1]
        wd_vals = _collect_wd_for_panel(obs, cases, height=float(h))
        center = _wd_center_from_values(wd_vals)

        owd = _wd_relative(pd.to_numeric(oo["WD"], errors="coerce"), center)
        ax.plot(
            oo["Minute"], owd,
            label="OBS", zorder=5,
            color=P2_STYLE["OBS"]["color"],
            linewidth=P2_STYLE["OBS"]["linewidth"]
        )
        if "WD_STD" in oo.columns:
            x = pd.to_numeric(oo["Minute"], errors="coerce").to_numpy(float)
            s = pd.to_numeric(oo["WD_STD"], errors="coerce").to_numpy(float)
            good = np.isfinite(x) & np.isfinite(owd) & np.isfinite(s)
            if good.any():
                ax.fill_between(
                    x[good], owd[good]-s[good], owd[good]+s[good],
                    color=P2_STYLE["OBS"]["color"], alpha=0.15, linewidth=0,
                    zorder=1
                )

        for label in MODEL_SERIES_ORDER:
            d = cases.get(label, pd.DataFrame())
            if d.empty:
                continue
            qq = d[np.isclose(d["Height"], h)].sort_values("Minute")
            if qq.empty:
                continue
            y = _wd_relative(pd.to_numeric(qq["WD"], errors="coerce"), center)
            marker = "o" if len(qq) <= 20 else None
            st = P2_STYLE[label]
            ax.plot(
                qq["Minute"], y,
                marker=marker, markersize=3.4,
                color=st["color"], linestyle=st["linestyle"],
                linewidth=st["linewidth"], label=label
            )

        ax.set_ylabel(f"{h:.0f} m\nWind direction")
        ticks = np.arange(-180, 181, 45, dtype=float)
        labels = []
        for t in ticks:
            key = int((45 * round(((center+t) % 360.0)/45.0)) % 360)
            labels.append(_COMPASS[key])
        ax.set_yticks(ticks)
        ax.set_yticklabels(labels)
        ax.set_ylim(-180, 180)
        ax.grid(True, alpha=0.24)
        _format_local_time_ticks_mode(ax, site, period, mode, lag_sec)

        if i == 0:
            ax.legend(loc="best", fontsize=8.3)

    for ax in axes[-1, :]:
        ax.set_xlabel("Local time (UTC+8)")

    if mode == "lag_diagnosed":
        lag_txt = f"; diagnosed lag={lag_sec/60.0:.1f} min"
    elif mode == "lag_fixed10":
        lag_txt = "; fixed lag=10.0 min"
    elif mode == "lag_fixed10+trim_first10":
        lag_txt = "; fixed lag=10.0 min; first 10 min removed"
    else:
        lag_txt = ""
    fig.suptitle(f"Section 3.1 — {site}, {period} — {MODE_LABELS[mode]}{lag_txt}")
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    save_fig(fig, out)



def plot_profiles_v11(blocks, title: str, out: Path, zmax: float):
    """4-column profile figure with fixed styles and OBS +/-1 SD bars.

    Mile / Site 2 TKE and TI panels show BOTH requested OBS definitions:
      - OBS speed-STD
      - OBS component-STD
    Site 1 / Yushe plotting is unchanged.
    """
    nrow = len(blocks)
    fig_h = max(4.5, 3.0*nrow)
    fig, axes = plt.subplots(nrow, 4, figsize=(16.0, fig_h), squeeze=False)

    vars_ = [
        ("WS", "Wind speed (m s$^{-1}$)"),
        ("WD", "Wind direction"),
        ("TKE", "TKE (m$^2$ s$^{-2}$)"),
        ("TI", "Turbulence intensity, $TI_h$"),
    ]

    for i, (row_title, obs, cases) in enumerate(blocks):
        for j, (var, xlabel) in enumerate(vars_):
            ax = axes[i, j]

            if var == "WD":
                vals = _collect_wd_for_panel(obs, cases, zmax=zmax)
                center = _wd_center_from_values(vals)

                for label in MODEL_SERIES_ORDER:
                    p = cases.get(label, pd.DataFrame())
                    if p.empty or "WD" not in p.columns:
                        continue
                    m = p[(p["z"] >= 0) & (p["z"] <= zmax)]
                    y = pd.to_numeric(m["z"], errors="coerce").to_numpy(float)
                    x = _wd_relative(pd.to_numeric(m["WD"], errors="coerce"), center)
                    good = np.isfinite(x) & np.isfinite(y)
                    if good.any():
                        st = P2_STYLE[label]
                        ax.plot(
                            x[good], y[good], label=label,
                            color=st["color"], linestyle=st["linestyle"],
                            linewidth=st["linewidth"]
                        )

                oo = obs[(obs["z"] >= 0) & (obs["z"] <= zmax)].copy()
                _obs_profile_errorbar(ax, oo, "WD", center_deg=center)
                _setup_compass_axis(ax, center)

            else:
                for label in MODEL_SERIES_ORDER:
                    p = cases.get(label, pd.DataFrame())
                    if p.empty or var not in p.columns:
                        continue
                    m = p[(p["z"] >= 0) & (p["z"] <= zmax)]
                    xx = pd.to_numeric(m[var], errors="coerce").to_numpy(float)
                    yy = pd.to_numeric(m["z"], errors="coerce").to_numpy(float)
                    good = np.isfinite(xx) & np.isfinite(yy)
                    if good.any():
                        st = P2_STYLE[label]
                        ax.plot(
                            xx[good], yy[good], label=label,
                            color=st["color"], linestyle=st["linestyle"],
                            linewidth=st["linewidth"]
                        )

                oo = obs[(obs["z"] >= 0) & (obs["z"] <= zmax)].copy()

                # Mile dual OBS turbulence references. Presence of these finite
                # columns is the switch, so Yushe remains untouched.
                dual_cols = {
                    "TKE": ("TKE_OBS_speedSTD", "TKE_OBS_componentSTD"),
                    "TI": ("TI_OBS_speedSTD", "TI_OBS_componentSTD"),
                }
                speed_col, comp_col = dual_cols.get(var, (None, None))
                has_dual = (
                    speed_col is not None
                    and speed_col in oo.columns
                    and comp_col in oo.columns
                    and (
                        np.isfinite(pd.to_numeric(oo[speed_col], errors="coerce")).any()
                        or np.isfinite(pd.to_numeric(oo[comp_col], errors="coerce")).any()
                    )
                )

                if has_dual:
                    yy = pd.to_numeric(oo["z"], errors="coerce").to_numpy(float)
                    xs = pd.to_numeric(oo[speed_col], errors="coerce").to_numpy(float)
                    xc = pd.to_numeric(oo[comp_col], errors="coerce").to_numpy(float)

                    gs = np.isfinite(xs) & np.isfinite(yy)
                    gc = np.isfinite(xc) & np.isfinite(yy)

                    if gs.any():
                        ax.plot(
                            xs[gs], yy[gs],
                            color=P2_STYLE["OBS"]["color"],
                            linestyle="--", marker="o", markersize=4.8,
                            linewidth=1.7,
                            label=("OBS speed-STD equiv." if var == "TKE"
                                   else "OBS speed-STD")
                        )
                    if gc.any():
                        ax.plot(
                            xc[gc], yy[gc],
                            color=P2_STYLE["OBS"]["color"],
                            linestyle="-", marker="s", markersize=4.6,
                            linewidth=1.9,
                            label="OBS component-STD"
                        )
                else:
                    _obs_profile_errorbar(ax, oo, var)

                ax.set_xlabel(xlabel)

            ax.set_ylim(0, zmax)
            ax.grid(True, alpha=0.23)
            if j == 0:
                ax.set_ylabel(f"{row_title}\nHeight AGL (m)")

            # Existing general legend plus explicit legends on the Mile TKE/TI
            # panels so the two OBS references are never ambiguous.
            if i == 0 and j == 0:
                ax.legend(loc="best", fontsize=8.3)
            if i == 0 and var in ("TKE", "TI"):
                handles, labels = ax.get_legend_handles_labels()
                if handles:
                    ax.legend(loc="best", fontsize=7.6)

    fig.suptitle(title)
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    save_fig(fig, out)

# =============================================================================
# V18.1 FIX — initialize V13 audit containers
# =============================================================================
# The supplied V17 referenced these two audit lists but never created them.
# They must exist before main_v13() calls .clear() and before the readers append.
OBS_COVERAGE_AUDIT_V13 = []
WRF_TURB_AUDIT_V13 = []


def _v13_clean_num(a):
    x = pd.to_numeric(a, errors="coerce").astype(float)
    x = x.replace([-99999, -9999, -999, 999, 9999, 99999], np.nan)
    return x


def _v13_clock_seconds(hh, mm, ss):
    hh = _v13_clean_num(hh)
    mm = _v13_clean_num(mm)
    ss = _v13_clean_num(ss)
    valid = hh.between(0, 23) & mm.between(0, 59) & ss.between(0, 59)
    sod = hh * 3600.0 + mm * 60.0 + ss
    return sod.where(valid)


def read_site1_obs_timeseries_v13(period: str, heights: np.ndarray) -> pd.DataFrame:
    """Read Site-1 OBS by the actual DZ/EA/EB clock; include end point for plotting."""
    f = resolve_path(SITE1_OBS_CANDIDATES, kind="Site-1 observation workbook")

    # Need EB for the actual clock, therefore read through EB rather than stopping at DT.
    raw = pd.read_excel(
        f, sheet_name=SITE1_OBS_SHEET, header=None, skiprows=1,
        nrows=144, usecols="H:EB", engine="openpyxl"
    )
    base = _excel_col_to_num("H")

    def c(letter: str) -> pd.Series:
        j = _excel_col_to_num(letter) - base
        return _v13_clean_num(raw.iloc[:, j])

    speed_cols = ["H","R","AB","AL","AV","BF","BP","BZ","CJ","CT","DD","DN"]
    hstd_cols  = ["I","S","AC","AM","AW","BG","BQ","CA","CK","CU","DE","DO"]
    dir_cols   = ["L","V","AF","AP","AZ","BJ","BT","CD","CN","CX","DH","DR"]
    # These are vertical-velocity SD columns in the original Yushe workbook.
    wstd_cols  = ["N","X","AH","AR","BB","BL","BV","CF","CP","CZ","DJ","DT"]

    ws = np.column_stack([c(x).to_numpy(float) for x in speed_cols])
    hs = np.column_stack([c(x).to_numpy(float) for x in hstd_cols])
    wd = np.column_stack([c(x).to_numpy(float) for x in dir_cols])
    wsd = np.column_stack([c(x).to_numpy(float) for x in wstd_cols])

    sod = _v13_clock_seconds(c("DZ"), c("EA"), c("EB")).to_numpy(float)

    if str(period).startswith("10"):
        start_sec, end_sec = 10*3600.0, 11*3600.0
    elif str(period).startswith("15"):
        start_sec, end_sec = 15*3600.0, 16*3600.0
    else:
        raise ValueError("Unsupported Site-1 time-series period.")

    # Include the exact right-edge sample for plotting.  Statistics later remain [lo, hi).
    sel = np.flatnonzero(
        np.isfinite(sod) & (sod >= start_sec - 1e-6) & (sod <= end_sec + 1e-6)
    )

    # FINAL policy: actual clock is mandatory; never silently use legacy row numbers.
    if sel.size < 6:
        raise RuntimeError(
            f"Site 1 OBS actual DZ/EA/EB clock returned too few samples for {period}: "
            f"N={sel.size}. Refusing legacy-row fallback."
        )
    minute = (sod[sel] - start_sec) / 60.0
    selection_basis = "actual DZ/EA/EB clock (strict; no fallback)"

    rows = []
    for kk, ii in enumerate(sel):
        for h in np.asarray(heights, float):
            j = int(np.argmin(np.abs(SITE1_HEIGHTS - h)))
            ws0 = float(ws[ii, j]) if np.isfinite(ws[ii, j]) else np.nan
            wd0 = float(wd[ii, j] % 360.0) if np.isfinite(wd[ii, j]) else np.nan
            sh = float(hs[ii, j]) if np.isfinite(hs[ii, j]) else np.nan
            sw = float(wsd[ii, j]) if np.isfinite(wsd[ii, j]) else np.nan

            # Preserve the legacy Site-1 uncertainty/TKE support already used in the workflow.
            var2 = (sh**2 if np.isfinite(sh) else np.nan) + (sw**2 if np.isfinite(sw) else np.nan)
            tke = 0.5 * var2 if np.isfinite(var2) else np.nan
            ti = (np.sqrt(max(var2, 0.0) / max(2.0*ws0**2, 1e-12))
                  if np.isfinite(var2) and np.isfinite(ws0) else np.nan)
            sigma = np.sqrt(max(var2, 0.0)) if np.isfinite(var2) else np.nan

            rows.append({
                "Minute": float(minute[kk]),
                "Height": float(SITE1_HEIGHTS[j]),
                "WS": ws0,
                "WS_STD": float(sh) if np.isfinite(sh) else np.nan,
                "WD": wd0,
                "WD_STD": (float(np.rad2deg(np.arctan2(sigma, max(abs(ws0), 1e-12))))
                           if np.isfinite(sigma) and np.isfinite(ws0) else np.nan),
                "TKE": tke, "TI": ti,
                "TKE_h": tke, "TI_h": ti,
                "TKE_3D": np.nan, "TI_3D": np.nan,
            })

    out = pd.DataFrame(rows).sort_values(["Height", "Minute"]).reset_index(drop=True)

    for h in np.asarray(heights, float):
        g = out[np.isclose(out["Height"], float(h))]
        OBS_COVERAGE_AUDIT_V13.append({
            "Site": "Site 1", "Period": period, "Height_m": float(h),
            "selection_basis": selection_basis,
            "N_rows": int(len(g)),
            "minute_min": float(g["Minute"].min()) if len(g) else np.nan,
            "minute_max": float(g["Minute"].max()) if len(g) else np.nan,
            "N_WS_finite": int(np.isfinite(pd.to_numeric(g["WS"], errors="coerce")).sum()),
            "N_WD_finite": int(np.isfinite(pd.to_numeric(g["WD"], errors="coerce")).sum()),
            "right_boundary_present": bool(np.any(np.isclose(pd.to_numeric(g["Minute"], errors="coerce"), 60.0, atol=1e-6))),
        })
    return out


def read_site2_obs_timeseries_v13(hour: int, heights: np.ndarray) -> pd.DataFrame:
    """Read Site-2 native OBS using actual DI/DJ/DK time; preserve real time gaps."""
    f = resolve_path(SITE2_OBS_CANDIDATES, kind="Site-2 observation workbook")
    q0 = _excel_col_to_num("Q") - 1
    needed_abs = []
    for j in range(12):
        b = q0 + 8*j
        needed_abs.extend([b+0, b+1, b+2, b+3, b+4])
    needed_abs += [
        _excel_col_to_num("DI")-1,
        _excel_col_to_num("DJ")-1,
        _excel_col_to_num("DK")-1,
    ]
    needed_abs = sorted(set(needed_abs))

    df = pd.read_excel(
        f, sheet_name=SITE2_OBS_SHEET, header=None, skiprows=12,
        nrows=86399, usecols=needed_abs, engine="openpyxl"
    )
    pos = {src: i for i, src in enumerate(needed_abs)}

    hh = df.iloc[:, pos[_excel_col_to_num("DI")-1]]
    mm = df.iloc[:, pos[_excel_col_to_num("DJ")-1]]
    ss = df.iloc[:, pos[_excel_col_to_num("DK")-1]]
    sod = _v13_clock_seconds(hh, mm, ss).to_numpy(float)

    start_sec = float(int(hour) * 3600)
    end_sec = start_sec + 3600.0
    sel = np.flatnonzero(
        np.isfinite(sod) & (sod >= start_sec - 1e-6) & (sod <= end_sec + 1e-6)
    )
    if sel.size < 3000:
        raise RuntimeError(
            f"Too few Site-2 observations from actual DI/DJ/DK clock for hour {hour}: N={sel.size}"
        )

    minute = (sod[sel] - start_sec) / 60.0
    rows = []

    for h in np.asarray(heights, float):
        j = int(np.argmin(np.abs(SITE2_HEIGHTS - h)))
        b = q0 + 8*j
        vals = []
        for off in range(5):
            col = _v13_clean_num(df.iloc[:, pos[b+off]]).to_numpy(float)
            vals.append(col[sel])
        ws, wd, ux, uy, uz = vals

        # Rolling variability stays a display diagnostic.  The actual timestamp
        # coordinate is preserved rather than compressed after missing rows.
        ws_std = pd.Series(ws).rolling(600, center=True, min_periods=60).std(ddof=0).to_numpy(float)

        wd_rad = np.deg2rad(wd)
        wd_unwrap = np.full_like(wd, np.nan, dtype=float)
        good_wd = np.isfinite(wd_rad)
        if good_wd.any():
            wd_unwrap[good_wd] = np.rad2deg(np.unwrap(wd_rad[good_wd]))
        wd_std = pd.Series(wd_unwrap).rolling(600, center=True, min_periods=60).std(ddof=0).to_numpy(float)

        su2 = pd.Series(ux).rolling(600, center=True, min_periods=60).var(ddof=0).to_numpy(float)
        sv2 = pd.Series(uy).rolling(600, center=True, min_periods=60).var(ddof=0).to_numpy(float)
        sw2 = pd.Series(uz).rolling(600, center=True, min_periods=60).var(ddof=0).to_numpy(float)

        tke_h = 0.5 * (su2 + sv2)
        ti_h = np.sqrt(np.maximum(su2 + sv2, 0.0) / np.maximum(2.0 * ws**2, 1e-12))
        tke_3d = 0.5 * (su2 + sv2 + sw2)
        ti_3d = np.sqrt(np.maximum(su2 + sv2 + sw2, 0.0) / np.maximum(3.0 * ws**2, 1e-12))
        main_tke = tke_3d if TURBULENCE_MODE == "3d" else tke_h
        main_ti = ti_3d if TURBULENCE_MODE == "3d" else ti_h

        for k in range(len(sel)):
            rows.append({
                "Minute": float(minute[k]),
                "Height": float(SITE2_HEIGHTS[j]),
                "WS": float(ws[k]) if np.isfinite(ws[k]) else np.nan,
                "WS_STD": float(ws_std[k]) if np.isfinite(ws_std[k]) else np.nan,
                "WD": float(wd[k] % 360.0) if np.isfinite(wd[k]) else np.nan,
                "WD_STD": float(wd_std[k]) if np.isfinite(wd_std[k]) else np.nan,
                "Ux": float(ux[k]) if np.isfinite(ux[k]) else np.nan,
                "Uy": float(uy[k]) if np.isfinite(uy[k]) else np.nan,
                "Uz": float(uz[k]) if np.isfinite(uz[k]) else np.nan,
                "TKE": float(main_tke[k]) if np.isfinite(main_tke[k]) else np.nan,
                "TI": float(main_ti[k]) if np.isfinite(main_ti[k]) else np.nan,
                "TKE_h": float(tke_h[k]) if np.isfinite(tke_h[k]) else np.nan,
                "TI_h": float(ti_h[k]) if np.isfinite(ti_h[k]) else np.nan,
                "TKE_3D": float(tke_3d[k]) if np.isfinite(tke_3d[k]) else np.nan,
                "TI_3D": float(ti_3d[k]) if np.isfinite(ti_3d[k]) else np.nan,
            })

    out = pd.DataFrame(rows).sort_values(["Height", "Minute"]).reset_index(drop=True)
    for h in np.asarray(heights, float):
        g = out[np.isclose(out["Height"], float(h))]
        OBS_COVERAGE_AUDIT_V13.append({
            "Site": "Site 2", "Period": f"{int(hour):02d}:00–{(int(hour)+1)%24:02d}:00",
            "Height_m": float(h),
            "selection_basis": "actual DI/DJ/DK clock",
            "N_rows": int(len(g)),
            "minute_min": float(g["Minute"].min()) if len(g) else np.nan,
            "minute_max": float(g["Minute"].max()) if len(g) else np.nan,
            "N_WS_finite": int(np.isfinite(pd.to_numeric(g["WS"], errors="coerce")).sum()),
            "N_WD_finite": int(np.isfinite(pd.to_numeric(g["WD"], errors="coerce")).sum()),
            "right_boundary_present": bool(np.any(np.isclose(pd.to_numeric(g["Minute"], errors="coerce"), 60.0, atol=1e-6))),
        })
    return out


# Activate clock-based readers.
read_site1_obs_timeseries = read_site1_obs_timeseries_v13
read_site1_obs_timeseries_v10 = read_site1_obs_timeseries_v13
read_site2_obs_timeseries = read_site2_obs_timeseries_v13
read_site2_obs_timeseries_v10 = read_site2_obs_timeseries_v13


# -----------------------------------------------------------------------------
# Keep end-boundary OBS point for plotting, but record the half-open support
# so metrics can still use [lo, hi).
# -----------------------------------------------------------------------------
def apply_mode_to_timeseries_v13(source: str, d: pd.DataFrame, mode: str,
                                 lag_sec: float) -> pd.DataFrame:
    if d is None or d.empty:
        return pd.DataFrame()
    q = d.copy()

    if mode in ("lag_diagnosed", "lag_fixed10", "lag_fixed10+trim_first10") and source in ("WRF-CFD", "WRF-Nudge-CFD"):
        q["Minute"] = pd.to_numeric(q["Minute"], errors="coerce") - float(lag_sec)/60.0

    lo, hi = _mode_window_minutes(mode, lag_sec)
    # OBS gets the exact right-edge point for display when it exists.
    q = _clip_minute(q, lo, hi, include_hi=(source == "OBS"))
    q.attrs["analysis_lo_min"] = float(lo)
    q.attrs["analysis_hi_min"] = float(hi)
    q.attrs["plot_includes_right_boundary"] = bool(source == "OBS")
    return q


apply_mode_to_timeseries = apply_mode_to_timeseries_v13


# =============================================================================
# V13 WRF NATIVE U/V/W + TKE/TI
# =============================================================================

def read_wrf_raw_uvw_window_v13(cfg_lookup, site: str, display_case: str,
                                heights: Sequence[float],
                                start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """Same validated Paper-1 clock/height mapping as U/V reader, now retaining W."""
    ref_case = WRF_DISPLAY_TO_REF[display_case]
    cfg = cfg_lookup[(site, ref_case)]
    prefix = "P2WRF" if display_case == "WRF" else "P2WRFN"

    frames = []
    errors = []
    for seg in cfg.segments:
        seg_start, seg_end = P1__segment_nominal_local_bounds(seg)
        if seg_end <= pd.Timestamp(start) or seg_start >= pd.Timestamp(end):
            continue
        try:
            base_dir = P1__segment_base_dir(cfg, seg)
            u_path = P1_resolve_wrf_file(base_dir, "UU")
            v_path = P1_resolve_wrf_file(base_dir, "VV")
            w_path = P1_resolve_wrf_file(base_dir, "WW")
            if not (u_path.exists() and v_path.exists() and w_path.exists()):
                raise FileNotFoundError(
                    f"Missing WRF U/V/W: {u_path}, {v_path}, {w_path}"
                )

            nu = P1__first_data_row_ncols(u_path)
            nv = P1__first_data_row_ncols(v_path)
            nw = P1__first_data_row_ncols(w_path)
            if not (nu == nv == nw):
                raise ValueError(f"WRF U/V/W column mismatch: U={nu}, V={nv}, W={nw}")

            n_levels = nu - 1
            z_agl, z_source = P1_read_agl_heights(base_dir, n_levels)
            selected_levels, interp_plan = P1_build_vertical_interpolation_plan(
                z_agl, heights
            )

            t_all = P1__load_time_column(u_path)
            row0 = int(seg.row_start_1based) - 1
            row1 = int(seg.row_end_1based)
            if row0 < 0 or row1 <= row0 or row1 > len(t_all):
                raise ValueError(
                    f"Invalid WRF row window {seg.row_start_1based}:{seg.row_end_1based}"
                )

            t_sel = np.asarray(t_all[row0:row1], dtype=float)
            local_hour = (
                t_sel - float(seg.matlab_time_shift_h) + float(seg.matlab_time_add_h)
            )
            time_all = pd.DatetimeIndex(
                seg.local_day + pd.to_timedelta(local_hour, unit="h"), name="time"
            ).round("100ms")

            mask = (time_all >= pd.Timestamp(start)) & (time_all < pd.Timestamp(end))
            pos = np.flatnonzero(mask)
            if pos.size == 0:
                continue

            p0, p1 = int(pos[0]), int(pos[-1]) + 1
            n_rows = p1 - p0
            keep = mask[p0:p1]

            us = P1__load_selected_profile_columns(
                u_path, row0+p0, n_rows, selected_levels
            )
            vs = P1__load_selected_profile_columns(
                v_path, row0+p0, n_rows, selected_levels
            )
            ws3 = P1__load_selected_profile_columns(
                w_path, row0+p0, n_rows, selected_levels
            )

            ut = P1__interpolate_selected_levels(
                us, selected_levels, interp_plan, heights
            )[keep]
            vt = P1__interpolate_selected_levels(
                vs, selected_levels, interp_plan, heights
            )[keep]
            wt = P1__interpolate_selected_levels(
                ws3, selected_levels, interp_plan, heights
            )[keep]
            tt = time_all[p0:p1][keep]

            frame = pd.DataFrame(index=tt)
            for j, h in enumerate(np.asarray(heights, float)):
                frame[f"{prefix}_U_{h:g}"] = ut[:, j]
                frame[f"{prefix}_V_{h:g}"] = vt[:, j]
                frame[f"{prefix}_W_{h:g}"] = wt[:, j]
            frame.attrs["base_dir"] = str(base_dir)
            frame.attrs["height_source"] = z_source
            frames.append(frame)

        except Exception as exc:
            errors.append(f"{seg.source_matlab}: {exc}")

    if not frames:
        if errors:
            raise RuntimeError(
                f"No usable WRF U/V/W for {site} {display_case}: " + " | ".join(errors)
            )
        return pd.DataFrame(index=pd.DatetimeIndex([], name="time"))

    out = pd.concat(frames).sort_index()
    out = out[~out.index.duplicated(keep="first")]
    return out


def _v13_direct_tke_candidates(site: str, period: str, display_case: str, cfg_lookup):
    """Search only SAME-case WRF roots; never borrow TKE from another terrain/case."""
    ref_case = WRF_DISPLAY_TO_REF[display_case]
    cfg = cfg_lookup[(site, ref_case)]
    cands = []

    # Parent folders of the actual U/V case.
    roots = []
    for seg in cfg.segments:
        bd = P1__segment_base_dir(cfg, seg)
        roots.extend([Path(bd), Path(bd).parent, Path(bd).parent.parent])

    # Historical period-specific filenames used in the supplied Mile MATLAB scripts.
    if site == "Site 2":
        fn = "tke4.txt" if period.startswith("04") else "tke20.txt"
        for r in roots:
            cands.append(Path(r) / fn)
    else:
        # Site-1 historical workflows sometimes use NCL-exported TKE + matched AGL.
        # Search only around the same WRF case; do not use the old 2022-12-17 LES
        # directory unless it is actually the active case root.
        for r in roots:
            for fn in ["z_t001_tke.txt", "z_t001_tke", "tke10.txt", "tke15.txt"]:
                cands.append(Path(r) / fn)

    seen, out = set(), []
    for p in cands:
        s = str(p)
        if s not in seen:
            seen.add(s)
            out.append(p)
    return out


def _v13_read_direct_tke_diag(site: str, period: str, display_case: str,
                              cfg_lookup, target_z: np.ndarray):
    """Optional diagnostic only; returns interpolated same-case model TKE if found."""
    chosen = next((p for p in _v13_direct_tke_candidates(
        site, period, display_case, cfg_lookup
    ) if p.exists()), None)
    if chosen is None:
        return np.full(len(target_z), np.nan), ""

    try:
        kval = np.asarray(np.loadtxt(chosen), float).reshape(-1)

        ref_case = WRF_DISPLAY_TO_REF[display_case]
        cfg = cfg_lookup[(site, ref_case)]
        # Use the first overlapping/available base directory to obtain AGL levels.
        zsrc = None
        for seg in cfg.segments:
            bd = P1__segment_base_dir(cfg, seg)
            try:
                u_path = P1_resolve_wrf_file(bd, "UU")
                if not u_path.exists():
                    continue
                nlev = P1__first_data_row_ncols(u_path) - 1
                zsrc, _ = P1_read_agl_heights(bd, nlev)
                break
            except Exception:
                continue
        if zsrc is None:
            return np.full(len(target_z), np.nan), str(chosen)

        n = min(len(kval), len(zsrc))
        kval = kval[:n]
        zsrc = np.asarray(zsrc[:n], float)
        order = np.argsort(zsrc)
        out = np.interp(target_z, zsrc[order], kval[order], left=np.nan, right=np.nan)
        return out, str(chosen)
    except Exception as exc:
        warnings.warn(f"Could not read diagnostic WRF TKE file {chosen}: {exc}")
        return np.full(len(target_z), np.nan), str(chosen)


def mean_wrf_profile_window_v13(cfg_lookup, site: str, display_case: str,
                                start: pd.Timestamp, end: pd.Timestamp,
                                heights: Sequence[float]) -> pd.DataFrame:
    """WRF mean profile + definition-consistent TKE_h/TI_h from native U/V/W."""
    z = np.asarray(heights, float)
    d = read_wrf_raw_uvw_window_v13(
        cfg_lookup, site, display_case, z, start, end
    )
    if d.empty:
        return pd.DataFrame()

    prefix = "P2WRF" if display_case == "WRF" else "P2WRFN"
    rows = []

    for h in z:
        tag = f"{float(h):g}"
        cu, cv, cw = (
            f"{prefix}_U_{tag}",
            f"{prefix}_V_{tag}",
            f"{prefix}_W_{tag}",
        )
        if not all(c in d.columns for c in [cu, cv, cw]):
            continue

        u = pd.to_numeric(d[cu], errors="coerce").to_numpy(float)
        v = pd.to_numeric(d[cv], errors="coerce").to_numpy(float)
        w = pd.to_numeric(d[cw], errors="coerce").to_numpy(float)
        good = np.isfinite(u) & np.isfinite(v) & np.isfinite(w)
        if good.sum() < 3:
            continue
        u, v, w = u[good], v[good], w[good]

        speed = np.hypot(u, v)
        ws_mean = float(np.nanmean(speed))
        um, vm = float(np.nanmean(u)), float(np.nanmean(v))
        wd_mean = float((270.0 - np.rad2deg(np.arctan2(vm, um))) % 360.0)

        su2 = float(np.nanvar(u, ddof=0))
        sv2 = float(np.nanvar(v, ddof=0))
        sw2 = float(np.nanvar(w, ddof=0))

        tke_h = 0.5 * (su2 + sv2)
        ti_h = float(np.sqrt(max(su2 + sv2, 0.0) / max(2.0*ws_mean**2, 1e-12)))
        tke_3d = 0.5 * (su2 + sv2 + sw2)
        ti_3d = float(np.sqrt(max(su2 + sv2 + sw2, 0.0) / max(3.0*ws_mean**2, 1e-12)))

        main_tke = tke_3d if TURBULENCE_MODE == "3d" else tke_h
        main_ti = ti_3d if TURBULENCE_MODE == "3d" else ti_h

        rows.append({
            "z": float(h),
            "WS": ws_mean,
            "WD": wd_mean,
            "TKE": main_tke,
            "TI": main_ti,
            "TKE_h": tke_h,
            "TI_h": ti_h,
            "TKE_3D": tke_3d,
            "TI_3D": ti_3d,
            "N_turb_samples": int(good.sum()),
        })

    out = pd.DataFrame(rows)
    if out.empty:
        return out

    period = None
    for (s, p), (p0, p1) in PERIOD_BOUNDS.items():
        if s == site and pd.Timestamp(start) >= p0 and pd.Timestamp(end) <= p1:
            period = p
            break
    if period is None:
        period = f"{pd.Timestamp(start).strftime('%H:%M')}–{pd.Timestamp(end).strftime('%H:%M')}"

    direct, direct_path = _v13_read_direct_tke_diag(
        site, period, display_case, cfg_lookup, out["z"].to_numpy(float)
    )
    out["TKE_model_file"] = direct

    WRF_TURB_AUDIT_V13.append({
        "Site": site,
        "Period": period,
        "Case": display_case,
        "Window_start": str(pd.Timestamp(start)),
        "Window_end": str(pd.Timestamp(end)),
        "N_time_samples_min": int(out["N_turb_samples"].min()) if len(out) else 0,
        "Main_TKE_definition": "3D UVW fluctuation" if TURBULENCE_MODE == "3d" else "horizontal UV fluctuation",
        "Main_TI_definition": "3D component RMS/mean WS" if TURBULENCE_MODE == "3d" else "horizontal component RMS/mean WS",
        "Direct_model_TKE_file": direct_path,
        "Direct_model_TKE_found": bool(direct_path and np.isfinite(direct).any()),
        "Note": "Direct model TKE is diagnostic/export only; main plotted TKE stays definition-consistent with CFD/OBS."
    })
    return out


# Activate WRF turbulence profile reader.
mean_wrf_profile_window_v10 = mean_wrf_profile_window_v13


# -----------------------------------------------------------------------------
# Time-series metrics: remove the plotting-only right boundary before scoring.
# -----------------------------------------------------------------------------
_timeseries_error_rows_v10_pre_v13 = timeseries_error_rows_v10

def timeseries_error_rows_v13(site: str, period: str, source: str,
                              model: pd.DataFrame, obs: pd.DataFrame,
                              mode: str) -> List[Dict[str, object]]:
    if obs is None or obs.empty:
        return []
    hi = obs.attrs.get("analysis_hi_min", None)
    if hi is not None:
        oo = obs[pd.to_numeric(obs["Minute"], errors="coerce") < float(hi) - 1e-9].copy()
    else:
        oo = obs.copy()

    mm = model.copy() if model is not None else pd.DataFrame()
    if hi is not None and not mm.empty:
        mm = mm[pd.to_numeric(mm["Minute"], errors="coerce") < float(hi) - 1e-9].copy()

    return _timeseries_error_rows_v10_pre_v13(site, period, source, mm, oo, mode)


timeseries_error_rows_v10 = timeseries_error_rows_v13


# =============================================================================
# V13 MAIN WRAPPER — SAVE NEW AUDITS
# =============================================================================

_main_v12_core = main_v10

def main_v13():
    OBS_COVERAGE_AUDIT_V13.clear()
    WRF_TURB_AUDIT_V13.clear()

    _main_v12_core()

    outroot = Path(__file__).resolve().parent / "paper2_3_1_outputs_v18_1_profile_errorbars_tsmetrics"
    outroot.mkdir(parents=True, exist_ok=True)

    if OBS_COVERAGE_AUDIT_V13:
        pd.DataFrame(OBS_COVERAGE_AUDIT_V13).drop_duplicates().to_csv(
            outroot / "OBS_timeseries_clock_coverage_audit.csv",
            index=False, encoding="utf-8-sig"
        )

    if WRF_TURB_AUDIT_V13:
        pd.DataFrame(WRF_TURB_AUDIT_V13).drop_duplicates().to_csv(
            outroot / "WRF_TKE_TI_source_audit.csv",
            index=False, encoding="utf-8-sig"
        )

    print("\n[V13] WRF TKE/TI added from native U/V/W fluctuation diagnostics.")
    print("[V13] Historical same-case WRF TKE files are audited as TKE_model_file when found.")
    print("[V13] OBS time-series selection now follows actual instrument clock columns.")
    print("[V13] Exact right-edge OBS samples are shown in plots but excluded from profile/error statistics.")


main = main_v13



# =============================================================================
# V14 OVERRIDES — ONLY CONFIRMED SOURCE-MAPPING CHANGES
# =============================================================================
#
# This version intentionally makes only the source changes that have now been
# explicitly confirmed:
#
#   SITE 2 / MILE
#   ----------------
#   WRF             -> mile2_USGS_1km_without_nudging
#   WRF+Nudging     -> mile2_SRTM_200m_with_nudging
#   CFD roots       -> unchanged from v13
#
#   SITE 1 / YUSHE
#   ----------------
#   WRF/WRF+Nudging U/V/W reading -> left exactly as v13 for now.
#   CFD roots / RADIR / sets       -> left exactly as v13.
#   WRF TKE is read, when available, from tke.txt in the corresponding
#   CFD-case root, as explicitly confirmed by the user.
#
# Important:
# - WRF TI is still calculated from the actual WRF U/V/W fluctuations over
#   the selected analysis window, because tke.txt contains TKE but not TI.
# - For WRF TKE, a confirmed native tke*.txt file is preferred for plotting.
#   If that file is not found, the code falls back to the v13 U/V/W-derived
#   TKE so the script can still run, and the audit records the fallback.
# - No Yushe CFD path/set/time-series logic is changed in this version.
# =============================================================================

V14_USE_NATIVE_WRF_TKE_FILE = True


def v14_wrf_ref_case(site: str, display_case: str) -> str:
    """Paper-2 source mapping, site-specific."""
    if display_case == "WRF":
        return "WRF"

    if display_case != "WRF+Nudging":
        raise KeyError(display_case)

    # User-confirmed Paper-2 Mile nudged mesoscale forcing:
    # SRTM 200 m + nudging.
    if site == "Site 2":
        return "SRTM-WRF-DA"

    # Site 1 is deliberately left as the v13 mapping until re-confirmed.
    return "WRF-DA"


# -----------------------------------------------------------------------------
# WRF U/V/W readers: only Mile WRF+Nudging mapping changes.
# -----------------------------------------------------------------------------

def read_wrf_raw_window_v14(cfg_lookup, site: str, display_case: str,
                            heights: Sequence[float],
                            start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    ref_case = v14_wrf_ref_case(site, display_case)
    cfg = cfg_lookup[(site, ref_case)]
    prefix = "P2WRF" if display_case == "WRF" else "P2WRFN"
    d = P1_read_raw_case(
        cfg,
        list(map(float, heights)),
        start_local=start,
        end_local=end,
        output_prefix=prefix,
    )
    d.attrs["paper2_prefix"] = prefix
    d.attrs["display_case"] = display_case
    d.attrs["paper2_ref_case"] = ref_case
    d.attrs["paper2_case_root"] = str(cfg.base_dir)
    return d


read_wrf_raw_window = read_wrf_raw_window_v14


def read_wrf_raw_uvw_window_v14(cfg_lookup, site: str, display_case: str,
                                heights: Sequence[float],
                                start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """Validated WRF clock/height mapping, now with site-specific Paper-2 case mapping."""
    ref_case = v14_wrf_ref_case(site, display_case)
    cfg = cfg_lookup[(site, ref_case)]
    prefix = "P2WRF" if display_case == "WRF" else "P2WRFN"

    frames = []
    errors = []

    for seg in cfg.segments:
        seg_start, seg_end = P1__segment_nominal_local_bounds(seg)
        if seg_end <= pd.Timestamp(start) or seg_start >= pd.Timestamp(end):
            continue

        try:
            base_dir = P1__segment_base_dir(cfg, seg)

            u_path = P1_resolve_wrf_file(base_dir, "UU")
            v_path = P1_resolve_wrf_file(base_dir, "VV")
            w_path = P1_resolve_wrf_file(base_dir, "WW")

            if not (u_path.exists() and v_path.exists() and w_path.exists()):
                raise FileNotFoundError(
                    f"Missing WRF U/V/W: {u_path}, {v_path}, {w_path}"
                )

            nu = P1__first_data_row_ncols(u_path)
            nv = P1__first_data_row_ncols(v_path)
            nw = P1__first_data_row_ncols(w_path)
            if not (nu == nv == nw):
                raise ValueError(
                    f"WRF U/V/W column mismatch: U={nu}, V={nv}, W={nw}"
                )

            n_levels = nu - 1
            z_agl, z_source = P1_read_agl_heights(base_dir, n_levels)
            selected_levels, interp_plan = P1_build_vertical_interpolation_plan(
                z_agl, heights
            )

            t_all = P1__load_time_column(u_path)
            row0 = int(seg.row_start_1based) - 1
            row1 = int(seg.row_end_1based)
            if row0 < 0 or row1 <= row0 or row1 > len(t_all):
                raise ValueError(
                    f"Invalid WRF row window {seg.row_start_1based}:{seg.row_end_1based}"
                )

            t_sel = np.asarray(t_all[row0:row1], dtype=float)
            local_hour = (
                t_sel
                - float(seg.matlab_time_shift_h)
                + float(seg.matlab_time_add_h)
            )
            time_all = pd.DatetimeIndex(
                seg.local_day + pd.to_timedelta(local_hour, unit="h"),
                name="time",
            ).round("100ms")

            mask = (
                (time_all >= pd.Timestamp(start))
                & (time_all < pd.Timestamp(end))
            )
            pos = np.flatnonzero(mask)
            if pos.size == 0:
                continue

            p0, p1 = int(pos[0]), int(pos[-1]) + 1
            n_rows = p1 - p0
            keep = mask[p0:p1]

            us = P1__load_selected_profile_columns(
                u_path, row0 + p0, n_rows, selected_levels
            )
            vs = P1__load_selected_profile_columns(
                v_path, row0 + p0, n_rows, selected_levels
            )
            ws3 = P1__load_selected_profile_columns(
                w_path, row0 + p0, n_rows, selected_levels
            )

            ut = P1__interpolate_selected_levels(
                us, selected_levels, interp_plan, heights
            )[keep]
            vt = P1__interpolate_selected_levels(
                vs, selected_levels, interp_plan, heights
            )[keep]
            wt = P1__interpolate_selected_levels(
                ws3, selected_levels, interp_plan, heights
            )[keep]
            tt = time_all[p0:p1][keep]

            frame = pd.DataFrame(index=tt)
            for j, h in enumerate(np.asarray(heights, float)):
                tag = f"{float(h):g}"
                frame[f"{prefix}_U_{tag}"] = ut[:, j]
                frame[f"{prefix}_V_{tag}"] = vt[:, j]
                frame[f"{prefix}_W_{tag}"] = wt[:, j]

            frame.attrs["base_dir"] = str(base_dir)
            frame.attrs["height_source"] = z_source
            frame.attrs["paper2_ref_case"] = ref_case
            frames.append(frame)

        except Exception as exc:
            errors.append(f"{seg.source_matlab}: {exc}")

    if not frames:
        if errors:
            raise RuntimeError(
                f"No usable WRF U/V/W for {site} {display_case}: "
                + " | ".join(errors)
            )
        return pd.DataFrame(index=pd.DatetimeIndex([], name="time"))

    out = pd.concat(frames).sort_index()
    out = out[~out.index.duplicated(keep="first")]
    out.attrs["paper2_ref_case"] = ref_case
    out.attrs["paper2_case_root"] = str(cfg.base_dir)
    return out


read_wrf_raw_uvw_window_v13 = read_wrf_raw_uvw_window_v14


# -----------------------------------------------------------------------------
# Native WRF TKE source paths.
# -----------------------------------------------------------------------------

V14_YUSHE_WRF_TKE = {
    ("Site 1", "10:00–11:00", "WRF"): [
        r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_09_without_nudging_k_les\tke.txt",
    ],
    ("Site 1", "10:00–11:00", "WRF+Nudging"): [
        r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_09_with_nudging_new_k_les\tke.txt",
    ],
    ("Site 1", "15:00–16:00", "WRF"): [
        r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_without_nudging_k_les\tke.txt",
    ],
    ("Site 1", "15:00–16:00", "WRF+Nudging"): [
        r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les\tke.txt",
    ],
}


FINAL_WRF_TKE_PATHS = {
    ("Site 1", "10:00–11:00", "WRF"):
        Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_09_without_nudging_k_les\tke.txt"),
    ("Site 1", "10:00–11:00", "WRF+Nudging"):
        Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data_new\last\tke2.txt"),
    ("Site 1", "15:00–16:00", "WRF"):
        Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_without_nudging_k_les\tke.txt"),
    ("Site 1", "15:00–16:00", "WRF+Nudging"):
        Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les\tke.txt"),
    ("Site 2", "04:00–05:00", "WRF"):
        Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\meso\mile2_USGS_1km_without_nudging\tke4.txt"),
    ("Site 2", "20:00–21:00", "WRF"):
        Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\meso\mile2_USGS_1km_without_nudging\tke20.txt"),
    ("Site 2", "04:00–05:00", "WRF+Nudging"):
        Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\meso\mile2_SRTM_200m_with_nudging\tke4.txt"),
    ("Site 2", "20:00–21:00", "WRF+Nudging"):
        Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\meso\mile2_SRTM_200m_with_nudging\tke20.txt"),
}


def _v14_direct_tke_candidates(site: str, period: str,
                               display_case: str, cfg_lookup):
    p = FINAL_WRF_TKE_PATHS.get((site, period, display_case))
    return [] if p is None else [p]


_v13_direct_tke_candidates = _v14_direct_tke_candidates


_v13_direct_tke_candidates = _v14_direct_tke_candidates


def _v14_read_direct_tke(site: str, period: str, display_case: str,
                         cfg_lookup, target_z: np.ndarray):
    """Read native WRF TKE profile and interpolate it to target_z.

    Height coordinate is taken from the exact WRF U/V/W case, matching the
    original MATLAB pattern data_tke(1:n-1) plotted against x = Z-HGT.
    """
    candidates = _v14_direct_tke_candidates(
        site, period, display_case, cfg_lookup
    )
    if len(candidates) != 1:
        raise KeyError(f"No unique locked WRF TKE path for {(site, period, display_case)}")
    chosen = Path(candidates[0])
    if not chosen.exists():
        raise FileNotFoundError(f"Locked WRF TKE file does not exist: {chosen}")

    try:
        kval = np.asarray(np.loadtxt(chosen), float).reshape(-1)

        ref_case = v14_wrf_ref_case(site, display_case)
        cfg = cfg_lookup[(site, ref_case)]

        zsrc = None
        zsrc_from = ""
        for seg in cfg.segments:
            bd = P1__segment_base_dir(cfg, seg)
            try:
                u_path = P1_resolve_wrf_file(bd, "UU")
                if not u_path.exists():
                    continue
                nlev = P1__first_data_row_ncols(u_path) - 1
                zsrc, zsrc_from = P1_read_agl_heights(bd, nlev)
                break
            except Exception:
                continue

        if zsrc is None:
            return np.full(len(target_z), np.nan), str(chosen), "TKE found, WRF height not found"

        n = min(len(kval), len(zsrc))
        kval = kval[:n]
        zsrc = np.asarray(zsrc[:n], float)

        ok = np.isfinite(zsrc) & np.isfinite(kval)
        if ok.sum() < 2:
            return np.full(len(target_z), np.nan), str(chosen), "too few finite TKE levels"

        order = np.argsort(zsrc[ok])
        zz = zsrc[ok][order]
        kk = kval[ok][order]

        out = np.interp(
            np.asarray(target_z, float),
            zz,
            kk,
            left=np.nan,
            right=np.nan,
        )
        return out, str(chosen), f"height={zsrc_from}"

    except Exception as exc:
        raise RuntimeError(
            f"Failed to read locked native WRF TKE file {chosen}: {exc}"
        ) from exc


def _v13_read_direct_tke_diag(site: str, period: str, display_case: str,
                              cfg_lookup, target_z: np.ndarray):
    out, path, _ = _v14_read_direct_tke(
        site, period, display_case, cfg_lookup, target_z
    )
    return out, path


# -----------------------------------------------------------------------------
# WRF profile: TKE prefers native tke*.txt; TI remains U/V/W-derived.
# -----------------------------------------------------------------------------

def mean_wrf_profile_window_v14(cfg_lookup, site: str, display_case: str,
                                start: pd.Timestamp, end: pd.Timestamp,
                                heights: Sequence[float]) -> pd.DataFrame:
    z = np.asarray(heights, float)

    d = read_wrf_raw_uvw_window_v14(
        cfg_lookup, site, display_case, z, start, end
    )
    if d.empty:
        return pd.DataFrame()

    prefix = "P2WRF" if display_case == "WRF" else "P2WRFN"
    rows = []

    for h in z:
        tag = f"{float(h):g}"
        cu = f"{prefix}_U_{tag}"
        cv = f"{prefix}_V_{tag}"
        cw = f"{prefix}_W_{tag}"

        if not all(c in d.columns for c in [cu, cv, cw]):
            continue

        u = pd.to_numeric(d[cu], errors="coerce").to_numpy(float)
        v = pd.to_numeric(d[cv], errors="coerce").to_numpy(float)
        w = pd.to_numeric(d[cw], errors="coerce").to_numpy(float)

        good = np.isfinite(u) & np.isfinite(v) & np.isfinite(w)
        if good.sum() < 3:
            continue

        u, v, w = u[good], v[good], w[good]
        speed = np.hypot(u, v)

        ws_mean = float(np.nanmean(speed))
        um = float(np.nanmean(u))
        vm = float(np.nanmean(v))
        wd_mean = float(
            (270.0 - np.rad2deg(np.arctan2(vm, um))) % 360.0
        )

        su2 = float(np.nanvar(u, ddof=0))
        sv2 = float(np.nanvar(v, ddof=0))
        sw2 = float(np.nanvar(w, ddof=0))

        # Fallback/diagnostic fluctuation TKE from WRF time variation.
        tke_h_uvw = 0.5 * (su2 + sv2)
        tke_3d_uvw = 0.5 * (su2 + sv2 + sw2)

        # TI remains time-window dependent and is therefore computed directly
        # from the actual WRF U/V/W samples for each analysis mode.
        ti_h = float(
            np.sqrt(
                max(su2 + sv2, 0.0)
                / max(2.0 * ws_mean**2, 1e-12)
            )
        )
        ti_3d = float(
            np.sqrt(
                max(su2 + sv2 + sw2, 0.0)
                / max(3.0 * ws_mean**2, 1e-12)
            )
        )

        rows.append({
            "z": float(h),
            "WS": ws_mean,
            "WD": wd_mean,
            "TKE": (
                tke_3d_uvw if TURBULENCE_MODE == "3d"
                else tke_h_uvw
            ),
            "TI": (
                ti_3d if TURBULENCE_MODE == "3d"
                else ti_h
            ),
            "TKE_h": tke_h_uvw,
            "TI_h": ti_h,
            "TKE_3D": tke_3d_uvw,
            "TI_3D": ti_3d,
            "N_turb_samples": int(good.sum()),
        })

    out = pd.DataFrame(rows)
    if out.empty:
        return out

    # Recover the selected canonical Paper-2 period.
    period = None
    for (s, p), (p0, p1) in PERIOD_BOUNDS.items():
        if (
            s == site
            and pd.Timestamp(start) >= p0
            and pd.Timestamp(end) <= p1
        ):
            period = p
            break

    if period is None:
        period = (
            f"{pd.Timestamp(start).strftime('%H:%M')}–"
            f"{pd.Timestamp(end).strftime('%H:%M')}"
        )

    native_tke, native_path, native_note = _v14_read_direct_tke(
        site,
        period,
        display_case,
        cfg_lookup,
        out["z"].to_numpy(float),
    )

    out["TKE_from_UVW_horizontal"] = out["TKE_h"].to_numpy(float)
    out["TKE_from_UVW_3D"] = out["TKE_3D"].to_numpy(float)
    out["TKE_native_file"] = native_tke
    out["TKE_native_file_path"] = native_path

    # Use native WRF TKE in the main profile when available, as requested.
    native_ok = np.isfinite(native_tke)
    if V14_USE_NATIVE_WRF_TKE_FILE and native_ok.any():
        main_tke = out["TKE"].to_numpy(float)
        main_tke[native_ok] = native_tke[native_ok]
        out["TKE"] = main_tke
        tke_source = "native WRF tke file"
    else:
        tke_source = (
            "fallback U/V/W fluctuation TKE"
            if V14_USE_NATIVE_WRF_TKE_FILE
            else "U/V/W fluctuation TKE by configuration"
        )

    ref_case = v14_wrf_ref_case(site, display_case)
    cfg = cfg_lookup[(site, ref_case)]

    WRF_TURB_AUDIT_V13.append({
        "Site": site,
        "Period": period,
        "Case": display_case,
        "Paper2_ref_case": ref_case,
        "WRF_case_root": str(cfg.base_dir),
        "Window_start": str(pd.Timestamp(start)),
        "Window_end": str(pd.Timestamp(end)),
        "N_time_samples_min": int(out["N_turb_samples"].min()),
        "Main_TKE_source": tke_source,
        "Native_TKE_file": native_path,
        "Native_TKE_found": bool(native_ok.any()),
        "Native_TKE_note": native_note,
        "Main_TI_source": "WRF U/V/W fluctuation over exact analysis window",
        "Turbulence_mode_for_TI": TURBULENCE_MODE,
    })

    return out


mean_wrf_profile_window_v10 = mean_wrf_profile_window_v14
mean_wrf_profile_window_v13 = mean_wrf_profile_window_v14


# =============================================================================
# V14 DATA-SOURCE CONFIGURATION AUDIT
# =============================================================================

def _v14_source_rows(cfg_lookup):
    rows = []

    for site, period in ALL_PROFILE_WINDOWS:
        for display_case in ["WRF", "WRF+Nudging"]:
            ref_case = v14_wrf_ref_case(site, display_case)
            cfg = cfg_lookup[(site, ref_case)]

            tke_candidates = _v14_direct_tke_candidates(
                site, period, display_case, cfg_lookup
            )

            rows.append({
                "Site": site,
                "Period": period,
                "Series": display_case,
                "Type": "WRF",
                "Reference_case_key": ref_case,
                "WRF_UVW_root": str(cfg.base_dir),
                "WRF_TKE_candidates": " ; ".join(map(str, tke_candidates)),
                "CFD_case_root": "",
                "CFD_profile_sets_root_1": "",
                "CFD_profile_sets_root_2": "",
            })

        for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
            nc = CFD_NATIVE_CFG[(site, period, cfd_case)]
            pc = CASE_CFG[(site, period, cfd_case)]

            rows.append({
                "Site": site,
                "Period": period,
                "Series": cfd_case,
                "Type": "CFD",
                "Reference_case_key": "",
                "WRF_UVW_root": "",
                "WRF_TKE_candidates": "",
                "CFD_case_root": " ; ".join(map(str, nc["roots"])),
                "CFD_profile_sets_root_1": str(pc["roots"][0]) if pc["roots"] else "",
                "CFD_profile_sets_root_2": str(pc["roots"][1]) if len(pc["roots"]) > 1 else "",
            })

    return rows


_main_v13_core = main_v13


def main_v14():
    cfg_lookup = p1_cfg_lookup()

    outroot = (
        Path(__file__).resolve().parent
        / "paper2_3_1_outputs_v18_1_profile_errorbars_tsmetrics"
    )
    outroot.mkdir(parents=True, exist_ok=True)

    source_df = pd.DataFrame(_v14_source_rows(cfg_lookup))
    source_df.to_csv(
        outroot / "DATA_SOURCE_CONFIGURATION_V14.csv",
        index=False,
        encoding="utf-8-sig",
    )

    print("=" * 96)
    print("V14 SOURCE MAPPING")
    print("Mile WRF+Nudging -> SRTM-WRF-DA / mile2_SRTM_200m_with_nudging")
    print("Yushe CFD paths are unchanged from v13.")
    print("Yushe WRF U/V/W paths are unchanged from v13.")
    print("Yushe WRF TKE -> corresponding CFD-case root/tke.txt.")
    print("=" * 96)

    for _, rr in source_df.iterrows():
        if rr["Type"] == "WRF":
            print(
                f"[{rr['Site']} {rr['Period']}] {rr['Series']}\n"
                f"  U/V/W root: {rr['WRF_UVW_root']}\n"
                f"  TKE candidates: {rr['WRF_TKE_candidates']}"
            )
        else:
            print(
                f"[{rr['Site']} {rr['Period']}] {rr['Series']}\n"
                f"  CFD root: {rr['CFD_case_root']}\n"
                f"  profile sets: {rr['CFD_profile_sets_root_1']}"
            )

    _main_v13_core()


main = main_v14




# =============================================================================
# V15 OVERRIDES — CORRECT YUSHE WRF U/V/W ONLY
# =============================================================================
#
# This version changes ONLY the Yushe WRF U/V/W (and their companion WRF
# vertical-coordinate Z/HGT files) according to the MATLAB scripts supplied
# by the user.
#
# NOT CHANGED here:
#   - all CFD roots / RADIR time-series / CFD sets
#   - all WRF TKE file paths and TKE-reading logic from V14
#   - OBS reading
#   - lag modes / trimming modes / plotting / metrics
#   - Mile mappings introduced in V14
#
# Yushe MATLAB-confirmed WRF sources:
#
# Site 1, 10:00–11:00, WRF:
#   C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_oldmap\27_9_3_1km\data_new\last1
#   rows_per_hour = 1620
#   10:00 BJT starts at Python row0 = 34*1620
#
# Site 1, 10:00–11:00, WRF+Nudging:
#   U/V/W/Z:
#   C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data_new\last
#   HGT:
#   C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data\
#       last_upper_air_10min_muti_layers_with_SRTM_200m\test\hgt.txt
#   rows_per_hour = 7500
#   10:00 BJT starts at Python row0 = 33*7500
#
# Site 1, 15:00–16:00, WRF:
#   C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_oldmap\27_9_3_1km\test
#   rows_per_hour = 1620
#   MATLAB time_start = 39*1620 (1-based), converted to Python row0 = ... - 1
#
# Site 1, 15:00–16:00, WRF+Nudging:
#   C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data\
#       last_upper_air_10min_muti_layers_with_SRTM_200m\test
#   rows_per_hour = 7500
#   MATLAB time_start = 38*7500 (1-based), converted to Python row0 = ... - 1
# =============================================================================

# Preserve V14 readers for Mile.
_V15_PREV_READ_WRF_RAW_WINDOW = read_wrf_raw_window
_V15_PREV_READ_WRF_UVW_WINDOW = read_wrf_raw_uvw_window_v14


YUSHE_WRF_MATLAB_CFG = {
    ("Site 1", "10:00–11:00", "WRF"): {
        "U": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_oldmap\27_9_3_1km\data_new\last1\t001.d04.UU",
        "V": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_oldmap\27_9_3_1km\data_new\last1\t001.d04.VV",
        "W": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_oldmap\27_9_3_1km\data_new\last1\t001.d04.WW",
        "Z": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_oldmap\27_9_3_1km\data_new\last1\zz.txt",
        "HGT": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_oldmap\27_9_3_1km\data_new\last1\hgt.txt",
        "rows_per_hour": 1620,
        # Corrected time-series MATLAB:
        # day-start row = 24*1620+1 (MATLAB), then +10 h.
        "period_row0": 34 * 1620,
        "matlab_reference": "Case1A 10-11 corrected time-series/profile scripts",
    },

    ("Site 1", "10:00–11:00", "WRF+Nudging"): {
        "U": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data_new\last\t001.d04.UU",
        "V": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data_new\last\t001.d04.VV",
        "W": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data_new\last\t001.d04.WW",
        "Z": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data_new\last\zz.txt",
        "HGT": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data_new\last\hgt.txt",
        "rows_per_hour": 7500,
        # MATLAB day start = 23*7500+1; 10:00 is +10 h.
        "period_row0": 33 * 7500,
        "matlab_reference": "Case3A 10-11 time-series/profile scripts",
    },

    ("Site 1", "15:00–16:00", "WRF"): {
        "U": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_oldmap\27_9_3_1km\test\t001.d04.UU",
        "V": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_oldmap\27_9_3_1km\test\t001.d04.VV",
        "W": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_oldmap\27_9_3_1km\test\t001.d04.WW",
        "Z": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_oldmap\27_9_3_1km\test\zz.txt",
        "HGT": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_oldmap\27_9_3_1km\test\hgt.txt",
        "rows_per_hour": 1620,
        # Supplied MATLAB: time_start=(8+24-8+15)*1620 = 39*1620.
        # MATLAB indexing is 1-based.
        "period_row0": 39 * 1620 - 1,
        "matlab_reference": "Yushe 15 without-nudging MATLAB scripts",
    },

    ("Site 1", "15:00–16:00", "WRF+Nudging"): {
        "U": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\t001.d04.UU",
        "V": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\t001.d04.VV",
        "W": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\t001.d04.WW",
        "Z": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\zz.txt",
        "HGT": r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\yushe\yushe_nudging\data\last_upper_air_10min_muti_layers_with_SRTM_200m\test\hgt.txt",
        "rows_per_hour": 7500,
        # Supplied MATLAB: time_start=(7+24-8+15)*7500 = 38*7500.
        # MATLAB indexing is 1-based.
        "period_row0": 38 * 7500 - 1,
        "matlab_reference": "Yushe 15 with-nudging MATLAB scripts",
    },
}


def _v15_resolve_file(path_str: str, label: str) -> Path:
    """Resolve I:/H:/D: drive variants without changing the configured path."""
    for p in drive_variants(path_str):
        if Path(p).exists():
            return Path(p)
    raise FileNotFoundError(f"{label} not found. Tried drive variants of: {path_str}")


def _v15_yushe_period_from_window(start: pd.Timestamp,
                                  end: pd.Timestamp) -> str:
    start = pd.Timestamp(start)
    end = pd.Timestamp(end)

    for period in ["10:00–11:00", "15:00–16:00"]:
        p0, p1 = PERIOD_BOUNDS[("Site 1", period)]
        if start >= p0 and end <= p1:
            return period

    raise ValueError(
        f"Yushe WRF requested window {start} -> {end} is outside the "
        "configured 10:00–11:00 / 15:00–16:00 periods."
    )


def _v15_read_yushe_wrf_uvw(display_case: str,
                            heights: Sequence[float],
                            start: pd.Timestamp,
                            end: pd.Timestamp) -> pd.DataFrame:
    """Read Yushe WRF U/V/W exactly from the user-supplied MATLAB case paths."""
    period = _v15_yushe_period_from_window(start, end)
    cfg = YUSHE_WRF_MATLAB_CFG[("Site 1", period, display_case)]

    upath = _v15_resolve_file(cfg["U"], f"{period} {display_case} U")
    vpath = _v15_resolve_file(cfg["V"], f"{period} {display_case} V")
    wpath = _v15_resolve_file(cfg["W"], f"{period} {display_case} W")
    zpath = _v15_resolve_file(cfg["Z"], f"{period} {display_case} Z")
    hpath = _v15_resolve_file(cfg["HGT"], f"{period} {display_case} HGT")

    nu = P1__first_data_row_ncols(upath)
    nv = P1__first_data_row_ncols(vpath)
    nw = P1__first_data_row_ncols(wpath)
    if not (nu == nv == nw):
        raise ValueError(
            f"Yushe WRF U/V/W column mismatch for {period} {display_case}: "
            f"U={nu}, V={nv}, W={nw}"
        )
    nlev = nu - 1

    z_raw = np.asarray(np.loadtxt(zpath), dtype=float).reshape(-1)
    hgt_raw = np.asarray(np.loadtxt(hpath), dtype=float).reshape(-1)

    if z_raw.size < nlev:
        raise ValueError(
            f"{period} {display_case}: zz.txt has {z_raw.size} values, "
            f"but WRF has {nlev} vertical levels."
        )
    z_raw = z_raw[:nlev]

    if hgt_raw.size == 1:
        z_agl = z_raw - float(hgt_raw[0])
    elif hgt_raw.size >= nlev:
        z_agl = z_raw - hgt_raw[:nlev]
    else:
        # Original MATLAB subtracts HGT directly.  If the saved HGT happens
        # to contain multiple values but not one per level, its first value
        # is the station terrain height used for this column profile.
        z_agl = z_raw - float(hgt_raw[0])

    target_heights = np.asarray(heights, dtype=float)
    selected_levels, interp_plan = P1_build_vertical_interpolation_plan(
        z_agl, target_heights
    )

    period_start, _ = PERIOD_BOUNDS[("Site 1", period)]
    dt_sec = 3600.0 / float(cfg["rows_per_hour"])

    dstart = (pd.Timestamp(start) - period_start).total_seconds()
    dend = (pd.Timestamp(end) - period_start).total_seconds()

    # Exact mode windows are minute-based, so these should be integer rows.
    offset0 = int(round(dstart / dt_sec))
    offset1 = int(round(dend / dt_sec))

    row0 = int(cfg["period_row0"]) + offset0
    row1 = int(cfg["period_row0"]) + offset1
    n_rows = row1 - row0

    if row0 < 0 or n_rows <= 0:
        raise ValueError(
            f"Invalid row window for {period} {display_case}: "
            f"row0={row0}, row1={row1}"
        )

    us = P1__load_selected_profile_columns(
        upath, row0, n_rows, selected_levels
    )
    vs = P1__load_selected_profile_columns(
        vpath, row0, n_rows, selected_levels
    )
    ws = P1__load_selected_profile_columns(
        wpath, row0, n_rows, selected_levels
    )

    ui = P1__interpolate_selected_levels(
        us, selected_levels, interp_plan, target_heights
    )
    vi = P1__interpolate_selected_levels(
        vs, selected_levels, interp_plan, target_heights
    )
    wi = P1__interpolate_selected_levels(
        ws, selected_levels, interp_plan, target_heights
    )

    n = min(len(ui), len(vi), len(wi), n_rows)
    ui, vi, wi = ui[:n], vi[:n], wi[:n]

    times = pd.DatetimeIndex(
        pd.Timestamp(start)
        + pd.to_timedelta(np.arange(n, dtype=float) * dt_sec, unit="s"),
        name="time"
    )

    prefix = "P2WRF" if display_case == "WRF" else "P2WRFN"
    out = pd.DataFrame(index=times)

    for j, h in enumerate(target_heights):
        tag = f"{float(h):g}"
        u_col = ui[:, j]
        v_col = vi[:, j]
        w_col = wi[:, j]

        # Keep the confirmed Yushe WRF U/V/W values unchanged.
        out[f"{prefix}_U_{tag}"] = u_col
        out[f"{prefix}_V_{tag}"] = v_col
        out[f"{prefix}_W_{tag}"] = w_col

        # The time-series plotting path expects WS/WD columns.  Derive them
        # directly from the same confirmed U/V values used by the profile path,
        # so profile and time-series figures use exactly the same WRF data.
        out[f"{prefix}_WS_{tag}"] = np.sqrt(u_col ** 2 + v_col ** 2)
        out[f"{prefix}_WD_{tag}"] = (
            270.0 - np.degrees(np.arctan2(v_col, u_col))
        ) % 360.0

    out.attrs["paper2_prefix"] = prefix
    out.attrs["display_case"] = display_case
    out.attrs["paper2_ref_case"] = "YUSHE_MATLAB_EXACT"
    out.attrs["paper2_case_root"] = str(upath.parent)
    out.attrs["U_path"] = str(upath)
    out.attrs["V_path"] = str(vpath)
    out.attrs["W_path"] = str(wpath)
    out.attrs["Z_path"] = str(zpath)
    out.attrs["HGT_path"] = str(hpath)
    out.attrs["rows_per_hour"] = int(cfg["rows_per_hour"])
    out.attrs["matlab_reference"] = cfg["matlab_reference"]

    return out


def read_wrf_raw_window_v15(cfg_lookup, site: str, display_case: str,
                            heights: Sequence[float],
                            start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """U/V time-series reader; Yushe uses exact MATLAB paths, Mile remains V14."""
    if site != "Site 1":
        return _V15_PREV_READ_WRF_RAW_WINDOW(
            cfg_lookup, site, display_case, heights, start, end
        )

    # Reuse the U/V/W reader and keep W as a harmless extra column.
    return _v15_read_yushe_wrf_uvw(
        display_case, heights, start, end
    )


def read_wrf_raw_uvw_window_v15(cfg_lookup, site: str, display_case: str,
                                heights: Sequence[float],
                                start: pd.Timestamp, end: pd.Timestamp) -> pd.DataFrame:
    """U/V/W profile/TI reader; Yushe exact MATLAB, Mile unchanged V14."""
    if site != "Site 1":
        return _V15_PREV_READ_WRF_UVW_WINDOW(
            cfg_lookup, site, display_case, heights, start, end
        )

    return _v15_read_yushe_wrf_uvw(
        display_case, heights, start, end
    )


# Activate V15 U/V/W readers.
read_wrf_raw_window = read_wrf_raw_window_v15
read_wrf_raw_uvw_window_v14 = read_wrf_raw_uvw_window_v15
read_wrf_raw_uvw_window_v13 = read_wrf_raw_uvw_window_v15


# =============================================================================
# V15 SOURCE AUDIT — CFD AND TKE ARE SHOWN BUT NOT MODIFIED
# =============================================================================

def _v15_source_rows(cfg_lookup):
    rows = []

    for site, period in ALL_PROFILE_WINDOWS:
        for display_case in ["WRF", "WRF+Nudging"]:
            if site == "Site 1":
                wc = YUSHE_WRF_MATLAB_CFG[(site, period, display_case)]
                uvw_root = str(Path(wc["U"]).parent)
                u_path = wc["U"]
                v_path = wc["V"]
                w_path = wc["W"]
                z_path = wc["Z"]
                hgt_path = wc["HGT"]
                mapping = "Yushe supplied MATLAB"
            else:
                ref_case = v14_wrf_ref_case(site, display_case)
                c = cfg_lookup[(site, ref_case)]
                uvw_root = str(c.base_dir)
                u_path = v_path = w_path = z_path = hgt_path = ""
                mapping = ref_case

            tke_candidates = _v14_direct_tke_candidates(
                site, period, display_case, cfg_lookup
            )

            rows.append({
                "Site": site,
                "Period": period,
                "Series": display_case,
                "Type": "WRF",
                "Mapping": mapping,
                "WRF_UVW_root": uvw_root,
                "WRF_U_path": u_path,
                "WRF_V_path": v_path,
                "WRF_W_path": w_path,
                "WRF_Z_path": z_path,
                "WRF_HGT_path": hgt_path,
                "WRF_TKE_candidates_UNCHANGED": " ; ".join(map(str, tke_candidates)),
                "CFD_case_root_UNCHANGED": "",
            })

        for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
            nc = CFD_NATIVE_CFG[(site, period, cfd_case)]
            pc = CASE_CFG[(site, period, cfd_case)]

            rows.append({
                "Site": site,
                "Period": period,
                "Series": cfd_case,
                "Type": "CFD",
                "Mapping": "UNCHANGED FROM V14/V13",
                "WRF_UVW_root": "",
                "WRF_U_path": "",
                "WRF_V_path": "",
                "WRF_W_path": "",
                "WRF_Z_path": "",
                "WRF_HGT_path": "",
                "WRF_TKE_candidates_UNCHANGED": "",
                "CFD_case_root_UNCHANGED": " ; ".join(map(str, nc["roots"])),
                "CFD_profile_sets_UNCHANGED": " ; ".join(map(str, pc["roots"])),
            })

    return rows


def main_v15():
    cfg_lookup = p1_cfg_lookup()

    outroot = (
        Path(__file__).resolve().parent
        / "paper2_3_1_outputs_v18_1_profile_errorbars_tsmetrics"
    )
    outroot.mkdir(parents=True, exist_ok=True)

    source_df = pd.DataFrame(_v15_source_rows(cfg_lookup))
    source_df.to_csv(
        outroot / "DATA_SOURCE_CONFIGURATION_V15.csv",
        index=False,
        encoding="utf-8-sig"
    )

    print("=" * 100)
    print("V15 — ONLY YUSHE WRF U/V/W SOURCE READING CHANGED")
    print("CFD reading: UNCHANGED")
    print("WRF TKE reading: UNCHANGED")
    print("Mile mapping: UNCHANGED from V14")
    print("=" * 100)

    for _, rr in source_df[source_df["Type"] == "WRF"].iterrows():
        print(
            f"[{rr['Site']} {rr['Period']}] {rr['Series']}\n"
            f"  U/V/W root: {rr['WRF_UVW_root']}\n"
            f"  U: {rr['WRF_U_path']}\n"
            f"  V: {rr['WRF_V_path']}\n"
            f"  W: {rr['WRF_W_path']}\n"
            f"  TKE (unchanged): {rr['WRF_TKE_candidates_UNCHANGED']}"
        )

    # Run the V13/V14 analysis workflow with the V15 readers above.
    # Calling the V13 core avoids re-writing the obsolete V14 source-audit table.
    _main_v13_core()



def main_v17():
    """V17 wrapper: keep V15/V16 source logic, add Mile dual OBS TKE/TI audit."""
    outroot = (
        Path(__file__).resolve().parent
        / "paper2_3_1_outputs_v18_1_profile_errorbars_tsmetrics"
    )
    outroot.mkdir(parents=True, exist_ok=True)

    pd.DataFrame([
        {
            "Site": "Site 2",
            "OBS_Method": "speed_std",
            "STD_source": "sigma_WS = std(horizontal wind-speed time series over the full 1-h OBS profile window)",
            "TKE_definition": "TKE_speedSTD_equiv = sigma_WS^2",
            "TI_definition": "TI_speedSTD = sigma_WS / mean(WS)",
            "Component_basis": "horizontal-equivalent; paired to current 2-component TKE_h/TI_h relationship",
            "Use_in_metrics": "Yes; independent OBS reference for Mile TKE/TI",
        },
        {
            "Site": "Site 2",
            "OBS_Method": "component_std",
            "STD_source": "sigma_u, sigma_v = std(U(t)), std(V(t)) over the full 1-h OBS profile window",
            "TKE_definition": "TKE_componentSTD = 0.5*(sigma_u^2 + sigma_v^2)",
            "TI_definition": "TI_componentSTD = sqrt((sigma_u^2 + sigma_v^2)/(2*mean(WS)^2))",
            "Component_basis": "2-component horizontal; exactly matches current CFD/WRF main comparison",
            "Use_in_metrics": "Yes; independent OBS reference for Mile TKE/TI",
        },
    ]).to_csv(
        outroot / "MILE_DUAL_OBS_TKE_TI_DEFINITIONS.csv",
        index=False, encoding="utf-8-sig"
    )

    print("=" * 100)
    print("V17 — MILE ONLY: TWO OBS TKE/TI REFERENCES")
    print("  speed_std     : sigma_WS route (MATLAB TI_mag family)")
    print("  component_std : sigma_u/sigma_v route, horizontal 2-component")
    print("Yushe OBS turbulence processing: UNCHANGED")
    print("Time-series OBS plotting: UNCHANGED")
    print("Profile OBS support: full 1 h for all six modes")
    print("Mile TKE/TI metrics: BOTH OBS references are exported")
    print("=" * 100)

    main_v15()


main = main_v17




# =============================================================================
# V18 OVERRIDES — PROFILE OBS ERROR BARS + MILE DUAL-OBS ERROR BARS
#                  + TIME-SERIES ERROR-METRIC FIGURES
# =============================================================================
#
# Scope requested by the user:
#   1) PROFILE figures only: restore OBS +/-1 std error bars for WS/WD.
#   2) Mile PROFILE TKE/TI keeps TWO OBS methods:
#        a) speed-STD
#        b) component-STD
#      and EACH method gets its own +/-1 std error bar.
#   3) All six profile modes keep using the SAME complete 1-h OBS profile.
#   4) Time-series DATA/plotting is NOT changed.
#   5) Yushe dual-TKE/TI logic is NOT introduced; Yushe remains on its existing
#      single OBS turbulence definition.
#   6) Existing time-series WS/WD metrics are now also plotted as standalone
#      error-metric figures (two figures per mode: WS and WD, each 3x4).
# =============================================================================


def _v18_finite_std(x) -> float:
    a = pd.to_numeric(pd.Series(np.asarray(x).reshape(-1)), errors="coerce").to_numpy(float)
    a = a[np.isfinite(a)]
    return float(np.nanstd(a, ddof=0)) if a.size >= 2 else np.nan


def _v18_rolling_window_samples(g: pd.DataFrame, target_seconds: float = 600.0) -> int:
    """Infer approximately 10-min rolling window length from the real OBS Minute axis."""
    if "Minute" not in g.columns or len(g) < 3:
        return 600
    t = pd.to_numeric(g["Minute"], errors="coerce").to_numpy(float)
    t = np.sort(t[np.isfinite(t)])
    if t.size < 3:
        return 600
    dt_s = np.nanmedian(np.diff(t)) * 60.0
    if not np.isfinite(dt_s) or dt_s <= 0:
        return 600
    return max(3, int(round(target_seconds / dt_s)))


def obs_profile_from_ts_v18(site: str, d: pd.DataFrame,
                            lo: float, hi: float) -> pd.DataFrame:
    """V17 profile OBS means + correct profile error-bar fields.

    The PROFILE mean definitions are unchanged from V17.  For Mile only,
    separate temporal-variability bars are added for the two OBS TKE/TI
    methods.  The supplied d/lo/hi are still honored; main_v10 passes
    0..60 min for every profile mode, so all six modes use the same full-hour
    OBS profile exactly as requested.
    """
    out = obs_profile_from_ts_v11(site, d, lo, hi)
    if out is None or out.empty:
        return out

    # WS/WD bars already exist in the V11 output:
    #   WS_STD_PROFILE, WD_STD_PROFILE
    # Keep Yushe untouched beyond those existing V11 fields.
    if site != "Site 2":
        return out

    q = _clip_minute(d, lo, hi)
    for idx, row in out.iterrows():
        h = float(row["z"])
        g = q[
            np.isclose(
                pd.to_numeric(q["Height"], errors="coerce"),
                h
            )
        ].copy().sort_values("Minute")

        if g.empty:
            continue

        ws = pd.to_numeric(g["WS"], errors="coerce").to_numpy(float)
        nroll = _v18_rolling_window_samples(g, 600.0)
        minp = max(3, int(round(0.10 * nroll)))

        # -------------------------------------------------------------
        # Method A: speed-STD
        # Mean profile point remains:
        #   sigma_WS(full hour)^2
        #   sigma_WS(full hour) / mean_WS(full hour)
        #
        # Its +/-1 std bar is the temporal spread of the corresponding
        # rolling 10-min speed-STD diagnostic through that same full hour.
        # -------------------------------------------------------------
        if "WS_STD" in g.columns:
            sig_ws_roll = pd.to_numeric(
                g["WS_STD"], errors="coerce"
            ).to_numpy(float)
        else:
            sig_ws_roll = (
                pd.Series(ws)
                .rolling(nroll, center=True, min_periods=minp)
                .std(ddof=0)
                .to_numpy(float)
            )

        ws_roll_mean = (
            pd.Series(ws)
            .rolling(nroll, center=True, min_periods=minp)
            .mean()
            .to_numpy(float)
        )
        tke_speed_series = sig_ws_roll ** 2
        ti_speed_series = sig_ws_roll / np.maximum(np.abs(ws_roll_mean), 1e-12)

        # -------------------------------------------------------------
        # Method B: component-STD
        # V17 Site-2 raw OBS already carries rolling horizontal diagnostics
        # TKE_h / TI_h derived from U/V component variances.
        # -------------------------------------------------------------
        if "TKE_h" in g.columns:
            tke_comp_series = pd.to_numeric(
                g["TKE_h"], errors="coerce"
            ).to_numpy(float)
        else:
            tke_comp_series = np.full(len(g), np.nan)

        if "TI_h" in g.columns:
            ti_comp_series = pd.to_numeric(
                g["TI_h"], errors="coerce"
            ).to_numpy(float)
        else:
            ti_comp_series = np.full(len(g), np.nan)

        out.loc[idx, "TKE_OBS_speedSTD_STD_PROFILE"] = _v18_finite_std(tke_speed_series)
        out.loc[idx, "TI_OBS_speedSTD_STD_PROFILE"] = _v18_finite_std(ti_speed_series)
        out.loc[idx, "TKE_OBS_componentSTD_STD_PROFILE"] = _v18_finite_std(tke_comp_series)
        out.loc[idx, "TI_OBS_componentSTD_STD_PROFILE"] = _v18_finite_std(ti_comp_series)

    return out


def _v18_errorbar_series(ax, x, y, xerr, *,
                         label: str,
                         linestyle: str,
                         marker: str,
                         linewidth: float,
                         markersize: float):
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    e = np.asarray(xerr, float)
    good = np.isfinite(x) & np.isfinite(y)
    if not good.any():
        return

    # Missing error-bar values should not suppress the mean profile point.
    ep = np.where(np.isfinite(e), np.maximum(e, 0.0), 0.0)

    ax.errorbar(
        x[good], y[good], xerr=ep[good],
        fmt=marker + linestyle,
        color=P2_STYLE["OBS"]["color"],
        ecolor=P2_STYLE["OBS"]["color"],
        elinewidth=1.0,
        capsize=2.5,
        alpha=0.86,
        linewidth=linewidth,
        markersize=markersize,
        label=label,
        zorder=8,
    )


def plot_profiles_v18(blocks, title: str, out: Path, zmax: float):
    """Profile plot used by ALL six modes.

    WS/WD:
      OBS +/-1 std bars restored.

    Mile TKE/TI:
      two OBS definitions, each with its own +/-1 std bar.

    Yushe:
      existing single OBS turbulence definition is retained.
    """
    nrow = len(blocks)
    fig_h = max(4.5, 3.0 * nrow)
    fig, axes = plt.subplots(
        nrow, 4, figsize=(16.0, fig_h), squeeze=False
    )

    vars_ = [
        ("WS", "Wind speed (m s$^{-1}$)"),
        ("WD", "Wind direction"),
        ("TKE", "TKE (m$^2$ s$^{-2}$)"),
        ("TI", "Turbulence intensity, $TI_h$"),
    ]

    for i, (row_title, obs, cases) in enumerate(blocks):
        for j, (var, xlabel) in enumerate(vars_):
            ax = axes[i, j]

            if var == "WD":
                vals = _collect_wd_for_panel(obs, cases, zmax=zmax)
                center = _wd_center_from_values(vals)

                for label in MODEL_SERIES_ORDER:
                    p = cases.get(label, pd.DataFrame())
                    if p.empty or "WD" not in p.columns:
                        continue
                    m = p[(p["z"] >= 0) & (p["z"] <= zmax)]
                    yy = pd.to_numeric(
                        m["z"], errors="coerce"
                    ).to_numpy(float)
                    xx = _wd_relative(
                        pd.to_numeric(
                            m["WD"], errors="coerce"
                        ),
                        center
                    )
                    good = np.isfinite(xx) & np.isfinite(yy)
                    if good.any():
                        st = P2_STYLE[label]
                        ax.plot(
                            xx[good], yy[good],
                            label=label,
                            color=st["color"],
                            linestyle=st["linestyle"],
                            linewidth=st["linewidth"],
                        )

                oo = obs[
                    (obs["z"] >= 0) & (obs["z"] <= zmax)
                ].copy()
                # Restored WD OBS +/-1 circular-std bar.
                _obs_profile_errorbar(
                    ax, oo, "WD", center_deg=center
                )
                _setup_compass_axis(ax, center)

            else:
                for label in MODEL_SERIES_ORDER:
                    p = cases.get(label, pd.DataFrame())
                    if p.empty or var not in p.columns:
                        continue
                    m = p[(p["z"] >= 0) & (p["z"] <= zmax)]
                    xx = pd.to_numeric(
                        m[var], errors="coerce"
                    ).to_numpy(float)
                    yy = pd.to_numeric(
                        m["z"], errors="coerce"
                    ).to_numpy(float)
                    good = np.isfinite(xx) & np.isfinite(yy)
                    if good.any():
                        st = P2_STYLE[label]
                        ax.plot(
                            xx[good], yy[good],
                            label=label,
                            color=st["color"],
                            linestyle=st["linestyle"],
                            linewidth=st["linewidth"],
                        )

                oo = obs[
                    (obs["z"] >= 0) & (obs["z"] <= zmax)
                ].copy()

                dual_cols = {
                    "TKE": (
                        "TKE_OBS_speedSTD",
                        "TKE_OBS_componentSTD",
                        "TKE_OBS_speedSTD_STD_PROFILE",
                        "TKE_OBS_componentSTD_STD_PROFILE",
                    ),
                    "TI": (
                        "TI_OBS_speedSTD",
                        "TI_OBS_componentSTD",
                        "TI_OBS_speedSTD_STD_PROFILE",
                        "TI_OBS_componentSTD_STD_PROFILE",
                    ),
                }
                vals = dual_cols.get(var)
                has_dual = False
                if vals is not None:
                    speed_col, comp_col, speed_err_col, comp_err_col = vals
                    has_dual = (
                        speed_col in oo.columns
                        and comp_col in oo.columns
                        and (
                            np.isfinite(
                                pd.to_numeric(
                                    oo[speed_col],
                                    errors="coerce"
                                )
                            ).any()
                            or np.isfinite(
                                pd.to_numeric(
                                    oo[comp_col],
                                    errors="coerce"
                                )
                            ).any()
                        )
                    )

                if has_dual:
                    yy = pd.to_numeric(
                        oo["z"], errors="coerce"
                    ).to_numpy(float)

                    xs = pd.to_numeric(
                        oo[speed_col], errors="coerce"
                    ).to_numpy(float)
                    xc = pd.to_numeric(
                        oo[comp_col], errors="coerce"
                    ).to_numpy(float)

                    es = (
                        pd.to_numeric(
                            oo[speed_err_col],
                            errors="coerce"
                        ).to_numpy(float)
                        if speed_err_col in oo.columns
                        else np.full(len(oo), np.nan)
                    )
                    ec = (
                        pd.to_numeric(
                            oo[comp_err_col],
                            errors="coerce"
                        ).to_numpy(float)
                        if comp_err_col in oo.columns
                        else np.full(len(oo), np.nan)
                    )

                    _v18_errorbar_series(
                        ax, xs, yy, es,
                        label=(
                            "OBS speed-STD equiv. ±1 std"
                            if var == "TKE"
                            else "OBS speed-STD ±1 std"
                        ),
                        linestyle="--",
                        marker="o",
                        linewidth=1.7,
                        markersize=4.8,
                    )
                    _v18_errorbar_series(
                        ax, xc, yy, ec,
                        label="OBS component-STD ±1 std",
                        linestyle="-",
                        marker="s",
                        linewidth=1.9,
                        markersize=4.6,
                    )

                    # Each Mile TKE/TI panel gets its own legend so the two
                    # observation definitions are always visible.
                    ax.legend(loc="best", fontsize=7.2)

                else:
                    # WS always comes here -> restored WS OBS +/-1 std bar.
                    # Yushe TKE/TI also stays on its existing single OBS route.
                    _obs_profile_errorbar(ax, oo, var)

                ax.set_xlabel(xlabel)

            ax.set_ylim(0, zmax)
            ax.grid(True, alpha=0.23)
            if j == 0:
                ax.set_ylabel(
                    f"{row_title}\nHeight AGL (m)"
                )

            if i == 0 and j == 0:
                ax.legend(loc="best", fontsize=8.3)

    fig.suptitle(title)
    fig.tight_layout(rect=(0, 0, 1, 0.98))
    save_fig(fig, out)


def plot_timeseries_metric_figures_v18(
    df: pd.DataFrame,
    title: str,
    metric_dir: Path,
    mode: str,
):
    """Plot already-computed time-series WS/WD error metrics.

    Two detailed figures per mode:
      - WS: 3 rows (MAE/RMSE/R) x 4 columns (four periods)
      - WD: same layout
    X-axis within each panel is the three displayed heights.
    Bars are the four model sources.
    """
    if df is None or df.empty:
        return

    metric_dir = Path(metric_dir)
    periods = list(ALL_PROFILE_WINDOWS)
    metrics = ["MAE", "RMSE", "R"]

    for var in ["WS", "WD"]:
        dv = df[df["Variable"].astype(str) == var].copy()
        if dv.empty:
            continue

        fig, axes = plt.subplots(
            3, 4, figsize=(17.5, 10.0), squeeze=False
        )

        for ci, (site, period) in enumerate(periods):
            heights = list(map(float, TIMESERIES_HEIGHTS[site]))
            x = np.arange(len(heights), dtype=float)

            available_cases = [
                c for c in MODEL_SERIES_ORDER
                if c in set(
                    dv[
                        (dv["Site"] == site)
                        & (dv["Period"] == period)
                    ]["Case"].astype(str)
                )
            ]
            width = 0.82 / max(len(available_cases), 1)

            for ri, metric in enumerate(metrics):
                ax = axes[ri, ci]
                vals_all = []

                for si, case in enumerate(available_cases):
                    vals = []
                    for h in heights:
                        q = dv[
                            (dv["Site"] == site)
                            & (dv["Period"] == period)
                            & (dv["Case"] == case)
                            & np.isclose(
                                pd.to_numeric(
                                    dv["Height_m"],
                                    errors="coerce"
                                ),
                                h
                            )
                        ]
                        vals.append(
                            float(q.iloc[0][metric])
                            if len(q) else np.nan
                        )

                    st = P2_STYLE.get(case, {})
                    bars = ax.bar(
                        x + (
                            si - (len(available_cases)-1)/2
                        ) * width,
                        vals,
                        width=width,
                        label=case,
                        color=st.get("color", None),
                    )
                    _bar_value_labels(ax, bars, metric)
                    vals_all.extend(
                        [v for v in vals if np.isfinite(v)]
                    )

                ax.set_xticks(x)
                ax.set_xticklabels(
                    [f"{h:g} m" for h in heights]
                )
                if ri == 0:
                    ax.set_title(f"{site}\n{period}")
                if ci == 0:
                    ax.set_ylabel(f"{var} {metric}")
                ax.grid(axis="y", alpha=0.22)

                if metric == "R":
                    ax.axhline(0, linewidth=0.8)
                    if vals_all:
                        ax.set_ylim(
                            min(-0.12, min(vals_all)-0.10),
                            max(1.05, max(vals_all)+0.08),
                        )
                elif vals_all:
                    ymax = max(vals_all)
                    ax.set_ylim(0, ymax*1.20 + 1e-12)

                if ri == 0 and ci == 3 and available_cases:
                    ax.legend(loc="best", fontsize=7.8)

        fig.suptitle(f"{title} — {var}")
        fig.tight_layout(rect=(0, 0, 1, 0.955), pad=1.15, w_pad=1.15, h_pad=1.25)
        save_fig(
            fig,
            metric_dir
            / f"Fig_3_1_timeseries_metrics_{var}_{mode}_3x4"
        )


# -------------------------------------------------------------------------
# Activate V18 profile logic.
# main_v10 resolves these globals when it RUNS, so no time-series reader or
# source mapping is changed.
# -------------------------------------------------------------------------
obs_profile_from_ts = obs_profile_from_ts_v18
plot_profiles_v10 = plot_profiles_v18


# Preserve the existing V17 wrapper/source logic.
main = main_v17




# =============================================================================
# V19 FINAL SELECTED OUTPUT
# =============================================================================
# IMPORTANT:
# - ALL original path/configuration dictionaries are intentionally retained.
# - Only the selected paper figures/statistics below are executed.
# - No other period/mode/height is plotted or scored in this version.
#
# Selected mode:
#   lag_fixed10+trim_first10
#
# Selected profile figures/statistics:
#   Site 1 10:00–11:00, 0–250 m, WS / WD / TI
#   Site 2 04:00–05:00, 0–250 m, WS / WD / TI
#
# Selected time-series figures/statistics:
#   Site 1 10:00–11:00, 101 m, WS / WD
#   Site 2 04:00–05:00, 100 m, WS / WD
#
# Mile TI OBS:
#   ONLY the second method is used:
#       component-STD = sqrt((sigma_u^2+sigma_v^2)/(2*mean(WS)^2))
#   Figure legend is simplified to "OBS ±1 std", same as Yushe.
#
# Profile-axis requests:
#   height: 0–250 m only
#   TI: 0–1
#   Site 1 WD: W -> NE
#   Site 2 WD: NE -> SW
#
# Time-series WS/WD y-axis ranges are NOT manually narrowed.
# =============================================================================

FINAL_MODE = "lag_fixed10+trim_first10"
FINAL_LAG_SEC = 10.0 * 60.0

FINAL_PROFILE_SELECTION = [
    ("Site 1", "10:00–11:00"),
    ("Site 2", "04:00–05:00"),
]

FINAL_TS_HEIGHT = {
    ("Site 1", "10:00–11:00"): 101.0,
    ("Site 2", "04:00–05:00"): 100.0,
}

FINAL_PROFILE_VARS = ["WS", "WD", "TKE", "TI"]
FINAL_TS_VARS = ["WS", "WD"]
FINAL_METRICS = ["MAE", "RMSE", "R"]


def _v19_unique_legend(ax, fontsize=8.0, loc="best"):
    handles, labels = ax.get_legend_handles_labels()
    seen = set()
    hh, ll = [], []
    for h, lab in zip(handles, labels):
        if lab in seen or lab == "":
            continue
        seen.add(lab)
        hh.append(h)
        ll.append(lab)
    if hh:
        ax.legend(hh, ll, loc=loc, fontsize=fontsize)


def _v19_profile_wd_transform(site: str, wd) -> np.ndarray:
    """Plot-only fixed branch for the requested profile WD ranges."""
    x = np.mod(np.asarray(wd, float), 360.0)
    if site == "Site 1":
        # Requested W -> NE.  Put N at 360 so the axis is continuous:
        # W(270), NW(315), N(360), NE(405).
        x = np.where(x < 180.0, x + 360.0, x)
    return x


def _v19_setup_profile_wd_axis(ax, site: str):
    if site == "Site 1":
        ax.set_xlim(270.0, 405.0)
        ax.set_xticks([270.0, 315.0, 360.0, 405.0])
        ax.set_xticklabels(["W", "NW", "N", "NE"])
    else:
        ax.set_xlim(45.0, 225.0)
        ax.set_xticks([45.0, 90.0, 135.0, 180.0, 225.0])
        ax.set_xticklabels(["NE", "E", "SE", "S", "SW"])
    ax.set_xlabel("Wind direction")


def _v19_primary_obs_ti(site: str, obs: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
    """Return the FINAL selected OBS TI profile and its +/-1 std."""
    if site == "Site 2":
        value_col = "TI_OBS_componentSTD"
        err_col = "TI_OBS_componentSTD_STD_PROFILE"
    else:
        value_col = "TI"
        err_col = "TI_STD_PROFILE"

    val = (
        pd.to_numeric(obs[value_col], errors="coerce").to_numpy(float)
        if value_col in obs.columns else np.full(len(obs), np.nan)
    )
    err = (
        pd.to_numeric(obs[err_col], errors="coerce").to_numpy(float)
        if err_col in obs.columns else np.full(len(obs), np.nan)
    )
    return val, err


def _v19_obs_profile_xyerr(site: str, obs: pd.DataFrame, var: str):
    oo = obs[(pd.to_numeric(obs["z"], errors="coerce") >= 0.0) &
             (pd.to_numeric(obs["z"], errors="coerce") <= 250.0)].copy()
    y = pd.to_numeric(oo["z"], errors="coerce").to_numpy(float)

    if var == "WS":
        x = pd.to_numeric(oo["WS"], errors="coerce").to_numpy(float)
        e = (
            pd.to_numeric(oo["WS_STD_PROFILE"], errors="coerce").to_numpy(float)
            if "WS_STD_PROFILE" in oo.columns else np.full(len(oo), np.nan)
        )
    elif var == "WD":
        raw = pd.to_numeric(oo["WD"], errors="coerce").to_numpy(float)
        x = _v19_profile_wd_transform(site, raw)
        e = (
            pd.to_numeric(oo["WD_STD_PROFILE"], errors="coerce").to_numpy(float)
            if "WD_STD_PROFILE" in oo.columns else np.full(len(oo), np.nan)
        )
    elif var == "TKE":
        x = pd.to_numeric(oo["TKE"], errors="coerce").to_numpy(float)
        e = (
            pd.to_numeric(oo["TKE_STD_PROFILE"], errors="coerce").to_numpy(float)
            if "TKE_STD_PROFILE" in oo.columns else np.full(len(oo), np.nan)
        )
    elif var == "TI":
        x, e = _v19_primary_obs_ti(site, oo)
    else:
        raise ValueError(var)

    return x, y, e


def _v19_plot_profile_panel(ax, site: str, period: str, obs: pd.DataFrame,
                            cases: Dict[str, pd.DataFrame], var: str,
                            show_legend: bool = True):
    # Model curves
    for label in MODEL_SERIES_ORDER:
        p = cases.get(label, pd.DataFrame())
        if p is None or p.empty or var not in p.columns:
            continue
        m = p[
            (pd.to_numeric(p["z"], errors="coerce") >= 0.0)
            & (pd.to_numeric(p["z"], errors="coerce") <= 250.0)
        ].copy()
        yy = pd.to_numeric(m["z"], errors="coerce").to_numpy(float)
        xx = pd.to_numeric(m[var], errors="coerce").to_numpy(float)
        if var == "WD":
            xx = _v19_profile_wd_transform(site, xx)
        good = np.isfinite(xx) & np.isfinite(yy)
        if good.any():
            st = P2_STYLE[label]
            ax.plot(
                xx[good], yy[good],
                color=st["color"],
                linestyle=st["linestyle"],
                linewidth=st["linewidth"],
                label=label,
            )

    # OBS mean +/-1 std
    x, y, e = _v19_obs_profile_xyerr(site, obs, var)
    good = np.isfinite(x) & np.isfinite(y)
    if good.any():
        ep = np.where(np.isfinite(e), np.maximum(e, 0.0), 0.0)
        ax.errorbar(
            x[good], y[good],
            xerr=ep[good],
            fmt="o-",
            color=P2_STYLE["OBS"]["color"],
            ecolor=P2_STYLE["OBS"]["color"],
            elinewidth=1.0,
            capsize=2.5,
            markersize=5.0,
            linewidth=P2_STYLE["OBS"]["linewidth"],
            label="OBS ±1 std",
            zorder=8,
        )

    ax.set_ylim(0.0, 250.0)
    ax.grid(True, alpha=0.23)

    if var == "WS":
        ax.set_xlabel("Wind speed (m s$^{-1}$)")
    elif var == "WD":
        _v19_setup_profile_wd_axis(ax, site)
    elif var == "TKE":
        ax.set_xlabel("TKE (m$^2$ s$^{-2}$)")
    elif var == "TI":
        ax.set_xlim(0.0, 1.0)
        ax.set_xlabel("Turbulence intensity")

    if show_legend:
        _v19_unique_legend(ax, fontsize=10.5)


def _v19_plot_profiles_combined(blocks, out: Path):
    """2 rows (selected site-periods) x 3 columns (WS/WD/TI)."""
    fig, axes = plt.subplots(2, 4, figsize=(20.2, 8.5), squeeze=False)

    for i, (site, period, obs, cases) in enumerate(blocks):
        for j, var in enumerate(FINAL_PROFILE_VARS):
            ax = axes[i, j]
            _v19_plot_profile_panel(
                ax, site, period, obs, cases, var,
                show_legend=(i == 0 and j == 0)
            )
            if i == 0:
                title = {
                    "WS": "Wind speed",
                    "WD": "Wind direction",
                    "TKE": "TKE",
                    "TI": "Turbulence intensity",
                }[var]
                ax.set_title(title)
            if j == 0:
                # Requested: left side only site/time + height, no lag/trim wording.
                ax.set_ylabel(f"{site}, {period}\nHeight AGL (m)")
            else:
                ax.set_ylabel("Height AGL (m)")

    fig.tight_layout(pad=1.25, w_pad=1.45, h_pad=1.55)
    save_fig(fig, out)


def _v19_plot_profiles_individual(blocks, outdir: Path):
    outdir = safe_mkdir(outdir)
    for site, period, obs, cases in blocks:
        safe = f"{site.replace(' ','')}_{period.replace(':','').replace('–','_')}"

        # Per-site 1x3 figure.
        fig, axes = plt.subplots(1, 4, figsize=(19.8, 5.4), squeeze=False)
        for j, var in enumerate(FINAL_PROFILE_VARS):
            ax = axes[0, j]
            _v19_plot_profile_panel(ax, site, period, obs, cases, var, show_legend=(j == 0))
            ax.set_ylabel("Height AGL (m)")
            ax.set_title({
                "WS": "Wind speed",
                "WD": "Wind direction",
                "TKE": "TKE",
                "TI": "Turbulence intensity",
            }[var])
        fig.suptitle(f"{site}, {period}")
        fig.tight_layout(rect=(0, 0, 1, 0.955), pad=1.20, w_pad=1.35)
        save_fig(fig, outdir / f"Profile_{safe}_WS_WD_TKE_TI")

        # True single-panel outputs ("子图").
        for var in FINAL_PROFILE_VARS:
            fig1, ax1 = plt.subplots(1, 1, figsize=(5.7, 5.5))
            _v19_plot_profile_panel(ax1, site, period, obs, cases, var, show_legend=True)
            ax1.set_ylabel("Height AGL (m)")
            ax1.set_title(f"{site}, {period} — {var}")
            fig1.tight_layout()
            save_fig(fig1, outdir / f"Profile_{safe}_{var}")


def _v19_collect_wd_panel_values(obs: pd.DataFrame, cases: Dict[str, pd.DataFrame], h: float):
    vals = []
    oo = obs[np.isclose(pd.to_numeric(obs["Height"], errors="coerce"), h)]
    if "WD" in oo.columns:
        vals.extend(pd.to_numeric(oo["WD"], errors="coerce").dropna().tolist())
    for label in MODEL_SERIES_ORDER:
        d = cases.get(label, pd.DataFrame())
        if d is None or d.empty:
            continue
        q = d[np.isclose(pd.to_numeric(d["Height"], errors="coerce"), h)]
        if "WD" in q.columns:
            vals.extend(pd.to_numeric(q["WD"], errors="coerce").dropna().tolist())
    return np.asarray(vals, float)


def _v19_plot_ts_panel(ax, site: str, period: str, height: float,
                       obs: pd.DataFrame, cases: Dict[str, pd.DataFrame],
                       var: str, show_legend: bool = True,
                       processing_method: str = "MODE_ALIGNED"):
    oo = obs[np.isclose(
        pd.to_numeric(obs["Height"], errors="coerce"),
        float(height)
    )].sort_values("Minute").copy()

    if var == "WS":
        x = pd.to_numeric(oo["Minute"], errors="coerce").to_numpy(float)
        y = pd.to_numeric(oo["WS"], errors="coerce").to_numpy(float)
        ax.plot(
            x, y,
            color=P2_STYLE["OBS"]["color"],
            linewidth=P2_STYLE["OBS"]["linewidth"],
            label="OBS",
            zorder=5,
        )
        if "WS_STD" in oo.columns:
            s = pd.to_numeric(oo["WS_STD"], errors="coerce").to_numpy(float)
            good = np.isfinite(x) & np.isfinite(y) & np.isfinite(s)
            if good.any():
                ax.fill_between(
                    x[good], y[good]-s[good], y[good]+s[good],
                    color=P2_STYLE["OBS"]["color"],
                    alpha=0.15, linewidth=0,
                    label="OBS ±1 std",
                    zorder=1,
                )

        for label in MODEL_SERIES_ORDER:
            d = cases.get(label, pd.DataFrame())
            if d is None or d.empty:
                continue
            q = d[np.isclose(
                pd.to_numeric(d["Height"], errors="coerce"),
                float(height)
            )].sort_values("Minute")
            if q.empty:
                continue
            st = P2_STYLE[label]
            marker = "o" if len(q) <= 20 else None
            ax.plot(
                q["Minute"], q["WS"],
                color=st["color"], linestyle=st["linestyle"],
                linewidth=st["linewidth"],
                marker=marker, markersize=3.4,
                label=label,
            )
        ax.set_ylabel("Wind speed (m s$^{-1}$)")
        # Requested: no manual WS y-limit adjustment.

    elif var == "WD":
        wd_vals = _v19_collect_wd_panel_values(obs, cases, float(height))
        center = _wd_center_from_values(wd_vals)

        x = pd.to_numeric(oo["Minute"], errors="coerce").to_numpy(float)
        wd = pd.to_numeric(oo["WD"], errors="coerce").to_numpy(float)
        y = _wd_relative(wd, center)
        ax.plot(
            x, y,
            color=P2_STYLE["OBS"]["color"],
            linewidth=P2_STYLE["OBS"]["linewidth"],
            label="OBS",
            zorder=5,
        )
        if "WD_STD" in oo.columns:
            s = pd.to_numeric(oo["WD_STD"], errors="coerce").to_numpy(float)
            good = np.isfinite(x) & np.isfinite(y) & np.isfinite(s)
            if good.any():
                ax.fill_between(
                    x[good], y[good]-s[good], y[good]+s[good],
                    color=P2_STYLE["OBS"]["color"],
                    alpha=0.15, linewidth=0,
                    label="OBS ±1 std",
                    zorder=1,
                )

        for label in MODEL_SERIES_ORDER:
            d = cases.get(label, pd.DataFrame())
            if d is None or d.empty:
                continue
            q = d[np.isclose(
                pd.to_numeric(d["Height"], errors="coerce"),
                float(height)
            )].sort_values("Minute")
            if q.empty:
                continue
            yy = _wd_relative(
                pd.to_numeric(q["WD"], errors="coerce"),
                center
            )
            st = P2_STYLE[label]
            marker = "o" if len(q) <= 20 else None
            ax.plot(
                q["Minute"], yy,
                color=st["color"], linestyle=st["linestyle"],
                linewidth=st["linewidth"],
                marker=marker, markersize=3.4,
                label=label,
            )

        # Preserve the existing time-series WD range/branch behavior.
        ticks = np.arange(-180, 181, 45, dtype=float)
        labels = []
        for t in ticks:
            key = int((45 * round(((center+t) % 360.0)/45.0)) % 360)
            labels.append(_COMPASS[key])
        ax.set_yticks(ticks)
        ax.set_yticklabels(labels)
        ax.set_ylim(-180.0, 180.0)
        ax.set_ylabel("Wind direction")

    else:
        raise ValueError(var)

    if processing_method == "LEGACY_MATLAB_ORIGINAL":
        _format_local_time_ticks_mode(ax, site, period, "raw_full_1h", 0.0)
    else:
        _format_local_time_ticks_mode(ax, site, period, FINAL_MODE, FINAL_LAG_SEC)
    ax.set_xlabel("Local time (UTC+8)")
    ax.grid(True, alpha=0.24)
    if show_legend:
        _v19_unique_legend(ax, fontsize=10.5)


def _v19_plot_timeseries_combined(blocks, out: Path):
    """2 selected rows x WS/WD."""
    fig, axes = plt.subplots(2, 2, figsize=(14.6, 8.4), squeeze=False)
    for i, (site, period, height, obs, cases) in enumerate(blocks):
        for j, var in enumerate(FINAL_TS_VARS):
            ax = axes[i, j]
            _v19_plot_ts_panel(
                ax, site, period, height, obs, cases, var,
                show_legend=(i == 0 and j == 0)
            )
            if i == 0:
                ax.set_title("Wind speed" if var == "WS" else "Wind direction")
            # Requested: left-side information = height and time only.
            if j == 0:
                ax.text(
                    0.01, 0.97,
                    f"{site}, {period}\n{height:.0f} m",
                    transform=ax.transAxes, ha="left", va="top",
                    fontsize=13.2,
                    bbox=dict(facecolor="white", edgecolor="none", alpha=0.72, pad=2.0)
                )
    fig.tight_layout(pad=1.25, w_pad=1.45, h_pad=1.55)
    save_fig(fig, out)


def _v19_plot_timeseries_individual(blocks, outdir: Path,
                                    processing_method: str = "MODE_ALIGNED"):
    outdir = safe_mkdir(outdir)
    for site, period, height, obs, cases in blocks:
        safe = f"{site.replace(' ','')}_{period.replace(':','').replace('–','_')}_{int(height)}m"

        # Per-site 1x2 figure.
        fig, axes = plt.subplots(1, 2, figsize=(13.8, 5.0), squeeze=False)
        for j, var in enumerate(FINAL_TS_VARS):
            ax = axes[0, j]
            _v19_plot_ts_panel(ax, site, period, height, obs, cases, var, show_legend=(j == 0), processing_method=processing_method)
            ax.set_title("Wind speed" if var == "WS" else "Wind direction")
        fig.suptitle(f"{site}, {period}, {height:.0f} m")
        fig.tight_layout(rect=(0, 0, 1, 0.94), pad=1.20, w_pad=1.45)
        save_fig(fig, outdir / f"Timeseries_{safe}_WS_WD")

        # True single-panel outputs.
        for var in FINAL_TS_VARS:
            fig1, ax1 = plt.subplots(1, 1, figsize=(6.8, 5.0))
            _v19_plot_ts_panel(ax1, site, period, height, obs, cases, var, show_legend=True, processing_method=processing_method)
            ax1.set_title(f"{site}, {period}, {height:.0f} m — {var}")
            fig1.tight_layout()
            save_fig(fig1, outdir / f"Timeseries_{safe}_{var}")


def _v19_profile_metric_rows(site: str, period: str, case: str,
                             model: pd.DataFrame, obs: pd.DataFrame) -> List[Dict[str, object]]:
    """FINAL profile metrics: WS, WD, TI only; Mile TI uses component-STD only."""
    if model is None or model.empty or obs is None or obs.empty:
        return []

    oo = obs[
        (pd.to_numeric(obs["z"], errors="coerce") >= 0.0)
        & (pd.to_numeric(obs["z"], errors="coerce") <= 250.0)
    ].copy()
    if oo.empty:
        return []

    mm = interp_profile(model, oo["z"].to_numpy(float))
    rows = []

    for var in FINAL_PROFILE_VARS:
        if var not in mm.columns:
            continue

        pred = pd.to_numeric(mm[var], errors="coerce").to_numpy(float)
        if var == "TI":
            if site == "Site 2":
                ref_col = "TI_OBS_componentSTD"
                obs_method = "component_std"
            else:
                ref_col = "TI"
                obs_method = "standard"
        else:
            ref_col = var
            obs_method = "standard"

        if ref_col not in oo.columns:
            continue
        ref = pd.to_numeric(oo[ref_col], errors="coerce").to_numpy(float)
        met = calc_metrics(pred, ref, circular=(var == "WD"))
        rows.append({
            "Mode": FINAL_MODE,
            "Site": site,
            "Period": period,
            "Case": case,
            "Variable": var,
            "OBS_Method": obs_method,
            **met,
        })
    return rows


def _v19_ts_metric_rows(site: str, period: str, case: str,
                        model: pd.DataFrame, obs: pd.DataFrame,
                        height: float) -> List[Dict[str, object]]:
    """FINAL time-series metrics at the one selected height only."""
    if model is None or model.empty or obs is None or obs.empty:
        return []

    oo = obs[np.isclose(
        pd.to_numeric(obs["Height"], errors="coerce"),
        float(height)
    )].sort_values("Minute")
    mm = model[np.isclose(
        pd.to_numeric(model["Height"], errors="coerce"),
        float(height)
    )].sort_values("Minute")
    if oo.empty or mm.empty:
        return []

    # Keep the same half-open scoring support used by the existing v13 logic.
    hi = obs.attrs.get("analysis_hi_min", None)
    if hi is not None:
        oo = oo[pd.to_numeric(oo["Minute"], errors="coerce") < float(hi)-1e-9]
        mm = mm[pd.to_numeric(mm["Minute"], errors="coerce") < float(hi)-1e-9]

    to = pd.to_numeric(oo["Minute"], errors="coerce").to_numpy(float)
    tm = pd.to_numeric(mm["Minute"], errors="coerce").to_numpy(float)
    if np.isfinite(tm).sum() < 2:
        return []

    rows = []
    for var in FINAL_TS_VARS:
        yo = pd.to_numeric(oo[var], errors="coerce").to_numpy(float)
        ym = pd.to_numeric(mm[var], errors="coerce").to_numpy(float)

        if var == "WD":
            yi = _interp_direction_to_times(tm, ym, to)
        else:
            ok = np.isfinite(tm) & np.isfinite(ym)
            if ok.sum() < 2:
                continue
            order = np.argsort(tm[ok])
            yi = np.interp(
                to, tm[ok][order], ym[ok][order],
                left=np.nan, right=np.nan
            )

        met = calc_metrics(yi, yo, circular=(var == "WD"))
        rows.append({
            "Mode": FINAL_MODE,
            "Site": site,
            "Period": period,
            "Height_m": float(height),
            "Case": case,
            "Variable": var,
            **met,
        })
    return rows


def _v19_plot_metric_matrix(df: pd.DataFrame, variables: Sequence[str],
                            title: str, out: Path,
                            site_filter: Optional[str] = None):
    """Metric matrix with rows = variables and columns = MAE/RMSE/r."""
    d = df.copy()
    if site_filter is not None:
        d = d[d["Site"].astype(str) == site_filter].copy()
    if d.empty:
        return

    metrics = [m for m in FINAL_METRICS if m in ["MAE", "RMSE", "R"]]
    nrows, ncols = len(variables), len(metrics)
    fig, axes = plt.subplots(
        nrows, ncols,
        figsize=(5.35*ncols, 3.95*nrows),
        squeeze=False
    )

    for ri, var in enumerate(variables):
        dv = d[d["Variable"].astype(str) == var].copy()

        # Final V31 workflow contains FOUR selected periods.
        # V31_ALL4_SELECTION is defined later in the file but is available
        # when this plotting function is actually called by main_v31_dual_method_all4().
        metric_selection = (
            V31_ALL4_SELECTION
            if "V31_ALL4_SELECTION" in globals()
            else FINAL_PROFILE_SELECTION
        )

        if site_filter is None:
            cats = []
            for s, p in metric_selection:
                q = dv[(dv["Site"] == s) & (dv["Period"] == p)]
                if not q.empty:
                    cats.append((s, p))
            xlabels = [f"{s.replace('Site ', 'S')}\n{p}" for s, p in cats]
        else:
            cats = []
            for s, p in metric_selection:
                if s != site_filter:
                    continue
                q = dv[(dv["Site"] == s) & (dv["Period"] == p)]
                if not q.empty:
                    cats.append((s, p))
            xlabels = [p for _, p in cats]

        x = np.arange(len(cats), dtype=float)
        cases = [c for c in MODEL_SERIES_ORDER if c in set(dv["Case"].astype(str))]
        width = 0.82 / max(len(cases), 1)

        for ci, metric in enumerate(metrics):
            ax = axes[ri, ci]
            vals_all = []
            for ki, case in enumerate(cases):
                vals = []
                for s, p in cats:
                    q = dv[(dv["Site"] == s) & (dv["Period"] == p) & (dv["Case"] == case)]
                    vals.append(float(q.iloc[0][metric]) if len(q) else np.nan)
                st = P2_STYLE.get(case, {})
                bars = ax.bar(
                    x + (ki - (len(cases)-1)/2)*width,
                    vals,
                    width=width,
                    color=st.get("color", None),
                    label=case,
                )
                _bar_value_labels(ax, bars, metric)
                vals_all.extend([v for v in vals if np.isfinite(v)])

            ax.set_xticks(x)
            ax.set_xticklabels(xlabels)
            if ri == 0:
                col_title = "r" if metric == "R" else metric
                ax.set_title(col_title)
            if ci == 0:
                row_label = {
                    "WS": "Wind speed",
                    "WD": "Wind direction",
                    "TKE": "TKE",
                    "TI": "Turbulence intensity",
                }.get(var, var)
                ax.set_ylabel(row_label)

            ax.grid(axis="y", alpha=0.22)

            if metric == "R":
                ax.axhline(0, linewidth=0.8)
                lower = min(-1.0, min(vals_all) - 0.20) if vals_all else -1.0
                upper = max(1.0, max(vals_all) + 0.20) if vals_all else 1.0
                ax.set_ylim(lower, upper)
            elif vals_all:
                ymin = min(0.0, min(vals_all)*1.08)
                ymax = max(vals_all)*1.40 + 1e-12
                ax.set_ylim(ymin, ymax)

            if ri == 0 and ci == ncols - 1:
                _v19_unique_legend(ax, fontsize=10.0)

    fig.suptitle(title)
    fig.tight_layout(rect=(0, 0, 1, 0.955), pad=1.15, w_pad=1.15, h_pad=1.25)
    save_fig(fig, out)


def _v19_plot_metric_single_panels(df: pd.DataFrame, variables: Sequence[str],
                                   outdir: Path, prefix: str):
    outdir = safe_mkdir(outdir)
    metric_selection = (
        V31_ALL4_SELECTION
        if "V31_ALL4_SELECTION" in globals()
        else FINAL_PROFILE_SELECTION
    )
    for site, period in metric_selection:
        ds = df[
            (df["Site"] == site)
            & (df["Period"] == period)
        ].copy()
        if ds.empty:
            continue
        safe = f"{site.replace(' ','')}_{period.replace(':','').replace('–','_')}"
        for metric in FINAL_METRICS:
            for var in variables:
                qv = ds[ds["Variable"] == var].copy()
                if qv.empty:
                    continue
                cases = [c for c in MODEL_SERIES_ORDER if c in set(qv["Case"].astype(str))]
                vals = []
                for c in cases:
                    q = qv[qv["Case"] == c]
                    vals.append(float(q.iloc[0][metric]) if len(q) else np.nan)

                fig, ax = plt.subplots(1, 1, figsize=(7.0, 5.0))
                bars = ax.bar(
                    np.arange(len(cases)),
                    vals,
                    color=[P2_STYLE[c]["color"] for c in cases],
                )
                _bar_value_labels(ax, bars, metric)
                ax.set_xticks(np.arange(len(cases)))
                ax.set_xticklabels(cases, rotation=18, ha="right")
                pretty_metric = "r" if metric == "R" else metric
                ax.set_ylabel(pretty_metric)
                ax.set_title(f"{site}, {period} — {var} {pretty_metric}")
                ax.grid(axis="y", alpha=0.22)
                if metric == "R":
                    ax.axhline(0, linewidth=0.8)
                    finite_vals = [v for v in vals if np.isfinite(v)]
                    if finite_vals:
                        ax.set_ylim(
                            min(-1.0, min(finite_vals) - 0.20),
                            max(1.0, max(finite_vals) + 0.20),
                        )
                else:
                    finite_vals = [v for v in vals if np.isfinite(v)]
                    if finite_vals:
                        ymin = min(0.0, min(finite_vals)*1.08)
                        ymax = max(finite_vals)*1.40 + 1e-12
                        ax.set_ylim(ymin, ymax)
                fig.tight_layout(pad=1.15)
                save_fig(fig, outdir / f"{prefix}_{safe}_{var}_{metric}")


def _v19_export_profile_values(site: str, period: str, obs: pd.DataFrame,
                               cases: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows = []

    oo = obs[
        (pd.to_numeric(obs["z"], errors="coerce") >= 0.0)
        & (pd.to_numeric(obs["z"], errors="coerce") <= 250.0)
    ].copy()
    ti_obs, ti_err = _v19_primary_obs_ti(site, oo)

    for i in range(len(oo)):
        rows.append({
            "Mode": FINAL_MODE,
            "Site": site,
            "Period": period,
            "Source": "OBS",
            "z": float(oo.iloc[i]["z"]),
            "WS": float(oo.iloc[i]["WS"]) if np.isfinite(oo.iloc[i]["WS"]) else np.nan,
            "WD": float(oo.iloc[i]["WD"]) if np.isfinite(oo.iloc[i]["WD"]) else np.nan,
            "TKE": float(oo.iloc[i]["TKE"]) if "TKE" in oo.columns and np.isfinite(oo.iloc[i]["TKE"]) else np.nan,
            "TI": float(ti_obs[i]) if i < len(ti_obs) and np.isfinite(ti_obs[i]) else np.nan,
            "WS_STD": float(oo.iloc[i]["WS_STD_PROFILE"]) if "WS_STD_PROFILE" in oo.columns and np.isfinite(oo.iloc[i]["WS_STD_PROFILE"]) else np.nan,
            "WD_STD": float(oo.iloc[i]["WD_STD_PROFILE"]) if "WD_STD_PROFILE" in oo.columns and np.isfinite(oo.iloc[i]["WD_STD_PROFILE"]) else np.nan,
            "TKE_STD": float(oo.iloc[i]["TKE_STD_PROFILE"]) if "TKE_STD_PROFILE" in oo.columns and np.isfinite(oo.iloc[i]["TKE_STD_PROFILE"]) else np.nan,
            "TI_STD": float(ti_err[i]) if i < len(ti_err) and np.isfinite(ti_err[i]) else np.nan,
            "OBS_TI_method": "component_std" if site == "Site 2" else "Yushe_existing",
        })

    for label in MODEL_SERIES_ORDER:
        p = cases.get(label, pd.DataFrame())
        if p is None or p.empty:
            continue
        q = p[
            (pd.to_numeric(p["z"], errors="coerce") >= 0.0)
            & (pd.to_numeric(p["z"], errors="coerce") <= 250.0)
        ].copy()
        for _, rr in q.iterrows():
            rows.append({
                "Mode": FINAL_MODE,
                "Site": site,
                "Period": period,
                "Source": label,
                "z": float(rr["z"]),
                "WS": pd.to_numeric(pd.Series([rr.get("WS", np.nan)]), errors="coerce").iloc[0],
                "WD": pd.to_numeric(pd.Series([rr.get("WD", np.nan)]), errors="coerce").iloc[0],
                "TKE": pd.to_numeric(pd.Series([rr.get("TKE", np.nan)]), errors="coerce").iloc[0],
                "TI": pd.to_numeric(pd.Series([rr.get("TI", np.nan)]), errors="coerce").iloc[0],
                "WS_STD": np.nan,
                "WD_STD": np.nan,
                "TKE_STD": np.nan,
                "TI_STD": np.nan,
                "OBS_TI_method": "",
            })
    return pd.DataFrame(rows)


def _v19_export_ts_values(site: str, period: str, height: float,
                          obs: pd.DataFrame,
                          cases: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    parts = []
    oo = obs[np.isclose(
        pd.to_numeric(obs["Height"], errors="coerce"),
        float(height)
    )].copy()
    if not oo.empty:
        oo.insert(0, "Source", "OBS")
        parts.append(oo)

    for label in MODEL_SERIES_ORDER:
        d = cases.get(label, pd.DataFrame())
        if d is None or d.empty:
            continue
        q = d[np.isclose(
            pd.to_numeric(d["Height"], errors="coerce"),
            float(height)
        )].copy()
        if q.empty:
            continue
        q.insert(0, "Source", label)
        parts.append(q)

    if not parts:
        return pd.DataFrame()
    out = pd.concat(parts, ignore_index=True, sort=False)
    out.insert(0, "Period", period)
    out.insert(0, "Site", site)
    out.insert(0, "Mode", FINAL_MODE)
    return out


def main_v19_selected():
    """Run ONLY the user-selected final figure/statistic subset."""
    ref_cfg = p1_cfg_lookup()

    outroot = safe_mkdir(
        Path(__file__).resolve().parent
        / "paper2_3_1_outputs_v19_SELECTED_FINAL"
    )
    prof_dir = safe_mkdir(outroot / "profiles")
    ts_dir = safe_mkdir(outroot / "timeseries")
    metric_dir = safe_mkdir(outroot / "metrics")
    profile_metric_dir = safe_mkdir(metric_dir / "profile")
    ts_metric_dir = safe_mkdir(metric_dir / "timeseries")

    print("=" * 104)
    print("Paper 2 Section 3.1 — V19 SELECTED FINAL OUTPUT")
    print("Mode: lag_fixed10+trim_first10 ONLY")
    print("Profile: Site1 10:00-11:00 + Site2 04:00-05:00 | 0-250 m | WS/WD/TI")
    print("Time series: Site1 101 m + Site2 100 m | WS/WD")
    print("Mile TI OBS: component-STD ONLY; legend shown simply as OBS +/-1 std")
    print("All original unused data-path configurations remain in this script.")
    print("=" * 104)

    profile_blocks = []
    ts_blocks = []
    profile_metric_rows = []
    ts_metric_rows = []
    profile_exports = []
    ts_exports = []

    lo_min, hi_min = _mode_window_minutes(FINAL_MODE, FINAL_LAG_SEC)

    for site, period in FINAL_PROFILE_SELECTION:
        print(f"\n[SELECTED] {site} {period}")
        start_abs, end_abs = PERIOD_BOUNDS[(site, period)]
        start_mode = start_abs + pd.Timedelta(minutes=float(lo_min))
        end_mode = start_abs + pd.Timedelta(minutes=float(hi_min))
        tcfg = TIMESERIES_CFG[(site, period)]

        # -------------------------------------------------------------
        # OBS:
        #   profile = complete original 1 h
        #   time series = selected mode support
        # -------------------------------------------------------------
        heights_all = np.asarray(
            SITE1_HEIGHTS if site == "Site 1" else SITE2_HEIGHTS,
            float
        )
        if site == "Site 1":
            obs_raw_profile = read_site1_obs_timeseries_v10(
                tcfg["obs_period"], heights_all
            )
        else:
            obs_raw_profile = read_site2_obs_timeseries_v10(
                tcfg["obs_hour"], heights_all
            )

        obs_prof = obs_profile_from_ts_v18(
            site, obs_raw_profile, 0.0, 60.0
        )

        # -------------------------------------------------------------
        # Profile model curves.
        # -------------------------------------------------------------
        cases_prof = {}
        metric_prof_exact = {}

        for display_case in ["WRF", "WRF+Nudging"]:
            # Smooth display profile.
            p_plot = mean_wrf_profile_window_v10(
                ref_cfg, site, display_case,
                start_mode, end_mode, WRF_PROFILE_GRID
            )
            if p_plot is not None and not p_plot.empty:
                cases_prof[display_case] = p_plot

            # Exact LiDAR-height profile for profile metrics.
            p_metric = mean_wrf_profile_window_v10(
                ref_cfg, site, display_case,
                start_mode, end_mode,
                obs_prof["z"].to_numpy(float)
            )
            if p_metric is not None and not p_metric.empty:
                metric_prof_exact[display_case] = p_metric

        for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
            cfg = CASE_CFG[(site, period, cfd_case)]
            p_cfd, root, used_ids, used_centers = mean_les_profile_v10(
                cfg, FINAL_MODE, FINAL_LAG_SEC
            )
            if p_cfd is not None and not p_cfd.empty:
                cases_prof[cfd_case] = p_cfd
                metric_prof_exact[cfd_case] = p_cfd
            print(
                f"  {cfd_case}: sets={used_ids} | centers={used_centers} | root={root}"
            )

        profile_blocks.append(
            (site, period, obs_prof, cases_prof)
        )

        for label in MODEL_SERIES_ORDER:
            p = metric_prof_exact.get(label, pd.DataFrame())
            if p is None or p.empty:
                continue
            profile_metric_rows += _v19_profile_metric_rows(
                site, period, label, p, obs_prof
            )

        profile_exports.append(
            _v19_export_profile_values(
                site, period, obs_prof, cases_prof
            )
        )

        # -------------------------------------------------------------
        # Selected one-height time series.
        # -------------------------------------------------------------
        hsel = FINAL_TS_HEIGHT[(site, period)]
        if site == "Site 1":
            obs_raw_ts = read_site1_obs_timeseries_v10(
                tcfg["obs_period"], np.asarray([hsel], float)
            )
        else:
            obs_raw_ts = read_site2_obs_timeseries_v10(
                tcfg["obs_hour"], np.asarray([hsel], float)
            )
        obs_mode = apply_mode_to_timeseries(
            "OBS", obs_raw_ts, FINAL_MODE, FINAL_LAG_SEC
        )

        cases_ts = {}

        for display_case in ["WRF", "WRF+Nudging"]:
            d_raw = read_wrf_raw_window(
                ref_cfg, site, display_case,
                [hsel], start_abs, end_abs
            )
            d_min = wrf_raw_to_minute_frame(
                d_raw, display_case, [hsel], start_abs
            )
            cases_ts[display_case] = apply_mode_to_timeseries(
                display_case, d_min, FINAL_MODE, FINAL_LAG_SEC
            )

        for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
            ccfg = CFD_NATIVE_CFG[(site, period, cfd_case)]
            d_cfd, cfd_root, counts = read_cfd_native_timeseries(
                ccfg["roots"], [hsel], ccfg["solver_t0"],
                window_seconds=3600.0
            )
            cases_ts[cfd_case] = apply_mode_to_timeseries(
                cfd_case, d_cfd, FINAL_MODE, FINAL_LAG_SEC
            )
            print(
                f"  {cfd_case} native TS: {hsel:.0f} m | "
                f"N={counts.get(float(hsel), 0)} | root={cfd_root}"
            )

        ts_blocks.append(
            (site, period, hsel, obs_mode, cases_ts)
        )

        for label in MODEL_SERIES_ORDER:
            d = cases_ts.get(label, pd.DataFrame())
            if d is None or d.empty:
                continue
            ts_metric_rows += _v19_ts_metric_rows(
                site, period, label, d, obs_mode, hsel
            )

        ts_exports.append(
            _v19_export_ts_values(
                site, period, hsel, obs_mode, cases_ts
            )
        )

    # -----------------------------------------------------------------
    # PROFILE FIGURES: only 0-250 m, only WS/WD/TI.
    # -----------------------------------------------------------------
    _v19_plot_profiles_combined(
        profile_blocks,
        prof_dir / "Fig_3_1_PROFILE_COMBINED_selected_2x4_0_250m"
    )
    _v19_plot_profiles_individual(
        profile_blocks,
        prof_dir / "individual"
    )

    # -----------------------------------------------------------------
    # TIME-SERIES FIGURES: only selected height/time at each site.
    # -----------------------------------------------------------------
    _v19_plot_timeseries_combined(
        ts_blocks,
        ts_dir / "Fig_3_1_TIMESERIES_COMBINED_selected_2x2"
    )
    _v19_plot_timeseries_individual(
        ts_blocks,
        ts_dir / "individual"
    )

    # -----------------------------------------------------------------
    # PROFILE METRICS: selected 2 periods, WS/WD/TI only.
    # -----------------------------------------------------------------
    pm = pd.DataFrame(profile_metric_rows)
    pm.to_csv(
        profile_metric_dir / "profile_error_metrics_SELECTED.csv",
        index=False, encoding="utf-8-sig"
    )
    if not pm.empty:
        _v19_plot_metric_matrix(
            pm, FINAL_PROFILE_VARS,
            "Profile error metrics — selected periods",
            profile_metric_dir / "Fig_PROFILE_METRICS_COMBINED_4x3"
        )
        for site, _ in FINAL_PROFILE_SELECTION:
            _v19_plot_metric_matrix(
                pm, FINAL_PROFILE_VARS,
                f"Profile error metrics — {site}",
                profile_metric_dir / f"Fig_PROFILE_METRICS_{site.replace(' ','')}_4x3",
                site_filter=site
            )
        _v19_plot_metric_single_panels(
            pm, FINAL_PROFILE_VARS,
            profile_metric_dir / "individual",
            "ProfileMetric"
        )

    # -----------------------------------------------------------------
    # TIME-SERIES METRICS: selected height/time, WS/WD only.
    # -----------------------------------------------------------------
    tm = pd.DataFrame(ts_metric_rows)
    tm.to_csv(
        ts_metric_dir / "timeseries_error_metrics_SELECTED.csv",
        index=False, encoding="utf-8-sig"
    )
    if not tm.empty:
        _v19_plot_metric_matrix(
            tm, FINAL_TS_VARS,
            "Time-series error metrics — selected periods/heights",
            ts_metric_dir / "Fig_TIMESERIES_METRICS_COMBINED_3x2"
        )
        for site, _ in FINAL_PROFILE_SELECTION:
            _v19_plot_metric_matrix(
                tm, FINAL_TS_VARS,
                f"Time-series error metrics — {site}",
                ts_metric_dir / f"Fig_TIMESERIES_METRICS_{site.replace(' ','')}_3x2",
                site_filter=site
            )
        _v19_plot_metric_single_panels(
            tm, FINAL_TS_VARS,
            ts_metric_dir / "individual",
            "TimeseriesMetric"
        )

    # -----------------------------------------------------------------
    # Exact values used in FINAL selected figures/statistics.
    # -----------------------------------------------------------------
    if profile_exports:
        pd.concat(
            [x for x in profile_exports if x is not None and not x.empty],
            ignore_index=True, sort=False
        ).to_csv(
            outroot / "SELECTED_profile_exact_values.csv",
            index=False, encoding="utf-8-sig"
        )

    if ts_exports:
        pd.concat(
            [x for x in ts_exports if x is not None and not x.empty],
            ignore_index=True, sort=False
        ).to_csv(
            outroot / "SELECTED_timeseries_exact_values.csv",
            index=False, encoding="utf-8-sig"
        )

    # Small final-scope audit.  This does NOT remove any unselected path config.
    pd.DataFrame([
        {
            "Mode": FINAL_MODE,
            "Site": "Site 1",
            "Period": "10:00–11:00",
            "Profile_height_range_m": "0-250",
            "Profile_variables": "WS;WD;TI",
            "Timeseries_height_m": 101,
            "Timeseries_variables": "WS;WD",
            "Mile_TI_OBS_method": "",
        },
        {
            "Mode": FINAL_MODE,
            "Site": "Site 2",
            "Period": "04:00–05:00",
            "Profile_height_range_m": "0-250",
            "Profile_variables": "WS;WD;TI",
            "Timeseries_height_m": 100,
            "Timeseries_variables": "WS;WD",
            "Mile_TI_OBS_method": "component_std only",
        },
    ]).to_csv(
        outroot / "FINAL_SELECTION_AUDIT.csv",
        index=False, encoding="utf-8-sig"
    )

    print("\nDONE.")
    print(f"Outputs: {outroot}")
    print("Only lag_fixed10+trim_first10 was run.")
    print("Only Site1 10-11 and Site2 04-05 were plotted/scored.")
    print("Profile: 0-250 m, WS/WD/TI only.")
    print("Time series: Site1 101 m and Site2 100 m, WS/WD only.")
    print("Mile TI OBS: component-STD only.")




# =============================================================================
# V19.6 — TWO TI GROUPS FROM V19.4
# =============================================================================
# This section intentionally starts from v19.4 and makes only the TI workflow
# two-track.  All original data paths, selected periods, lag/trim mode,
# WS/WD processing, time-series plotting, and time-series metrics are retained.
#
# GROUP A — 3D TI
# ----------------
# Use the conventional RMS-per-component 3D intensity:
#
#       TI_3D = sqrt(2*k_3D/3) / U_h
#
# where:
#   CFD       : k_3D = 0.5*(uuR_total + vvR_total + wwR_total)
#   WRF       : k_3D = native WRF TKE file when available
#   Site2 OBS : k_3D = 0.5*(sigma_u^2 + sigma_v^2 + sigma_w^2)
#   Site1 OBS : k_3D proxy = 0.5*(sigma_h^2 + sigma_w^2)
#               (because Site1 provides horizontal-speed SD sigma_h and
#                vertical-velocity SD sigma_w, not independent sigma_u/sigma_v)
#
# GROUP B — anisotropy-projected horizontal TI
# ---------------------------------------------
# First diagnose the ACTUAL horizontal energy fraction, never force 2/3:
#
#       f_h = k_h / k_3D
#
# then:
#
#       TI_H_PROJ = sqrt(f_h * k_3D) / U_h
#
# This is the equivalent RMS of the two horizontal components.
#
# f_h sources:
#   CFD       : (uuR + vvR)/(uuR + vvR + wwR)
#   WRF       : (sigma_u^2 + sigma_v^2)/
#               (sigma_u^2 + sigma_v^2 + sigma_w^2)
#               (ratio only; total magnitude still comes from native WRF TKE)
#   Site2 OBS : same ratio from observed sigma_u/sigma_v/sigma_w
#   Site1 OBS : sigma_h^2/(sigma_h^2 + sigma_w^2)
#
# NOTE:
# The Site1 3D quantity is explicitly an "available-component proxy", because
# sigma_h is the standard deviation of horizontal wind-speed magnitude.
# =============================================================================

TI_GROUPS_V196 = {
    "DIRECT_STD_2D": {
        "obs_tke_col": "MODE_DIRECT_2D_TKE",
        "obs_ti_col": "MODE_DIRECT_2D_TI",
        "obs_tke_err": "MODE_DIRECT_2D_TKE_STD_PROFILE",
        "obs_ti_err": "MODE_DIRECT_2D_TI_STD_PROFILE",
        "dimension": "2D",
        "obs_method": "DIRECT_STD",
        "label": "2D TI — direct OBS STD",
        "tke_label": "2D TKE — direct OBS STD",
        "file_tag": "DIRECT_STD_2D",
    },
    "DIRECT_STD_3D": {
        "obs_tke_col": "MODE_DIRECT_3D_TKE",
        "obs_ti_col": "MODE_DIRECT_3D_TI",
        "obs_tke_err": "MODE_DIRECT_3D_TKE_STD_PROFILE",
        "obs_ti_err": "MODE_DIRECT_3D_TI_STD_PROFILE",
        "dimension": "3D",
        "obs_method": "DIRECT_STD",
        "label": "3D TI — direct OBS STD",
        "tke_label": "3D TKE — direct OBS STD",
        "file_tag": "DIRECT_STD_3D",
    },
    "TIMESERIES_10MIN_STD_2D": {
        "obs_tke_col": "MODE_TS10_2D_TKE",
        "obs_ti_col": "MODE_TS10_2D_TI",
        "obs_tke_err": "MODE_TS10_2D_TKE_STD_PROFILE",
        "obs_ti_err": "MODE_TS10_2D_TI_STD_PROFILE",
        "dimension": "2D",
        "obs_method": "TIMESERIES_10MIN_STD",
        "label": "2D TI — 10-min time-series STD",
        "tke_label": "2D TKE — 10-min time-series STD",
        "file_tag": "TIMESERIES_10MIN_STD_2D",
    },
    "TIMESERIES_10MIN_STD_3D": {
        "obs_tke_col": "MODE_TS10_3D_TKE",
        "obs_ti_col": "MODE_TS10_3D_TI",
        "obs_tke_err": "MODE_TS10_3D_TKE_STD_PROFILE",
        "obs_ti_err": "MODE_TS10_3D_TI_STD_PROFILE",
        "dimension": "3D",
        "obs_method": "TIMESERIES_10MIN_STD",
        "label": "3D TI — 10-min time-series STD",
        "tke_label": "3D TKE — 10-min time-series STD",
        "file_tag": "TIMESERIES_10MIN_STD_3D",
    },
    "LEGACY": {
        "col": "TI",
        "err": "TI_STD_PROFILE",
        "tke_col": "TKE",
        "tke_err": "TKE_STD_PROFILE",
        "dimension": "MATLAB_ORIGINAL",
        "obs_method": "MATLAB_ORIGINAL",
        "label": "MATLAB original TI",
        "tke_label": "MATLAB original TKE",
        "file_tag": "LEGACY_MATLAB_ORIGINAL",
    },
}


def _v8_group_keys_for_method(method: str) -> List[str]:
    if method == "MODE_ALIGNED":
        return [
            "DIRECT_STD_2D",
            "DIRECT_STD_3D",
            "TIMESERIES_10MIN_STD_2D",
            "TIMESERIES_10MIN_STD_3D",
        ]
    if method == "LEGACY_MATLAB_ORIGINAL":
        return ["LEGACY"]
    raise ValueError(method)


def _v9_group_supported_for_site(site: str, group_key: str) -> bool:
    if site == "Site 1" and group_key.startswith("TIMESERIES_10MIN_STD"):
        return False
    return True


def _v196_safe_ratio(num, den):
    num = np.asarray(num, float)
    den = np.asarray(den, float)
    out = np.full(np.broadcast(num, den).shape, np.nan, dtype=float)
    good = np.isfinite(num) & np.isfinite(den) & (den > 1e-12)
    out[good] = num[good] / den[good]
    return np.clip(out, 0.0, 1.0)


def _v196_ti3d_from_k(k3d, ws):
    k3d = np.asarray(k3d, float)
    ws = np.asarray(ws, float)
    out = np.full(np.broadcast(k3d, ws).shape, np.nan, dtype=float)
    good = np.isfinite(k3d) & np.isfinite(ws) & (np.abs(ws) > 1e-12)
    out[good] = np.sqrt(np.maximum(2.0*k3d[good]/3.0, 0.0)) / np.abs(ws[good])
    return out


def _v196_ti_projected_from_k_fh(k3d, fh, ws):
    k3d = np.asarray(k3d, float)
    fh = np.asarray(fh, float)
    ws = np.asarray(ws, float)
    out = np.full(np.broadcast(k3d, fh, ws).shape, np.nan, dtype=float)
    good = (
        np.isfinite(k3d) & np.isfinite(fh) & np.isfinite(ws)
        & (np.abs(ws) > 1e-12)
    )
    out[good] = (
        np.sqrt(np.maximum(fh[good]*k3d[good], 0.0))
        / np.abs(ws[good])
    )
    return out


# -----------------------------------------------------------------------------
# CFD: derive both groups from Reynolds-stress TOTAL and actual anisotropy.
# -----------------------------------------------------------------------------
_v194_read_les_set_profile = read_les_set_profile_v10


def read_les_set_profile_v196(set_dir: Path) -> pd.DataFrame:
    p = _v194_read_les_set_profile(set_dir).copy()

    k_h = pd.to_numeric(p["TKE_h"], errors="coerce").to_numpy(float)
    k_3d = pd.to_numeric(p["TKE_3D"], errors="coerce").to_numpy(float)
    ws = pd.to_numeric(p["WS"], errors="coerce").to_numpy(float)

    fh = _v196_safe_ratio(k_h, k_3d)
    ti3d = _v196_ti3d_from_k(k_3d, ws)
    tip = _v196_ti_projected_from_k_fh(k_3d, fh, ws)

    p["FH_H"] = fh
    p["K3D_FOR_TI"] = k_3d
    p["TI_3D_GROUP"] = ti3d
    p["TI_PROJECTED"] = tip
    p["TI_3D_SOURCE"] = "CFD Reynolds-stress total: 0.5*(uuR+vvR+wwR)"
    p["FH_SOURCE"] = "CFD anisotropy: (uuR+vvR)/(uuR+vvR+wwR)"
    return p


read_les_set_profile_v10 = read_les_set_profile_v196
read_les_set_profile = read_les_set_profile_v196


def _mean_cfd_profiles_v196(profs: List[pd.DataFrame]) -> pd.DataFrame:
    if not profs:
        return pd.DataFrame()
    zref = profs[0]["z"].to_numpy(float)

    scalar_cols = [
        "WS", "TKE", "TI", "TKE_h", "TI_h", "TKE_3D", "TI_3D",
        "FH_H", "K3D_FOR_TI", "TI_3D_GROUP", "TI_PROJECTED",
    ]
    stack = {k: [] for k in scalar_cols}
    wd_stack = []

    for p in profs:
        z = p["z"].to_numpy(float)
        for k in scalar_cols:
            if k in p.columns:
                stack[k].append(_interp_scalar(z, p[k], zref))
            else:
                stack[k].append(np.full_like(zref, np.nan, dtype=float))

        u, v = uv_from_ws_wd(
            p["WS"].to_numpy(float),
            p["WD"].to_numpy(float)
        )
        ui = _interp_scalar(z, u, zref)
        vi = _interp_scalar(z, v, zref)
        wd_stack.append(
            (270.0 - np.rad2deg(np.arctan2(vi, ui))) % 360.0
        )

    out = {"z": zref}
    for k, arrs in stack.items():
        out[k] = np.nanmean(np.vstack(arrs), axis=0)
    out["WD"] = circular_mean_deg(np.vstack(wd_stack), axis=0)
    return pd.DataFrame(out)


_mean_cfd_profiles = _mean_cfd_profiles_v196


# -----------------------------------------------------------------------------
# WRF: total magnitude from native WRF TKE; anisotropy ratio from U/V/W.
# -----------------------------------------------------------------------------
_v194_mean_wrf_profile = mean_wrf_profile_window_v14


def mean_wrf_profile_window_v196(cfg_lookup, site: str, display_case: str,
                                 start: pd.Timestamp, end: pd.Timestamp,
                                 heights: Sequence[float]) -> pd.DataFrame:
    p = _v194_mean_wrf_profile(
        cfg_lookup, site, display_case, start, end, heights
    )
    if p is None or p.empty:
        return p

    p = p.copy()
    kh_uvw = pd.to_numeric(
        p.get("TKE_from_UVW_horizontal", p.get("TKE_h")),
        errors="coerce"
    ).to_numpy(float)
    k3_uvw = pd.to_numeric(
        p.get("TKE_from_UVW_3D", p.get("TKE_3D")),
        errors="coerce"
    ).to_numpy(float)

    # Actual anisotropy is diagnosed from the U/V/W variability.
    fh = _v196_safe_ratio(kh_uvw, k3_uvw)

    # Total TKE magnitude comes from the native WRF TKE file wherever present.
    if "TKE_native_file" in p.columns:
        k_native = pd.to_numeric(
            p["TKE_native_file"], errors="coerce"
        ).to_numpy(float)
    else:
        k_native = np.full(len(p), np.nan)

    k_total = np.where(np.isfinite(k_native), k_native, k3_uvw)
    ws = pd.to_numeric(p["WS"], errors="coerce").to_numpy(float)

    p["FH_H"] = fh
    p["K3D_FOR_TI"] = k_total
    p["TI_3D_GROUP"] = _v196_ti3d_from_k(k_total, ws)
    p["TI_PROJECTED"] = _v196_ti_projected_from_k_fh(
        k_total, fh, ws
    )
    p["TI_3D_SOURCE"] = np.where(
        np.isfinite(k_native),
        "native WRF TKE file",
        "fallback U/V/W fluctuation TKE"
    )
    p["FH_SOURCE"] = "WRF U/V/W anisotropy over exact analysis window"

    return p


mean_wrf_profile_window_v10 = mean_wrf_profile_window_v196
mean_wrf_profile_window_v13 = mean_wrf_profile_window_v196
mean_wrf_profile_window_v14 = mean_wrf_profile_window_v196


# -----------------------------------------------------------------------------
# OBS time-series augmentation.
# Site1: sigma_h + sigma_w
# Site2: sigma_u + sigma_v + sigma_w
# -----------------------------------------------------------------------------
_v194_read_site1_obs = read_site1_obs_timeseries_v13
_v194_read_site2_obs = read_site2_obs_timeseries_v13


def read_site1_obs_timeseries_v196(period: str,
                                   heights: np.ndarray) -> pd.DataFrame:
    d = _v194_read_site1_obs(period, heights).copy()
    if d.empty:
        return d

    sh = pd.to_numeric(d["WS_STD"], errors="coerce").to_numpy(float)

    # Original v19.4 Site1 TKE_h was 0.5*(sigma_h^2 + sigma_w^2).
    # Recover sigma_w^2 without touching the original workbook reader.
    k_available = pd.to_numeric(
        d["TKE_h"], errors="coerce"
    ).to_numpy(float)
    sum2 = 2.0 * k_available
    sw2 = np.maximum(sum2 - sh**2, 0.0)

    fh = _v196_safe_ratio(sh**2, sum2)
    ws = pd.to_numeric(d["WS"], errors="coerce").to_numpy(float)

    # Treat the available (sigma_h, sigma_w) pair as the Site1 3D proxy.
    k3_proxy = 0.5 * sum2

    d["SIGMA_H"] = sh
    d["SIGMA_W"] = np.sqrt(sw2)
    d["FH_H"] = fh
    d["K3D_FOR_TI"] = k3_proxy
    d["TI_3D_GROUP"] = _v196_ti3d_from_k(k3_proxy, ws)
    d["TI_PROJECTED"] = _v196_ti_projected_from_k_fh(
        k3_proxy, fh, ws
    )
    d["TI_3D_SOURCE"] = "Site1 available-component proxy: 0.5*(sigma_h^2+sigma_w^2)"
    d["FH_SOURCE"] = "Site1 anisotropy proxy: sigma_h^2/(sigma_h^2+sigma_w^2)"
    return d


def read_site2_obs_timeseries_v196(hour: int,
                                   heights: np.ndarray) -> pd.DataFrame:
    d = _v194_read_site2_obs(hour, heights).copy()
    if d.empty:
        return d

    kh = pd.to_numeric(d["TKE_h"], errors="coerce").to_numpy(float)
    k3 = pd.to_numeric(d["TKE_3D"], errors="coerce").to_numpy(float)
    fh = _v196_safe_ratio(kh, k3)
    ws = pd.to_numeric(d["WS"], errors="coerce").to_numpy(float)

    d["FH_H"] = fh
    d["K3D_FOR_TI"] = k3
    d["TI_3D_GROUP"] = _v196_ti3d_from_k(k3, ws)
    d["TI_PROJECTED"] = _v196_ti_projected_from_k_fh(k3, fh, ws)
    d["TI_3D_SOURCE"] = "Site2 OBS: 0.5*(sigma_u^2+sigma_v^2+sigma_w^2)"
    d["FH_SOURCE"] = "Site2 OBS: (sigma_u^2+sigma_v^2)/(sigma_u^2+sigma_v^2+sigma_w^2)"
    return d


read_site1_obs_timeseries_v10 = read_site1_obs_timeseries_v196
read_site1_obs_timeseries = read_site1_obs_timeseries_v196
read_site2_obs_timeseries_v10 = read_site2_obs_timeseries_v196
read_site2_obs_timeseries = read_site2_obs_timeseries_v196


# -----------------------------------------------------------------------------
# OBS full-hour profile: add both TI groups and their uncertainty bars.
# -----------------------------------------------------------------------------
_v194_obs_profile = obs_profile_from_ts_v18


def obs_profile_from_ts_v196(site: str, d: pd.DataFrame,
                             lo: float, hi: float) -> pd.DataFrame:
    out = _v194_obs_profile(site, d, lo, hi)
    if out is None or out.empty:
        return out

    out = out.copy()
    q = _clip_minute(d, lo, hi)

    for idx, rr in out.iterrows():
        h = float(rr["z"])
        g = q[
            np.isclose(
                pd.to_numeric(q["Height"], errors="coerce"),
                h
            )
        ].copy().sort_values("Minute")
        if g.empty:
            continue

        if site == "Site 2" and all(
            c in g.columns for c in ["Ux", "Uy", "Uz"]
        ):
            ux = pd.to_numeric(g["Ux"], errors="coerce").to_numpy(float)
            uy = pd.to_numeric(g["Uy"], errors="coerce").to_numpy(float)
            uz = pd.to_numeric(g["Uz"], errors="coerce").to_numpy(float)
            ws = pd.to_numeric(g["WS"], errors="coerce").to_numpy(float)

            su2 = float(np.nanvar(ux, ddof=0))
            sv2 = float(np.nanvar(uy, ddof=0))
            sw2 = float(np.nanvar(uz, ddof=0))
            k3 = 0.5*(su2 + sv2 + sw2)
            kh = 0.5*(su2 + sv2)
            fh = float(_v196_safe_ratio(
                np.asarray([kh]), np.asarray([k3])
            )[0])
            ws_m = float(np.nanmean(ws))
            ti3 = float(_v196_ti3d_from_k(
                np.asarray([k3]), np.asarray([ws_m])
            )[0])
            tip = float(_v196_ti_projected_from_k_fh(
                np.asarray([k3]), np.asarray([fh]), np.asarray([ws_m])
            )[0])

            out.loc[idx, "K3D_FOR_TI"] = k3
            out.loc[idx, "FH_H"] = fh
            out.loc[idx, "TI_3D_GROUP"] = ti3
            out.loc[idx, "TI_PROJECTED"] = tip

        else:
            # Site1 uses the already augmented sigma_h/sigma_w rows.
            for col in ["K3D_FOR_TI", "FH_H",
                        "TI_3D_GROUP", "TI_PROJECTED"]:
                if col in g.columns:
                    vals = pd.to_numeric(
                        g[col], errors="coerce"
                    ).to_numpy(float)
                    if np.isfinite(vals).any():
                        out.loc[idx, col] = float(np.nanmean(vals))

        # TKE values paired algebraically with the two TI groups.
        k3_val = pd.to_numeric(pd.Series([out.loc[idx, "K3D_FOR_TI"]]), errors="coerce").iloc[0] if "K3D_FOR_TI" in out.columns else np.nan
        fh_val = pd.to_numeric(pd.Series([out.loc[idx, "FH_H"]]), errors="coerce").iloc[0] if "FH_H" in out.columns else np.nan
        out.loc[idx, "TKE_3D_GROUP"] = k3_val
        out.loc[idx, "TKE_PROJECTED"] = fh_val * k3_val if np.isfinite(fh_val) and np.isfinite(k3_val) else np.nan

        if "K3D_FOR_TI" in g.columns:
            k3_series = pd.to_numeric(g["K3D_FOR_TI"], errors="coerce").to_numpy(float)
            k3_f = k3_series[np.isfinite(k3_series)]
            out.loc[idx, "TKE_3D_GROUP_STD_PROFILE"] = float(np.nanstd(k3_f, ddof=0)) if k3_f.size >= 2 else np.nan
            if "FH_H" in g.columns:
                fh_series = pd.to_numeric(g["FH_H"], errors="coerce").to_numpy(float)
                kh_series = fh_series * k3_series
                kh_f = kh_series[np.isfinite(kh_series)]
                out.loc[idx, "TKE_PROJECTED_STD_PROFILE"] = float(np.nanstd(kh_f, ddof=0)) if kh_f.size >= 2 else np.nan

        # Error bar = temporal spread of the corresponding diagnostic
        # over the SAME selected OBS profile window.
        for col, errcol in [
            ("TI_3D_GROUP", "TI_3D_GROUP_STD_PROFILE"),
            ("TI_PROJECTED", "TI_PROJECTED_STD_PROFILE"),
        ]:
            if col in g.columns:
                vals = pd.to_numeric(
                    g[col], errors="coerce"
                ).to_numpy(float)
                finite = vals[np.isfinite(vals)]
                out.loc[idx, errcol] = (
                    float(np.nanstd(finite, ddof=0))
                    if finite.size >= 2 else np.nan
                )

    return out



# =============================================================================
# V9 MODE_ALIGNED OBS TKE/TI MATRIX
# =============================================================================
_v8_obs_profile_from_ts_v196 = obs_profile_from_ts_v196


def _v9_mean_std(a):
    a = np.asarray(a, float)
    a = a[np.isfinite(a)]
    if a.size == 0:
        return np.nan, np.nan
    return float(np.nanmean(a)), (
        float(np.nanstd(a, ddof=0)) if a.size >= 2 else np.nan
    )


def _v9_site2_10min_block_turbulence(g: pd.DataFrame):
    """Six non-overlapping 10-min component-STD blocks from raw Site2 U/V/W."""
    gg = g.copy()
    minute = pd.to_numeric(gg["Minute"], errors="coerce").to_numpy(float)
    keep = np.isfinite(minute) & (minute >= 0.0) & (minute < 60.0)
    gg = gg.loc[keep].copy()
    if gg.empty:
        raise RuntimeError("Site2 10-min turbulence: empty observation support")

    minute = pd.to_numeric(gg["Minute"], errors="coerce").to_numpy(float)
    bin_id = np.floor(minute / 10.0).astype(int)

    k2_list, ti2_list, k3_list, ti3_list, counts = [], [], [], [], []

    for ib in range(6):
        b = gg.loc[bin_id == ib].copy()
        ux = pd.to_numeric(b["Ux"], errors="coerce").to_numpy(float)
        uy = pd.to_numeric(b["Uy"], errors="coerce").to_numpy(float)
        uz = pd.to_numeric(b["Uz"], errors="coerce").to_numpy(float)
        ws = pd.to_numeric(b["WS"], errors="coerce").to_numpy(float)

        good = np.isfinite(ux) & np.isfinite(uy) & np.isfinite(uz) & np.isfinite(ws)
        n = int(np.sum(good))
        counts.append(n)
        if n < 300:
            raise RuntimeError(
                f"Site2 10-min block {ib} has only {n} complete U/V/W/WS samples (<300)"
            )

        ux, uy, uz, ws = ux[good], uy[good], uz[good], ws[good]
        su2 = float(np.nanvar(ux, ddof=0))
        sv2 = float(np.nanvar(uy, ddof=0))
        sw2 = float(np.nanvar(uz, ddof=0))
        ws_m = float(np.nanmean(ws))

        k2 = 0.5 * (su2 + sv2)
        k3 = 0.5 * (su2 + sv2 + sw2)
        ti2 = np.sqrt(max(k2, 0.0)) / max(abs(ws_m), 1e-12)
        ti3 = np.sqrt(max((su2 + sv2 + sw2) / 3.0, 0.0)) / max(abs(ws_m), 1e-12)

        k2_list.append(k2)
        ti2_list.append(ti2)
        k3_list.append(k3)
        ti3_list.append(ti3)

    return {
        "k2": np.asarray(k2_list, float),
        "ti2": np.asarray(ti2_list, float),
        "k3": np.asarray(k3_list, float),
        "ti3": np.asarray(ti3_list, float),
        "counts": counts,
    }


def obs_profile_from_ts_v196(site: str, d: pd.DataFrame,
                             lo: float, hi: float) -> pd.DataFrame:
    """
    Existing validated profile plus MODE_ALIGNED turbulence alternatives.

    Site1:
      DIRECT_STD_2D / DIRECT_STD_3D only.
      Uses workbook-provided sigma_h/sigma_w already carried in the observation
      frame. No time-series STD is recomputed.

    Site2:
      DIRECT_STD_2D / DIRECT_STD_3D use the existing 600-s STD diagnostics in
      the imported observation frame.
      TIMESERIES_10MIN_STD_2D / _3D independently recompute population STD
      within each of six non-overlapping 10-min U/V/W blocks.
    """
    out = _v8_obs_profile_from_ts_v196(site, d, lo, hi)
    if out is None or out.empty:
        return out

    out = out.copy()
    q = _clip_minute(d, lo, hi)

    for idx, rr in out.iterrows():
        h = float(rr["z"])
        g = q[
            np.isclose(pd.to_numeric(q["Height"], errors="coerce"), h)
        ].copy().sort_values("Minute")
        if g.empty:
            continue

        if site == "Site 1":
            sh = pd.to_numeric(g["SIGMA_H"], errors="coerce").to_numpy(float)
            sw = pd.to_numeric(g["SIGMA_W"], errors="coerce").to_numpy(float)
            ws = pd.to_numeric(g["WS"], errors="coerce").to_numpy(float)

            # Available-variable horizontal proxy; sigma_h is NOT sigma_u/sigma_v.
            k2 = 0.5 * sh**2
            ti2 = np.sqrt(np.maximum(k2, 0.0)) / np.maximum(np.abs(ws), 1e-12)

            # Available-component 3D proxy.
            k3 = 0.5 * (sh**2 + sw**2)
            ti3 = np.sqrt(np.maximum(2.0*k3/3.0, 0.0)) / np.maximum(np.abs(ws), 1e-12)

            out.loc[idx, "MODE_DIRECT_2D_TKE"], out.loc[idx, "MODE_DIRECT_2D_TKE_STD_PROFILE"] = _v9_mean_std(k2)
            out.loc[idx, "MODE_DIRECT_2D_TI"], out.loc[idx, "MODE_DIRECT_2D_TI_STD_PROFILE"] = _v9_mean_std(ti2)
            out.loc[idx, "MODE_DIRECT_3D_TKE"], out.loc[idx, "MODE_DIRECT_3D_TKE_STD_PROFILE"] = _v9_mean_std(k3)
            out.loc[idx, "MODE_DIRECT_3D_TI"], out.loc[idx, "MODE_DIRECT_3D_TI_STD_PROFILE"] = _v9_mean_std(ti3)

            for c in [
                "MODE_TS10_2D_TKE", "MODE_TS10_2D_TI",
                "MODE_TS10_3D_TKE", "MODE_TS10_3D_TI",
                "MODE_TS10_2D_TKE_STD_PROFILE", "MODE_TS10_2D_TI_STD_PROFILE",
                "MODE_TS10_3D_TKE_STD_PROFILE", "MODE_TS10_3D_TI_STD_PROFILE",
            ]:
                out.loc[idx, c] = np.nan

            out.loc[idx, "MODE_TURB_SOURCE_DIRECT"] = (
                "Site1 workbook sigma_h + sigma_w; no time-series STD recomputation"
            )
            out.loc[idx, "MODE_TURB_SOURCE_TS10"] = "NOT_USED_FOR_SITE1"

        else:
            # DIRECT route: use the existing observation STD diagnostics already
            # carried in the imported Site2 observation frame.
            k2 = pd.to_numeric(g["TKE_h"], errors="coerce").to_numpy(float)
            ti2 = pd.to_numeric(g["TI_h"], errors="coerce").to_numpy(float)
            k3 = pd.to_numeric(g["TKE_3D"], errors="coerce").to_numpy(float)
            ti3 = pd.to_numeric(g["TI_3D"], errors="coerce").to_numpy(float)

            out.loc[idx, "MODE_DIRECT_2D_TKE"], out.loc[idx, "MODE_DIRECT_2D_TKE_STD_PROFILE"] = _v9_mean_std(k2)
            out.loc[idx, "MODE_DIRECT_2D_TI"], out.loc[idx, "MODE_DIRECT_2D_TI_STD_PROFILE"] = _v9_mean_std(ti2)
            out.loc[idx, "MODE_DIRECT_3D_TKE"], out.loc[idx, "MODE_DIRECT_3D_TKE_STD_PROFILE"] = _v9_mean_std(k3)
            out.loc[idx, "MODE_DIRECT_3D_TI"], out.loc[idx, "MODE_DIRECT_3D_TI_STD_PROFILE"] = _v9_mean_std(ti3)

            b = _v9_site2_10min_block_turbulence(g)
            out.loc[idx, "MODE_TS10_2D_TKE"], out.loc[idx, "MODE_TS10_2D_TKE_STD_PROFILE"] = _v9_mean_std(b["k2"])
            out.loc[idx, "MODE_TS10_2D_TI"], out.loc[idx, "MODE_TS10_2D_TI_STD_PROFILE"] = _v9_mean_std(b["ti2"])
            out.loc[idx, "MODE_TS10_3D_TKE"], out.loc[idx, "MODE_TS10_3D_TKE_STD_PROFILE"] = _v9_mean_std(b["k3"])
            out.loc[idx, "MODE_TS10_3D_TI"], out.loc[idx, "MODE_TS10_3D_TI_STD_PROFILE"] = _v9_mean_std(b["ti3"])
            out.loc[idx, "MODE_TS10_VALID_COUNTS"] = ";".join(map(str, b["counts"]))

            out.loc[idx, "MODE_TURB_SOURCE_DIRECT"] = (
                "Site2 existing 600-s OBS STD diagnostics in imported observation frame"
            )
            out.loc[idx, "MODE_TURB_SOURCE_TS10"] = (
                "Site2 raw U/V/W; six non-overlapping 10-min blocks; ddof=0"
            )

    return out


obs_profile_from_ts_v18 = obs_profile_from_ts_v196

# -----------------------------------------------------------------------------
# Group helpers for reusing the already-validated v19.4 plotting/statistics.
# -----------------------------------------------------------------------------
def _v196_groupify_obs(site: str, obs: pd.DataFrame,
                       group_key: str) -> pd.DataFrame:
    cfg = TI_GROUPS_V196[group_key]
    q = obs.copy()

    if group_key != "LEGACY":
        if not _v9_group_supported_for_site(site, group_key):
            raise ValueError(f"{group_key} is intentionally unsupported for {site}")

        q["TKE"] = pd.to_numeric(q[cfg["obs_tke_col"]], errors="coerce")
        q["TI"] = pd.to_numeric(q[cfg["obs_ti_col"]], errors="coerce")
        q["TKE_STD_PROFILE"] = (
            pd.to_numeric(q[cfg["obs_tke_err"]], errors="coerce")
            if cfg["obs_tke_err"] in q.columns else np.nan
        )
        q["TI_STD_PROFILE"] = (
            pd.to_numeric(q[cfg["obs_ti_err"]], errors="coerce")
            if cfg["obs_ti_err"] in q.columns else np.nan
        )

    if site == "Site 2":
        q["TI_OBS_componentSTD"] = pd.to_numeric(q["TI"], errors="coerce")
        q["TI_OBS_componentSTD_STD_PROFILE"] = (
            pd.to_numeric(q["TI_STD_PROFILE"], errors="coerce")
            if "TI_STD_PROFILE" in q.columns else np.nan
        )
    return q


def _v9_model_2d_columns(q: pd.DataFrame):
    ws = pd.to_numeric(q["WS"], errors="coerce").to_numpy(float)

    if "TKE_h" in q.columns:
        k2 = pd.to_numeric(q["TKE_h"], errors="coerce").to_numpy(float)
    elif "TKE_from_UVW_horizontal" in q.columns:
        k2 = pd.to_numeric(q["TKE_from_UVW_horizontal"], errors="coerce").to_numpy(float)
    else:
        k2 = np.full(len(q), np.nan)

    if "TI_h" in q.columns:
        ti2 = pd.to_numeric(q["TI_h"], errors="coerce").to_numpy(float)
    else:
        ti2 = np.full(len(q), np.nan)

    bad = ~np.isfinite(ti2)
    if np.any(bad):
        ti2[bad] = np.sqrt(np.maximum(k2[bad], 0.0)) / np.maximum(np.abs(ws[bad]), 1e-12)

    return k2, ti2


def _v9_model_3d_columns(q: pd.DataFrame):
    ws = pd.to_numeric(q["WS"], errors="coerce").to_numpy(float)

    if "K3D_FOR_TI" in q.columns:
        k3 = pd.to_numeric(q["K3D_FOR_TI"], errors="coerce").to_numpy(float)
    elif "TKE_3D" in q.columns:
        k3 = pd.to_numeric(q["TKE_3D"], errors="coerce").to_numpy(float)
    else:
        k3 = np.full(len(q), np.nan)

    if "TI_3D_GROUP" in q.columns:
        ti3 = pd.to_numeric(q["TI_3D_GROUP"], errors="coerce").to_numpy(float)
    elif "TI_3D" in q.columns:
        ti3 = pd.to_numeric(q["TI_3D"], errors="coerce").to_numpy(float)
    else:
        ti3 = _v196_ti3d_from_k(k3, ws)

    return k3, ti3


def _v196_groupify_cases(cases: Dict[str, pd.DataFrame],
                         group_key: str) -> Dict[str, pd.DataFrame]:
    cfg = TI_GROUPS_V196[group_key]
    out = {}

    for label, p in cases.items():
        if p is None or p.empty:
            out[label] = p
            continue

        q = p.copy()
        if group_key != "LEGACY":
            if cfg["dimension"] == "2D":
                k, ti = _v9_model_2d_columns(q)
            elif cfg["dimension"] == "3D":
                k, ti = _v9_model_3d_columns(q)
            else:
                raise ValueError(group_key)
            q["TKE"] = k
            q["TI"] = ti

        out[label] = q

    return out


def _v196_metric_rows(site: str, period: str, case: str,
                      model: pd.DataFrame, obs: pd.DataFrame,
                      group_key: str) -> List[Dict[str, object]]:
    rows = _v19_profile_metric_rows(site, period, case, model, obs)
    cfg = TI_GROUPS_V196[group_key]

    for r in rows:
        r["TI_Group"] = group_key
        r["TKE_TI_Dimension"] = cfg["dimension"]
        if r.get("Variable") in ("TKE", "TI"):
            if group_key == "LEGACY":
                r["OBS_Method"] = "LEGACY_MATLAB_ORIGINAL"
            else:
                method_name = cfg["obs_method"]
                if site == "Site 1" and cfg["dimension"] == "2D":
                    method_name += "_Site1_sigma_h_2D_proxy"
                elif site == "Site 1" and cfg["dimension"] == "3D":
                    method_name += "_Site1_sigma_h_sigma_w_3D_proxy"
                elif site == "Site 2":
                    method_name += f"_Site2_{cfg['dimension']}"
                r["OBS_Method"] = method_name
    return rows


# -----------------------------------------------------------------------------
# Profile figure wrappers: same 2x3/individual layouts, only TI title differs.
# -----------------------------------------------------------------------------
def _v196_plot_profiles_combined(blocks, out: Path, group_key: str):
    group_label = TI_GROUPS_V196[group_key]["label"]
    fig, axes = plt.subplots(2, 4, figsize=(20.2, 8.5), squeeze=False)

    for i, (site, period, obs, cases) in enumerate(blocks):
        for j, var in enumerate(FINAL_PROFILE_VARS):
            ax = axes[i, j]
            _v19_plot_profile_panel(
                ax, site, period, obs, cases, var,
                show_legend=(i == 0 and j == 0)
            )
            if i == 0:
                title = {
                    "WS": "Wind speed",
                    "WD": "Wind direction",
                    "TKE": TI_GROUPS_V196[group_key].get("tke_label", "TKE"),
                    "TI": group_label,
                }[var]
                ax.set_title(title)
            if j == 0:
                ax.set_ylabel(f"{site}, {period}\nHeight AGL (m)")
            else:
                ax.set_ylabel("Height AGL (m)")

    fig.tight_layout(pad=1.25, w_pad=1.45, h_pad=1.55)
    save_fig(fig, out)


def _v196_plot_profiles_individual(blocks, outdir: Path,
                                   group_key: str):
    outdir = safe_mkdir(outdir)
    group_label = TI_GROUPS_V196[group_key]["label"]

    for site, period, obs, cases in blocks:
        safe = f"{site.replace(' ','')}_{period.replace(':','').replace('–','_')}"

        fig, axes = plt.subplots(1, 4, figsize=(19.8, 5.4), squeeze=False)
        for j, var in enumerate(FINAL_PROFILE_VARS):
            ax = axes[0, j]
            _v19_plot_profile_panel(
                ax, site, period, obs, cases, var,
                show_legend=(j == 0)
            )
            ax.set_ylabel("Height AGL (m)")
            ax.set_title({
                "WS": "Wind speed",
                "WD": "Wind direction",
                "TKE": TI_GROUPS_V196[group_key].get("tke_label", "TKE"),
                "TI": group_label,
            }[var])

        fig.suptitle(f"{site}, {period}")
        fig.tight_layout(rect=(0, 0, 1, 0.955), pad=1.20, w_pad=1.35)
        save_fig(
            fig,
            outdir / f"Profile_{safe}_WS_WD_TKE_{TI_GROUPS_V196[group_key]['file_tag']}"
        )

        for var in FINAL_PROFILE_VARS:
            fig1, ax1 = plt.subplots(1, 1, figsize=(5.7, 5.5))
            _v19_plot_profile_panel(
                ax1, site, period, obs, cases, var,
                show_legend=True
            )
            ax1.set_ylabel("Height AGL (m)")
            var_title = group_label if var == "TI" else (TI_GROUPS_V196[group_key].get("tke_label", "TKE") if var == "TKE" else var)
            ax1.set_title(f"{site}, {period} — {var_title}")
            fig1.tight_layout()
            save_fig(
                fig1,
                outdir / f"Profile_{safe}_{var}_{TI_GROUPS_V196[group_key]['file_tag']}"
            )


def _v196_export_profile_values(site: str, period: str,
                                obs: pd.DataFrame,
                                cases: Dict[str, pd.DataFrame],
                                group_key: str) -> pd.DataFrame:
    obs_g = _v196_groupify_obs(site, obs, group_key)
    cases_g = _v196_groupify_cases(cases, group_key)
    out = _v19_export_profile_values(
        site, period, obs_g, cases_g
    )
    out["TI_Group"] = group_key
    return out


# -----------------------------------------------------------------------------
# FINAL selected runner.
# Time series is intentionally left on the v19.4 WS/WD workflow.
# -----------------------------------------------------------------------------
def main_v196_selected():
    ref_cfg = p1_cfg_lookup()

    outroot = safe_mkdir(
        Path(__file__).resolve().parent
        / "paper2_3_1_outputs_v19_6_TWO_TI_GROUPS"
    )
    prof_dir = safe_mkdir(outroot / "profiles")
    ts_dir = safe_mkdir(outroot / "timeseries")
    metric_dir = safe_mkdir(outroot / "metrics")
    profile_metric_dir = safe_mkdir(metric_dir / "profile")
    ts_metric_dir = safe_mkdir(metric_dir / "timeseries")

    print("=" * 110)
    print("Paper 2 Section 3.1 — V19.6 TWO TI GROUPS (based on v19.4)")
    print("Mode: lag_fixed10+trim_first10 ONLY")
    print("Profile: Site1 10:00-11:00 + Site2 04:00-05:00 | 0-250 m | WS/WD/TI")
    print("TI Group A: 3D TI = sqrt(2*k3D/3)/Uh")
    print("TI Group B: anisotropy-projected horizontal TI = sqrt(f_h*k3D)/Uh")
    print("CFD k3D: Reynolds-stress TOTAL")
    print("WRF k3D: native WRF TKE; f_h from WRF U/V/W anisotropy")
    print("Site2 OBS: sigma_u/sigma_v/sigma_w")
    print("Site1 OBS: sigma_h + sigma_w available-component proxy")
    print("Time-series WS/WD: UNCHANGED from v19.4")
    print("=" * 110)

    profile_blocks_raw = []
    ts_blocks = []
    ts_metric_rows = []
    ts_exports = []

    lo_min, hi_min = _mode_window_minutes(
        FINAL_MODE, FINAL_LAG_SEC
    )

    for site, period in FINAL_PROFILE_SELECTION:
        print(f"\n[SELECTED] {site} {period}")
        start_abs, end_abs = PERIOD_BOUNDS[(site, period)]
        start_mode = start_abs + pd.Timedelta(minutes=float(lo_min))
        end_mode = start_abs + pd.Timedelta(minutes=float(hi_min))
        tcfg = TIMESERIES_CFG[(site, period)]

        heights_all = np.asarray(
            SITE1_HEIGHTS if site == "Site 1" else SITE2_HEIGHTS,
            float
        )

        if site == "Site 1":
            obs_raw_profile = read_site1_obs_timeseries_v10(
                tcfg["obs_period"], heights_all
            )
        else:
            obs_raw_profile = read_site2_obs_timeseries_v10(
                tcfg["obs_hour"], heights_all
            )

        # Profile OBS remains full original 1 h for BOTH TI groups.
        obs_prof = obs_profile_from_ts_v196(
            site, obs_raw_profile, 0.0, 60.0
        )

        cases_prof = {}
        metric_prof_exact = {}

        for display_case in ["WRF", "WRF+Nudging"]:
            p_plot = mean_wrf_profile_window_v10(
                ref_cfg, site, display_case,
                start_mode, end_mode, WRF_PROFILE_GRID
            )
            if p_plot is not None and not p_plot.empty:
                cases_prof[display_case] = p_plot

            p_metric = mean_wrf_profile_window_v10(
                ref_cfg, site, display_case,
                start_mode, end_mode,
                obs_prof["z"].to_numpy(float)
            )
            if p_metric is not None and not p_metric.empty:
                metric_prof_exact[display_case] = p_metric

        for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
            cfg = CASE_CFG[(site, period, cfd_case)]
            p_cfd, root, used_ids, used_centers = mean_les_profile_v10(
                cfg, FINAL_MODE, FINAL_LAG_SEC
            )
            if p_cfd is not None and not p_cfd.empty:
                cases_prof[cfd_case] = p_cfd
                metric_prof_exact[cfd_case] = p_cfd
            print(
                f"  {cfd_case}: sets={used_ids} | "
                f"centers={used_centers} | root={root}"
            )

        profile_blocks_raw.append(
            (site, period, obs_prof, cases_prof, metric_prof_exact)
        )

        # -------------------------------------------------------------
        # Time series — EXACTLY the v19.4 selected WS/WD workflow.
        # -------------------------------------------------------------
        hsel = FINAL_TS_HEIGHT[(site, period)]
        if site == "Site 1":
            obs_raw_ts = read_site1_obs_timeseries_v10(
                tcfg["obs_period"], np.asarray([hsel], float)
            )
        else:
            obs_raw_ts = read_site2_obs_timeseries_v10(
                tcfg["obs_hour"], np.asarray([hsel], float)
            )
        obs_mode = apply_mode_to_timeseries(
            "OBS", obs_raw_ts, FINAL_MODE, FINAL_LAG_SEC
        )

        cases_ts = {}
        for display_case in ["WRF", "WRF+Nudging"]:
            d_raw = read_wrf_raw_window(
                ref_cfg, site, display_case,
                [hsel], start_abs, end_abs
            )
            d_min = wrf_raw_to_minute_frame(
                d_raw, display_case, [hsel], start_abs
            )
            cases_ts[display_case] = apply_mode_to_timeseries(
                display_case, d_min, FINAL_MODE, FINAL_LAG_SEC
            )

        for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
            ccfg = CFD_NATIVE_CFG[(site, period, cfd_case)]
            d_cfd, cfd_root, counts = read_cfd_native_timeseries(
                ccfg["roots"], [hsel], ccfg["solver_t0"],
                window_seconds=3600.0
            )
            cases_ts[cfd_case] = apply_mode_to_timeseries(
                cfd_case, d_cfd, FINAL_MODE, FINAL_LAG_SEC
            )
            print(
                f"  {cfd_case} native TS: {hsel:.0f} m | "
                f"N={counts.get(float(hsel), 0)} | root={cfd_root}"
            )

        ts_blocks.append(
            (site, period, hsel, obs_mode, cases_ts)
        )

        for label in MODEL_SERIES_ORDER:
            d = cases_ts.get(label, pd.DataFrame())
            if d is None or d.empty:
                continue
            ts_metric_rows += _v19_ts_metric_rows(
                site, period, label, d, obs_mode, hsel
            )

        ts_exports.append(
            _v19_export_ts_values(
                site, period, hsel, obs_mode, cases_ts
            )
        )

    # -----------------------------------------------------------------
    # TWO profile/metric groups.
    # -----------------------------------------------------------------
    all_profile_exports = []

    for group_key, group_cfg in TI_GROUPS_V196.items():
        print(f"\n[TI GROUP] {group_key}: {group_cfg['label']}")

        g_prof_dir = safe_mkdir(
            prof_dir / group_cfg["file_tag"]
        )
        g_metric_dir = safe_mkdir(
            profile_metric_dir / group_cfg["file_tag"]
        )

        blocks = []
        metric_rows = []

        for site, period, obs_prof, cases_prof, metric_exact in profile_blocks_raw:
            obs_g = _v196_groupify_obs(
                site, obs_prof, group_key
            )
            cases_g = _v196_groupify_cases(
                cases_prof, group_key
            )
            metric_g = _v196_groupify_cases(
                metric_exact, group_key
            )

            blocks.append(
                (site, period, obs_g, cases_g)
            )

            for label in MODEL_SERIES_ORDER:
                p = metric_g.get(label, pd.DataFrame())
                if p is None or p.empty:
                    continue
                metric_rows += _v196_metric_rows(
                    site, period, label,
                    p, obs_g, group_key
                )

            all_profile_exports.append(
                _v196_export_profile_values(
                    site, period,
                    obs_prof, cases_prof,
                    group_key
                )
            )

        # Profiles: combination + individual panels.
        _v196_plot_profiles_combined(
            blocks,
            g_prof_dir
            / f"Fig_3_1_PROFILE_COMBINED_{group_cfg['file_tag']}_2x4_0_250m",
            group_key
        )
        _v196_plot_profiles_individual(
            blocks,
            g_prof_dir / "individual",
            group_key
        )

        # Profile metrics: same v19.4 layout, rows=WS/WD/TI,
        # columns=MAE/RMSE/r.
        pm = pd.DataFrame(metric_rows)
        pm.to_csv(
            g_metric_dir
            / f"profile_error_metrics_{group_cfg['file_tag']}.csv",
            index=False, encoding="utf-8-sig"
        )

        if not pm.empty:
            _v19_plot_metric_matrix(
                pm, FINAL_PROFILE_VARS,
                f"Profile error metrics — {group_cfg['label']}",
                g_metric_dir
                / f"Fig_PROFILE_METRICS_COMBINED_{group_cfg['file_tag']}_4x3"
            )
            for site, _ in FINAL_PROFILE_SELECTION:
                _v19_plot_metric_matrix(
                    pm, FINAL_PROFILE_VARS,
                    f"Profile error metrics — {site} — {group_cfg['label']}",
                    g_metric_dir
                    / f"Fig_PROFILE_METRICS_{site.replace(' ','')}_{group_cfg['file_tag']}_4x3",
                    site_filter=site
                )
            _v19_plot_metric_single_panels(
                pm, FINAL_PROFILE_VARS,
                g_metric_dir / "individual",
                f"ProfileMetric_{group_cfg['file_tag']}"
            )

    # -----------------------------------------------------------------
    # Time series and time-series metrics: unchanged from v19.4.
    # -----------------------------------------------------------------
    _v19_plot_timeseries_combined(
        ts_blocks,
        ts_dir / "Fig_3_1_TIMESERIES_COMBINED_selected_2x2"
    )
    _v19_plot_timeseries_individual(
        ts_blocks,
        ts_dir / "individual"
    )

    tm = pd.DataFrame(ts_metric_rows)
    tm.to_csv(
        ts_metric_dir / "timeseries_error_metrics_SELECTED.csv",
        index=False, encoding="utf-8-sig"
    )
    if not tm.empty:
        _v19_plot_metric_matrix(
            tm, FINAL_TS_VARS,
            "Time-series error metrics — selected periods/heights",
            ts_metric_dir / "Fig_TIMESERIES_METRICS_COMBINED_2x3"
        )
        for site, _ in FINAL_PROFILE_SELECTION:
            _v19_plot_metric_matrix(
                tm, FINAL_TS_VARS,
                f"Time-series error metrics — {site}",
                ts_metric_dir
                / f"Fig_TIMESERIES_METRICS_{site.replace(' ','')}_2x3",
                site_filter=site
            )
        _v19_plot_metric_single_panels(
            tm, FINAL_TS_VARS,
            ts_metric_dir / "individual",
            "TimeseriesMetric"
        )

    # -----------------------------------------------------------------
    # Exact-value exports and explicit TI definition audit.
    # -----------------------------------------------------------------
    if all_profile_exports:
        pd.concat(
            [x for x in all_profile_exports if x is not None and not x.empty],
            ignore_index=True, sort=False
        ).to_csv(
            outroot / "SELECTED_profile_exact_values_TWO_TI_GROUPS.csv",
            index=False, encoding="utf-8-sig"
        )

    if ts_exports:
        pd.concat(
            [x for x in ts_exports if x is not None and not x.empty],
            ignore_index=True, sort=False
        ).to_csv(
            outroot / "SELECTED_timeseries_exact_values.csv",
            index=False, encoding="utf-8-sig"
        )

    pd.DataFrame([
        {
            "Source": "CFD",
            "k3D": "0.5*(uuR+vvR+wwR), Reynolds-stress total",
            "fh": "(uuR+vvR)/(uuR+vvR+wwR)",
            "TI_3D": "sqrt(2*k3D/3)/Uh",
            "TI_projected": "sqrt(fh*k3D)/Uh",
            "Note": "No isotropic 2/3 fraction imposed",
        },
        {
            "Source": "WRF",
            "k3D": "native WRF TKE file; fallback U/V/W fluctuation TKE only if file unavailable",
            "fh": "(var(U)+var(V))/(var(U)+var(V)+var(W)) over exact analysis window",
            "TI_3D": "sqrt(2*k3D/3)/Uh",
            "TI_projected": "sqrt(fh*k3D)/Uh",
            "Note": "TKE magnitude and anisotropy source are intentionally separated",
        },
        {
            "Source": "Site2 OBS",
            "k3D": "0.5*(sigma_u^2+sigma_v^2+sigma_w^2)",
            "fh": "(sigma_u^2+sigma_v^2)/(sigma_u^2+sigma_v^2+sigma_w^2)",
            "TI_3D": "sqrt(2*k3D/3)/Uh",
            "TI_projected": "sqrt(fh*k3D)/Uh",
            "Note": "Full three-component observation",
        },
        {
            "Source": "Site1 OBS",
            "k3D": "0.5*(sigma_h^2+sigma_w^2), available-component proxy",
            "fh": "sigma_h^2/(sigma_h^2+sigma_w^2)",
            "TI_3D": "sqrt(2*k3D/3)/Uh",
            "TI_projected": "sqrt(fh*k3D)/Uh",
            "Note": "sigma_h is horizontal wind-speed-magnitude SD; not independent sigma_u/sigma_v",
        },
    ]).to_csv(
        outroot / "TI_DEFINITION_AUDIT_TWO_GROUPS.csv",
        index=False, encoding="utf-8-sig"
    )

    print("\nDONE.")
    print(f"Outputs: {outroot}")
    print("Profile TI outputs are split into:")
    print("  1) TI3D")
    print("  2) TI_PROJECTED")
    print("WS/WD time-series workflow remains unchanged from v19.4.")



# =============================================================================
# V19.6 FONT-SCI V3 OVERRIDE — ALL FOUR PERIODS x TWO PROCESSING METHODS
# =============================================================================
# Added at the user's request without changing the validated v19.6 TI definitions,
# source paths, line styles, fonts, or MODE_ALIGNED logic.
#
# Processing methods:
#   1) MODE_ALIGNED
#      - exactly the v19.6 / v18.1 rule: lag_fixed10+trim_first10
#      - OBS profile = complete original 1 h
#      - WRF/WRF+Nudging profile = 10–50 min mode support
#      - CFD profile = mode-aware set-slot selection
#
#   2) LEGACY_MATLAB_ORIGINAL
#      - reproduces the original MATLAB/PPT profile support used before the
#        common-support experiment.
#      - Site 1 legacy support is 10:20–11:00 / 15:20–16:00 and uses the
#        MATLAB-confirmed four CFD profile sets.
#      - Site 2 legacy support is the original unshifted 1-h profile and six
#        10-min profile sets.  The historical label LEGACY_MATLAB_ORIGINAL is kept
#        for consistency even though Site 2 is not literally one set.
#
# IMPORTANT: the dual-method branch below applies to PROFILE figures/statistics.
# Time-series output remains the validated MODE_ALIGNED workflow; it is expanded
# to all four site-period windows but no synthetic "legacy time series" is made.
# =============================================================================

V31_ALL4_SELECTION = [
    ("Site 1", "10:00–11:00"),
    ("Site 1", "15:00–16:00"),
    ("Site 2", "04:00–05:00"),
    ("Site 2", "20:00–21:00"),
]

V5_PLOT_PAIRS = [
    ("PAIR1_S1_1000_1100_S2_0400_0500",
     [("Site 1", "10:00–11:00"), ("Site 2", "04:00–05:00")]),
    ("PAIR2_S1_1500_1600_S2_2000_2100",
     [("Site 1", "15:00–16:00"), ("Site 2", "20:00–21:00")]),
]

V31_TS_HEIGHT = {
    ("Site 1", "10:00–11:00"): 101.0,
    ("Site 1", "15:00–16:00"): 101.0,
    ("Site 2", "04:00–05:00"): 100.0,
    ("Site 2", "20:00–21:00"): 100.0,
}

# Exact profile support recovered from the original Paper-2 MATLAB/PPT workflow.
V31_LEGACY_SUPPORT_MIN = {
    ("Site 1", "10:00–11:00"): (20.0, 60.0),
    ("Site 1", "15:00–16:00"): (20.0, 60.0),
    ("Site 2", "04:00–05:00"): (0.0, 60.0),
    ("Site 2", "20:00–21:00"): (0.0, 60.0),
}

V31_LEGACY_CFD_SET_IDS = {
    ("Site 1", "10:00–11:00", "WRF-CFD"):
        ["12590", "13190", "13790", "14390"],
    ("Site 1", "10:00–11:00", "WRF-Nudge-CFD"):
        ["12590", "13190", "13790", "14400"],
    ("Site 1", "15:00–16:00", "WRF-CFD"):
        ["1790", "2390", "2990", "3600"],
    ("Site 1", "15:00–16:00", "WRF-Nudge-CFD"):
        ["1790", "2390", "2990", "3600"],
    ("Site 2", "04:00–05:00", "WRF-CFD"):
        ["4190", "4790", "5390", "5990", "6590", "7190"],
    ("Site 2", "04:00–05:00", "WRF-Nudge-CFD"):
        ["4100", "4700", "5300", "5900", "6500", "7100"],
    ("Site 2", "20:00–21:00", "WRF-CFD"):
        ["4190", "4790", "5390", "5990", "6590", "7190"],
    ("Site 2", "20:00–21:00", "WRF-Nudge-CFD"):
        ["4190", "4790", "5390", "5990", "6590", "7190"],
}

# -----------------------------------------------------------------------------
# Rechecked against the user-supplied original MATLAB cases (Case1A/Case3A/
# Case1B/Case3B) and the validated v19.6/v18.1 MODE_ALIGNED rule.
#
# IMPORTANT distinction:
#   * The IDs below are the EXPECTED MODE_ALIGNED CFD profile sets before any
#     filesystem-level skipping of missing folders/files.
#   * MODE_ALIGNED is not the same thing as the original MATLAB legacy mean.
#     It uses v19.6: six nominal 10-min slots -> shift CFD by -10 min -> trim
#     the first 10 min of the common support.  Therefore the 3rd-6th nominal
#     slots are retained.
#   * Site 1 happens to retain the same four CFD sets as the original MATLAB
#     legacy mean, but OBS/WRF support is still different between the methods.
#
# Original MATLAB cross-check for Site 1:
#   Case1A: cfd_sets includes 11990/12590/13190/13790/14390/(15000), and the
#           legacy mean explicitly averages CFD(2:5) -> 12590/13190/13790/14390.
#   Case3A: cfd_sets = 11980/12590/13190/13790/14400, and the legacy mean
#           explicitly averages CFD(2:5) -> 12590/13190/13790/14400.
#   Case1B/3B: cfd_sets = 1190/1790/2390/2990/3600, and the legacy mean
#               averages CFD(2:5) -> 1790/2390/2990/3600.
#
# Site 2 uses the six original unshifted MATLAB profile sets for LEGACY, while
# MODE_ALIGNED retains nominal slots 3-6 after the v19.6 lag/trim operation.
# -----------------------------------------------------------------------------
V31_MODE_ALIGNED_EXPECTED_CFD_SET_IDS = {
    ("Site 1", "10:00–11:00", "WRF-CFD"):
        ["12590", "13190", "13790", "14390"],
    ("Site 1", "10:00–11:00", "WRF-Nudge-CFD"):
        ["12590", "13190", "13790", "14400"],
    ("Site 1", "15:00–16:00", "WRF-CFD"):
        ["1790", "2390", "2990", "3600"],
    ("Site 1", "15:00–16:00", "WRF-Nudge-CFD"):
        ["1790", "2390", "2990", "3600"],
    ("Site 2", "04:00–05:00", "WRF-CFD"):
        ["5390", "5990", "6590", "7190"],
    ("Site 2", "04:00–05:00", "WRF-Nudge-CFD"):
        ["5300", "5900", "6500", "7100"],
    ("Site 2", "20:00–21:00", "WRF-CFD"):
        ["5390", "5990", "6590", "7190"],
    ("Site 2", "20:00–21:00", "WRF-Nudge-CFD"):
        ["5390", "5990", "6590", "7190"],
}


def _v31_expected_mode_ids_from_cfg(case_cfg: dict) -> List[str]:
    """Reproduce the v19.6 slot-selection logic without reading files."""
    ids = [str(x) for x in case_cfg["set_ids"]]
    centers = 5.0 + 10.0 * np.arange(len(ids), dtype=float)
    shifted = centers - float(FINAL_LAG_SEC) / 60.0
    overlap_end = max(0.0, 60.0 - float(FINAL_LAG_SEC) / 60.0)
    overlap_start = TRIM_FIRST10_MIN
    keep = (shifted >= overlap_start) & (shifted <= overlap_end)
    return [sid for sid, flag in zip(ids, keep) if bool(flag)]


def _v31_validate_expected_mode_mapping() -> pd.DataFrame:
    """Fail early if a later CASE_CFG edit silently changes MODE_ALIGNED mapping."""
    rows = []
    for key, expected in V31_MODE_ALIGNED_EXPECTED_CFD_SET_IDS.items():
        actual = _v31_expected_mode_ids_from_cfg(CASE_CFG[key])
        ok = actual == list(expected)
        rows.append({
            "Site": key[0],
            "Period": key[1],
            "Series": key[2],
            "Expected_MODE_ALIGNED_sets": ";".join(expected),
            "Derived_from_current_CASE_CFG": ";".join(actual),
            "Mapping_OK": bool(ok),
            "Note": (
                "Expected IDs are checked before filesystem-level skipping. "
                "If a configured set folder/file is absent, runtime audit may contain fewer actually used sets."
            ),
        })
        if not ok:
            raise RuntimeError(
                f"MODE_ALIGNED set mapping changed for {key}: expected {expected}, derived {actual}"
            )
    return pd.DataFrame(rows)




def _v8_is_confirmed_optional_cfd_set(root: Path, sid: str) -> bool:
    """Return True only for the user-confirmed missing Site-2 04 WRF-CFD set 5990.

    This is intentionally narrow:
      - set ID must be 5990
      - ordinary Site-2 04 without-nudging WRF-CFD root
      - NOT a mod_k_inflow case
    No other set is silently optional.
    """
    s = str(root).replace("\\", "/").lower()
    return (
        str(sid) == "5990"
        and "mile_2023_09_17_04_les_k_new_method_suc_without_nudging_wrf" in s
        and "mod_k_inflow" not in s
    )


def _v8_log_optional_missing_set(site: str, period: str, series: str,
                                 set_dir: Path, detail: str) -> None:
    _v8_log_event(
        "OPTIONAL_MISSING",
        "CFD_PROFILE_SET",
        site=site,
        period=period,
        series=series,
        source=str(set_dir),
        detail=detail,
    )


def _v31_exact_cfd_profile(case_cfg: dict, exact_set_ids: Sequence[str]):
    """Read the requested legacy CFD profile sets.

    Every requested set is required EXCEPT the single user-confirmed optional
    Site-2 04:00–05:00 ordinary WRF-CFD set 5990. If that one is absent, it is
    explicitly logged and skipped. No other missing set is allowed.
    """
    root = resolve_path(case_cfg["roots"], kind="LES sets root", required=True)
    profs, used = [], []
    requested = [str(x) for x in exact_set_ids]

    for sid in requested:
        set_dir = root / sid
        try:
            p = read_les_set_profile_v10(set_dir)
            if p is None or p.empty:
                raise RuntimeError(f"Empty CFD profile set: {set_dir}")
            profs.append(p)
            used.append(sid)
            _v8_log_event(
                "OK", "CFD_PROFILE_SET",
                source=str(set_dir),
                detail="legacy requested set"
            )
        except Exception as exc:
            if _v8_is_confirmed_optional_cfd_set(root, sid):
                _v8_log_optional_missing_set(
                    "Site 2", "04:00–05:00", "WRF-CFD", set_dir,
                    f"Confirmed by user: set 5990 is absent and must be skipped. "
                    f"Original read error: {type(exc).__name__}: {exc}"
                )
                continue
            _v8_log_failure("CFD_PROFILE_SET", exc, source=str(set_dir))
            _v8_flush_read_audits()
            raise

    expected_used = [
        sid for sid in requested
        if not (_v8_is_confirmed_optional_cfd_set(root, sid) and not (root / sid).exists())
    ]
    if used != expected_used:
        raise RuntimeError(
            f"Legacy CFD set mismatch after optional-set policy: "
            f"requested={requested}, expected_used={expected_used}, used={used}"
        )
    if not profs:
        raise RuntimeError(f"No valid CFD profile sets remained under {root}")

    return _mean_cfd_profiles_v196(profs), str(root), used

def _v31_obs_raw_all_heights(site: str, period: str, tcfg: dict) -> pd.DataFrame:
    heights_all = np.asarray(
        SITE1_HEIGHTS if site == "Site 1" else SITE2_HEIGHTS,
        float,
    )
    if site == "Site 1":
        return read_site1_obs_timeseries_v10(tcfg["obs_period"], heights_all)
    return read_site2_obs_timeseries_v10(tcfg["obs_hour"], heights_all)


def _v8_circular_std_deg(values) -> float:
    """Circular population standard deviation in degrees (self-contained)."""
    x = np.asarray(values, float)
    x = x[np.isfinite(x)]
    if x.size < 2:
        return np.nan
    rad = np.deg2rad(x)
    c = float(np.mean(np.cos(rad)))
    s = float(np.mean(np.sin(rad)))
    R = float(np.hypot(c, s))
    R = min(max(R, 1e-12), 1.0)
    return float(np.rad2deg(np.sqrt(max(-2.0 * np.log(R), 0.0))))


def _v8_read_site1_obs_profile_matlab(period: str) -> pd.DataFrame:
    """Exact legacy Site-1 mean mapping from supplied MATLAB replay: 63:66 / 93:96."""
    f = resolve_path(SITE1_OBS_CANDIDATES, kind="Site-1 observation workbook")
    raw = pd.read_excel(
        f, sheet_name=SITE1_OBS_SHEET, header=None, skiprows=1,
        nrows=144, usecols="H:DT", engine="openpyxl"
    )
    base = _excel_col_to_num("H")
    def c(letter: str) -> np.ndarray:
        j = _excel_col_to_num(letter) - base
        return pd.to_numeric(raw.iloc[:, j], errors="coerce").to_numpy(float)

    speed_cols = ["H","R","AB","AL","AV","BF","BP","BZ","CJ","CT","DD","DN"]
    ustd_cols  = ["I","S","AC","AM","AW","BG","BQ","CA","CK","CU","DE","DO"]
    dir_cols   = ["L","V","AF","AP","AZ","BJ","BT","CD","CN","CX","DH","DR"]
    vstd_cols  = ["N","X","AH","AR","BB","BL","BV","CF","CP","CZ","DJ","DT"]
    ws = np.column_stack([c(x) for x in speed_cols])
    us = np.column_stack([c(x) for x in ustd_cols])
    wd = np.column_stack([c(x) for x in dir_cols])
    vs = np.column_stack([c(x) for x in vstd_cols])

    if str(period).startswith("10"):
        idx = np.arange(62, 66)  # MATLAB 63:66
    elif str(period).startswith("15"):
        idx = np.arange(92, 96)  # MATLAB 93:96
    else:
        raise ValueError("Site-1 period must start with 10 or 15")

    ws_m = np.nanmean(ws[idx], axis=0)
    wd_m = np.asarray([circular_mean_deg(wd[idx, j]) for j in range(wd.shape[1])], float)
    us_m = np.nanmean(us[idx], axis=0)
    vs_m = np.nanmean(vs[idx], axis=0)
    tke = 0.5 * (us_m**2 + vs_m**2)
    ti = np.sqrt((us_m**2 + vs_m**2) / np.maximum(ws_m**2, 1e-12) / 3.0)

    # Error bars do NOT alter the legacy means: temporal spread over the exact
    # four MATLAB-selected 10-min bins. This definition is written to the audit.
    ws_std = np.nanstd(ws[idx], axis=0, ddof=0)
    wd_std = np.asarray([_v8_circular_std_deg(wd[idx, j]) for j in range(wd.shape[1])], float)
    tke_inst = 0.5*(us[idx]**2 + vs[idx]**2)
    ti_inst = np.sqrt((us[idx]**2 + vs[idx]**2) / np.maximum(ws[idx]**2, 1e-12) / 3.0)

    return pd.DataFrame({
        "z": SITE1_HEIGHTS, "WS": ws_m, "WD": wd_m,
        "TKE": tke, "TI": ti,
        "WS_STD_PROFILE": ws_std,
        "WD_STD_PROFILE": wd_std,
        "TKE_STD_PROFILE": np.nanstd(tke_inst, axis=0, ddof=0),
        "TI_STD_PROFILE": np.nanstd(ti_inst, axis=0, ddof=0),
        "LEGACY_OBS_RULE": "MATLAB rows 63:66 / 93:96; exact legacy mean",
        "LEGACY_STD_RULE": "temporal population std across those exact four 10-min bins",
    })


def _v8_read_site2_obs_profile_matlab(hour: int) -> pd.DataFrame:
    """Exact supplied MATLAB row windows; legacy TKE/TI are horizontal (u,v)."""
    f = resolve_path(SITE2_OBS_CANDIDATES, kind="Site-2 observation workbook")
    q0 = _excel_col_to_num("Q") - 1
    needed_abs = []
    for j in range(12):
        b = q0 + 8*j
        needed_abs.extend([b+0, b+1, b+2, b+3, b+4])
    needed_abs += [_excel_col_to_num("DI")-1, _excel_col_to_num("DJ")-1, _excel_col_to_num("DK")-1]
    needed_abs = sorted(set(needed_abs))
    df = pd.read_excel(
        f, sheet_name=SITE2_OBS_SHEET, header=None, skiprows=12, nrows=86399,
        usecols=needed_abs, engine="openpyxl"
    )
    pos = {src: i for i, src in enumerate(needed_abs)}
    matlab_windows = {4: (14400, 18000), 20: (71999, 75599)}
    if int(hour) not in matlab_windows:
        raise ValueError(f"No locked MATLAB legacy window for Site2 hour={hour}")
    i1_m, i2_m = matlab_windows[int(hour)]
    sel = np.arange(i1_m-1, i2_m, dtype=int)
    sel = sel[(sel >= 0) & (sel < len(df))]
    expected_n = i2_m - i1_m + 1
    if sel.size != expected_n:
        raise RuntimeError(f"Site2 MATLAB row window truncated: expected {expected_n}, got {sel.size}")

    rows = []
    for j, h in enumerate(SITE2_HEIGHTS):
        b = q0 + 8*j
        vals = [pd.to_numeric(df.iloc[:, pos[b+off]], errors="coerce").to_numpy(float)[sel] for off in range(5)]
        ws, wd, ux, uy, uz = vals
        ws_mean = float(np.nanmean(ws))
        wd_mean = float(circular_mean_deg(wd))
        su = float(np.nanstd(ux, ddof=0)); sv = float(np.nanstd(uy, ddof=0))
        tke = 0.5*(su**2 + sv**2)
        ti = float(np.sqrt((su**2 + sv**2) / max(ws_mean**2, 1e-12) / 2.0))
        rows.append({
            "z": float(h), "WS": ws_mean, "WD": wd_mean, "TKE": tke, "TI": ti,
            "WS_STD_PROFILE": float(np.nanstd(ws, ddof=0)),
            "WD_STD_PROFILE": _v8_circular_std_deg(wd),
            # The supplied legacy MATLAB replay defines one aggregate TKE/TI
            # for the full row window; it does not define a second uncertainty
            # statistic for them. Keep NaN rather than inventing one.
            "TKE_STD_PROFILE": np.nan,
            "TI_STD_PROFILE": np.nan,
            "LEGACY_OBS_RULE": f"MATLAB rows {i1_m}:{i2_m} inclusive; horizontal TKE/TI",
            "LEGACY_STD_RULE": "WS/WD temporal std only; legacy TKE/TI errorbar not invented",
        })
    return pd.DataFrame(rows)


def _v8_make_wrf_matlab_legacy(p: pd.DataFrame) -> pd.DataFrame:
    """One legacy WRF turbulence definition: locked native TKE + 3D RMS TI."""
    if p is None or p.empty:
        return p
    q = p.copy()
    if "K3D_FOR_TI" in q.columns:
        k = pd.to_numeric(q["K3D_FOR_TI"], errors="coerce").to_numpy(float)
    elif "TKE_native_file" in q.columns:
        k = pd.to_numeric(q["TKE_native_file"], errors="coerce").to_numpy(float)
    elif "TKE_3D" in q.columns:
        k = pd.to_numeric(q["TKE_3D"], errors="coerce").to_numpy(float)
    else:
        k = pd.to_numeric(q.get("TKE", np.nan), errors="coerce").to_numpy(float)
    ws = pd.to_numeric(q["WS"], errors="coerce").to_numpy(float)
    q["TKE"] = k
    q["TI"] = _v196_ti3d_from_k(k, ws)
    return q


def _v8_make_cfd_matlab_legacy(p: pd.DataFrame) -> pd.DataFrame:
    """Exact legacy CFD turbulence columns from R total: 3D TKE and 3D TI."""
    if p is None or p.empty:
        return p
    q = p.copy()
    if "TKE_3D" in q.columns:
        q["TKE"] = pd.to_numeric(q["TKE_3D"], errors="coerce")
    if "TI_3D" in q.columns:
        q["TI"] = pd.to_numeric(q["TI_3D"], errors="coerce")
    return q


def _v31_build_profile_method(ref_cfg, method: str, site: str, period: str,
                              obs_raw: pd.DataFrame):
    """Return obs profile, display cases, exact-metric cases, and audit rows."""
    start_abs, end_abs = PERIOD_BOUNDS[(site, period)]
    audit = []

    if method == "MODE_ALIGNED":
        lo_min, hi_min = _mode_window_minutes(FINAL_MODE, FINAL_LAG_SEC)
        wrf_lo, wrf_hi = float(lo_min), float(hi_min)
        obs_lo, obs_hi = 0.0, 60.0
        start_wrf = start_abs + pd.Timedelta(minutes=wrf_lo)
        end_wrf = start_abs + pd.Timedelta(minutes=wrf_hi)
        obs_prof = obs_profile_from_ts_v196(site, obs_raw, obs_lo, obs_hi)
    elif method == "LEGACY_MATLAB_ORIGINAL":
        wrf_lo, wrf_hi = V31_LEGACY_SUPPORT_MIN[(site, period)]
        obs_lo, obs_hi = wrf_lo, wrf_hi
        start_wrf = start_abs + pd.Timedelta(minutes=float(wrf_lo))
        end_wrf = start_abs + pd.Timedelta(minutes=float(wrf_hi))
        # Strict replay of the supplied MATLAB observation mapping; one TI only.
        if site == "Site 1":
            obs_prof = _v8_read_site1_obs_profile_matlab(period)
        else:
            obs_prof = _v8_read_site2_obs_profile_matlab(int(start_abs.hour))
    else:
        raise ValueError(method)

    cases_plot: Dict[str, pd.DataFrame] = {}
    cases_metric: Dict[str, pd.DataFrame] = {}

    # WRF / WRF+Nudging use the method-specific time support.
    for display_case in ["WRF", "WRF+Nudging"]:
        try:
            p_plot = mean_wrf_profile_window_v10(
                ref_cfg, site, display_case,
                start_wrf, end_wrf, WRF_PROFILE_GRID,
            )
            if method == "LEGACY_MATLAB_ORIGINAL":
                p_plot = _v8_make_wrf_matlab_legacy(p_plot)
            if p_plot is None or p_plot.empty:
                raise RuntimeError("WRF display profile is empty; required data cannot be dropped")
            cases_plot[display_case] = p_plot

            p_metric = mean_wrf_profile_window_v10(
                ref_cfg, site, display_case,
                start_wrf, end_wrf,
                obs_prof["z"].to_numpy(float),
            )
            if method == "LEGACY_MATLAB_ORIGINAL":
                p_metric = _v8_make_wrf_matlab_legacy(p_metric)
            if p_metric is None or p_metric.empty:
                raise RuntimeError("WRF metric profile is empty; required data cannot be dropped")
            cases_metric[display_case] = p_metric
            _v8_log_event("OK", "PROFILE_WRF", site, period, display_case,
                          detail=f"method={method}; window={start_wrf}..{end_wrf}")

            audit.append({
                "Processing_Method": method,
                "Site": site,
                "Period": period,
                "Series": display_case,
                "Data_Type": "WRF",
                "OBS_support_min": f"{obs_lo:g}-{obs_hi:g}",
                "WRF_support_min": f"{wrf_lo:g}-{wrf_hi:g}",
                "CFD_set_ids_used": "",
                "CFD_nominal_centers_min": "",
                "Root": "",
                "Note": "WRF profile uses method-specific absolute UTC+8 window.",
            })
        except Exception as exc:
            _v8_log_failure("PROFILE_WRF", exc, site, period, display_case,
                            source=f"method={method}; window={start_wrf}..{end_wrf}")
            _v8_flush_read_audits()
            raise

    # CFD profiles.
    for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
        cfg = CASE_CFG[(site, period, cfd_case)]
        try:
            if method == "MODE_ALIGNED":
                p, root, used_ids, used_centers = mean_les_profile_v10(
                    cfg, FINAL_MODE, FINAL_LAG_SEC
                )
                note = "v19.6 mode-aware set-slot selection."
            else:
                exact = V31_LEGACY_CFD_SET_IDS[(site, period, cfd_case)]
                p, root, used_ids = _v31_exact_cfd_profile(cfg, exact)
                used_centers = []
                note = (
                    "Original MATLAB/PPT unshifted profile selection; "
                    "Site1 uses 10:20-11:00 / 15:20-16:00; "
                    "Site2 uses original full-hour unshifted sets."
                )

            if method == "LEGACY_MATLAB_ORIGINAL":
                p = _v8_make_cfd_matlab_legacy(p)
            if p is None or p.empty:
                raise RuntimeError("CFD profile is empty; required data cannot be dropped")
            cases_plot[cfd_case] = p
            cases_metric[cfd_case] = p
            _v8_log_event("OK", "PROFILE_CFD", site, period, cfd_case,
                          source=root, detail=f"method={method}; sets={used_ids}")

            audit.append({
                "Processing_Method": method,
                "Site": site,
                "Period": period,
                "Series": cfd_case,
                "Data_Type": "CFD",
                "OBS_support_min": f"{obs_lo:g}-{obs_hi:g}",
                "WRF_support_min": f"{wrf_lo:g}-{wrf_hi:g}",
                "CFD_set_ids_used": ";".join(map(str, used_ids)),
                "CFD_nominal_centers_min": ";".join(f"{x:g}" for x in used_centers),
                "Root": root,
                "Note": note,
            })
            print(
                f"  [{method}] {site} {period} {cfd_case}: "
                f"sets={used_ids} | centers={used_centers} | root={root}"
            )
        except Exception as exc:
            _v8_log_failure("PROFILE_CFD", exc, site, period, cfd_case,
                            source=str(CASE_CFG[(site, period, cfd_case)].get("roots", [])))
            _v8_flush_read_audits()
            raise

    # OBS audit row.
    audit.insert(0, {
        "Processing_Method": method,
        "Site": site,
        "Period": period,
        "Series": "OBS",
        "Data_Type": "OBS",
        "OBS_support_min": f"{obs_lo:g}-{obs_hi:g}",
        "WRF_support_min": "",
        "CFD_set_ids_used": "",
        "CFD_nominal_centers_min": "",
        "Root": "",
        "Note": "OBS profile support follows the selected processing method.",
    })

    return obs_prof, cases_plot, cases_metric, audit


def _v31_plot_profiles_4x3(blocks, out: Path, group_key: str, method: str):
    """Four site-period rows x WS/WD/TI, preserving the FONT_SCI_v2 panel style."""
    group_label = TI_GROUPS_V196[group_key]["label"]
    fig, axes = plt.subplots(4, 4, figsize=(20.2, 15.8), squeeze=False)

    for i, (site, period, obs, cases) in enumerate(blocks):
        for j, var in enumerate(FINAL_PROFILE_VARS):
            ax = axes[i, j]
            _v19_plot_profile_panel(
                ax, site, period, obs, cases, var,
                show_legend=(i == 0 and j == 0),
            )
            if i == 0:
                ax.set_title({
                    "WS": "Wind speed",
                    "WD": "Wind direction",
                    "TKE": TI_GROUPS_V196[group_key].get("tke_label", "TKE"),
                    "TI": group_label,
                }[var])
            if j == 0:
                ax.set_ylabel(f"{site}, {period}\nHeight AGL (m)")
            else:
                ax.set_ylabel("Height AGL (m)")

    fig.suptitle(method.replace("_", " "), y=0.998, fontsize=15.0)
    fig.tight_layout(rect=(0, 0, 1, 0.988), pad=1.25, w_pad=1.45, h_pad=1.55)
    save_fig(fig, out)


def _v31_plot_profiles_by_site(blocks, outdir: Path, group_key: str, method: str):
    outdir = safe_mkdir(outdir)
    for site in ["Site 1", "Site 2"]:
        sb = [b for b in blocks if b[0] == site]
        if len(sb) != 2:
            continue
        # Existing v19.6 2x3 routine exactly matches two periods per site.
        _v196_plot_profiles_combined(
            sb,
            outdir / f"Fig_PROFILE_{site.replace(' ','')}_{method}_{TI_GROUPS_V196[group_key]['file_tag']}_2x4_0_250m",
            group_key,
        )


def _v31_add_method_column(df: pd.DataFrame, method: str) -> pd.DataFrame:
    if df is None or df.empty:
        return df
    q = df.copy()
    q.insert(0, "Processing_Method", method)
    return q


def _v5_pair_blocks(blocks, members):
    wanted = set(members)
    return [b for b in blocks if (b[0], b[1]) in wanted]


def _v5_plot_profile_pairs(blocks, outdir: Path, group_key: str, method: str):
    outdir = safe_mkdir(outdir)
    for tag, members in V5_PLOT_PAIRS:
        pb = _v5_pair_blocks(blocks, members)
        if len(pb) == 2:
            _v196_plot_profiles_combined(
                pb,
                outdir / f"Fig_PROFILE_{tag}_{method}_{TI_GROUPS_V196[group_key]['file_tag']}_2x4_0_250m",
                group_key,
            )


def _v5_plot_timeseries_pairs(blocks, outdir: Path):
    outdir = safe_mkdir(outdir)
    for tag, members in V5_PLOT_PAIRS:
        pb = _v5_pair_blocks(blocks, members)
        if len(pb) == 2:
            _v19_plot_timeseries_combined(pb, outdir / f"Fig_TIMESERIES_{tag}_2x2")


def _v5_pair_metric_subset(df: pd.DataFrame, members):
    if df is None or df.empty:
        return pd.DataFrame()
    mask = np.zeros(len(df), dtype=bool)
    for site, period in members:
        mask |= (
            (df["Site"].astype(str) == site)
            & (df["Period"].astype(str) == period)
        ).to_numpy(bool)
    return df.loc[mask].copy()


def _v8_check_path(checks: List[Dict[str, object]], kind: str, path: Path,
                   site: str = "", period: str = "", series: str = "",
                   require_file: Optional[bool] = None) -> None:
    p = Path(path)
    exists = p.is_file() if require_file is True else (p.is_dir() if require_file is False else p.exists())
    row = {
        "Kind": kind, "Site": site, "Period": period, "Series": series,
        "Path": str(p), "Exists": bool(exists),
    }
    checks.append(row)
    if exists:
        _v8_log_event("OK", "PREFLIGHT", site, period, series, str(p), kind)
    else:
        exc = FileNotFoundError(f"Required {kind} does not exist: {p}")
        _v8_log_failure("PREFLIGHT", exc, site, period, series, str(p))


def _v8_preflight_all_sources(ref_cfg, outroot: Path) -> pd.DataFrame:
    checks: List[Dict[str, object]] = []
    _v8_set_audit_outdir(outroot)

    # Exact H-drive observations.
    _v8_check_path(checks, "OBS workbook", Path(SITE1_OBS_CANDIDATES[0]), "Site 1", series="OBS", require_file=True)
    _v8_check_path(checks, "OBS workbook", Path(SITE2_OBS_CANDIDATES[0]), "Site 2", series="OBS", require_file=True)

    # Locked WRF TKE files.
    for (site, period, case), p in FINAL_WRF_TKE_PATHS.items():
        _v8_check_path(checks, "WRF TKE", Path(p), site, period, case, require_file=True)

    # Site-1 exact MATLAB-mapped U/V/W/Z/HGT files.
    for (site, period, case), cfg in YUSHE_WRF_MATLAB_CFG.items():
        if (site, period) not in set(V31_ALL4_SELECTION):
            continue
        for key in ["U", "V", "W", "Z", "HGT"]:
            _v8_check_path(checks, f"WRF {key}", Path(cfg[key]), site, period, case, require_file=True)

    # Site-2 WRF source directories used by the Paper-1 verified reader.
    for display_case in ["WRF", "WRF+Nudging"]:
        ref_case = WRF_DISPLAY_TO_REF[display_case]
        cfg = ref_cfg[("Site 2", ref_case)]
        for iseg, seg in enumerate(cfg.segments):
            bd = Path(P1__segment_base_dir(cfg, seg))
            _v8_check_path(checks, f"Site2 WRF segment dir {iseg}", bd, "Site 2", "04/20", display_case, require_file=False)

    # Main CFD profile sets: check the UNION required by MODE_ALIGNED and LEGACY.
    for site, period in V31_ALL4_SELECTION:
        for case in ["WRF-CFD", "WRF-Nudge-CFD"]:
            cfg = CASE_CFG[(site, period, case)]
            root = resolve_path(cfg["roots"], kind="LES sets root", required=False)
            if root is None:
                # log every configured candidate to make correction easy
                for cand in cfg["roots"]:
                    _v8_check_path(checks, "CFD sets root candidate", Path(cand), site, period, case, require_file=False)
                continue
            _v8_check_path(checks, "CFD sets root", root, site, period, case, require_file=False)
            required_ids = set(V31_LEGACY_CFD_SET_IDS[(site, period, case)]) | set(V31_MODE_ALIGNED_EXPECTED_CFD_SET_IDS[(site, period, case)])
            for sid in sorted(required_ids, key=float):
                sd = root / str(sid)

                if _v8_is_confirmed_optional_cfd_set(root, str(sid)) and not sd.exists():
                    checks.append({
                        "Kind": "CFD set dir",
                        "Site": site,
                        "Period": period,
                        "Series": case,
                        "Path": str(sd),
                        "Exists": False,
                        "Requirement": "OPTIONAL_CONFIRMED_MISSING",
                    })
                    _v8_log_optional_missing_set(
                        site, period, case, sd,
                        "Confirmed by user: ordinary Site2 04 WRF-CFD set 5990 does not exist; skip it."
                    )
                    # Do not generate duplicate file-level failures beneath a missing optional directory.
                    continue

                _v8_check_path(checks, "CFD set dir", sd, site, period, case, require_file=False)
                _v8_check_path(checks, "CFD U profile", sd / "radir_U_UMean.csv", site, period, case, require_file=True)
                _v8_check_path(checks, "CFD R profile", sd / "radir_RMean_uuMean_uuRTotal.csv", site, period, case, require_file=True)

    # Extra Site2 04 mod_k_inflow group: all six legacy sets are required.
    if "SITE2_MODK_CASE_CFG" in globals():
        for case, cfg in SITE2_MODK_CASE_CFG.items():
            root = resolve_path(cfg["roots"], kind="mod_k_inflow LES sets root", required=False)
            if root is None:
                for cand in cfg["roots"]:
                    _v8_check_path(checks, "mod_k_inflow sets root candidate", Path(cand), "Site 2", "04:00–05:00", case, require_file=False)
                continue
            _v8_check_path(checks, "mod_k_inflow sets root", root, "Site 2", "04:00–05:00", case, require_file=False)
            for sid in cfg["set_ids"]:
                sd = root / str(sid)
                _v8_check_path(checks, "mod_k_inflow CFD set dir", sd, "Site 2", "04:00–05:00", case, require_file=False)
                _v8_check_path(checks, "mod_k_inflow CFD U profile", sd / "radir_U_UMean.csv", "Site 2", "04:00–05:00", case, require_file=True)
                _v8_check_path(checks, "mod_k_inflow CFD R profile", sd / "radir_RMean_uuMean_uuRTotal.csv", "Site 2", "04:00–05:00", case, require_file=True)

    df = pd.DataFrame(checks)
    df.to_csv(outroot / "00_DATA_SOURCE_PREFLIGHT.csv", index=False, encoding="utf-8-sig")
    _v8_flush_read_audits()
    if V8_READ_FAILURES:
        raise RuntimeError(
            f"Preflight found {len(V8_READ_FAILURES)} missing/failed required inputs. "
            f"See {outroot / '00_FAILED_DATA_READS.txt'}"
        )
    return df


def main_v31_dual_method_all4():
    ref_cfg = p1_cfg_lookup()

    outroot = safe_mkdir(
        Path(__file__).resolve().parent
        / "P2S31_v94"
    )
    _v8_set_audit_outdir(outroot)
    _v8_preflight_all_sources(ref_cfg, outroot)

    # Preflight: lock the MODE_ALIGNED set mapping to the rechecked v19.6 rule.
    mode_map_audit = _v31_validate_expected_mode_mapping()
    mode_map_audit.to_csv(
        outroot / "MODE_ALIGNED_EXPECTED_SET_MAPPING_RECHECKED.csv",
        index=False, encoding="utf-8-sig",
    )
    profile_root = safe_mkdir(outroot / "profiles")
    metric_root = safe_mkdir(outroot / "metrics" / "profile")
    ts_root = safe_mkdir(outroot / "timeseries_MODE_ALIGNED")
    ts_metric_root = safe_mkdir(outroot / "metrics" / "timeseries_MODE_ALIGNED")

    print("=" * 120)
    print("Paper 2 Section 3.1 — V19.6 FONT SCI V3 | ALL FOUR PERIODS | TWO PROFILE METHODS")
    print("Periods: Site1 10-11, Site1 15-16, Site2 04-05, Site2 20-21")
    print("Methods: MODE_ALIGNED + LEGACY_MATLAB_ORIGINAL")
    print("MODE_ALIGNED = exact v19.6 lag_fixed10+trim_first10 profile rule")
    print("LEGACY_MATLAB_ORIGINAL = original MATLAB/PPT profile support")
    print("MODE_ALIGNED: Site1 DIRECT_STD 2D/3D; Site2 DIRECT_STD + TIMESERIES_10MIN_STD, each 2D/3D")
    print("LEGACY_MATLAB_ORIGINAL: strict original MATLAB branch; not split into the MODE_ALIGNED matrix")
    print("Main time series = WS/WD MODE_ALIGNED; TKE is added to PROFILE plots/statistics only because validated native CFD TS Reynolds-stress TKE is unavailable")
    print("=" * 120)

    method_blocks_raw = {
        "MODE_ALIGNED": [],
        "LEGACY_MATLAB_ORIGINAL": [],
    }
    audit_rows = []

    # Pre-read each OBS hour once, then build both profile methods from the same raw source.
    for site, period in V31_ALL4_SELECTION:
        tcfg = TIMESERIES_CFG[(site, period)]
        obs_raw = _v31_obs_raw_all_heights(site, period, tcfg)

        for method in ["MODE_ALIGNED", "LEGACY_MATLAB_ORIGINAL"]:
            obs_prof, cases_plot, cases_metric, aud = _v31_build_profile_method(
                ref_cfg, method, site, period, obs_raw
            )
            method_blocks_raw[method].append(
                (site, period, obs_prof, cases_plot, cases_metric)
            )
            audit_rows.extend(aud)

    # -----------------------------------------------------------------
    # Profiles + profile metrics for BOTH processing methods and BOTH TI groups.
    # -----------------------------------------------------------------
    all_profile_exports = []
    all_profile_metrics = []

    for method, raw_blocks in method_blocks_raw.items():
        method_profile_root = safe_mkdir(profile_root / method)
        method_metric_root = safe_mkdir(metric_root / method)

        for group_key in _v8_group_keys_for_method(method):
            group_cfg = TI_GROUPS_V196[group_key]
            group_profile_dir = safe_mkdir(method_profile_root / group_cfg["file_tag"])
            group_metric_dir = safe_mkdir(method_metric_root / group_cfg["file_tag"])

            blocks = []
            metric_rows = []

            for site, period, obs_prof, cases_plot, cases_metric in raw_blocks:
                if not _v9_group_supported_for_site(site, group_key):
                    continue
                obs_g = _v196_groupify_obs(site, obs_prof, group_key)
                cases_g = _v196_groupify_cases(cases_plot, group_key)
                metric_g = _v196_groupify_cases(cases_metric, group_key)
                blocks.append((site, period, obs_g, cases_g))

                for label in MODEL_SERIES_ORDER:
                    p = metric_g.get(label, pd.DataFrame())
                    if p is None or p.empty:
                        continue
                    rr = _v196_metric_rows(
                        site, period, label, p, obs_g, group_key
                    )
                    for x in rr:
                        x["Processing_Method"] = method
                    metric_rows.extend(rr)

                ex = _v196_export_profile_values(
                    site, period, obs_prof, cases_plot, group_key
                )
                if ex is not None and not ex.empty:
                    ex.insert(0, "Processing_Method", method)
                    all_profile_exports.append(ex)

            # DIRECT_STD groups contain all four periods.
            # Site2 10-min STD groups intentionally contain Site2 only.
            if len(blocks) == 4:
                _v31_plot_profiles_4x3(
                    blocks,
                    group_profile_dir / f"Fig_PROFILE_ALL4_{method}_{group_cfg['file_tag']}_4x4_0_250m",
                    group_key, method,
                )
                _v5_plot_profile_pairs(
                    blocks, group_profile_dir / "paper_pairs", group_key, method
                )
            _v31_plot_profiles_by_site(
                blocks, group_profile_dir / "by_site", group_key, method
            )
            _v196_plot_profiles_individual(
                blocks, group_profile_dir / "individual", group_key
            )

            pm = pd.DataFrame(metric_rows)
            pm.to_csv(
                group_metric_dir / f"profile_error_metrics_{method}_{group_cfg['file_tag']}.csv",
                index=False, encoding="utf-8-sig",
            )
            all_profile_metrics.append(pm)

            if not pm.empty:
                _v19_plot_metric_matrix(
                    pm, FINAL_PROFILE_VARS,
                    f"Profile error metrics — {method} — {group_cfg['label']}",
                    group_metric_dir / f"Fig_PROFILE_METRICS_ALL4_{method}_{group_cfg['file_tag']}_4x3",
                )
                for site in ["Site 1", "Site 2"]:
                    _v19_plot_metric_matrix(
                        pm, FINAL_PROFILE_VARS,
                        f"Profile error metrics — {site} — {method} — {group_cfg['label']}",
                        group_metric_dir / f"Fig_PROFILE_METRICS_{site.replace(' ','')}_{method}_{group_cfg['file_tag']}_4x3",
                        site_filter=site,
                    )
                available_members = set(
                    zip(pm["Site"].astype(str), pm["Period"].astype(str))
                )
                for pair_tag, members in V5_PLOT_PAIRS:
                    # Paper-pair figures are meaningful only when both members
                    # of the requested pair exist in this turbulence group.
                    # Site2-only TIMESERIES_10MIN_STD groups therefore skip
                    # these cross-site pair figures instead of producing a
                    # misleading/partial pair.
                    if not all((str(s), str(p)) in available_members for s, p in members):
                        continue
                    pair_df = _v5_pair_metric_subset(pm, members)
                    _v19_plot_metric_matrix(
                        pair_df, FINAL_PROFILE_VARS,
                        f"Profile error metrics — {pair_tag} — {method} — {group_cfg['label']}",
                        group_metric_dir / "paper_pairs" / f"Fig_PROFILE_METRICS_{pair_tag}_{method}_{group_cfg['file_tag']}_4x3",
                    )
                _v19_plot_metric_single_panels(
                    pm, FINAL_PROFILE_VARS,
                    group_metric_dir / "individual",
                    f"ProfileMetric_{method}_{group_cfg['file_tag']}",
                )

    # Combined profile tables for direct method-to-method comparison.
    if all_profile_exports:
        pd.concat(all_profile_exports, ignore_index=True, sort=False).to_csv(
            outroot / "PROFILE_EXACT_VALUES_ALL4_METHOD_SPECIFIC_TKE_TI.csv",
            index=False, encoding="utf-8-sig",
        )
    if all_profile_metrics:
        pd.concat([x for x in all_profile_metrics if x is not None and not x.empty],
                  ignore_index=True, sort=False).to_csv(
            outroot / "PROFILE_METRICS_ALL4_METHOD_SPECIFIC_TKE_TI.csv",
            index=False, encoding="utf-8-sig",
        )

    pd.DataFrame(audit_rows).to_csv(
        outroot / "PROFILE_PROCESSING_AUDIT_ALL4_BOTH_METHODS.csv",
        index=False, encoding="utf-8-sig",
    )

    (outroot / "MODE_ALIGNED_TKE_TI_DEFINITIONS.txt").write_text(
        "Paper 2 Section 3.1 — MODE_ALIGNED TKE/TI definitions\\n"
        "======================================================\\n\\n"
        "LEGACY_MATLAB_ORIGINAL is separate and keeps the strict historical MATLAB branch.\\n\\n"
        "MODE_ALIGNED / Site 1\\n"
        "  DIRECT_STD_2D: workbook sigma_h only; NO time-series STD recomputation.\\n"
        "  DIRECT_STD_3D: workbook sigma_h + sigma_w; NO time-series STD recomputation.\\n"
        "  No TIMESERIES_10MIN_STD groups are generated for Site 1.\\n\\n"
        "MODE_ALIGNED / Site 2\\n"
        "  DIRECT_STD_2D / DIRECT_STD_3D: use existing 600-s OBS STD diagnostics.\\n"
        "  TIMESERIES_10MIN_STD_2D / _3D: raw 1-Hz U/V/W split into six non-overlapping 10-min bins;\\n"
        "    population STD ddof=0 is calculated independently in each bin.\\n"
        "    Profile mean = mean of six block diagnostics; error bar = std across six blocks.\\n\\n"
        "2D model side: horizontal TKE/TI.\\n"
        "3D model side: total TKE/3D TI; WRF uses native TKE magnitude where available.\\n",
        encoding="utf-8"
    )

    # -----------------------------------------------------------------
    # MODE_ALIGNED WS/WD time series — same validated v19.4/v19.6 rule,
    # now generated for all four periods.  This is intentionally NOT duplicated
    # under LEGACY_MATLAB_ORIGINAL because the old profile workflow does not define a
    # consistent second native time-series transformation for all four periods.
    # -----------------------------------------------------------------
    ts_blocks, ts_metric_rows, ts_exports, ts_audit = [], [], [], []

    for site, period in V31_ALL4_SELECTION:
        start_abs, end_abs = PERIOD_BOUNDS[(site, period)]
        tcfg = TIMESERIES_CFG[(site, period)]
        hsel = V31_TS_HEIGHT[(site, period)]

        if site == "Site 1":
            obs_raw_ts = read_site1_obs_timeseries_v10(
                tcfg["obs_period"], np.asarray([hsel], float)
            )
        else:
            obs_raw_ts = read_site2_obs_timeseries_v10(
                tcfg["obs_hour"], np.asarray([hsel], float)
            )
        obs_mode = apply_mode_to_timeseries(
            "OBS", obs_raw_ts, FINAL_MODE, FINAL_LAG_SEC
        )

        cases_ts = {}
        for display_case in ["WRF", "WRF+Nudging"]:
            try:
                d_raw = read_wrf_raw_window(
                    ref_cfg, site, display_case,
                    [hsel], start_abs, end_abs
                )
                d_min = wrf_raw_to_minute_frame(
                    d_raw, display_case, [hsel], start_abs
                )
                cases_ts[display_case] = apply_mode_to_timeseries(
                    display_case, d_min, FINAL_MODE, FINAL_LAG_SEC
                )
            except Exception as exc:
                _v8_log_failure("TIMESERIES_WRF", exc, site, period, display_case)
                _v8_flush_read_audits()
                raise

        for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
            try:
                ccfg = CFD_NATIVE_CFG[(site, period, cfd_case)]
                d_cfd, cfd_root, counts = read_cfd_native_timeseries(
                    ccfg["roots"], [hsel], ccfg["solver_t0"],
                    window_seconds=3600.0,
                )
                d_mode = apply_mode_to_timeseries(
                    cfd_case, d_cfd, FINAL_MODE, FINAL_LAG_SEC
                )
                cases_ts[cfd_case] = d_mode
                ts_audit.append({
                    "Processing_Method": "MODE_ALIGNED",
                    "Site": site,
                    "Period": period,
                    "Series": cfd_case,
                    "Height_m": hsel,
                    "Native_count": counts.get(float(hsel), 0),
                    "Root": cfd_root,
                    "Final_N": int(len(d_mode)),
                    "Status": "OK",
                    "Note": "",
                })
            except Exception as exc:
                # Native CFD WS/WD time series are a separate optional diagnostic.
                # Do NOT reconstruct them from 10-min profile sets and do NOT
                # substitute another height/case.  If the exact native series
                # at the requested height is absent, record it explicitly and
                # continue.  Profile figures/statistics remain strict and are
                # unaffected.
                cases_ts[cfd_case] = pd.DataFrame()
                ccfg = CFD_NATIVE_CFG[(site, period, cfd_case)]
                _v8_log_event(
                    "OPTIONAL_MISSING",
                    "TIMESERIES_CFD_NATIVE",
                    site=site,
                    period=period,
                    series=cfd_case,
                    source=str(ccfg["roots"]),
                    detail=f"{type(exc).__name__}: {exc}",
                )
                ts_audit.append({
                    "Processing_Method": "MODE_ALIGNED",
                    "Site": site,
                    "Period": period,
                    "Series": cfd_case,
                    "Height_m": hsel,
                    "Native_count": 0,
                    "Root": str(ccfg["roots"]),
                    "Final_N": 0,
                    "Status": "OPTIONAL_MISSING",
                    "Note": (
                        "Exact native CFD time series at the requested height "
                        "is unavailable; no substitution/reconstruction applied. "
                        f"{type(exc).__name__}: {exc}"
                    ),
                })
                _v8_flush_read_audits()

        ts_blocks.append((site, period, hsel, obs_mode, cases_ts))
        for label in MODEL_SERIES_ORDER:
            d = cases_ts.get(label, pd.DataFrame())
            if d is None or d.empty:
                continue
            rr = _v19_ts_metric_rows(site, period, label, d, obs_mode, hsel)
            for x in rr:
                x["Processing_Method"] = "MODE_ALIGNED"
            ts_metric_rows.extend(rr)

        ex = _v19_export_ts_values(site, period, hsel, obs_mode, cases_ts)
        if ex is not None and not ex.empty:
            ex.insert(0, "Processing_Method", "MODE_ALIGNED")
            ts_exports.append(ex)

    # Four-period time-series figures: individual outputs are always valid.
    _v19_plot_timeseries_individual(ts_blocks, ts_root / "individual")

    # Paper-ready cross-site pairs confirmed by user.
    _v5_plot_timeseries_pairs(ts_blocks, ts_root / "paper_pairs")

    # Keep per-site combined figures as diagnostics.
    for site in ["Site 1", "Site 2"]:
        sb = [b for b in ts_blocks if b[0] == site]
        if len(sb) == 2:
            _v19_plot_timeseries_combined(
                sb, ts_root / f"Fig_TIMESERIES_{site.replace(' ','')}_TWO_PERIODS_2x2"
            )

    tm = pd.DataFrame(ts_metric_rows)
    tm.to_csv(
        ts_metric_root / "timeseries_error_metrics_ALL4_MODE_ALIGNED.csv",
        index=False, encoding="utf-8-sig",
    )
    if not tm.empty:
        _v19_plot_metric_matrix(
            tm, FINAL_TS_VARS,
            "Time-series error metrics — all four periods — MODE_ALIGNED",
            ts_metric_root / "Fig_TIMESERIES_METRICS_ALL4_MODE_ALIGNED_2x3",
        )
        for site in ["Site 1", "Site 2"]:
            _v19_plot_metric_matrix(
                tm, FINAL_TS_VARS,
                f"Time-series error metrics — {site} — MODE_ALIGNED",
                ts_metric_root / f"Fig_TIMESERIES_METRICS_{site.replace(' ','')}_MODE_ALIGNED_2x3",
                site_filter=site,
            )
        for pair_tag, members in V5_PLOT_PAIRS:
            pair_df = _v5_pair_metric_subset(tm, members)
            _v19_plot_metric_matrix(
                pair_df, FINAL_TS_VARS,
                f"Time-series error metrics — {pair_tag} — MODE_ALIGNED",
                ts_metric_root / "paper_pairs" / f"Fig_TIMESERIES_METRICS_{pair_tag}_MODE_ALIGNED_2x3",
            )
        _v19_plot_metric_single_panels(
            tm, FINAL_TS_VARS,
            ts_metric_root / "individual",
            "TimeseriesMetric_MODE_ALIGNED",
        )

    if ts_exports:
        pd.concat(ts_exports, ignore_index=True, sort=False).to_csv(
            outroot / "TIMESERIES_EXACT_VALUES_ALL4_MODE_ALIGNED.csv",
            index=False, encoding="utf-8-sig",
        )
    pd.DataFrame(ts_audit).to_csv(
        outroot / "TIMESERIES_NATIVE_AUDIT_ALL4_MODE_ALIGNED.csv",
        index=False, encoding="utf-8-sig",
    )

    # Explicit method-definition audit.
    pd.DataFrame([
        {
            "Processing_Method": "MODE_ALIGNED",
            "OBS_profile_rule": "complete original 1 h (0-60 min)",
            "WRF_profile_rule": "10-50 min for lag_fixed10+trim_first10",
            "CFD_profile_rule": "configured 10-min slots -> shift -10 min -> keep common support",
            "Time_series_rule": "validated v19.6/v19.4 MODE_ALIGNED workflow",
        },
        {
            "Processing_Method": "LEGACY_MATLAB_ORIGINAL",
            "OBS_profile_rule": "Site1: 20-60 min; Site2: full original 1 h",
            "WRF_profile_rule": "same legacy support as OBS",
            "CFD_profile_rule": "original MATLAB/PPT unshifted set selection",
            "Time_series_rule": "main workflow not generated; mod_k extra group keeps its explicitly requested legacy/raw TS branch",
            "Turbulence_rule": "ONE legacy MATLAB TKE/TI definition only; no v19.6 two-TI split",
        },
    ]).to_csv(
        outroot / "PROCESSING_METHOD_DEFINITIONS.csv",
        index=False, encoding="utf-8-sig",
    )

    # Preserve the v19.6 TI-definition audit in the new output tree.
    pd.DataFrame([
        {
            "Source": "CFD",
            "k3D": "0.5*(uuR+vvR+wwR), Reynolds-stress total",
            "fh": "(uuR+vvR)/(uuR+vvR+wwR)",
            "TI_3D": "sqrt(2*k3D/3)/Uh",
            "TI_projected": "sqrt(fh*k3D)/Uh",
            "Note": "No isotropic 2/3 fraction imposed",
        },
        {
            "Source": "WRF",
            "k3D": "native WRF TKE file; fallback U/V/W fluctuation TKE only if file unavailable",
            "fh": "(var(U)+var(V))/(var(U)+var(V)+var(W)) over exact analysis window",
            "TI_3D": "sqrt(2*k3D/3)/Uh",
            "TI_projected": "sqrt(fh*k3D)/Uh",
            "Note": "TKE magnitude and anisotropy source are intentionally separated",
        },
        {
            "Source": "Site2 OBS",
            "k3D": "0.5*(sigma_u^2+sigma_v^2+sigma_w^2)",
            "fh": "(sigma_u^2+sigma_v^2)/(sigma_u^2+sigma_v^2+sigma_w^2)",
            "TI_3D": "sqrt(2*k3D/3)/Uh",
            "TI_projected": "sqrt(fh*k3D)/Uh",
            "Note": "Full three-component observation",
        },
        {
            "Source": "Site1 OBS",
            "k3D": "0.5*(sigma_h^2+sigma_w^2), available-component proxy",
            "fh": "sigma_h^2/(sigma_h^2+sigma_w^2)",
            "TI_3D": "sqrt(2*k3D/3)/Uh",
            "TI_projected": "sqrt(fh*k3D)/Uh",
            "Note": "sigma_h is horizontal wind-speed-magnitude SD; not independent sigma_u/sigma_v",
        },
    ]).to_csv(
        outroot / "TI_DEFINITION_AUDIT_TWO_GROUPS.csv",
        index=False, encoding="utf-8-sig",
    )

    (outroot / "TKE_SCOPE_AND_DEFINITION.txt").write_text(
        "TKE is included in all PROFILE plots, exports and MAE/RMSE/r statistics.\n"
        "MODE_ALIGNED: TKE is paired with the selected TI group (3D or anisotropy-projected horizontal).\n"
        "LEGACY_MATLAB_ORIGINAL: one MATLAB-legacy TKE/TI definition only.\n"
        "Main native time-series plots remain WS/WD only because the validated CFD RADIR time-series reader does not provide Reynolds-stress TKE; no TKE time series is fabricated.\n",
        encoding="utf-8"
    )
    _v8_flush_read_audits()

    print("\nDONE.")
    print(f"Outputs: {outroot}")
    print("Profile methods: MODE_ALIGNED + LEGACY_MATLAB_ORIGINAL")
    print("Periods: all four site-period windows")
    print("Turbulence: MODE_ALIGNED = 3D + projected groups; LEGACY = one MATLAB definition; TKE included")
    print("Time series: MODE_ALIGNED only, all four periods")
    print("MODE_ALIGNED set mapping: rechecked against v19.6/v18.1 + supplied MATLAB; preflight audit written.")




# =============================================================================
# V6 EXTRA GROUP — SITE 2 04:00–05:00 MOD_K_INFLOW
# =============================================================================
SITE2_MODK_CASE_CFG = {
    "WRF-CFD": dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_04_LES_k_new_method_suc_without_nudging_wrf_mod_k_inflow\sets"],
        set_ids=["4190", "4790", "5390", "5990", "6590", "7190"],
        obs_hour=4,
    ),
    "WRF-Nudge-CFD": dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_04_LES_k_new_method_suc_with_nudging_wrf_mod_k_inflow\sets"],
        set_ids=["4190", "4790", "5390", "5990", "6590", "7190"],
        obs_hour=4,
    ),
}
SITE2_MODK_NATIVE_CFG = {
    "WRF-CFD": dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_04_LES_k_new_method_suc_without_nudging_wrf_mod_k_inflow"],
        solver_t0=3600.0,
    ),
    "WRF-Nudge-CFD": dict(
        roots=[r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_04_LES_k_new_method_suc_with_nudging_wrf_mod_k_inflow"],
        solver_t0=3600.0,
    ),
}


def _v6_build_modk_profile_method(ref_cfg, method: str, obs_raw: pd.DataFrame):
    site, period = "Site 2", "04:00–05:00"
    start_abs, _ = PERIOD_BOUNDS[(site, period)]

    if method == "MODE_ALIGNED":
        lo_min, hi_min = _mode_window_minutes(FINAL_MODE, FINAL_LAG_SEC)
        wrf_lo, wrf_hi = float(lo_min), float(hi_min)
        obs_lo, obs_hi = 0.0, 60.0
    elif method == "LEGACY_MATLAB_ORIGINAL":
        wrf_lo, wrf_hi = 0.0, 60.0
        obs_lo, obs_hi = 0.0, 60.0
    else:
        raise ValueError(method)

    start_wrf = start_abs + pd.Timedelta(minutes=wrf_lo)
    end_wrf = start_abs + pd.Timedelta(minutes=wrf_hi)
    obs_prof = (
        _v8_read_site2_obs_profile_matlab(4)
        if method == "LEGACY_MATLAB_ORIGINAL"
        else obs_profile_from_ts_v196(site, obs_raw, obs_lo, obs_hi)
    )

    cases_plot, cases_metric, audit = {}, {}, []

    for display_case in ["WRF", "WRF+Nudging"]:
        p_plot = mean_wrf_profile_window_v10(
            ref_cfg, site, display_case, start_wrf, end_wrf, WRF_PROFILE_GRID
        )
        p_metric = mean_wrf_profile_window_v10(
            ref_cfg, site, display_case, start_wrf, end_wrf,
            obs_prof["z"].to_numpy(float)
        )
        if method == "LEGACY_MATLAB_ORIGINAL":
            p_plot = _v8_make_wrf_matlab_legacy(p_plot)
            p_metric = _v8_make_wrf_matlab_legacy(p_metric)
        if p_plot is None or p_plot.empty or p_metric is None or p_metric.empty:
            exc = RuntimeError("mod_k comparison WRF profile empty; refusing to drop required series")
            _v8_log_failure("MODK_PROFILE_WRF", exc, site, period, display_case)
            _v8_flush_read_audits()
            raise exc
        cases_plot[display_case] = p_plot
        cases_metric[display_case] = p_metric
        _v8_log_event("OK", "MODK_PROFILE_WRF", site, period, display_case,
                      detail=f"method={method}")
        audit.append({
            "Processing_Method": method, "Site": site, "Period": period,
            "Series": display_case, "Data_Type": "WRF",
            "Root": "", "CFD_set_ids_used": "",
            "Note": "Same WRF field as main Site2 04:00-05:00 group.",
        })

    for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
        cfg = SITE2_MODK_CASE_CFG[cfd_case]
        if method == "MODE_ALIGNED":
            p, root, used_ids, used_centers = mean_les_profile_v10(
                cfg, FINAL_MODE, FINAL_LAG_SEC
            )
        else:
            p, root, used_ids = _v31_exact_cfd_profile(cfg, cfg["set_ids"])
            used_centers = []

        if method == "LEGACY_MATLAB_ORIGINAL":
            p = _v8_make_cfd_matlab_legacy(p)
        if p is None or p.empty:
            exc = RuntimeError("mod_k CFD profile empty; refusing to drop required series")
            _v8_log_failure("MODK_PROFILE_CFD", exc, site, period, cfd_case, source=root)
            _v8_flush_read_audits()
            raise exc
        cases_plot[cfd_case] = p
        cases_metric[cfd_case] = p
        _v8_log_event("OK", "MODK_PROFILE_CFD", site, period, cfd_case,
                      source=root, detail=f"method={method}; sets={used_ids}")

        audit.append({
            "Processing_Method": method, "Site": site, "Period": period,
            "Series": cfd_case, "Data_Type": "CFD_MOD_K_INFLOW",
            "Root": root,
            "CFD_set_ids_used": ";".join(map(str, used_ids)),
            "CFD_nominal_centers_min": ";".join(f"{x:g}" for x in used_centers),
            "Note": "Extra I:-drive mod_k_inflow comparison.",
        })

    return obs_prof, cases_plot, cases_metric, audit


def _v7_apply_ts_method(source: str, d: pd.DataFrame,
                        processing_method: str) -> pd.DataFrame:
    """Apply the two requested processing methods to a native time series."""
    if d is None or d.empty:
        return pd.DataFrame()

    if processing_method == "MODE_ALIGNED":
        q = apply_mode_to_timeseries(source, d, FINAL_MODE, FINAL_LAG_SEC)
        q.attrs["analysis_hi_min"] = _mode_window_minutes(
            FINAL_MODE, FINAL_LAG_SEC
        )[1]
        q.attrs["processing_method"] = "MODE_ALIGNED"
        return q

    if processing_method == "LEGACY_MATLAB_ORIGINAL":
        # Time-series counterpart of the legacy/unshifted comparison:
        # no CFD lag shift and no first-10-min trim; retain the native 0-60 min hour.
        q = _clip_minute(d, 0.0, 60.0)
        q.attrs["analysis_hi_min"] = 60.0
        q.attrs["processing_method"] = "LEGACY_MATLAB_ORIGINAL"
        return q

    raise ValueError(processing_method)


def _v6_run_site2_modk_group(ref_cfg, parent_outroot: Path):
    site, period = "Site 2", "04:00–05:00"
    outroot = safe_mkdir(parent_outroot / "EXTRA_Site2_0400_0500_MOD_K_INFLOW")

    tcfg = TIMESERIES_CFG[(site, period)]
    obs_raw_profile = _v31_obs_raw_all_heights(site, period, tcfg)

    # Read native one-height time-series sources once; then process them by method.
    start_abs, end_abs = PERIOD_BOUNDS[(site, period)]
    hsel = V31_TS_HEIGHT[(site, period)]

    obs_raw_ts = read_site2_obs_timeseries_v10(
        tcfg["obs_hour"], np.asarray([hsel], float)
    )

    wrf_raw_ts = {}
    for display_case in ["WRF", "WRF+Nudging"]:
        d_raw = read_wrf_raw_window(
            ref_cfg, site, display_case, [hsel], start_abs, end_abs
        )
        wrf_raw_ts[display_case] = wrf_raw_to_minute_frame(
            d_raw, display_case, [hsel], start_abs
        )

    cfd_raw_ts = {}
    cfd_native_meta = {}
    for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
        ccfg = SITE2_MODK_NATIVE_CFG[cfd_case]
        d_cfd, cfd_root, counts = read_cfd_native_timeseries(
            ccfg["roots"], [hsel], ccfg["solver_t0"],
            window_seconds=3600.0
        )
        cfd_raw_ts[cfd_case] = d_cfd
        cfd_native_meta[cfd_case] = {
            "root": cfd_root,
            "native_count": counts.get(float(hsel), 0),
        }

    global_profile_exports = []
    global_profile_metrics = []
    global_ts_exports = []
    global_ts_metrics = []
    global_profile_audit = []
    global_ts_audit = []

    for method in ["MODE_ALIGNED", "LEGACY_MATLAB_ORIGINAL"]:
        # User-requested top-level separation:
        # EXTRA.../MODE_ALIGNED/...
        # EXTRA.../LEGACY_MATLAB_ORIGINAL/...
        method_root = safe_mkdir(outroot / method)
        prof_root = safe_mkdir(method_root / "profiles")
        prof_metric_root = safe_mkdir(method_root / "metrics" / "profile")
        ts_root = safe_mkdir(method_root / "timeseries")
        ts_metric_root = safe_mkdir(method_root / "metrics" / "timeseries")
        csv_root = safe_mkdir(method_root / "csv")

        # ---------------- PROFILE ----------------
        obs_prof, cases_plot, cases_metric, aud = _v6_build_modk_profile_method(
            ref_cfg, method, obs_raw_profile
        )
        for a in aud:
            a["Comparison_Group"] = "MOD_K_INFLOW"
        global_profile_audit.extend(aud)

        method_profile_exports = []
        method_profile_metrics = []

        for group_key in _v8_group_keys_for_method(method):
            group_cfg = TI_GROUPS_V196[group_key]
            pdir = safe_mkdir(prof_root / group_cfg["file_tag"])
            mdir = safe_mkdir(prof_metric_root / group_cfg["file_tag"])

            obs_g = _v196_groupify_obs(site, obs_prof, group_key)
            cases_g = _v196_groupify_cases(cases_plot, group_key)
            metric_g = _v196_groupify_cases(cases_metric, group_key)

            _v196_plot_profiles_individual(
                [(site, period, obs_g, cases_g)], pdir, group_key
            )

            rows = []
            for label in MODEL_SERIES_ORDER:
                p = metric_g.get(label, pd.DataFrame())
                if p is None or p.empty:
                    continue
                rr = _v196_metric_rows(
                    site, period, label, p, obs_g, group_key
                )
                for x in rr:
                    x["Mode"] = method
                    x["Processing_Method"] = method
                    x["Comparison_Group"] = "MOD_K_INFLOW"
                rows.extend(rr)

            pm = pd.DataFrame(rows)
            pm.to_csv(
                mdir / f"profile_error_metrics_{method}_{group_cfg['file_tag']}_MOD_K_INFLOW.csv",
                index=False, encoding="utf-8-sig"
            )
            if not pm.empty:
                _v19_plot_metric_matrix(
                    pm, FINAL_PROFILE_VARS,
                    f"Site 2 04:00–05:00 mod_k_inflow — {method} — {group_cfg['label']}",
                    mdir / f"Fig_PROFILE_METRICS_MOD_K_INFLOW_{method}_{group_cfg['file_tag']}_4x3",
                )
                _v19_plot_metric_single_panels(
                    pm, FINAL_PROFILE_VARS,
                    mdir / "individual",
                    f"ProfileMetric_MOD_K_INFLOW_{method}_{group_cfg['file_tag']}"
                )
                method_profile_metrics.append(pm)
                global_profile_metrics.append(pm)

            ex = _v196_export_profile_values(
                site, period, obs_prof, cases_plot, group_key
            )
            if ex is not None and not ex.empty:
                ex["Mode"] = method
                ex.insert(0, "Processing_Method", method)
                ex.insert(1, "Comparison_Group", "MOD_K_INFLOW")
                method_profile_exports.append(ex)
                global_profile_exports.append(ex)

        if method_profile_exports:
            pd.concat(
                method_profile_exports, ignore_index=True, sort=False
            ).to_csv(
                csv_root / f"PROFILE_EXACT_VALUES_{method}_MOD_K_INFLOW.csv",
                index=False, encoding="utf-8-sig"
            )
        if method_profile_metrics:
            pd.concat(
                method_profile_metrics, ignore_index=True, sort=False
            ).to_csv(
                csv_root / f"PROFILE_METRICS_{method}_MOD_K_INFLOW.csv",
                index=False, encoding="utf-8-sig"
            )

        # ---------------- TIME SERIES ----------------
        obs_method = _v7_apply_ts_method("OBS", obs_raw_ts, method)

        cases_ts = {}
        for display_case in ["WRF", "WRF+Nudging"]:
            cases_ts[display_case] = _v7_apply_ts_method(
                display_case, wrf_raw_ts[display_case], method
            )

        for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
            cases_ts[cfd_case] = _v7_apply_ts_method(
                cfd_case, cfd_raw_ts[cfd_case], method
            )
            global_ts_audit.append({
                "Processing_Method": method,
                "Site": site,
                "Period": period,
                "Series": cfd_case,
                "Comparison_Group": "MOD_K_INFLOW",
                "Height_m": hsel,
                "Native_count": cfd_native_meta[cfd_case]["native_count"],
                "Root": cfd_native_meta[cfd_case]["root"],
                "Final_N": int(len(cases_ts[cfd_case])),
                "Rule": (
                    "lag_fixed10+trim_first10"
                    if method == "MODE_ALIGNED"
                    else "native 0-60 min; no lag shift; no trim"
                ),
            })

        ts_block = [(site, period, hsel, obs_method, cases_ts)]
        _v19_plot_timeseries_individual(
            ts_block, ts_root / "individual",
            processing_method=method
        )

        ts_rows = []
        for label in MODEL_SERIES_ORDER:
            d = cases_ts.get(label, pd.DataFrame())
            if d is None or d.empty:
                continue
            rr = _v19_ts_metric_rows(
                site, period, label, d, obs_method, hsel
            )
            for x in rr:
                x["Mode"] = method
                x["Processing_Method"] = method
                x["Comparison_Group"] = "MOD_K_INFLOW"
            ts_rows.extend(rr)

        tm = pd.DataFrame(ts_rows)
        tm.to_csv(
            ts_metric_root / f"timeseries_error_metrics_MOD_K_INFLOW_{method}.csv",
            index=False, encoding="utf-8-sig"
        )
        if not tm.empty:
            _v19_plot_metric_matrix(
                tm, FINAL_TS_VARS,
                f"Site 2 04:00–05:00 mod_k_inflow — {method} — time-series error metrics",
                ts_metric_root / f"Fig_TIMESERIES_METRICS_MOD_K_INFLOW_{method}_2x3"
            )
            _v19_plot_metric_single_panels(
                tm, FINAL_TS_VARS,
                ts_metric_root / "individual",
                f"TimeseriesMetric_MOD_K_INFLOW_{method}"
            )
            global_ts_metrics.append(tm)

        ex = _v19_export_ts_values(
            site, period, hsel, obs_method, cases_ts
        )
        if ex is not None and not ex.empty:
            ex["Mode"] = method
            ex.insert(0, "Processing_Method", method)
            ex.insert(1, "Comparison_Group", "MOD_K_INFLOW")
            ex.to_csv(
                csv_root / f"TIMESERIES_EXACT_VALUES_MOD_K_INFLOW_{method}.csv",
                index=False, encoding="utf-8-sig"
            )
            global_ts_exports.append(ex)

    # Combined audit/CSV files at the EXTRA-group root.
    if global_profile_exports:
        pd.concat(
            global_profile_exports, ignore_index=True, sort=False
        ).to_csv(
            outroot / "PROFILE_EXACT_VALUES_MOD_K_INFLOW_METHOD_SPECIFIC_TKE_TI.csv",
            index=False, encoding="utf-8-sig"
        )
    if global_profile_metrics:
        pd.concat(
            global_profile_metrics, ignore_index=True, sort=False
        ).to_csv(
            outroot / "PROFILE_METRICS_MOD_K_INFLOW_METHOD_SPECIFIC_TKE_TI.csv",
            index=False, encoding="utf-8-sig"
        )
    if global_ts_exports:
        pd.concat(
            global_ts_exports, ignore_index=True, sort=False
        ).to_csv(
            outroot / "TIMESERIES_EXACT_VALUES_MOD_K_INFLOW_BOTH_METHODS.csv",
            index=False, encoding="utf-8-sig"
        )
    if global_ts_metrics:
        pd.concat(
            global_ts_metrics, ignore_index=True, sort=False
        ).to_csv(
            outroot / "TIMESERIES_METRICS_MOD_K_INFLOW_BOTH_METHODS.csv",
            index=False, encoding="utf-8-sig"
        )

    pd.DataFrame(global_profile_audit).to_csv(
        outroot / "PROFILE_PROCESSING_AUDIT_MOD_K_INFLOW.csv",
        index=False, encoding="utf-8-sig"
    )
    pd.DataFrame(global_ts_audit).to_csv(
        outroot / "TIMESERIES_NATIVE_AUDIT_MOD_K_INFLOW_BOTH_METHODS.csv",
        index=False, encoding="utf-8-sig"
    )


_main_v6_four_periods = main_v31_dual_method_all4


def main_v8_strict_final():
    _main_v6_four_periods()
    parent_outroot = Path(__file__).resolve().parent / "P2S31_v94"
    ref_cfg = p1_cfg_lookup()
    _v6_run_site2_modk_group(ref_cfg, parent_outroot)
    _v8_flush_read_audits()

    rows = []
    for k, p in FINAL_WRF_TKE_PATHS.items():
        rows.append({
            "Category": "WRF_TKE", "Site": k[0], "Period": k[1],
            "Case": k[2], "Path": str(p)
        })
    rows += [
        {"Category": "OBS", "Site": "Site 1", "Period": "selected", "Case": "OBS", "Path": str(SITE1_OBS_CANDIDATES[0])},
        {"Category": "OBS", "Site": "Site 2", "Period": "selected", "Case": "OBS", "Path": str(SITE2_OBS_CANDIDATES[0])},
        {"Category": "WRF_HGT", "Site": "Site 1", "Period": "10:00–11:00", "Case": "WRF+Nudging",
         "Path": YUSHE_WRF_MATLAB_CFG[("Site 1", "10:00–11:00", "WRF+Nudging")]["HGT"]},
        {"Category": "CFD_MOD_K_INFLOW", "Site": "Site 2", "Period": "04:00–05:00", "Case": "WRF-CFD",
         "Path": SITE2_MODK_NATIVE_CFG["WRF-CFD"]["roots"][0]},
        {"Category": "CFD_MOD_K_INFLOW", "Site": "Site 2", "Period": "04:00–05:00", "Case": "WRF-Nudge-CFD",
         "Path": SITE2_MODK_NATIVE_CFG["WRF-Nudge-CFD"]["roots"][0]},
    ]
    pd.DataFrame(rows).to_csv(
        parent_outroot / "FINAL_DATA_SOURCE_LOCKS.csv",
        index=False, encoding="utf-8-sig"
    )


main = main_v8_strict_final


if False and __name__ == "__main__":
    main()


# =============================================================================
# SELECTED TKE / MOD-K SCI OUTPUTS (standalone addon)
# =============================================================================
# This file embeds v9.4 above, so no companion .py file is required.
base = sys.modules[__name__]
BASE_PATH = Path(__file__).resolve()

# -----------------------------------------------------------------------------
# Global style: larger fonts, compact SCI-ready layout.
# -----------------------------------------------------------------------------
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 15.5,
    "axes.labelsize": 16.5,
    "axes.titlesize": 17.0,
    "figure.titlesize": 18.0,
    "legend.fontsize": 12.5,
    "xtick.labelsize": 14.0,
    "ytick.labelsize": 14.0,
    "axes.linewidth": 1.15,
    "xtick.major.width": 1.0,
    "ytick.major.width": 1.0,
    "xtick.major.size": 4.0,
    "ytick.major.size": 4.0,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


# -----------------------------------------------------------------------------
# Fixed user-selected scope.
# -----------------------------------------------------------------------------
MODE = "lag_fixed10+trim_first10"
GROUP_KEY = "DIRECT_STD_3D"
GROUP_CFG = base.TI_GROUPS_V196[GROUP_KEY]
OUTROOT = Path(__file__).resolve().parent / "paper2_3_1_outputs_v9_6_3_SELECTED_TKE_MODK_SCI_3x3_KEEP_SITE1_COMPACT_WS_WD"

SITE1 = ("Site 1", "10:00–11:00")
SITE2 = ("Site 2", "04:00–05:00")
SITE_ZMAX = {"Site 1": 150.0, "Site 2": 220.0}
MODK_LABEL = "WRF-Nudge-CFD (mod_k_inflow)"

# Explicit plotting order for panels.
SITE1_TKE_ORDER = ["WRF", "WRF+Nudging", "WRF-CFD", "WRF-Nudge-CFD"]
SITE2_TKE_ORDER = ["WRF", "WRF+Nudging", "WRF-CFD", "WRF-Nudge-CFD", MODK_LABEL]
SITE2_WS_WD_ORDER = ["WRF-Nudge-CFD", MODK_LABEL]

# Extended style map.
STYLE = dict(base.P2_STYLE)
STYLE[MODK_LABEL] = dict(color="#8c564b", linestyle="--", linewidth=2.2)


# -----------------------------------------------------------------------------
# Utilities.
# -----------------------------------------------------------------------------
def safe_mkdir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def _dedup_legend(ax, fontsize: float = 12.0, loc: str = "best"):
    handles, labels = ax.get_legend_handles_labels()
    seen = set()
    hh, ll = [], []
    for h, lab in zip(handles, labels):
        if not lab or lab in seen:
            continue
        seen.add(lab)
        hh.append(h)
        ll.append(lab)
    if hh:
        ax.legend(hh, ll, loc=loc, fontsize=fontsize, frameon=True)


def _filter_z(df: pd.DataFrame, zmax: float = 250.0) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()
    q = df.copy()
    z = pd.to_numeric(q["z"], errors="coerce")
    return q[(z >= 0.0) & (z <= zmax)].copy()


def _obs_xyerr(site: str, obs: pd.DataFrame, var: str, zmax: float = 250.0):
    oo = _filter_z(obs, zmax)
    y = pd.to_numeric(oo["z"], errors="coerce").to_numpy(float)

    if var == "WS":
        x = pd.to_numeric(oo["WS"], errors="coerce").to_numpy(float)
        e = pd.to_numeric(oo["WS_STD_PROFILE"], errors="coerce").to_numpy(float) if "WS_STD_PROFILE" in oo.columns else np.full(len(oo), np.nan)
    elif var == "WD":
        raw = pd.to_numeric(oo["WD"], errors="coerce").to_numpy(float)
        x = base._v19_profile_wd_transform(site, raw)
        e = pd.to_numeric(oo["WD_STD_PROFILE"], errors="coerce").to_numpy(float) if "WD_STD_PROFILE" in oo.columns else np.full(len(oo), np.nan)
    elif var == "TKE":
        x = pd.to_numeric(oo["TKE"], errors="coerce").to_numpy(float)
        e = pd.to_numeric(oo["TKE_STD_PROFILE"], errors="coerce").to_numpy(float) if "TKE_STD_PROFILE" in oo.columns else np.full(len(oo), np.nan)
    else:
        raise ValueError(var)
    return x, y, e


def _load_mode_aligned_direct3d_cases(site: str, period: str) -> dict:
    """Read OBS profile + base/model curves, then groupify to DIRECT_STD_3D."""
    ref_cfg = base.p1_cfg_lookup()
    tcfg = base.TIMESERIES_CFG[(site, period)]
    obs_raw = base._v31_obs_raw_all_heights(site, period, tcfg)
    obs_prof_raw, cases_plot_raw, cases_metric_raw, audit = base._v31_build_profile_method(
        ref_cfg, "MODE_ALIGNED", site, period, obs_raw
    )
    obs_prof = base._v196_groupify_obs(site, obs_prof_raw, GROUP_KEY)
    cases_plot = base._v196_groupify_cases(cases_plot_raw, GROUP_KEY)
    cases_metric = base._v196_groupify_cases(cases_metric_raw, GROUP_KEY)
    return {
        "site": site,
        "period": period,
        "obs_profile": obs_prof,
        "cases_plot": cases_plot,
        "cases_metric": cases_metric,
        "audit": audit,
    }


def _load_site2_modk_direct3d() -> dict:
    """Read only the requested Site 2 04–05 WRF-Nudge-CFD mod-k-inflow profile."""
    site, period = SITE2
    cfg = base.SITE2_MODK_CASE_CFG["WRF-Nudge-CFD"]
    p_raw, root, used_ids, used_centers = base.mean_les_profile_v10(cfg, MODE, base.FINAL_LAG_SEC)
    grouped = base._v196_groupify_cases({"tmp": p_raw}, GROUP_KEY)["tmp"]
    return {
        "profile": grouped,
        "root": root,
        "set_ids": used_ids,
        "centers": used_centers,
    }


def collect_selected_data() -> dict:
    s1 = _load_mode_aligned_direct3d_cases(*SITE1)
    s2 = _load_mode_aligned_direct3d_cases(*SITE2)
    s2_modk = _load_site2_modk_direct3d()
    s2["cases_plot_with_modk"] = dict(s2["cases_plot"])
    s2["cases_plot_with_modk"][MODK_LABEL] = s2_modk["profile"]
    s2["cases_metric_with_modk"] = dict(s2["cases_metric"])
    s2["cases_metric_with_modk"][MODK_LABEL] = s2_modk["profile"]
    s2["modk_info"] = s2_modk
    return {"site1": s1, "site2": s2}


def _plot_profile_panel(ax, site: str, period: str, obs: pd.DataFrame, cases: dict,
                        var: str, case_order: list[str], title: str,
                        show_ylabel: bool = True, show_legend: bool = False,
                        zmax: float = 250.0):
    qobs = _filter_z(obs, zmax)

    vals_all = []
    for label in case_order:
        p = cases.get(label, pd.DataFrame())
        p = _filter_z(p, zmax)
        if p.empty or var not in p.columns:
            continue
        yy = pd.to_numeric(p["z"], errors="coerce").to_numpy(float)
        xx = pd.to_numeric(p[var], errors="coerce").to_numpy(float)
        if var == "WD":
            xx = base._v19_profile_wd_transform(site, xx)
        good = np.isfinite(xx) & np.isfinite(yy)
        if not good.any():
            continue
        st = STYLE.get(label, {})
        ax.plot(xx[good], yy[good],
                color=st.get("color"), linestyle=st.get("linestyle", "-"),
                linewidth=max(2.2, st.get("linewidth", 1.8)), label=label)
        vals_all.extend(xx[good].tolist())

    x, y, e = _obs_xyerr(site, qobs, var, zmax)
    good = np.isfinite(x) & np.isfinite(y)
    if good.any():
        xe = np.where(np.isfinite(e), np.maximum(e, 0.0), 0.0)
        ax.errorbar(
            x[good], y[good], xerr=xe[good],
            fmt="o-", markersize=5.6,
            color=STYLE["OBS"]["color"], ecolor=STYLE["OBS"]["color"],
            elinewidth=1.2, capsize=3.0,
            linewidth=max(2.0, STYLE["OBS"].get("linewidth", 1.8)),
            label="OBS ±1 std", zorder=8,
        )
        vals_all.extend(x[good].tolist())

    ax.set_title(title)
    ax.set_ylim(0.0, zmax)
    ax.grid(True, alpha=0.24)
    if show_ylabel:
        ax.set_ylabel("Height AGL (m)")

    if var == "WS":
        ax.set_xlabel("Wind speed (m s$^{-1}$)")
        if site == "Site 2":
            ax.set_xlim(0.0, 5.0)
    elif var == "WD":
        base._v19_setup_profile_wd_axis(ax, site)
        if site == "Site 2":
            # Requested Site-2 range: NE -> SW.
            ax.set_xlim(45.0, 225.0)
            ax.set_xticks([45.0, 90.0, 135.0, 180.0, 225.0])
            ax.set_xticklabels(["NE", "E", "SE", "S", "SW"])
    elif var == "TKE":
        ax.set_xlabel("TKE (m$^2$ s$^{-2}$)")
        if site == "Site 1":
            ax.set_xlim(0.0, 15.0)
        else:
            ax.set_xlim(0.0, 1.0)

    if show_legend:
        _dedup_legend(ax, fontsize=11.8)


def plot_selected_profiles(data: dict, outdir: Path):
    """Selected 2x2 profile figure with one complete shared legend.

    Important:
      * Site 1 still has no mod_k_inflow curve.
      * The legend is assembled from all four panels, so it includes the
        Site-2-only WRF-Nudge-CFD (mod_k_inflow) case without adding that
        curve to Site 1.
    """
    outdir = safe_mkdir(outdir)
    fig, axes = plt.subplots(2, 2, figsize=(14.8, 10.2), squeeze=False, sharey=False)

    s1 = data["site1"]
    s2 = data["site2"]

    # Draw all panels without a local legend first.  A complete, de-duplicated
    # legend is assembled afterwards from every panel.
    _plot_profile_panel(
        axes[0, 0], s1["site"], s1["period"], s1["obs_profile"], s1["cases_plot"],
        "TKE", SITE1_TKE_ORDER,
        title="(a) Site 1, 10:00–11:00 — TKE",
        show_ylabel=True, show_legend=False, zmax=SITE_ZMAX["Site 1"],
    )
    _plot_profile_panel(
        axes[0, 1], s2["site"], s2["period"], s2["obs_profile"], s2["cases_plot_with_modk"],
        "TKE", SITE2_TKE_ORDER,
        title="(b) Site 2, 04:00–05:00 — TKE",
        show_ylabel=False, show_legend=False, zmax=SITE_ZMAX["Site 2"],
    )
    _plot_profile_panel(
        axes[1, 0], s2["site"], s2["period"], s2["obs_profile"], s2["cases_plot_with_modk"],
        "WS", SITE2_WS_WD_ORDER,
        title="(c) Site 2, 04:00–05:00 — Wind speed",
        show_ylabel=True, show_legend=False, zmax=SITE_ZMAX["Site 2"],
    )
    _plot_profile_panel(
        axes[1, 1], s2["site"], s2["period"], s2["obs_profile"], s2["cases_plot_with_modk"],
        "WD", SITE2_WS_WD_ORDER,
        title="(d) Site 2, 04:00–05:00 — Wind direction",
        show_ylabel=False, show_legend=False, zmax=SITE_ZMAX["Site 2"],
    )

    # Complete legend: 4 baseline cases + Site-2-only mod_k_inflow + OBS.
    # Collect actual handles from all panels, but enforce the intended order.
    handle_by_label = {}
    for ax in axes.ravel():
        hh, ll = ax.get_legend_handles_labels()
        for h, lab in zip(hh, ll):
            if lab and lab not in handle_by_label:
                handle_by_label[lab] = h

    legend_order = [
        "WRF",
        "WRF+Nudging",
        "WRF-CFD",
        "WRF-Nudge-CFD",
        MODK_LABEL,
        "OBS ±1 std",
    ]
    legend_handles = [handle_by_label[x] for x in legend_order if x in handle_by_label]
    legend_labels = [x for x in legend_order if x in handle_by_label]

    if legend_handles:
        axes[0, 0].legend(
            legend_handles, legend_labels,
            loc="lower right",
            fontsize=11.2,
            frameon=True,
            borderaxespad=0.55,
            handlelength=2.4,
        )

    fig.tight_layout(pad=1.2, w_pad=1.25, h_pad=1.25)
    base.save_fig(fig, outdir / "Fig1_selected_profiles_TKE_WS_WD_modk_2x2")


# -----------------------------------------------------------------------------
# Metrics.
# -----------------------------------------------------------------------------
def _calc_profile_metric_row(site: str, period: str, var: str,
                             obs: pd.DataFrame, cases: dict,
                             case_order: list[str]) -> list[dict]:
    rows = []
    zmax = SITE_ZMAX[site]
    oo = _filter_z(obs, zmax)
    if oo.empty:
        return rows
    zref = oo["z"].to_numpy(float)
    if var == "WS":
        obs_vec = pd.to_numeric(oo["WS"], errors="coerce").to_numpy(float)
        circular = False
    elif var == "WD":
        obs_vec = pd.to_numeric(oo["WD"], errors="coerce").to_numpy(float)
        circular = True
    elif var == "TKE":
        obs_vec = pd.to_numeric(oo["TKE"], errors="coerce").to_numpy(float)
        circular = False
    else:
        raise ValueError(var)

    for case in case_order:
        model = cases.get(case, pd.DataFrame())
        model = _filter_z(model, zmax)
        if model.empty or var not in model.columns:
            continue
        mm = base.interp_profile(model, zref)
        if var not in mm.columns:
            continue
        pred = pd.to_numeric(mm[var], errors="coerce").to_numpy(float)
        met = base.calc_metrics(pred, obs_vec, circular=circular)
        rows.append({
            "Site": site,
            "Period": period,
            "Variable": var,
            "Case": case,
            "MAE": met.get("MAE", np.nan),
            "RMSE": met.get("RMSE", np.nan),
            "R": met.get("R", np.nan),
        })
    return rows


def compute_selected_metrics(data: dict) -> pd.DataFrame:
    s1 = data["site1"]
    s2 = data["site2"]
    rows = []
    rows.extend(_calc_profile_metric_row(s1["site"], s1["period"], "TKE", s1["obs_profile"], s1["cases_metric"], SITE1_TKE_ORDER))
    rows.extend(_calc_profile_metric_row(s2["site"], s2["period"], "TKE", s2["obs_profile"], s2["cases_metric_with_modk"], SITE2_TKE_ORDER))
    rows.extend(_calc_profile_metric_row(s2["site"], s2["period"], "WS", s2["obs_profile"], s2["cases_metric_with_modk"], SITE2_WS_WD_ORDER))
    rows.extend(_calc_profile_metric_row(s2["site"], s2["period"], "WD", s2["obs_profile"], s2["cases_metric_with_modk"], SITE2_WS_WD_ORDER))
    df = pd.DataFrame(rows)
    order_map = {
        ("Site 1", "10:00–11:00", "TKE"): 0,
        ("Site 2", "04:00–05:00", "TKE"): 1,
        ("Site 2", "04:00–05:00", "WS"): 2,
        ("Site 2", "04:00–05:00", "WD"): 3,
    }
    if not df.empty:
        df["RowOrder"] = [order_map.get((s, p, v), 999) for s, p, v in zip(df["Site"], df["Period"], df["Variable"])]
    return df


def _metric_label(metric: str) -> str:
    return "r" if metric == "R" else metric


def _bar_value_labels(ax, bars, metric: str):
    vals = [b.get_height() for b in bars if np.isfinite(b.get_height())]
    if not vals:
        return
    vmax = max(abs(v) for v in vals) if vals else 1.0
    if metric == "R":
        offset = max(0.02, 0.035 * vmax)
    else:
        offset = max(0.012, 0.035 * vmax)
    for b in bars:
        h = b.get_height()
        if not np.isfinite(h):
            continue
        x = b.get_x() + b.get_width() / 2.0
        y = h + offset if h >= 0 else h - offset
        va = "bottom" if h >= 0 else "top"
        ax.text(x, y, f"{h:.2f}", ha="center", va=va, fontsize=13.0, fontweight="normal", clip_on=False)


def plot_selected_metrics(df: pd.DataFrame, outdir: Path):
    """Compact 3x3-block SCI layout without dropping Site 1.

    Macro-layout:
      Row 1: Site 1 TKE            × MAE / RMSE / r
      Row 2: Site 2 TKE            × MAE / RMSE / r
      Row 3: Site 2 WS + WD paired × MAE / RMSE / r

    The third-row WS and WD plots are placed side-by-side *inside each metric
    cell*.  They keep independent y-axes because WS and WD have different
    units/magnitudes.  This removes the large empty width of the former
    full-width two-bar panels without mixing WS and WD numerically.

    Data reading, case selection, z-range, MODE_ALIGNED support, DIRECT_STD_3D,
    and the MAE/RMSE/r calculations are unchanged.
    """
    outdir = safe_mkdir(outdir)
    if df.empty:
        return

    metrics = ["MAE", "RMSE", "R"]

    def _subset(site: str, period: str, var: str) -> pd.DataFrame:
        return df[
            (df["Site"] == site)
            & (df["Period"] == period)
            & (df["Variable"] == var)
        ].copy()

    def _draw_bars(ax, sub: pd.DataFrame, case_order: list[str], metric: str,
                   width: float = 0.64, short_labels: bool = False):
        present = set(sub["Case"].astype(str))
        case_order = [c for c in case_order if c in present]
        x = np.arange(len(case_order), dtype=float)

        vals = []
        for case in case_order:
            q = sub[sub["Case"] == case]
            vals.append(float(q.iloc[0][metric]) if len(q) else np.nan)

        bars = ax.bar(
            x, vals, width=width,
            color=[STYLE.get(case, {}).get("color", None) for case in case_order],
            edgecolor="black", linewidth=0.65,
        )
        _bar_value_labels(ax, bars, metric)

        ax.set_xticks(x)
        if short_labels:
            label_map = {
                "WRF-Nudge-CFD": "Nudge-CFD",
                MODK_LABEL: "mod_k",
            }
            labels = [label_map.get(c, c) for c in case_order]
            ax.set_xticklabels(labels, rotation=18, ha="right", fontsize=11.0)
        else:
            ax.set_xticklabels(case_order, rotation=18, ha="right")

        ax.grid(axis="y", alpha=0.22)

        vals_f = [v for v in vals if np.isfinite(v)]
        if metric == "R":
            ax.axhline(0.0, color="0.35", linewidth=0.9)
            lo = min(-1.0, min(vals_f) - 0.20) if vals_f else -1.0
            hi = max(1.0, max(vals_f) + 0.20) if vals_f else 1.0
            ax.set_ylim(lo, hi)
        else:
            ymax = max(vals_f) if vals_f else 1.0
            ax.set_ylim(0.0, ymax * 1.38 + 1e-12)

        # Do not let two bars visually fill a whole panel.
        if len(case_order) == 2:
            ax.set_xlim(-0.65, 1.65)
        ax.margins(y=0.22)
        return bars

    # 3 x 3 macro-grid.  The third row is split internally into WS / WD.
    fig = plt.figure(figsize=(15.5, 10.9))
    gs = fig.add_gridspec(
        3, 3,
        height_ratios=[1.0, 1.0, 1.08],
        hspace=0.78,
        wspace=0.20,
    )

    # -------------------------
    # Row 1 — Site 1 TKE
    # -------------------------
    s1_tke = _subset("Site 1", "10:00–11:00", "TKE")
    for ci, metric in enumerate(metrics):
        ax = fig.add_subplot(gs[0, ci])
        _draw_bars(ax, s1_tke, SITE1_TKE_ORDER, metric, width=0.64)
        ax.set_title(_metric_label(metric), fontsize=17.0)
        if ci == 0:
            ax.set_ylabel("Site 1 TKE", fontsize=16.5)

    # -------------------------
    # Row 2 — Site 2 TKE
    # -------------------------
    s2_tke = _subset("Site 2", "04:00–05:00", "TKE")
    for ci, metric in enumerate(metrics):
        ax = fig.add_subplot(gs[1, ci])
        _draw_bars(ax, s2_tke, SITE2_TKE_ORDER, metric, width=0.64)
        if ci == 0:
            ax.set_ylabel("Site 2 TKE", fontsize=16.5)

    # ---------------------------------------------------------
    # Row 3 — Site 2 WS and WD paired inside each metric column
    # ---------------------------------------------------------
    s2_ws = _subset("Site 2", "04:00–05:00", "WS")
    s2_wd = _subset("Site 2", "04:00–05:00", "WD")

    bottom_axes = []
    for ci, metric in enumerate(metrics):
        subgs = gs[2, ci].subgridspec(1, 2, wspace=0.42)

        ax_ws = fig.add_subplot(subgs[0, 0])
        ax_wd = fig.add_subplot(subgs[0, 1])
        bottom_axes.extend([ax_ws, ax_wd])

        _draw_bars(
            ax_ws, s2_ws, SITE2_WS_WD_ORDER, metric,
            width=0.48, short_labels=True,
        )
        _draw_bars(
            ax_wd, s2_wd, SITE2_WS_WD_ORDER, metric,
            width=0.48, short_labels=True,
        )

        # Small variable labels make the paired structure explicit.
        ax_ws.set_title("Wind speed", fontsize=13.0, pad=4.0)
        ax_wd.set_title("Wind direction", fontsize=13.0, pad=4.0)

        if ci == 0:
            ax_ws.set_ylabel("Site 2", fontsize=16.0)

    # Keep enough lower margin for the rotated short x labels.
    fig.subplots_adjust(left=0.075, right=0.985, top=0.955, bottom=0.105)
    base.save_fig(
        fig,
        outdir / "Fig2_selected_profile_error_metrics_KEEP_SITE1_TKE_WS_WD_compact_3x3"
    )


# -----------------------------------------------------------------------------
# Exports / audit.
# -----------------------------------------------------------------------------
def export_exact_values(data: dict, outroot: Path):
    parts = []
    for key in ["site1", "site2"]:
        row = data[key]
        site = row["site"]
        period = row["period"]
        zmax = SITE_ZMAX[site]
        obs = _filter_z(row["obs_profile"], zmax).copy()
        if not obs.empty:
            keep = [c for c in ["z", "WS", "WD", "TKE", "WS_STD_PROFILE", "WD_STD_PROFILE", "TKE_STD_PROFILE"] if c in obs.columns]
            q = obs[keep].copy()
            q.insert(0, "Source", "OBS")
            q.insert(0, "Period", period)
            q.insert(0, "Site", site)
            parts.append(q)

        if key == "site1":
            cases = row["cases_plot"]
            order = SITE1_TKE_ORDER
            needed = ["TKE"]
        else:
            cases = row["cases_plot_with_modk"]
            order = list(dict.fromkeys(SITE2_TKE_ORDER + SITE2_WS_WD_ORDER))
            needed = ["WS", "WD", "TKE"]

        for case in order:
            p = _filter_z(cases.get(case, pd.DataFrame()), zmax)
            if p.empty:
                continue
            keep = [c for c in ["z"] + needed if c in p.columns]
            q = p[keep].copy()
            q.insert(0, "Source", case)
            q.insert(0, "Period", period)
            q.insert(0, "Site", site)
            parts.append(q)

    if parts:
        pd.concat(parts, ignore_index=True, sort=False).to_csv(
            outroot / "selected_profile_exact_values_TKE_WS_WD.csv",
            index=False, encoding="utf-8-sig"
        )


def export_audit(data: dict, outroot: Path):
    rows = []
    s1 = data["site1"]
    rows.append({
        "Site": s1["site"],
        "Period": s1["period"],
        "Group": GROUP_KEY,
        "Panel": "TKE",
        "Cases": ";".join(SITE1_TKE_ORDER),
        "Extra_modk_root": "",
        "Extra_modk_set_ids": "",
    })
    s2 = data["site2"]
    rows.append({
        "Site": s2["site"],
        "Period": s2["period"],
        "Group": GROUP_KEY,
        "Panel": "TKE;WS;WD",
        "Cases": ";".join(SITE2_TKE_ORDER),
        "Extra_modk_root": s2["modk_info"].get("root", ""),
        "Extra_modk_set_ids": ";".join(map(str, s2["modk_info"].get("set_ids", []))),
    })
    pd.DataFrame(rows).to_csv(outroot / "selection_audit.csv", index=False, encoding="utf-8-sig")


# -----------------------------------------------------------------------------
# Main.
# -----------------------------------------------------------------------------
def main():
    outroot = safe_mkdir(OUTROOT)
    prof_dir = safe_mkdir(outroot / "Fig1_profiles")
    metric_dir = safe_mkdir(outroot / "Fig2_profile_metrics")

    print("=" * 110)
    print("Paper 2 Section 3.1 — selected TKE / mod-k-inflow SCI outputs")
    print(f"Base code : {BASE_PATH.name}")
    print(f"Mode      : {MODE}")
    print(f"TKE group : {GROUP_KEY} ({GROUP_CFG.get('tke_label', '')})")
    print("Profile fig: 2x2 | row1 = TKE/TKE ; row2 = WS/WD")
    print("Site 1    : 10:00–11:00 TKE")
    print("Site 2    : 04:00–05:00 TKE + WS + WD")
    print("Site 2 add: WRF-Nudge-CFD (mod_k_inflow) only")
    print("Metrics   : compact 3x3 blocks | Site1 TKE / Site2 TKE / paired Site2 WS+WD × MAE/RMSE/r")
    print("=" * 110)

    data = collect_selected_data()

    plot_selected_profiles(data, prof_dir)
    metrics = compute_selected_metrics(data)
    metrics.to_csv(metric_dir / "selected_profile_error_metrics_TKE_WS_WD.csv", index=False, encoding="utf-8-sig")
    plot_selected_metrics(metrics, metric_dir)

    export_exact_values(data, outroot)
    export_audit(data, outroot)

    print("Done.")
    print(f"Outputs written to: {outroot}")


if __name__ == "__main__":
    main()
