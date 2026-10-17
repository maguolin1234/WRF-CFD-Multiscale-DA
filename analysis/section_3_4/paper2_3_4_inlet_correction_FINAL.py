# -*- coding: utf-8 -*-
"""Common utilities embedded into each Paper-2 Section 3.x plotting script.
Generated from the user's supplied MATLAB/Python post-processing logic.
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Tuple
import math
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 12.0,
    "axes.labelsize": 13.0,
    "axes.titlesize": 13.0,
    "legend.fontsize": 10.0,
    "xtick.labelsize": 11.0,
    "ytick.labelsize": 11.0,
    "axes.linewidth": 1.0,
    "lines.linewidth": 1.8,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

SAVE_DPI = 600
SITE1_HEIGHTS = np.array([40, 44, 47, 58, 61, 73, 91, 101, 113, 121, 135, 143], float)
SITE2_HEIGHTS = np.array([40, 60, 80, 90, 100, 110, 120, 140, 160, 180, 200, 210], float)

SITE1_OBS_CANDIDATES = [
    r"C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx",
    r"C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx",
    r"C:\PAPER2_TOOLS\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-山西榆社\data\last\山西榆社20221222.xlsx",
]
SITE1_OBS_SHEET = "山西榆社20221222"

SITE2_OBS_CANDIDATES = [
    r"C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx",
    r"C:\PAPER2_DATA\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx",
    r"C:\PAPER2_TOOLS\2022.3\TIAN\xinguihua\复杂地形非定常——金风\复杂地形下非定常仿真技术预研(1)\复杂山地项目-云南弥勒\data\last\弥勒20230917.xlsx",
]
SITE2_OBS_SHEET = "弥勒20230917"


def drive_variants(path_text: str) -> List[Path]:
    """Try the exact Windows path, then the same suffix on D/H/I drives."""
    out: List[Path] = []
    s = str(path_text)
    if len(s) >= 3 and s[1] == ":" and s[2] in "\\/":
        suffix = s[2:]
        for d in [s[0].upper(), "D", "H", "I"]:
            p = Path(d + ":" + suffix)
            if p not in out:
                out.append(p)
    else:
        out.append(Path(s))
    return out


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
    if str(period).startswith("10"):
        idx = np.arange(62, 66)  # MATLAB 63:66
    elif str(period).startswith("15"):
        idx = np.arange(92, 96)  # MATLAB 93:96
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
    df = pd.DataFrame(rows)
    df.to_csv(path, index=False, encoding="utf-8-sig")
    return df


def save_fig(fig, path: Path):
    fig.savefig(path.with_suffix(".png"), dpi=SAVE_DPI, bbox_inches="tight")
    fig.savefig(path.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def plot_profile_panels(obs: pd.DataFrame, cases: Dict[str, pd.DataFrame], title: str, out: Path,
                        mark_heights: Optional[Sequence[float]] = None):
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 5.0), sharey=True)
    varspec = [("WS", "Wind speed (m s$^{-1}$)"), ("WD", "Wind direction (°)"), ("TKE", "Horizontal TKE, $TKE_h$ (m$^2$ s$^{-2}$)")]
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
    fig.tight_layout()
    save_fig(fig, out)


def plot_two_site_profiles(site_blocks: Sequence[Tuple[str, pd.DataFrame, Dict[str, pd.DataFrame]]], title: str, out: Path):
    fig, axes = plt.subplots(len(site_blocks), 3, figsize=(12.4, 8.0), squeeze=False)
    varspec = [("WS", "Wind speed (m s$^{-1}$)"), ("WD", "Wind direction (°)"), ("TKE", "Horizontal TKE, $TKE_h$ (m$^2$ s$^{-2}$)")]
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
    fig.tight_layout()
    save_fig(fig, out)


def plot_metric_grid(df: pd.DataFrame, category_col: str, series_col: str, title: str, out: Path,
                     group_filter: str = "All heights"):
    d = df[df["Group"] == group_filter].copy() if "Group" in df.columns else df.copy()
    variables = [v for v in ["WS", "WD", "TKE"] if v in set(d["Variable"])]
    metrics = ["MAE", "RMSE"]
    fig, axes = plt.subplots(2, len(variables), figsize=(4.4*len(variables), 7.0), squeeze=False)
    categories = list(dict.fromkeys(d[category_col].astype(str)))
    series = list(dict.fromkeys(d[series_col].astype(str)))
    x = np.arange(len(categories), dtype=float)
    width = 0.8 / max(len(series), 1)
    for ri, metric in enumerate(metrics):
        for ci, var in enumerate(variables):
            ax = axes[ri, ci]
            for si, s in enumerate(series):
                vals = []
                for cat in categories:
                    q = d[(d[category_col].astype(str) == cat) & (d[series_col].astype(str) == s) & (d["Variable"] == var)]
                    vals.append(float(q.iloc[0][metric]) if len(q) else np.nan)
                ax.bar(x + (si-(len(series)-1)/2)*width, vals, width=width, label=s)
            ax.set_xticks(x)
            ax.set_xticklabels(categories, rotation=20, ha="right")
            ax.set_title(f"{var} {metric}")
            ax.grid(axis="y", alpha=0.22)
            if ci == 0:
                ax.set_ylabel(metric)
            if ri == 0 and ci == len(variables)-1:
                ax.legend(loc="best")
    fig.suptitle(title)
    fig.tight_layout()
    save_fig(fig, out)


def plot_r_grid(df: pd.DataFrame, category_col: str, series_col: str, title: str, out: Path,
                group_filter: str = "All heights"):
    d = df[df["Group"] == group_filter].copy() if "Group" in df.columns else df.copy()
    variables = [v for v in ["WS", "WD", "TKE"] if v in set(d["Variable"])]
    fig, axes = plt.subplots(1, len(variables), figsize=(4.4*len(variables), 3.8), squeeze=False)
    categories = list(dict.fromkeys(d[category_col].astype(str)))
    series = list(dict.fromkeys(d[series_col].astype(str)))
    x = np.arange(len(categories), dtype=float)
    width = 0.8 / max(len(series), 1)
    for ci, var in enumerate(variables):
        ax = axes[0, ci]
        for si, s in enumerate(series):
            vals = []
            for cat in categories:
                q = d[(d[category_col].astype(str) == cat) & (d[series_col].astype(str) == s) & (d["Variable"] == var)]
                vals.append(float(q.iloc[0]["R"]) if len(q) else np.nan)
            ax.bar(x + (si-(len(series)-1)/2)*width, vals, width=width, label=s)
        ax.axhline(0, linewidth=0.8)
        ax.set_xticks(x)
        ax.set_xticklabels(categories, rotation=20, ha="right")
        ax.set_title(f"{var} R")
        ax.grid(axis="y", alpha=0.22)
        if ci == 0:
            ax.set_ylabel("R / circular agreement")
        if ci == len(variables)-1:
            ax.legend(loc="best")
    fig.suptitle(title)
    fig.tight_layout()
    save_fig(fig, out)


def audit_case(rows: List[Dict[str, object]], site: str, period: str, case: str, root: str, sets: Sequence[str], note: str = ""):
    rows.append({"Site": site, "Period": period, "Case": case, "LES_root": root, "Set_IDs_used": ";".join(sets), "Note": note})

# =============================================================================
# Section 3.4 — Effect of Inlet Correction
# Role in the paper:
#   Compact mechanism-validation section, not an inlet-correction sensitivity study.
#
# Final choices fixed from manuscript116 + the user's MiLe PPT:
#   Site 1: Case 3B2 (DA3) vs Case 3B3 (DA3 + inlet correction).
#   Site 2: WRF-Nudge-CFD-DA3 vs bc_mod1 only.
#           bc_mod2 and bc_mod3 are not plotted or statistically compared here.
#   Site-2 profiles/statistics use original unshifted LES profiles.
#   TKE means horizontal TKE_h for OBS-LES error comparison.
# =============================================================================

OUTDIR = safe_mkdir(Path(__file__).resolve().parent / "paper2_3_4_outputs")

SITE1_CFG = {
    "DA3": dict(
        roots=[r"C:\PAPER2_DATA\2022.3\paper\中微尺度耦合_资料同化\tu\tu07\15_16\Case3B2\sets"],
        set_ids=["5381"],
        note="Case 3B2; 40/101/143 m CFD DA; exact MATLAB source/set 5381.",
    ),
    "DA3-IC": dict(
        roots=[r"C:\PAPER2_DATA\2022.3\paper\中微尺度耦合_资料同化\tu\tu07\15_16\Case3B3\sets"],
        set_ids=["4181"],
        note="Case 3B3; inlet-corrected 40/101/143 m CFD DA; exact MATLAB source/set 4181.",
    ),
}

SITE2_CFG = {
    "DA3": dict(
        roots=[r"C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf_da_cfd\sets"],
        set_ids=["4190", "4790", "5390", "5990", "6590", "7190"],
        note="Site 2, 20:00–21:00, WRF-Nudge-CFD-DA3; unshifted MATLAB profile sets.",
    ),
    "DA3-IC": dict(
        roots=[r"C:\PAPER2_DATA\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf_da_cfd_bc_mod1\sets"],
        set_ids=["4190", "4790", "5390", "5990", "6590", "7190"],
        note="Site 2 final IC case = bc_mod1, selected from PPT; unshifted MATLAB profile sets.",
    ),
}

SITE1_DA_HEIGHTS = np.array([40.0, 101.0, 143.0])
SITE2_DA_HEIGHTS = np.array([40.0, 100.0, 160.0])


def groups(obs_heights: np.ndarray, da_heights: np.ndarray):
    return {
        "All heights": obs_heights,
        "Assimilated heights": da_heights,
        "Non-assimilated heights": [h for h in obs_heights if h not in set(da_heights)],
    }


def plot_difference_profiles(obs: pd.DataFrame, before: pd.DataFrame, after: pd.DataFrame,
                             site: str, out: Path):
    z = obs["z"].to_numpy(float)
    b = interp_profile(before, z)
    a = interp_profile(after, z)
    fig, axes = plt.subplots(1, 3, figsize=(12.0, 4.8), sharey=True)
    vals = [
        (a["WS"].to_numpy() - b["WS"].to_numpy(), "IC − DA3 WS (m s$^{-1}$)"),
        (angle_diff_deg(a["WD"].to_numpy(), b["WD"].to_numpy()), "IC − DA3 WD (°)"),
        (a["TKE"].to_numpy() - b["TKE"].to_numpy(), "IC − DA3 $TKE_h$ (m$^2$ s$^{-2}$)"),
    ]
    for ax, (x, xlabel) in zip(axes, vals):
        ax.plot(x, z, marker="o")
        ax.axvline(0, linewidth=0.8, linestyle="--")
        ax.set_xlabel(xlabel)
        ax.grid(True, alpha=0.25)
    axes[0].set_ylabel("Height AGL (m)")
    fig.suptitle(f"{site}: response introduced by inlet correction")
    fig.tight_layout()
    save_fig(fig, out)



def main():
    rows: List[Dict[str, object]] = []
    audit: List[Dict[str, object]] = []

    # ---------------- Site 1: 3B2 vs 3B3 ----------------
    obs1 = read_site1_obs_profile("15")
    p1: Dict[str, pd.DataFrame] = {}
    for case, cfg in SITE1_CFG.items():
        try:
            p, root, used = mean_les_profile(cfg["roots"], cfg["set_ids"], fallback_last_n=0, required=False)
            if p is None:
                warnings.warn(f"Site 1 {case} unavailable.")
                continue
            p1[case] = p
            rows += profile_metrics_rows("Site 1", "15:20–16:00", case, p, obs1,
                                         groups(SITE1_HEIGHTS, SITE1_DA_HEIGHTS))
            audit_case(audit, "Site 1", "15:20–16:00", case, root, used, cfg["note"])
        except Exception as e:
            warnings.warn(f"Site 1 {case}: {e}")

    if set(["DA3", "DA3-IC"]).issubset(p1):
        plot_profile_panels(obs1, {"DA3": p1["DA3"], "DA3-IC": p1["DA3-IC"]},
                            "Section 3.4 — Site 1: effect of inlet correction",
                            OUTDIR / "Fig_3_4_site1_profiles",
                            mark_heights=SITE1_DA_HEIGHTS)
        plot_difference_profiles(obs1, p1["DA3"], p1["DA3-IC"], "Site 1",
                                 OUTDIR / "Fig_3_4_site1_IC_minus_DA3")

    # ---------------- Site 2: DA3 vs selected bc_mod1 only ----------------
    obs2 = read_site2_obs_profile(20, use_w_for_tke=False)
    p2: Dict[str, pd.DataFrame] = {}
    for case, cfg in SITE2_CFG.items():
        try:
            p, root, used = mean_les_profile(cfg["roots"], cfg["set_ids"], fallback_last_n=0, required=False)
            if p is None:
                warnings.warn(f"Site 2 {case} unavailable.")
                continue
            p2[case] = p
            rows += profile_metrics_rows("Site 2", "20:00–21:00", case, p, obs2,
                                         groups(SITE2_HEIGHTS, SITE2_DA_HEIGHTS))
            audit_case(audit, "Site 2", "20:00–21:00", case, root, used, cfg["note"])
        except Exception as e:
            warnings.warn(f"Site 2 {case}: {e}")

    if set(["DA3", "DA3-IC"]).issubset(p2):
        plot_profile_panels(obs2, {"DA3": p2["DA3"], "DA3-IC": p2["DA3-IC"]},
                            "Section 3.4 — Site 2: effect of inlet correction (bc_mod1)",
                            OUTDIR / "Fig_3_4_site2_profiles",
                            mark_heights=SITE2_DA_HEIGHTS)
        plot_difference_profiles(obs2, p2["DA3"], p2["DA3-IC"], "Site 2",
                                 OUTDIR / "Fig_3_4_site2_IC_minus_DA3")

    df = save_table(rows, OUTDIR / "section_3_4_profile_metrics.csv")
    save_table(audit, OUTDIR / "section_3_4_case_audit.csv")

    # Error change after inlet correction, separately for each site.
    gain_rows = []
    if not df.empty:
        allh = df[df["Group"] == "All heights"]
        for site in ["Site 1", "Site 2"]:
            for var in ["WS", "WD", "TKE"]:
                b = allh[(allh["Site"] == site) & (allh["Case"] == "DA3") & (allh["Variable"] == var)]
                a = allh[(allh["Site"] == site) & (allh["Case"] == "DA3-IC") & (allh["Variable"] == var)]
                if b.empty or a.empty:
                    continue
                rb, ra = b.iloc[0], a.iloc[0]
                row = {"Site": site, "Variable": var}
                for metric in ["MAE", "RMSE"]:
                    bv, av = float(rb[metric]), float(ra[metric])
                    row[f"{metric}_DA3"] = bv
                    row[f"{metric}_DA3_IC"] = av
                    row[f"{metric}_change_pct"] = 100.0*(bv-av)/bv if np.isfinite(bv) and bv != 0 else np.nan
                gain_rows.append(row)
        pd.DataFrame(gain_rows).to_csv(OUTDIR / "section_3_4_inlet_correction_error_change.csv",
                                        index=False, encoding="utf-8-sig")

        plot_metric_grid(df, "Site", "Case",
                         "Section 3.4 — Inlet correction: profile error response",
                         OUTDIR / "Fig_3_4_two_site_MAE_RMSE",
                         group_filter="All heights")
        plot_r_grid(df, "Site", "Case",
                    "Section 3.4 — Inlet correction: profile agreement",
                    OUTDIR / "Fig_3_4_two_site_R",
                    group_filter="All heights")

    print(f"Done. Outputs: {OUTDIR}")
    print("Site-2 inlet-correction case fixed to bc_mod1; mod2/mod3 are intentionally excluded.")
    if audit:
        print("\nCase/set audit (exact MATLAB sources):")
        print(pd.DataFrame(audit).to_string(index=False))


if __name__ == "__main__":
    main()
