from __future__ import annotations

"""
Paper 2 Section 3.1 — selected SCI-ready outputs
-------------------------------------------------
Built as a lightweight wrapper around:
    paper2_3_1_v9_4_windows_longpath_fixed.py

This script keeps the original data-reading / processing logic from the base
code, but only produces the currently requested three figure groups:

1) Figure 1: MODE_ALIGNED selected profiles (WS + WD only)
   - Site 1 10:00–11:00, z = 0–150 m
   - Site 2 04:00–05:00, z = 0–220 m
   - combined 2x2 + per-site subfigures + single panels

2) Figure 2: MODE_ALIGNED selected profile error metrics (WS + WD only)
   - 2x3 layout
   - rows: wind speed / wind direction
   - cols: MAE / RMSE / r
   - bar-top numeric labels
   - combined + per-site subfigures + single panels

3) Figure 3: selected time series (WS + WD only)
   - Site 1 10:00–11:00 at 101 m
   - Site 2 04:00–05:00 at 100 m
   - combined 2x2 + per-site subfigures + single panels

Notes
-----
- Mode is fixed to lag_fixed10+trim_first10.
- Uses the MODE_ALIGNED processing path from the base script.
- Plot fonts are enlarged for SCI use, while keeping a compact overall size.
"""

from pathlib import Path
import importlib.util
import sys
import math
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# -----------------------------------------------------------------------------
# Import base script as a module without executing it as __main__.
# -----------------------------------------------------------------------------
BASE_PATH = Path(__file__).resolve().parent / "paper2_3_1_v9_4_windows_longpath_fixed.py"
spec = importlib.util.spec_from_file_location("p2s31_base_v94", str(BASE_PATH))
base = importlib.util.module_from_spec(spec)
assert spec.loader is not None

# Python 3.8 dataclasses + ``from __future__ import annotations`` require the
# dynamically imported module to exist in sys.modules while the module body is
# being executed.  Without this registration dataclasses may fail with:
# AttributeError: 'NoneType' object has no attribute '__dict__'
sys.modules[spec.name] = base
spec.loader.exec_module(base)


# -----------------------------------------------------------------------------
# Plot styling (fonts larger; overall figure size still manuscript-friendly).
# -----------------------------------------------------------------------------
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 14.5,
    "axes.labelsize": 15.5,
    "axes.titlesize": 16.0,
    "figure.titlesize": 16.5,
    "legend.fontsize": 12.0,
    "xtick.labelsize": 13.5,
    "ytick.labelsize": 13.5,
    "axes.linewidth": 1.1,
    "xtick.major.width": 1.0,
    "ytick.major.width": 1.0,
    "xtick.major.size": 4.0,
    "ytick.major.size": 4.0,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


# -----------------------------------------------------------------------------
# Current selected scope.
# -----------------------------------------------------------------------------
MODE = "lag_fixed10+trim_first10"
LAG_SEC = 10.0 * 60.0
SELECTED = [
    ("Site 1", "10:00–11:00"),
    ("Site 2", "04:00–05:00"),
]
PROFILE_ZMAX = {
    ("Site 1", "10:00–11:00"): 150.0,
    ("Site 2", "04:00–05:00"): 220.0,
}
TS_HEIGHT = {
    ("Site 1", "10:00–11:00"): 101.0,
    ("Site 2", "04:00–05:00"): 100.0,
}
PROFILE_VARS = ["WS", "WD"]
TS_VARS = ["WS", "WD"]
METRICS = ["MAE", "RMSE", "R"]
OUTROOT = Path(__file__).resolve().parent / "paper2_3_1_outputs_v9_5_SELECTED_WS_WD_SCI"


# -----------------------------------------------------------------------------
# Helpers.
# -----------------------------------------------------------------------------
def safe_mkdir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def _metric_label(metric: str) -> str:
    return "r" if metric == "R" else metric


def _site_period_label(site: str, period: str) -> str:
    return f"{site.replace('Site ', 'S')}\n{period}"


def _dedup_legend(ax, loc="best", fontsize=11.6):
    h, l = ax.get_legend_handles_labels()
    seen = set()
    hh, ll = [], []
    for handle, lab in zip(h, l):
        if not lab or lab in seen:
            continue
        seen.add(lab)
        hh.append(handle)
        ll.append(lab)
    if hh:
        ax.legend(hh, ll, loc=loc, fontsize=fontsize, frameon=False)


def _collect_selected_data():
    ref_cfg = base.p1_cfg_lookup()
    lo_min, hi_min = base._mode_window_minutes(MODE, LAG_SEC)

    out = []
    for site, period in SELECTED:
        start_abs, end_abs = base.PERIOD_BOUNDS[(site, period)]
        start_mode = start_abs + pd.Timedelta(minutes=float(lo_min))
        end_mode = start_abs + pd.Timedelta(minutes=float(hi_min))
        tcfg = base.TIMESERIES_CFG[(site, period)]

        # OBS raw/profile
        heights_all = np.asarray(base.SITE1_HEIGHTS if site == "Site 1" else base.SITE2_HEIGHTS, float)
        if site == "Site 1":
            obs_raw_profile = base.read_site1_obs_timeseries_v10(tcfg["obs_period"], heights_all)
        else:
            obs_raw_profile = base.read_site2_obs_timeseries_v10(tcfg["obs_hour"], heights_all)
        obs_prof = base.obs_profile_from_ts_v18(site, obs_raw_profile, 0.0, 60.0)

        # profile model curves: plotting copy + metric copy
        cases_prof_plot = {}
        cases_prof_metric = {}
        for display_case in ["WRF", "WRF+Nudging"]:
            p_plot = base.mean_wrf_profile_window_v10(
                ref_cfg, site, display_case, start_mode, end_mode, base.WRF_PROFILE_GRID
            )
            if p_plot is not None and not p_plot.empty:
                cases_prof_plot[display_case] = p_plot

            p_metric = base.mean_wrf_profile_window_v10(
                ref_cfg, site, display_case, start_mode, end_mode, obs_prof["z"].to_numpy(float)
            )
            if p_metric is not None and not p_metric.empty:
                cases_prof_metric[display_case] = p_metric

        for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
            cfg = base.CASE_CFG[(site, period, cfd_case)]
            p_cfd, root, used_ids, used_centers = base.mean_les_profile_v10(cfg, MODE, LAG_SEC)
            if p_cfd is not None and not p_cfd.empty:
                cases_prof_plot[cfd_case] = p_cfd
                cases_prof_metric[cfd_case] = p_cfd

        # selected time series
        hsel = TS_HEIGHT[(site, period)]
        if site == "Site 1":
            obs_raw_ts = base.read_site1_obs_timeseries_v10(tcfg["obs_period"], np.asarray([hsel], float))
        else:
            obs_raw_ts = base.read_site2_obs_timeseries_v10(tcfg["obs_hour"], np.asarray([hsel], float))
        obs_mode = base.apply_mode_to_timeseries("OBS", obs_raw_ts, MODE, LAG_SEC)

        cases_ts = {}
        for display_case in ["WRF", "WRF+Nudging"]:
            d_raw = base.read_wrf_raw_window(ref_cfg, site, display_case, [hsel], start_abs, end_abs)
            d_min = base.wrf_raw_to_minute_frame(d_raw, display_case, [hsel], start_abs)
            cases_ts[display_case] = base.apply_mode_to_timeseries(display_case, d_min, MODE, LAG_SEC)

        for cfd_case in ["WRF-CFD", "WRF-Nudge-CFD"]:
            ccfg = base.CFD_NATIVE_CFG[(site, period, cfd_case)]
            d_cfd, _, _ = base.read_cfd_native_timeseries(ccfg["roots"], [hsel], ccfg["solver_t0"], window_seconds=3600.0)
            cases_ts[cfd_case] = base.apply_mode_to_timeseries(cfd_case, d_cfd, MODE, LAG_SEC)

        out.append({
            "site": site,
            "period": period,
            "zmax": PROFILE_ZMAX[(site, period)],
            "ts_height": hsel,
            "obs_profile": obs_prof,
            "cases_profile_plot": cases_prof_plot,
            "cases_profile_metric": cases_prof_metric,
            "obs_ts": obs_mode,
            "cases_ts": cases_ts,
        })
    return out


def _profile_obs_xyerr(site: str, obs: pd.DataFrame, var: str, zmax: float):
    oo = obs[(pd.to_numeric(obs["z"], errors="coerce") >= 0.0) &
             (pd.to_numeric(obs["z"], errors="coerce") <= zmax)].copy()
    y = pd.to_numeric(oo["z"], errors="coerce").to_numpy(float)
    if var == "WS":
        x = pd.to_numeric(oo["WS"], errors="coerce").to_numpy(float)
        if "WS_STD_PROFILE" in oo.columns:
            e = pd.to_numeric(oo["WS_STD_PROFILE"], errors="coerce").to_numpy(float)
        else:
            e = np.full(len(oo), np.nan, dtype=float)
    else:
        raw = pd.to_numeric(oo["WD"], errors="coerce").to_numpy(float)
        x = base._v19_profile_wd_transform(site, raw)
        if "WD_STD_PROFILE" in oo.columns:
            e = pd.to_numeric(oo["WD_STD_PROFILE"], errors="coerce").to_numpy(float)
        else:
            e = np.full(len(oo), np.nan, dtype=float)
    return x, y, e


def _plot_profile_panel(ax, site: str, period: str, zmax: float,
                        obs: pd.DataFrame, cases: dict, var: str,
                        add_legend: bool = False):
    for label in base.MODEL_SERIES_ORDER:
        p = cases.get(label, pd.DataFrame())
        if p is None or p.empty or var not in p.columns:
            continue
        m = p[(pd.to_numeric(p["z"], errors="coerce") >= 0.0) &
              (pd.to_numeric(p["z"], errors="coerce") <= zmax)].copy()
        yy = pd.to_numeric(m["z"], errors="coerce").to_numpy(float)
        xx = pd.to_numeric(m[var], errors="coerce").to_numpy(float)
        if var == "WD":
            xx = base._v19_profile_wd_transform(site, xx)
        good = np.isfinite(xx) & np.isfinite(yy)
        if good.any():
            st = base.P2_STYLE[label]
            ax.plot(xx[good], yy[good], color=st.get("color"), linestyle=st.get("linestyle", "-"),
                    linewidth=max(2.0, st.get("linewidth", 1.8)), label=label)

    x, y, e = _profile_obs_xyerr(site, obs, var, zmax)
    good = np.isfinite(x) & np.isfinite(y)
    if good.any():
        ep = np.where(np.isfinite(e), np.maximum(e, 0.0), 0.0)
        ax.errorbar(x[good], y[good], xerr=ep[good], fmt="o-", color=base.P2_STYLE["OBS"]["color"],
                    ecolor=base.P2_STYLE["OBS"]["color"], elinewidth=1.2, capsize=2.8,
                    markersize=5.2, linewidth=max(2.0, base.P2_STYLE["OBS"].get("linewidth", 1.8)),
                    label="OBS ±1 std", zorder=8)

    ax.set_ylim(0.0, zmax)
    ax.grid(True, alpha=0.24)
    if var == "WS":
        ax.set_xlabel("Wind speed (m s$^{-1}$)")
    else:
        base._v19_setup_profile_wd_axis(ax, site)
    if add_legend:
        _dedup_legend(ax, fontsize=11.0)


def plot_selected_profiles(data_rows: list[dict], outdir: Path):
    outdir = safe_mkdir(outdir)

    # combined 2x2
    fig, axes = plt.subplots(2, 2, figsize=(13.8, 9.2), squeeze=False)
    for i, row in enumerate(data_rows):
        site, period, zmax = row["site"], row["period"], row["zmax"]
        for j, var in enumerate(PROFILE_VARS):
            ax = axes[i, j]
            _plot_profile_panel(ax, site, period, zmax, row["obs_profile"], row["cases_profile_plot"], var,
                                add_legend=(i == 0 and j == 0))
            if i == 0:
                ax.set_title("Wind speed" if var == "WS" else "Wind direction")
            if j == 0:
                ax.set_ylabel(f"{site}, {period}\nHeight AGL (m)")
            else:
                ax.set_ylabel("Height AGL (m)")
    fig.tight_layout(pad=1.2, w_pad=1.35, h_pad=1.35)
    base.save_fig(fig, outdir / "Fig1_selected_profiles_WS_WD_2x2")

    # per-site 1x2 + singles
    indiv_dir = safe_mkdir(outdir / "individual")
    for row in data_rows:
        site, period, zmax = row["site"], row["period"], row["zmax"]
        safe = f"{site.replace(' ', '')}_{period.replace(':','').replace('–','_')}"
        fig, axes = plt.subplots(1, 2, figsize=(12.6, 4.9), squeeze=False)
        for j, var in enumerate(PROFILE_VARS):
            ax = axes[0, j]
            _plot_profile_panel(ax, site, period, zmax, row["obs_profile"], row["cases_profile_plot"], var,
                                add_legend=(j == 0))
            ax.set_ylabel("Height AGL (m)")
            ax.set_title("Wind speed" if var == "WS" else "Wind direction")
        fig.tight_layout(pad=1.15, w_pad=1.25)
        base.save_fig(fig, indiv_dir / f"Fig1_profile_{safe}_1x2")

        for var in PROFILE_VARS:
            fig1, ax1 = plt.subplots(1, 1, figsize=(6.0, 5.0))
            _plot_profile_panel(ax1, site, period, zmax, row["obs_profile"], row["cases_profile_plot"], var,
                                add_legend=True)
            ax1.set_ylabel("Height AGL (m)")
            ax1.set_title(f"{site}, {period} — {'Wind speed' if var == 'WS' else 'Wind direction'}")
            fig1.tight_layout(pad=1.1)
            base.save_fig(fig1, indiv_dir / f"Fig1_profile_{safe}_{var}")


def _profile_metric_rows(data_rows: list[dict]) -> pd.DataFrame:
    rows = []
    for row in data_rows:
        site, period, zmax = row["site"], row["period"], row["zmax"]
        oo = row["obs_profile"]
        oo = oo[(pd.to_numeric(oo["z"], errors="coerce") >= 0.0) &
                (pd.to_numeric(oo["z"], errors="coerce") <= zmax)].copy()
        if oo.empty:
            continue
        for case in base.MODEL_SERIES_ORDER:
            model = row["cases_profile_metric"].get(case, pd.DataFrame())
            if model is None or model.empty:
                continue
            mm = base.interp_profile(model, oo["z"].to_numpy(float))
            for var in PROFILE_VARS:
                if var not in mm.columns or var not in oo.columns:
                    continue
                met = base.calc_metrics(pd.to_numeric(mm[var], errors="coerce").to_numpy(float),
                                        pd.to_numeric(oo[var], errors="coerce").to_numpy(float),
                                        circular=(var == "WD"))
                rows.append({
                    "Site": site,
                    "Period": period,
                    "Case": case,
                    "Variable": var,
                    **met,
                })
    return pd.DataFrame(rows)


def _bar_value_labels(ax, bars, metric: str):
    vals = [b.get_height() for b in bars if np.isfinite(b.get_height())]
    if not vals:
        return
    span = max(vals) - min(vals)
    offset = max(0.012 if metric == "R" else 0.01, 0.03 * (span if span > 1e-12 else max(vals) if vals else 1.0))
    for b in bars:
        h = b.get_height()
        if not np.isfinite(h):
            continue
        x = b.get_x() + b.get_width() / 2.0
        y = h + offset if h >= 0 else h - offset
        va = "bottom" if h >= 0 else "top"
        ax.text(x, y, f"{h:.2f}", ha="center", va=va, fontsize=10.3, clip_on=False)


def _plot_metric_matrix(df: pd.DataFrame, outpath: Path, title: str, single_site: str | None = None):
    d = df.copy()
    if single_site is not None:
        d = d[d["Site"] == single_site].copy()
    if d.empty:
        return

    cats = [(r["site"], r["period"]) for r in _GLOBAL_DATA_ROWS if (single_site is None or r["site"] == single_site)]
    xlabels = [_site_period_label(s, p) if single_site is None else p for s, p in cats]
    x = np.arange(len(cats), dtype=float)
    cases = [c for c in base.MODEL_SERIES_ORDER if c in set(d["Case"].astype(str))]
    width = 0.82 / max(len(cases), 1)

    fig, axes = plt.subplots(2, 3, figsize=(15.8, 8.0), squeeze=False)
    for ri, var in enumerate(PROFILE_VARS):
        dv = d[d["Variable"] == var].copy()
        for ci, metric in enumerate(METRICS):
            ax = axes[ri, ci]
            vals_all = []
            for ki, case in enumerate(cases):
                vals = []
                for s, p in cats:
                    q = dv[(dv["Site"] == s) & (dv["Period"] == p) & (dv["Case"] == case)]
                    vals.append(float(q.iloc[0][metric]) if len(q) else np.nan)
                bars = ax.bar(
                    x + (ki - (len(cases)-1)/2.0) * width,
                    vals,
                    width=width,
                    color=base.P2_STYLE.get(case, {}).get("color", None),
                    label=case,
                )
                _bar_value_labels(ax, bars, metric)
                vals_all.extend([v for v in vals if np.isfinite(v)])

            ax.set_xticks(x)
            ax.set_xticklabels(xlabels)
            if ri == 0:
                ax.set_title(_metric_label(metric))
            if ci == 0:
                ax.set_ylabel("Wind speed" if var == "WS" else "Wind direction")
            ax.grid(axis="y", alpha=0.22)
            ax.margins(y=0.16)
            if metric == "R":
                ax.axhline(0.0, linewidth=0.9, color="0.35")
                if vals_all:
                    lo = min(-1.0, min(vals_all) - 0.22)
                    hi = max(1.0, max(vals_all) + 0.22)
                    ax.set_ylim(lo, hi)
            elif vals_all:
                ymax = max(vals_all)
                ax.set_ylim(0.0, ymax * 1.32 + 1e-12)
            if ri == 0 and ci == 2:
                _dedup_legend(ax, fontsize=10.6)

    fig.suptitle(title)
    fig.tight_layout(rect=(0, 0, 1, 0.965), pad=1.15, w_pad=1.1, h_pad=1.3)
    base.save_fig(fig, outpath)


def _plot_metric_individual(df: pd.DataFrame, outdir: Path):
    outdir = safe_mkdir(outdir)
    # per-site 1x3
    for site in sorted(df["Site"].dropna().unique()):
        _plot_metric_matrix(df, outdir / f"Fig2_profile_metrics_{site.replace(' ', '')}_1x3rows2", f"Selected profile error metrics — {site}", single_site=site)

    # single panels per site/variable/metric
    for row in _GLOBAL_DATA_ROWS:
        site, period = row["site"], row["period"]
        ds = df[(df["Site"] == site) & (df["Period"] == period)].copy()
        if ds.empty:
            continue
        safe = f"{site.replace(' ','')}_{period.replace(':','').replace('–','_')}"
        for var in PROFILE_VARS:
            for metric in METRICS:
                qv = ds[ds["Variable"] == var].copy()
                if qv.empty:
                    continue
                cases = [c for c in base.MODEL_SERIES_ORDER if c in set(qv["Case"].astype(str))]
                vals = []
                for case in cases:
                    q = qv[qv["Case"] == case]
                    vals.append(float(q.iloc[0][metric]) if len(q) else np.nan)
                fig, ax = plt.subplots(1, 1, figsize=(7.0, 4.9))
                bars = ax.bar(np.arange(len(cases)), vals, color=[base.P2_STYLE.get(c, {}).get("color", None) for c in cases])
                _bar_value_labels(ax, bars, metric)
                ax.set_xticks(np.arange(len(cases)))
                ax.set_xticklabels(cases, rotation=16, ha="right")
                ax.set_ylabel(_metric_label(metric))
                ax.set_title(f"{site}, {period} — {'Wind speed' if var == 'WS' else 'Wind direction'} {_metric_label(metric)}")
                ax.grid(axis="y", alpha=0.22)
                if metric == "R":
                    ax.axhline(0.0, linewidth=0.9, color="0.35")
                    finite = [v for v in vals if np.isfinite(v)]
                    if finite:
                        ax.set_ylim(min(-1.0, min(finite)-0.22), max(1.0, max(finite)+0.22))
                else:
                    finite = [v for v in vals if np.isfinite(v)]
                    if finite:
                        ax.set_ylim(0.0, max(finite)*1.32 + 1e-12)
                fig.tight_layout(pad=1.1)
                base.save_fig(fig, outdir / f"Fig2_profile_metric_{safe}_{var}_{metric}")


def _plot_ts_combined(data_rows: list[dict], outdir: Path):
    outdir = safe_mkdir(outdir)
    fig, axes = plt.subplots(2, 2, figsize=(14.0, 8.3), squeeze=False)
    for i, row in enumerate(data_rows):
        for j, var in enumerate(TS_VARS):
            ax = axes[i, j]
            base._v19_plot_ts_panel(ax, row["site"], row["period"], row["ts_height"], row["obs_ts"], row["cases_ts"], var,
                                    show_legend=(i == 0 and j == 0), processing_method="MODE_ALIGNED")
            if i == 0:
                ax.set_title("Wind speed" if var == "WS" else "Wind direction")
            if j == 0:
                ax.text(0.01, 0.97, f"{row['site']}, {row['period']}\n{row['ts_height']:.0f} m",
                        transform=ax.transAxes, ha="left", va="top", fontsize=13.6,
                        bbox=dict(facecolor="white", edgecolor="none", alpha=0.72, pad=2.0))
    fig.tight_layout(pad=1.2, w_pad=1.35, h_pad=1.35)
    base.save_fig(fig, outdir / "Fig3_selected_timeseries_WS_WD_2x2")

    indiv_dir = safe_mkdir(outdir / "individual")
    for row in data_rows:
        site, period, h = row["site"], row["period"], row["ts_height"]
        safe = f"{site.replace(' ', '')}_{period.replace(':','').replace('–','_')}_{int(h)}m"
        fig, axes = plt.subplots(1, 2, figsize=(12.8, 4.8), squeeze=False)
        for j, var in enumerate(TS_VARS):
            ax = axes[0, j]
            base._v19_plot_ts_panel(ax, site, period, h, row["obs_ts"], row["cases_ts"], var,
                                    show_legend=(j == 0), processing_method="MODE_ALIGNED")
            ax.set_title("Wind speed" if var == "WS" else "Wind direction")
        fig.tight_layout(pad=1.15, w_pad=1.25)
        base.save_fig(fig, indiv_dir / f"Fig3_timeseries_{safe}_1x2")

        for var in TS_VARS:
            fig1, ax1 = plt.subplots(1, 1, figsize=(6.8, 5.0))
            base._v19_plot_ts_panel(ax1, site, period, h, row["obs_ts"], row["cases_ts"], var,
                                    show_legend=True, processing_method="MODE_ALIGNED")
            ax1.set_title(f"{site}, {period}, {h:.0f} m — {'Wind speed' if var == 'WS' else 'Wind direction'}")
            fig1.tight_layout(pad=1.1)
            base.save_fig(fig1, indiv_dir / f"Fig3_timeseries_{safe}_{var}")


def _ts_metric_rows(data_rows: list[dict]) -> pd.DataFrame:
    rows = []
    for row in data_rows:
        site, period, h = row["site"], row["period"], row["ts_height"]
        obs = row["obs_ts"]
        for case in base.MODEL_SERIES_ORDER:
            model = row["cases_ts"].get(case, pd.DataFrame())
            if model is None or model.empty:
                continue
            rows.extend(base._v19_ts_metric_rows(site, period, case, model, obs, h))
    return pd.DataFrame(rows)


def export_exact_values(data_rows: list[dict], outroot: Path):
    prof_parts = []
    ts_parts = []
    for row in data_rows:
        site, period, zmax, h = row["site"], row["period"], row["zmax"], row["ts_height"]
        oo = row["obs_profile"][(pd.to_numeric(row["obs_profile"]["z"], errors="coerce") >= 0.0) &
                                 (pd.to_numeric(row["obs_profile"]["z"], errors="coerce") <= zmax)].copy()
        if not oo.empty:
            oo = oo[[c for c in oo.columns if c in ["z", "WS", "WD", "WS_STD_PROFILE", "WD_STD_PROFILE"]]].copy()
            oo.insert(0, "Source", "OBS")
            oo.insert(0, "Period", period)
            oo.insert(0, "Site", site)
            prof_parts.append(oo)
        for case in base.MODEL_SERIES_ORDER:
            mm = row["cases_profile_plot"].get(case, pd.DataFrame())
            if mm is None or mm.empty:
                continue
            mm = mm[(pd.to_numeric(mm["z"], errors="coerce") >= 0.0) & (pd.to_numeric(mm["z"], errors="coerce") <= zmax)].copy()
            if mm.empty:
                continue
            mm = mm[[c for c in mm.columns if c in ["z", "WS", "WD"]]].copy()
            mm.insert(0, "Source", case)
            mm.insert(0, "Period", period)
            mm.insert(0, "Site", site)
            prof_parts.append(mm)

        oo_ts = row["obs_ts"][np.isclose(pd.to_numeric(row["obs_ts"]["Height"], errors="coerce"), h)].copy()
        if not oo_ts.empty:
            oo_ts.insert(0, "Source", "OBS")
            oo_ts.insert(0, "Period", period)
            oo_ts.insert(0, "Site", site)
            ts_parts.append(oo_ts)
        for case in base.MODEL_SERIES_ORDER:
            dd = row["cases_ts"].get(case, pd.DataFrame())
            if dd is None or dd.empty:
                continue
            dd = dd[np.isclose(pd.to_numeric(dd["Height"], errors="coerce"), h)].copy()
            if dd.empty:
                continue
            dd.insert(0, "Source", case)
            dd.insert(0, "Period", period)
            dd.insert(0, "Site", site)
            ts_parts.append(dd)

    if prof_parts:
        pd.concat(prof_parts, ignore_index=True, sort=False).to_csv(outroot / "selected_profile_exact_values_WS_WD.csv", index=False, encoding="utf-8-sig")
    if ts_parts:
        pd.concat(ts_parts, ignore_index=True, sort=False).to_csv(outroot / "selected_timeseries_exact_values_WS_WD.csv", index=False, encoding="utf-8-sig")


def main():
    global _GLOBAL_DATA_ROWS
    outroot = safe_mkdir(OUTROOT)
    prof_dir = safe_mkdir(outroot / "Fig1_profiles")
    metric_dir = safe_mkdir(outroot / "Fig2_profile_metrics")
    ts_dir = safe_mkdir(outroot / "Fig3_timeseries")

    print("=" * 100)
    print("Paper 2 Section 3.1 — SELECTED MODE_ALIGNED WS/WD SCI outputs")
    print(f"Base code : {BASE_PATH.name}")
    print(f"Mode      : {MODE}")
    print("Periods   : Site 1 10:00–11:00 ; Site 2 04:00–05:00")
    print("Profiles  : WS + WD only")
    print("Metrics   : WS + WD only, 2x3 layout, bar-top labels")
    print("Timeseries: Site 1 101 m ; Site 2 100 m")
    print("=" * 100)

    _GLOBAL_DATA_ROWS = _collect_selected_data()

    # Fig 1
    plot_selected_profiles(_GLOBAL_DATA_ROWS, prof_dir)

    # Fig 2
    pm = _profile_metric_rows(_GLOBAL_DATA_ROWS)
    pm.to_csv(metric_dir / "selected_profile_error_metrics_WS_WD.csv", index=False, encoding="utf-8-sig")
    _plot_metric_matrix(pm, metric_dir / "Fig2_selected_profile_error_metrics_WS_WD_2x3",
                        "Selected profile error metrics — MODE_ALIGNED")
    _plot_metric_individual(pm, metric_dir / "individual")

    # Fig 3
    _plot_ts_combined(_GLOBAL_DATA_ROWS, ts_dir)

    # exports / audit
    tm = _ts_metric_rows(_GLOBAL_DATA_ROWS)
    tm.to_csv(ts_dir / "selected_timeseries_error_metrics_WS_WD.csv", index=False, encoding="utf-8-sig")
    export_exact_values(_GLOBAL_DATA_ROWS, outroot)

    audit_rows = []
    for row in _GLOBAL_DATA_ROWS:
        audit_rows.append({
            "Mode": MODE,
            "Site": row["site"],
            "Period": row["period"],
            "Profile_vars": "WS;WD",
            "Profile_zmax_m": row["zmax"],
            "Timeseries_height_m": row["ts_height"],
            "Timeseries_vars": "WS;WD",
        })
    pd.DataFrame(audit_rows).to_csv(outroot / "selection_audit.csv", index=False, encoding="utf-8-sig")

    print("Done.")
    print(f"Outputs written to: {outroot}")


if __name__ == "__main__":
    main()
