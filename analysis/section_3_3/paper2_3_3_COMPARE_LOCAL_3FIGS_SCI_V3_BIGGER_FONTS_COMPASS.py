#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Paper 2 Section 3.3 - LOCAL comparison figures (SCI-focused final version)
===========================================================================

Local/Windows-only script. It does NOT read OpenFOAM VTK and does NOT require
PyVista/OpenFOAM. It reads numerical exports created by:
    paper2_3_3_streamwise_plot_v6_EXPORT_LOCAL_COMPARE.py

Final user-confirmed scope
--------------------------
1) Compare 1: S2_04_NUDGE_CFD vs S2_20_NUDGE_CFD
   - keep WS profiles, WD profiles, and WS cloud maps only
   - remove TKE profiles/clouds
   - crop everything at D2 (remove OUT and downstream-to-outlet region)
   - use larger fonts / thicker lines for SCI layout

2) Compare 2: S1_15_NUDGE_CFD vs S1_15_NUDGE_CFD_DA3
   3) Compare 3: S2_20_NUDGE_CFD vs S2_20_NUDGE_CFD_DA3
   - keep WS profiles, WD profiles, and WS cloud maps
   - add DA-effect WS difference cloud: WS_DA3 - WS_NoDA
   - add SourceU cloud (DA only)
   - remove TKE profiles/clouds
   - crop everything at D2
   - in the right-column DA3 profile panels, overlay the no-DA CFD profile as a
     gray dashed reference

Additional plotting rules
-------------------------
* Stations retained: IN, U2, U1, LD, D1, D2 (OUT removed everywhere)
* In all WS profile rows, the case IN profile is redrawn as a black dashed
  reference in the following stations.
* Compare 2/3 profile case styles follow Section 3.2 v40: baseline WRF-Nudge-CFD
  is red solid and WRF-Nudge-CFD + CFD-DA3 is pink dash-dot.
* At LD only, the exact FIRST_LAYER_V2 WRF+Nudging and OBS±1std references are
  overlaid from the exported CSV; nothing is digitized from a screenshot.
* For Compare 2/3, the CFD and CFD-DA3 WS/WD curves at LD are read from the
  exact Section-3.2 v40 radir profile sources and FINAL original-MATLAB set
  selections. Plot style is NOT copied from v40.
* Cloud maps are cropped slightly beyond D2 so the strange near-outlet feature
  is excluded from the final paper figures.
* Fonts, spines, cloud terrain lines, station lines, and profile lines are all
  deliberately thicker / larger for SCI-paper readability.
"""

from pathlib import Path
import math
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


# =============================================================================
# 0. USER SETTINGS
# =============================================================================
LOCAL_ROOT = Path(r"C:\PAPER2_DATA\2022.3\paper\中微尺度耦合_资料同化——微尺度\figure\tu6\3.3")
STREAMWISE_ROOT = LOCAL_ROOT / "paper2_3_3_streamwise_figures_v5"
OUTPUT_DIR = LOCAL_ROOT / "paper2_3_3_COMPARE_LOCAL"

FIRST_LAYER_FILENAME = "Fig_3_3_FIRST_LAYER_v2_exact_profile_values.csv"
REQUIRE_FIRST_LAYER_REFERENCE = True

SAVE_PNG = True
SAVE_PDF = True
DPI = 600
N_LEVELS = 55

# OUT is intentionally removed from all final comparison figures.
STATIONS = ["IN", "U2", "U1", "LD", "D1", "D2"]
STATION_COLORS = {
    "IN":  "#6A3D9A",
    "U2":  "#1F78B4",
    "U1":  "#00A6D6",
    "LD":  "#009E73",
    "D1":  "#E6AB02",
    "D2":  "#E66101",
}
INLET_REF_COLOR = "#111111"
# Plot style is intentionally independent of the Section-3.2 v40 source code.
# v40 is used below ONLY to reproduce the WS/WD DATA SOURCE at LD.
BASE_REF_COLOR = "#6F6F6F"
WRF_COLOR = "#F07C00"               # WRF + mesoscale nudging
OBS_COLOR = "#8E5CC2"               # OBS ±1 std
DIFF_CMAP = "RdBu_r"

COMPASS_8 = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

def deg_to_compass_label(deg):
    if not np.isfinite(deg):
        return ""
    d = float(deg) % 360.0
    idx = int(np.round(d / 45.0)) % 8
    return COMPASS_8[idx]

def apply_wd_compass_ticks(ax):
    ticks = ax.get_xticks()
    ax.set_xticks(ticks)
    ax.set_xticklabels([deg_to_compass_label(tt) for tt in ticks], fontsize=16.0)

COMPARES = [
    dict(
        key="COMPARE1_S2_04_vs_S2_20",
        title="Compare 1 - Site 2 flow-condition comparison",
        left="S2_04_NUDGE_CFD",
        right="S2_20_NUDGE_CFD",
        left_title="Site 2, 04:00-05:00",
        right_title="Site 2, 20:00-21:00",
        mode="flow_condition",
    ),
    dict(
        key="COMPARE2_S1_15_NoDA_vs_DA3",
        title="Compare 2 - Site 1, 15:00-16:00: No CFD-DA vs CFD-DA3",
        left="S1_15_NUDGE_CFD",
        right="S1_15_NUDGE_CFD_DA3",
        left_title="WRF-Nudge-CFD",
        right_title="WRF-Nudge-CFD + CFD-DA3",
        mode="noda_vs_da",
    ),
    dict(
        key="COMPARE3_S2_20_NoDA_vs_DA3",
        title="Compare 3 - Site 2, 20:00-21:00: No CFD-DA vs CFD-DA3",
        left="S2_20_NUDGE_CFD",
        right="S2_20_NUDGE_CFD_DA3",
        left_title="WRF-Nudge-CFD",
        right_title="WRF-Nudge-CFD + CFD-DA3",
        mode="noda_vs_da",
    ),
]

# Audit-only reference wind directions of the already sampled planes.
EXPECTED_SECTION_WD = {
    "S2_04_NUDGE_CFD": 157.16,
    "S1_15_NUDGE_CFD": 330.0,
    "S1_15_NUDGE_CFD_DA3": 330.0,
    "S2_20_NUDGE_CFD": float(__import__('os').environ.get('PAPER2_S2_20_OBS_WD_DEG','nan')),
    "S2_20_NUDGE_CFD_DA3": float(__import__('os').environ.get('PAPER2_S2_20_OBS_WD_DEG','nan')),
}

# -----------------------------------------------------------------------------
# Section 3.2 v40 WS/WD DATA SOURCE lock for the LiDAR (LD) profile only.
# IMPORTANT: these paths / set selections reproduce the FINAL v40 main branch
# (CORRECTED_ORIGINAL_CASE_SETS).  They do NOT define plot colors or linestyles.
# v40's radir_U_UMean.csv is the LiDAR/radir vertical profile, so it can replace
# the LD mini-panel only. IN/U2/U1/D1/D2 continue to come from the streamwise
# VTK/CSV export, because v40 contains no profiles at those five stations.
# -----------------------------------------------------------------------------
V40_LD_SOURCE = {
    "S1_15_NUDGE_CFD": dict(
        roots=[
            Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les\postProcessing\sets"),
            Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les\sets"),
        ],
        set_ids=["1790", "2390", "2990", "3600"],
        label="WRF-Nudge-CFD",
    ),
    "S1_15_NUDGE_CFD_DA3": dict(
        roots=[
            Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\yushe\yushe_2022_12_22_15_with_nudging_new_k_les_mod_test3_newtest19\sets"),
            Path(r"C:\PAPER2_DATA\2022.3\paper\中微尺度耦合_资料同化\tu\tu07\15_16\Case3B2\sets"),
        ],
        # FINAL v40 main uses ORIGINAL MATLAB set selection: DA3 = 5381 only.
        set_ids=["5381"],
        label="WRF-Nudge-CFD + CFD-DA3",
    ),
    "S2_20_NUDGE_CFD": dict(
        roots=[
            Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf\postProcessing\sets"),
            Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf\sets"),
        ],
        set_ids=["4190", "4790", "5390", "5990", "6590", "7190"],
        label="WRF-Nudge-CFD",
    ),
    "S2_20_NUDGE_CFD_DA3": dict(
        roots=[
            Path(r"C:\PAPER2_TOOLS\tian\shujuchuli\GW\nudging\mile\les\mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf_da_cfd\sets"),
        ],
        set_ids=["4190", "4790", "5390", "5990", "6590", "7190"],
        label="WRF-Nudge-CFD + CFD-DA3",
    ),
}

V40_SITE2_OPTIONAL_SET = "5990"

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 20.0,
    "axes.labelsize": 21.0,
    "axes.titlesize": 21.0,
    "axes.linewidth": 2.2,
    "xtick.labelsize": 17.0,
    "ytick.labelsize": 17.0,
    "xtick.major.width": 1.85,
    "ytick.major.width": 1.85,
    "xtick.minor.width": 1.50,
    "ytick.minor.width": 1.50,
    "legend.fontsize": 17.0,
    "legend.frameon": False,
    "savefig.bbox": "tight",
})


# =============================================================================
# 1. IO + BASIC HELPERS
# =============================================================================
def _norm_period(x):
    return str(x).replace("–", "-").replace("—", "-").strip()


def _find_col(df, names, required=False):
    cols = {str(c).strip(): c for c in df.columns}
    for n in names:
        if n in cols:
            return cols[n]
    if required:
        raise KeyError("Missing one of required columns: %s" % list(names))
    return None


def find_first_layer_csv():
    candidates = [
        LOCAL_ROOT / FIRST_LAYER_FILENAME,
        LOCAL_ROOT / "paper2_3_3_first_layer_v2_STRICT_LATEST" / FIRST_LAYER_FILENAME,
        Path(__file__).resolve().parent / FIRST_LAYER_FILENAME,
    ]
    for p in candidates:
        if p.exists():
            return p
    for root in [LOCAL_ROOT, LOCAL_ROOT.parent]:
        if root.exists():
            hits = list(root.rglob(FIRST_LAYER_FILENAME))
            if hits:
                return hits[0]
    return None


def load_first_layer_reference():
    p = find_first_layer_csv()
    if p is None:
        msg = (
            "Could not find %s. Put the exact-profile CSV exported by "
            "paper2_3_3_inflow_bias_CFD_response_FIRST_LAYER_v2_STRICT_LATEST.py "
            "under %s (or a subfolder)." % (FIRST_LAYER_FILENAME, LOCAL_ROOT)
        )
        if REQUIRE_FIRST_LAYER_REFERENCE:
            raise FileNotFoundError(msg)
        warnings.warn(msg)
        return None, None
    print("FIRST_LAYER reference:", p)
    return pd.read_csv(p), p


def reference_profiles(ref_df, site, period):
    if ref_df is None:
        return {}
    if not all(c in ref_df.columns for c in ["Site", "Period", "Series"]):
        raise KeyError("FIRST_LAYER CSV must contain Site, Period, Series")
    m = (
        ref_df["Site"].astype(str).str.strip().eq(site) &
        ref_df["Period"].map(_norm_period).eq(_norm_period(period))
    )
    d = ref_df[m].copy()
    if d.empty:
        raise RuntimeError("No FIRST_LAYER rows for %s %s" % (site, period))

    zc = _find_col(d, ["z", "z_agl_m", "height", "height_agl_m"], required=True)
    wsc = _find_col(d, ["WS", "wind_speed"], required=True)
    wdc = _find_col(d, ["WD", "wind_direction"], required=True)
    wsstd = _find_col(d, ["WS_STD_PROFILE", "WS_STD", "WS_std"])
    wdstd = _find_col(d, ["WD_STD_PROFILE", "WD_STD", "WD_std"])

    out = {}
    for series in ["OBS", "WRF+Nudging"]:
        q = d[d["Series"].astype(str).str.strip().eq(series)].copy()
        if q.empty:
            continue
        qq = pd.DataFrame({
            "z": pd.to_numeric(q[zc], errors="coerce"),
            "WS": pd.to_numeric(q[wsc], errors="coerce"),
            "WD": pd.to_numeric(q[wdc], errors="coerce"),
        })
        qq["WS_STD"] = pd.to_numeric(q[wsstd], errors="coerce") if wsstd else np.nan
        qq["WD_STD"] = pd.to_numeric(q[wdstd], errors="coerce") if wdstd else np.nan
        qq = qq.replace([np.inf, -np.inf], np.nan).dropna(subset=["z"])
        out[series] = qq.sort_values("z")
    return out


def _npz_scalar(d, key, default=""):
    keys = d.files if hasattr(d, "files") else d.keys()
    if key not in keys:
        return default
    a = np.asarray(d[key])
    if a.ndim == 0:
        return a.item()
    if a.size == 1:
        return a.reshape(-1)[0].item()
    return a


def load_case(case_key):
    cdir = STREAMWISE_ROOT / case_key
    p_csv = cdir / (case_key + "_streamwise_profiles.csv")
    p_npz = cdir / (case_key + "_cloud_fields.npz")
    if not p_csv.exists():
        raise FileNotFoundError("Missing profile CSV: %s" % p_csv)
    if not p_npz.exists():
        raise FileNotFoundError(
            "Missing cloud NPZ: %s\n"
            "Run paper2_3_3_streamwise_plot_v6_EXPORT_LOCAL_COMPARE.py on HPC, "
            "then recopy paper2_3_3_streamwise_figures_v5." % p_npz
        )
    prof = pd.read_csv(p_csv)
    z = np.load(p_npz, allow_pickle=False)
    cloud = {k: z[k] for k in z.files}
    z.close()

    got = float(np.asarray(cloud.get("obs_wd_deg", np.nan)).reshape(-1)[0])
    exp = EXPECTED_SECTION_WD.get(case_key)
    if exp is not None and np.isfinite(got) and abs(got - exp) > 0.05:
        raise RuntimeError(
            "%s: sampled-plane reference WD changed: got %.6f, expected %.6f" %
            (case_key, got, exp)
        )

    return dict(key=case_key, dir=cdir, prof=prof, cloud=cloud)


# =============================================================================
# 1B. SECTION 3.2 V40 LD WS/WD DATA-SOURCE READER
# =============================================================================
def _v40_choose_root(roots):
    for r in roots:
        if Path(r).exists():
            return Path(r)
    return None


def _v40_interp(z_src, x_src, z_dst):
    z = np.asarray(z_src, float)
    x = np.asarray(x_src, float)
    good = np.isfinite(z) & np.isfinite(x)
    if np.sum(good) < 2:
        return np.full_like(np.asarray(z_dst, float), np.nan, dtype=float)
    z = z[good]; x = x[good]
    order = np.argsort(z)
    z = z[order]; x = x[order]
    zu, idx = np.unique(z, return_index=True)
    xu = x[idx]
    out = np.interp(np.asarray(z_dst, float), zu, xu)
    zd = np.asarray(z_dst, float)
    out[(zd < zu[0]) | (zd > zu[-1])] = np.nan
    return out


def _v40_read_one_radir_profile(set_dir):
    """Replicate the v40 WS/WD source reader for one CFD profile set."""
    set_dir = Path(set_dir)
    uf = set_dir / "radir_U_UMean.csv"
    rf = set_dir / "radir_RMean_uuMean_uuRTotal.csv"
    # v40 requires both files to regard the set as a valid LES profile.
    if not uf.exists() or not rf.exists():
        raise FileNotFoundError("Missing v40 U/R profile in %s" % set_dir)
    udat = np.atleast_2d(np.loadtxt(uf, delimiter=",", skiprows=1))
    rdat = np.atleast_2d(np.loadtxt(rf, delimiter=",", skiprows=1))
    n = min(len(udat), len(rdat))
    if n == 0:
        raise RuntimeError("Empty v40 U/R profile in %s" % set_dir)
    udat = udat[:n]
    z = udat[:, 0] - udat[0, 0]
    ux = udat[:, 4]
    vy = udat[:, 5]
    ws = np.hypot(ux, vy)
    wd = np.mod(270.0 - np.rad2deg(np.arctan2(vy, ux)), 360.0)
    return pd.DataFrame({"z_agl_m": z, "WS": ws, "WD": wd})


def _v40_mean_profiles(profs):
    """Replicate v40 profile averaging: scalar WS mean + circular WD mean."""
    if not profs:
        return pd.DataFrame()
    zref = profs[0]["z_agl_m"].to_numpy(float)
    ws_stack = []
    cos_stack = []
    sin_stack = []
    for p in profs:
        z = p["z_agl_m"].to_numpy(float)
        ws = _v40_interp(z, p["WS"].to_numpy(float), zref)
        wd = p["WD"].to_numpy(float)
        # Interpolate direction through vector components, then circular-average.
        u = -p["WS"].to_numpy(float) * np.sin(np.deg2rad(wd))
        v = -p["WS"].to_numpy(float) * np.cos(np.deg2rad(wd))
        ui = _v40_interp(z, u, zref)
        vi = _v40_interp(z, v, zref)
        wdi = np.mod(270.0 - np.rad2deg(np.arctan2(vi, ui)), 360.0)
        ws_stack.append(ws)
        cos_stack.append(np.cos(np.deg2rad(wdi)))
        sin_stack.append(np.sin(np.deg2rad(wdi)))
    ws_mean = np.nanmean(np.vstack(ws_stack), axis=0)
    c = np.nanmean(np.vstack(cos_stack), axis=0)
    s = np.nanmean(np.vstack(sin_stack), axis=0)
    wd_mean = np.mod(np.rad2deg(np.arctan2(s, c)), 360.0)
    return pd.DataFrame({"z_agl_m": zref, "WS": ws_mean, "WD": wd_mean})


def load_v40_ld_profile(case_key, required=False):
    cfg = V40_LD_SOURCE.get(case_key)
    if cfg is None:
        return None
    root = _v40_choose_root(cfg["roots"])
    if root is None:
        msg = "v40 LD source root not found for %s; candidates=%s" % (case_key, cfg["roots"])
        if required:
            raise FileNotFoundError(msg)
        warnings.warn(msg)
        return None
    profs = []
    used = []
    missing = []
    for sid in cfg["set_ids"]:
        try:
            p = _v40_read_one_radir_profile(root / str(sid))
            profs.append(p); used.append(str(sid))
        except Exception:
            missing.append(str(sid))
    required_missing = [x for x in missing if not (case_key.startswith("S2_") and x == V40_SITE2_OPTIONAL_SET)]
    if required_missing:
        raise RuntimeError("v40 LD source missing required sets for %s: %s; root=%s" %
                           (case_key, required_missing, root))
    if not profs:
        raise RuntimeError("No v40 LD profile sets could be read for %s from %s" % (case_key, root))
    out = _v40_mean_profiles(profs)
    out.attrs["v40_root"] = str(root)
    out.attrs["v40_requested_sets"] = ";".join(map(str, cfg["set_ids"]))
    out.attrs["v40_used_sets"] = ";".join(used)
    out.attrs["v40_missing_sets"] = ";".join(missing)
    out.attrs["v40_label"] = cfg["label"]
    return out


# =============================================================================
# 2. PROFILE HELPERS
# =============================================================================
def station_frame(case, label):
    q = case["prof"][case["prof"]["label"].astype(str).eq(label)].copy()
    if q.empty:
        raise RuntimeError("%s missing station %s in profile CSV" % (case["key"], label))
    return q.sort_values("z_agl_m")


def unwrap_near(values_deg, center_deg):
    a = np.asarray(values_deg, float)
    return center_deg + (((a - center_deg + 180.0) % 360.0) - 180.0)


def finite_xlim(arrays, pad=0.06, floor_zero=False):
    vals = []
    for a in arrays:
        x = np.asarray(a, float)
        x = x[np.isfinite(x)]
        if x.size:
            vals.append(x)
    if not vals:
        return (0.0, 1.0)
    a = np.concatenate(vals)
    lo = float(np.nanmin(a))
    hi = float(np.nanmax(a))
    if floor_zero:
        lo = min(lo, 0.0)
    if not np.isfinite(lo) or not np.isfinite(hi):
        return (0.0, 1.0)
    if hi <= lo:
        hi = lo + 1.0
    span = hi - lo
    lo -= pad * span
    hi += pad * span
    if floor_zero:
        lo = min(lo, 0.0)
    return lo, hi


def profile_xlim_for_compare(left, right, refs, var, wd_ref):
    arrs = []
    for case in [left, right]:
        for lab in STATIONS:
            q = station_frame(case, lab)
            x = q[var].to_numpy(float)
            arrs.append(unwrap_near(x, wd_ref) if var == "WD" else x)
    for ref in refs:
        if ref:
            for key in ["OBS", "WRF+Nudging"]:
                if key in ref and not ref[key].empty:
                    a = ref[key][var].to_numpy(float)
                    arrs.append(unwrap_near(a, wd_ref) if var == "WD" else a)
    return finite_xlim(arrs, pad=0.065, floor_zero=(var == "WS"))


def _plot_reference_at_ld(ax, ref, var, wd_ref, zmax):
    if not ref:
        return
    wrf = ref.get("WRF+Nudging")
    if wrf is not None and not wrf.empty:
        x = wrf[var].to_numpy(float)
        if var == "WD":
            x = unwrap_near(x, wd_ref)
        z = wrf["z"].to_numpy(float)
        good = np.isfinite(x) & np.isfinite(z) & (z >= 0) & (z <= zmax)
        if np.any(good):
            ax.plot(x[good], z[good], color=WRF_COLOR, lw=3.35, zorder=7)

    obs = ref.get("OBS")
    if obs is not None and not obs.empty:
        x = obs[var].to_numpy(float)
        if var == "WD":
            x = unwrap_near(x, wd_ref)
        z = obs["z"].to_numpy(float)
        sd = obs[(var + "_STD")].to_numpy(float) if (var + "_STD") in obs.columns else np.full(len(obs), np.nan)
        good = np.isfinite(x) & np.isfinite(z) & (z >= 0) & (z <= zmax)
        if np.any(good):
            err = np.where(np.isfinite(sd[good]), np.maximum(sd[good], 0.0), 0.0)
            ax.errorbar(
                x[good], z[good], xerr=err,
                fmt="o-" if var == "WS" else "o",
                color=OBS_COLOR, ecolor=OBS_COLOR,
                markersize=7.0, linewidth=2.35, elinewidth=1.85,
                capsize=3.4, capthick=1.65, zorder=8,
            )


def plot_profile_group(fig, subspec, case, var, xlim, wd_ref, ref, zmax,
                       overlay_case=None, add_station_y=False,
                       ld_override=None, overlay_ld_override=None):
    sub = subspec.subgridspec(1, len(STATIONS), wspace=0.16)
    axes = []
    inlet = station_frame(case, "IN")
    z_in = inlet["z_agl_m"].to_numpy(float)
    x_in = inlet[var].to_numpy(float)
    if var == "WD":
        x_in = unwrap_near(x_in, wd_ref)

    unit = {"WS": "m s$^{-1}$", "WD": "compass"}[var]
    row_title = {"WS": "Wind speed", "WD": "Wind direction"}[var]

    for j, lab in enumerate(STATIONS):
        ax = fig.add_subplot(sub[0, j])
        axes.append(ax)

        if lab == "LD" and ld_override is not None:
            q = ld_override.copy()
        else:
            q = station_frame(case, lab)
        z = q["z_agl_m"].to_numpy(float)
        x = q[var].to_numpy(float)
        if var == "WD":
            x = unwrap_near(x, wd_ref)
        good = np.isfinite(x) & np.isfinite(z)
        if np.any(good):
            ax.plot(x[good], z[good], color=STATION_COLORS[lab], lw=4.15, zorder=5)

        if overlay_case is not None:
            if lab == "LD" and overlay_ld_override is not None:
                q0 = overlay_ld_override.copy()
            else:
                q0 = station_frame(overlay_case, lab)
            z0 = q0["z_agl_m"].to_numpy(float)
            x0 = q0[var].to_numpy(float)
            if var == "WD":
                x0 = unwrap_near(x0, wd_ref)
            g0 = np.isfinite(x0) & np.isfinite(z0)
            if np.any(g0):
                ax.plot(x0[g0], z0[g0], color=BASE_REF_COLOR, ls='-.', lw=3.20, zorder=3)

        if var == "WS" and lab != "IN":
            goodi = np.isfinite(x_in) & np.isfinite(z_in)
            if np.any(goodi):
                ax.plot(x_in[goodi], z_in[goodi], color=INLET_REF_COLOR,
                        ls=':', lw=2.95, zorder=2)

        if lab == "LD":
            _plot_reference_at_ld(ax, ref, var, wd_ref, zmax)

        ax.set_ylim(0.0, zmax)
        ax.set_xlim(*xlim)
        ax.grid(True, alpha=0.18, linewidth=1.0)
        ax.set_title(lab, color=STATION_COLORS[lab], fontsize=19.5,
                     fontweight='bold', pad=7.0)
        ax.tick_params(axis='both', labelsize=16.2, pad=2.8, width=1.75, length=4.5)
        ax.locator_params(axis='x', nbins=3)
        for spine in ax.spines.values():
            spine.set_linewidth(2.15)
            spine.set_color('0.18')
        if j == 0:
            ylab = 'Height AGL (m)'
            if add_station_y:
                ylab = row_title + '\n' + ylab
            ax.set_ylabel(ylab, fontsize=18.6, labelpad=7.2)
        else:
            ax.tick_params(axis='y', labelleft=False)
        if j == len(STATIONS) // 2:
            ax.set_xlabel(row_title + ('\n' + '(m s$^{-1}$)' if var=='WS' else '\n(compass)'), fontsize=18.0, labelpad=6.5)
        else:
            ax.set_xlabel('')
        if var == 'WD':
            apply_wd_compass_ticks(ax)
    return axes


# =============================================================================
# 3. CLOUD HELPERS
# =============================================================================
def cloud_field(case, prefix):
    c = case["cloud"]
    keys = [prefix + "_s", prefix + "_z", prefix + "_grid"]
    if not all(k in c for k in keys):
        return None
    return np.asarray(c[keys[0]], float), np.asarray(c[keys[1]], float), np.asarray(c[keys[2]], float)


def robust_range(fields, zero_floor=False, qlo=0.005, qhi=0.995):
    vals = []
    for f in fields:
        if f is None:
            continue
        a = np.asarray(f[2], float)
        a = a[np.isfinite(a)]
        if len(a):
            vals.append(a)
    if not vals:
        return None
    a = np.concatenate(vals)
    lo = float(np.quantile(a, qlo))
    hi = float(np.quantile(a, qhi))
    if zero_floor:
        lo = 0.0
    if hi <= lo:
        hi = lo + max(1e-12, abs(lo) * 0.05)
    return lo, hi


def symmetric_range(arr, q=0.995):
    a = np.asarray(arr, float)
    a = a[np.isfinite(a)]
    if a.size == 0:
        return (-1.0, 1.0)
    vmax = float(np.quantile(np.abs(a), q))
    if not np.isfinite(vmax) or vmax <= 0:
        vmax = max(float(np.nanmax(np.abs(a))) if a.size else 1.0, 1e-6)
    return (-vmax, vmax)


def common_cloud_ylim(left, right):
    mins, maxs = [], []
    for case in [left, right]:
        c = case["cloud"]
        ts = np.asarray(c["terrain_z"], float)
        cloud_h = float(np.asarray(c.get("cloud_zmax_agl", 250.0)).reshape(-1)[0])
        mins.append(float(np.nanmin(ts)) - 15.0)
        maxs.append(float(np.nanmax(ts)) + cloud_h + 25.0)
    return min(mins), max(maxs)


def compare_xlim(case):
    c = case["cloud"]
    sg = np.asarray(c["terrain_s"], float)
    ss = np.asarray(c["station_s"], float)
    labs = [str(x) for x in np.asarray(c["station_labels"]).reshape(-1)]
    mapping = dict(zip(labs, ss))
    smin = float(np.nanmin(sg))
    smax = float(np.nanmax(sg))
    d2 = float(mapping.get("D2", smax))
    pad = 0.02 * (smax - smin)
    return smin, d2 + pad


def _crop_cloud_arrays(s, z, V, xlim):
    mask = np.asarray(s, float) <= float(xlim[1])
    return np.asarray(s, float)[mask], np.asarray(z, float), np.asarray(V, float)[:, mask]


def plot_cloud(ax, case, prefix, vrange, cmap, ylim, xlim, show_ylabel=True):
    fld = cloud_field(case, prefix)
    if fld is None:
        return None
    s, z, V = fld
    s, z, V = _crop_cloud_arrays(s, z, V, xlim)
    lo, hi = vrange
    levels = np.linspace(lo, hi, N_LEVELS)
    h = ax.contourf(s, z, V, levels=levels, cmap=cmap, extend="both")

    c = case["cloud"]
    sg = np.asarray(c["terrain_s"], float)
    zg = np.asarray(c["terrain_z"], float)
    keep_t = sg <= float(xlim[1])
    sg = sg[keep_t]
    zg = zg[keep_t]
    ax.fill_between(sg, ylim[0] - 500.0, zg, color="0.70", zorder=7)
    ax.plot(sg, zg, color="0.18", lw=2.55, zorder=8)

    ss = np.asarray(c["station_s"], float)
    labs = [str(x) for x in np.asarray(c["station_labels"]).reshape(-1)]
    for x, lab in zip(ss, labs):
        if lab not in STATIONS or x > xlim[1]:
            continue
        ax.axvline(x, color=STATION_COLORS.get(lab, "0.4"), lw=2.15, alpha=0.82, zorder=8)
        ax.text(x, 0.985, lab, transform=ax.get_xaxis_transform(),
                ha="center", va="top", fontsize=16.5, fontweight="bold",
                color=STATION_COLORS.get(lab, "0.15"),
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.76, pad=1.0), zorder=10)
    ax.axvline(0.0, color="k", ls="--", lw=2.10, zorder=9)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_xlabel("Along-wind distance from LiDAR (m)", fontsize=18.4, labelpad=6.4)
    ax.set_ylabel("Elevation z (m)" if show_ylabel else "", fontsize=18.4, labelpad=7.0)
    ax.tick_params(labelsize=16.2, width=1.65, length=4.8)
    for spine in ax.spines.values():
        spine.set_linewidth(2.0)
        spine.set_color("0.20")
    ax.grid(False)
    return h


def plot_diff_cloud(ax, left, right, prefix, xlim, ylim, show_ylabel=True):
    lf = cloud_field(left, prefix)
    rf = cloud_field(right, prefix)
    if lf is None or rf is None:
        raise RuntimeError("Missing %s cloud field for difference plot" % prefix)
    sl, zl, Vl = lf
    sr, zr, Vr = rf
    if Vl.shape != Vr.shape or sl.shape != sr.shape or zl.shape != zr.shape or \
       not (np.allclose(sl, sr, equal_nan=True) and np.allclose(zl, zr, equal_nan=True)):
        raise RuntimeError("Difference cloud requires matching grids for %s" % prefix)
    diff = Vr - Vl
    sl, zl, diff = _crop_cloud_arrays(sl, zl, diff, xlim)
    lo, hi = symmetric_range(diff)
    levels = np.linspace(lo, hi, N_LEVELS)
    h = ax.contourf(sl, zl, diff, levels=levels, cmap=DIFF_CMAP, extend="both")

    c = right["cloud"]
    sg = np.asarray(c["terrain_s"], float)
    zg = np.asarray(c["terrain_z"], float)
    keep_t = sg <= float(xlim[1])
    sg = sg[keep_t]
    zg = zg[keep_t]
    ax.fill_between(sg, ylim[0] - 500.0, zg, color="0.70", zorder=7)
    ax.plot(sg, zg, color="0.18", lw=2.55, zorder=8)
    ss = np.asarray(c["station_s"], float)
    labs = [str(x) for x in np.asarray(c["station_labels"]).reshape(-1)]
    for x, lab in zip(ss, labs):
        if lab not in STATIONS or x > xlim[1]:
            continue
        ax.axvline(x, color=STATION_COLORS.get(lab, "0.4"), lw=2.15, alpha=0.82, zorder=8)
        ax.text(x, 0.985, lab, transform=ax.get_xaxis_transform(),
                ha="center", va="top", fontsize=16.5, fontweight="bold",
                color=STATION_COLORS.get(lab, "0.15"),
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.76, pad=1.0), zorder=10)
    ax.axvline(0.0, color="k", ls="--", lw=2.10, zorder=9)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_xlabel("Along-wind distance from LiDAR (m)", fontsize=18.4, labelpad=6.4)
    ax.set_ylabel("Elevation z (m)" if show_ylabel else "", fontsize=18.4, labelpad=7.0)
    ax.tick_params(labelsize=16.2, width=1.65, length=4.8)
    for spine in ax.spines.values():
        spine.set_linewidth(2.0)
        spine.set_color("0.20")
    ax.grid(False)
    return h


# =============================================================================
# 4. FIGURE-SPECIFIC LEGENDS / TITLES
# =============================================================================
def line_legend_handles(mode="flow_condition"):
    handles = [
        Line2D([0], [0], color=STATION_COLORS["LD"], lw=4.15,
               label="CFD profile at panel station"),
    ]
    if mode == "noda_vs_da":
        handles.append(Line2D([0], [0], color=BASE_REF_COLOR, lw=3.20, ls="-.",
                              label="No-DA CFD reference"))
    handles.extend([
        Line2D([0], [0], color=INLET_REF_COLOR, lw=2.95, ls=":",
               label="IN WS reference"),
        Line2D([0], [0], color=WRF_COLOR, lw=3.35,
               label="WRF + mesoscale nudging at LD"),
        Line2D([0], [0], color=OBS_COLOR, lw=2.35, marker='o', markersize=7.2,
               label="OBS ±1 std at LD"),
    ])
    return handles


def station_legend_handles():
    return [
        Line2D([0], [0], color=STATION_COLORS[lab], lw=3.2, label=lab) for lab in STATIONS
    ]


def add_compare_header(fig, cfg, axes_top_left, axes_top_right, two_legends=False):
    fig.suptitle(cfg["title"], fontsize=26.0, fontweight="bold", y=0.989)
    fig.text((axes_top_left[0].get_position().x0 + axes_top_left[-1].get_position().x1) / 2.0,
             0.944, cfg["left_title"], ha="center", va="bottom",
             fontsize=21.5, fontweight="bold")
    fig.text((axes_top_right[0].get_position().x0 + axes_top_right[-1].get_position().x1) / 2.0,
             0.944, cfg["right_title"], ha="center", va="bottom",
             fontsize=21.5, fontweight="bold")

    mode = cfg.get("mode", "flow_condition")
    handles = line_legend_handles(mode=mode)
    leg1 = fig.legend(handles=handles,
                      loc="upper center", bbox_to_anchor=(0.50, 0.976),
                      ncol=min(len(handles), 5), frameon=False,
                      columnspacing=1.35, handlelength=2.4, handletextpad=0.75)
    for t in leg1.get_texts():
        t.set_fontsize(17.2)
    if two_legends:
        leg2 = fig.legend(handles=station_legend_handles(),
                          loc="upper center", bbox_to_anchor=(0.50, 0.952),
                          ncol=len(STATIONS), frameon=False, columnspacing=1.08,
                          handlelength=2.0, handletextpad=0.45)
        for t in leg2.get_texts():
            t.set_fontsize(16.8)
        fig.add_artist(leg1)


# =============================================================================
# 5. ONE COMPLETE COMPARISON FIGURE
# =============================================================================
def build_compare_figure(cfg, left, right, ref_left, ref_right):
    mode = cfg["mode"]
    # Keep Compare 1 the same overall size as Compare 2/3. The missing bottom-row
    # cloud panels are left blank to preserve a consistent layout across all figures.
    fig = plt.figure(figsize=(32.8, 23.4))
    gs = fig.add_gridspec(
        4, 2,
        left=0.046, right=0.982, bottom=0.045, top=0.905,
        hspace=0.42, wspace=0.10,
        height_ratios=[1.0, 1.0, 1.18, 1.18],
    )

    refs = [ref_left, ref_right]
    wd_ref = float(np.nanmean([EXPECTED_SECTION_WD[left["key"]], EXPECTED_SECTION_WD[right["key"]]]))
    zmax = max(
        float(pd.to_numeric(left["prof"]["z_agl_m"], errors="coerce").max()),
        float(pd.to_numeric(right["prof"]["z_agl_m"], errors="coerce").max()),
    )
    left_overlay = None
    right_overlay = left if mode == "noda_vs_da" else None

    v40_left_ld = load_v40_ld_profile(left["key"], required=(mode == "noda_vs_da")) if mode == "noda_vs_da" else None
    v40_right_ld = load_v40_ld_profile(right["key"], required=(mode == "noda_vs_da")) if mode == "noda_vs_da" else None
    v40_overlay_ld = v40_left_ld if mode == "noda_vs_da" else None

    xlims = {}
    for var in ["WS", "WD"]:
        lo, hi = profile_xlim_for_compare(left, right, refs, var, wd_ref)
        extras = []
        for q in [v40_left_ld, v40_right_ld]:
            if q is not None and not q.empty and var in q.columns:
                a = q[var].to_numpy(float)
                extras.append(unwrap_near(a, wd_ref) if var == "WD" else a)
        if extras:
            elo, ehi = finite_xlim(extras, pad=0.03, floor_zero=(var == "WS"))
            lo = min(lo, elo); hi = max(hi, ehi)
        xlims[var] = (lo, hi)

    axes_top_left = plot_profile_group(
        fig, gs[0, 0], left, "WS", xlims["WS"], wd_ref, ref_left, zmax,
        overlay_case=left_overlay, add_station_y=True, ld_override=v40_left_ld, overlay_ld_override=None
    )
    axes_top_right = plot_profile_group(
        fig, gs[0, 1], right, "WS", xlims["WS"], wd_ref, ref_right, zmax,
        overlay_case=right_overlay, add_station_y=True, ld_override=v40_right_ld, overlay_ld_override=v40_overlay_ld
    )
    plot_profile_group(
        fig, gs[1, 0], left, "WD", xlims["WD"], wd_ref, ref_left, zmax,
        overlay_case=left_overlay, add_station_y=True, ld_override=v40_left_ld, overlay_ld_override=None
    )
    plot_profile_group(
        fig, gs[1, 1], right, "WD", xlims["WD"], wd_ref, ref_right, zmax,
        overlay_case=right_overlay, add_station_y=True, ld_override=v40_right_ld, overlay_ld_override=v40_overlay_ld
    )

    xl_left = compare_xlim(left)
    xl_right = compare_xlim(right)
    xlim_cloud = (min(xl_left[0], xl_right[0]), max(xl_left[1], xl_right[1]))
    ylim = common_cloud_ylim(left, right)

    # Row 3: left/right WS cloud panels, each with its own colorbar.
    for side_case, cell, title, show_ylabel, mode_local in [
        (left, gs[2, 0], 'WS field', True, mode),
        (right, gs[2, 1], 'WS field', False, mode),
    ]:
        sub = cell.subgridspec(1, 2, width_ratios=[1.0, 0.040], wspace=0.10)
        ax = fig.add_subplot(sub[0, 0])
        cax = fig.add_subplot(sub[0, 1])
        if mode_local == 'flow_condition':
            vr = robust_range([cloud_field(side_case, 'WS')], zero_floor=True)
        else:
            vr = robust_range([cloud_field(left, 'WS'), cloud_field(right, 'WS')], zero_floor=True)
        h = plot_cloud(ax, side_case, 'WS', vr, 'viridis', ylim, xlim_cloud, show_ylabel=show_ylabel)
        ax.set_title(title, fontsize=18.2, fontweight='bold', pad=6.8)
        cb = fig.colorbar(h, cax=cax)
        cb.set_label('m s$^{-1}$', fontsize=17.4, labelpad=8.5)
        cb.ax.tick_params(labelsize=15.8, width=1.55)
        for spine in cax.spines.values():
            spine.set_linewidth(1.8)

    # Row 4: blank for Compare 1; 2x2 cloud layout continuation for Compare 2/3.
    if mode == 'flow_condition':
        for cell in [gs[3, 0], gs[3, 1]]:
            axblank = fig.add_subplot(cell)
            axblank.axis('off')
    else:
        sub_diff = gs[3, 0].subgridspec(1, 2, width_ratios=[1.0, 0.040], wspace=0.10)
        axd = fig.add_subplot(sub_diff[0, 0])
        caxd = fig.add_subplot(sub_diff[0, 1])
        hd = plot_diff_cloud(axd, left, right, 'WS', xlim_cloud, ylim, show_ylabel=True)
        axd.set_title('DA effect on WS field (CFD-DA3 - no CFD-DA)', fontsize=18.2, fontweight='bold', pad=6.8)
        cbd = fig.colorbar(hd, cax=caxd)
        cbd.set_label('ΔWS (m s$^{-1}$)', fontsize=17.2, labelpad=8.5)
        cbd.ax.tick_params(labelsize=15.6, width=1.55)
        for spine in caxd.spines.values():
            spine.set_linewidth(1.8)

        sub_src = gs[3, 1].subgridspec(1, 2, width_ratios=[1.0, 0.040], wspace=0.10)
        axsrc = fig.add_subplot(sub_src[0, 0])
        caxs = fig.add_subplot(sub_src[0, 1])
        rf_src = cloud_field(right, 'SourceU_mean_mag')
        if rf_src is None:
            raise RuntimeError('DA case %s has no SourceU_mean_mag_grid' % right['key'])
        vr_src = robust_range([rf_src], zero_floor=True)
        hs = plot_cloud(axsrc, right, 'SourceU_mean_mag', vr_src, 'magma', ylim, xlim_cloud, show_ylabel=False)
        axsrc.set_title('CFD-DA source magnitude', fontsize=18.2, fontweight='bold', pad=6.8)
        cbs = fig.colorbar(hs, cax=caxs)
        unit = str(_npz_scalar(right['cloud'], 'SourceU_unit_label', 'OpenFOAM source units'))
        cbs.set_label(unit, fontsize=16.4, labelpad=8.0)
        cbs.ax.tick_params(labelsize=15.2, width=1.55)
        for spine in caxs.spines.values():
            spine.set_linewidth(1.8)

    add_compare_header(fig, cfg, axes_top_left, axes_top_right, two_legends=(mode == 'flow_condition'))

    out_png = OUTPUT_DIR / (cfg['key'] + '.png')
    out_pdf = OUTPUT_DIR / (cfg['key'] + '.pdf')
    if SAVE_PNG:
        fig.savefig(out_png, dpi=DPI)
    if SAVE_PDF:
        fig.savefig(out_pdf)
    print('Saved:', out_png)
    if SAVE_PDF:
        print('Saved:', out_pdf)
    plt.close(fig)
    print("Saved:", out_png)
    if SAVE_PDF:
        print("Saved:", out_pdf)


# =============================================================================
# 6. MAIN
# =============================================================================
def main():
    if not STREAMWISE_ROOT.exists():
        raise FileNotFoundError("STREAMWISE_ROOT does not exist: %s" % STREAMWISE_ROOT)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    ref_df, ref_path = load_first_layer_reference()

    needed = sorted(set([c["left"] for c in COMPARES] + [c["right"] for c in COMPARES]))
    cases = {k: load_case(k) for k in needed}

    refs = {}
    for key, case in cases.items():
        c = case["cloud"]
        site = str(_npz_scalar(c, "site", ""))
        period = str(_npz_scalar(c, "period", ""))
        refs[key] = reference_profiles(ref_df, site, period) if ref_df is not None else {}

    print("=" * 118)
    print("Paper 2 Section 3.3 LOCAL comparisons - final SCI version")
    print("Streamwise root:", STREAMWISE_ROOT)
    print("Output:", OUTPUT_DIR)
    print("Three comparisons:")
    for c in COMPARES:
        print("  %s: %s  vs  %s" % (c["key"], c["left"], c["right"]))
    print("=" * 118)

    failures = []
    for cfg in COMPARES:
        try:
            build_compare_figure(
                cfg,
                cases[cfg["left"]], cases[cfg["right"]],
                refs[cfg["left"]], refs[cfg["right"]],
            )
        except Exception as exc:
            failures.append((cfg["key"], str(exc)))
            print("ERROR", cfg["key"], ":", exc)

    audit = []
    for cfg in COMPARES:
        for side in ["left", "right"]:
            key = cfg[side]
            c = cases[key]["cloud"]
            audit.append({
                "compare": cfg["key"], "side": side, "case": key,
                "site": str(_npz_scalar(c, "site", "")),
                "period": str(_npz_scalar(c, "period", "")),
                "reference_WD_FROM_deg": float(_npz_scalar(c, "obs_wd_deg", np.nan)),
                "source_available": "SourceU_mean_mag_grid" in c,
                "first_layer_reference_csv": str(ref_path) if ref_path is not None else "",
                "stations_used": ";".join(STATIONS),
                "crop_after_station": "D2",
                "LD_WS_WD_source": ("Section3.2_v40_CORRECTED_ORIGINAL_CASE_SETS"
                                    if cfg.get("mode") == "noda_vs_da" else "Section3.3_streamwise_export"),
                "V40_LD_set_ids": (";".join(V40_LD_SOURCE.get(key, {}).get("set_ids", []))
                                    if cfg.get("mode") == "noda_vs_da" else ""),
            })
    pd.DataFrame(audit).to_csv(OUTPUT_DIR / "P33_LOCAL_COMPARE_AUDIT.csv",
                               index=False, encoding="utf-8-sig")

    if failures:
        print("\nFAILED:")
        for k, e in failures:
            print(" ", k, ":", e)
        raise SystemExit(1)
    print("\nAll three local comparisons completed.")


if __name__ == "__main__":
    main()
