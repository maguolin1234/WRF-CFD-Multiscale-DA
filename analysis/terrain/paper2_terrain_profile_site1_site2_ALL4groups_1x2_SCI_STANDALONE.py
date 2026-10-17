from __future__ import annotations

from pathlib import Path
import csv
import warnings

import numpy as np
import matplotlib.pyplot as plt
import xarray as xr
from pyproj import Transformer
from scipy.spatial import cKDTree
from stl import mesh as stl_mesh

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    # Sized for final use as TWO side-by-side panels in an SCI manuscript.
    "font.size": 16.0,
    "axes.labelsize": 17.0,
    "axes.titlesize": 16.5,
    "figure.titlesize": 17.0,
    "legend.fontsize": 13.0,
    "xtick.labelsize": 14.5,
    "ytick.labelsize": 14.5,
    "axes.linewidth": 1.2,
    "xtick.major.width": 1.1,
    "ytick.major.width": 1.1,
    "xtick.major.size": 4.5,
    "ytick.major.size": 4.5,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

# ============================================================================
# Configuration
# ============================================================================
CFG = {
    "Site 1": {
        "lidar_xy": (float(__import__('os').environ.get('PAPER2_S1_LIDAR_X','nan')), float(__import__('os').environ.get('PAPER2_S1_LIDAR_Y','nan'))),
        "utm_epsg": 32649,  # 112.7E, 37.2N -> UTM zone 49N
        "wrf_case1_label": "WRF",
        "wrf_case1_path": [
            "/path/to/hpc_user/ask/goldwind/yunshe_newmap_1km/wrfout_d04_2022-12-22_04:00:00",
            "/path/to/hpc_user/ask/goldwind/yushe_newmap_1km/wrfout_d04_2022-12-22_04:00:00",
        ],
        "wrf_case3_label": "SRTM-WRF",
        "wrf_case3_path": "/path/to/hpc_user/ask/goldwind/yushe_2022_12_22_15_with_nudging_new_k_les/MMC/wrfout/wrfout_d04_2022-12-22_08:50:00",
        "cfd_label": "CFD",
        "cfd_stl_path": "/path/to/hpc_user/ask/goldwind/yushe_2022_12_22_15_with_nudging_new_k_les_mod_test3_newtest9_mod4/constant/triSurface/shanxiyushe.stl",
        "profile_mode": "wind",
        "profiles": [
            # Original OBS-aligned transects.
            {"period": "10:00–11:00", "tag": "1000_1100", "wind_from_deg": 358.3,
             "direction_source": "OBS (~101 m)"},
            {"period": "15:20–16:00", "tag": "1520_1600", "wind_from_deg": 330.0,
             "direction_source": "OBS (~101 m)"},

            # Additional CFD-wind-aligned transects from SELECTED_profile_exact_values.csv.
            # WD is circularly interpolated to the same representative height (101 m).
            {"period": "10:00–11:00", "tag": "1000_1100_wrf_cfd_wd",
             "wind_from_deg": 331.9214820537857, "direction_source": "WRF-CFD (101 m)"},
            {"period": "10:00–11:00", "tag": "1000_1100_wrf_nudge_cfd_wd",
             "wind_from_deg": 337.4006978892691, "direction_source": "WRF-Nudge-CFD (101 m)"},
        ],
        "half_length_m": 1800.0,
        "n_samples": 801,
        "elevation_ylim": None,
    },
    "Site 2": {
        "lidar_xy": (float(__import__('os').environ.get('PAPER2_S2_LIDAR_X','nan')), float(__import__('os').environ.get('PAPER2_S2_LIDAR_Y','nan'))),
        "utm_epsg": 32648,  # 103.23E, 23.87N -> UTM zone 48N
        "wrf_case1_label": "WRF",
        "wrf_case1_path": "/path/to/hpc_user/ask/nudging/mile/mile2_USGS_1km_with_nudging/wrfout_d04_2023-09-16_00:00:00",
        "wrf_case3_label": "SRTM-WRF",
        "wrf_case3_path": "/path/to/hpc_user/ask/nudging/mile/mile2_SRTM_200m_with_nudging/wrfout_d04_2023-09-16_00:00:00",
        "cfd_label": "CFD",
        "cfd_stl_path": "/path/to/hpc_user/ask/nudging/mile/les/mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf_da_cfd_bc_mod3/constant/triSurface/yunnanmile.stl",
        "profile_mode": "wind",
        "profiles": [
            # Original OBS-aligned transects.
            {"period": "04:00–05:00", "tag": "0400_0500", "wind_from_deg": 157.16,
             "direction_source": "OBS (~100 m)"},
            {"period": "20:00–21:00", "tag": "2000_2100", "wind_from_deg": float(__import__('os').environ.get('PAPER2_S2_20_OBS_WD_DEG','nan')),
             "direction_source": "OBS (~100 m)"},

            # Additional CFD-wind-aligned transects from SELECTED_profile_exact_values.csv.
            # WD is circularly interpolated to the same representative height (100 m).
            {"period": "04:00–05:00", "tag": "0400_0500_wrf_cfd_wd",
             "wind_from_deg": 131.54023531592568, "direction_source": "WRF-CFD (100 m)"},
            {"period": "04:00–05:00", "tag": "0400_0500_wrf_nudge_cfd_wd",
             "wind_from_deg": 152.81851911632663, "direction_source": "WRF-Nudge-CFD (100 m)"},
        ],
        "half_length_m": 1800.0,
        "n_samples": 801,
        "elevation_ylim": None,
    },
}

OUTDIR = Path(__file__).resolve().parent / "paper2_terrain_profile_outputs"
OUTDIR.mkdir(parents=True, exist_ok=True)
SAVE_DPI = 1200


# ============================================================================
# Helper functions
# ============================================================================
def _drop_time_dim(a: np.ndarray) -> np.ndarray:
    a = np.asarray(a)
    if a.ndim == 3:
        return a[0]
    return a


def resolve_existing_path(path_or_candidates):
    """Return the first existing path. Accepts a string/Path or a list/tuple."""
    if isinstance(path_or_candidates, (list, tuple)):
        tried = []
        for item in path_or_candidates:
            p = Path(item)
            tried.append(str(p))
            if p.exists():
                return p
        raise FileNotFoundError("None of the candidate paths exists:\n  " + "\n  ".join(tried))
    p = Path(path_or_candidates)
    if not p.exists():
        raise FileNotFoundError(p)
    return p


def read_wrf_terrain(wrf_path: str | Path, utm_epsg: int):
    wrf_path = resolve_existing_path(wrf_path)

    ds = xr.open_dataset(wrf_path)
    try:
        if "HGT" in ds.variables:
            hgt = _drop_time_dim(ds["HGT"].values)
        elif "HGT_M" in ds.variables:
            hgt = _drop_time_dim(ds["HGT_M"].values)
        else:
            raise KeyError(f"No HGT/HGT_M found in {wrf_path}")

        if "XLONG" in ds.variables:
            lon = _drop_time_dim(ds["XLONG"].values)
        elif "XLONG_M" in ds.variables:
            lon = _drop_time_dim(ds["XLONG_M"].values)
        else:
            raise KeyError(f"No XLONG/XLONG_M found in {wrf_path}")

        if "XLAT" in ds.variables:
            lat = _drop_time_dim(ds["XLAT"].values)
        elif "XLAT_M" in ds.variables:
            lat = _drop_time_dim(ds["XLAT_M"].values)
        else:
            raise KeyError(f"No XLAT/XLAT_M found in {wrf_path}")
    finally:
        ds.close()

    transformer = Transformer.from_crs("EPSG:4326", f"EPSG:{utm_epsg}", always_xy=True)
    x, y = transformer.transform(lon, lat)
    return np.asarray(x, float), np.asarray(y, float), np.asarray(hgt, float)


def read_stl_vertices(stl_path: str | Path):
    stl_path = Path(stl_path)
    if not stl_path.exists():
        raise FileNotFoundError(stl_path)
    m = stl_mesh.Mesh.from_file(str(stl_path))
    pts = m.vectors.reshape(-1, 3)
    # remove duplicates and tiny numerical noise
    pts = np.unique(np.round(pts, 6), axis=0)
    return pts[:, 0], pts[:, 1], pts[:, 2]


def build_profile_points(lidar_xy, half_length_m, n_samples, mode="wind", wind_from_deg=None):
    """Build a transect through the LiDAR.

    For mode='wind', wind_from_deg is the meteorological wind direction
    (direction FROM which the wind blows, clockwise from north).  The
    horizontal coordinate s is oriented positive DOWNSTREAM, so figures
    read upstream -> LiDAR -> downstream from left to right.
    """
    x0, y0 = lidar_xy
    s = np.linspace(-half_length_m, half_length_m, n_samples)

    if mode.lower() == "wind":
        if wind_from_deg is None:
            raise ValueError("wind_from_deg is required when profile_mode='wind'.")
        # Meteorological FROM direction -> downstream TO azimuth.
        to_deg = (float(wind_from_deg) + 180.0) % 360.0
        th = np.deg2rad(to_deg)
        # x=east, y=north; azimuth measured clockwise from north.
        dx_ds = np.sin(th)
        dy_ds = np.cos(th)
        xp = x0 + s * dx_ds
        yp = y0 + s * dy_ds
        xlabel = "Distance along wind-aligned transect (m)"
    elif mode.lower() == "y":
        xp = np.full_like(s, x0)
        yp = y0 + s
        xlabel = "Terrain coordinate y relative to LiDAR (m)"
    elif mode.lower() == "x":
        xp = x0 + s
        yp = np.full_like(s, y0)
        xlabel = "Terrain coordinate x relative to LiDAR (m)"
    else:
        raise ValueError("profile_mode must be 'wind', 'x', or 'y'.")
    return xp, yp, s, xlabel


def idw_sample(x_src, y_src, z_src, xq, yq, k=8, eps=1e-12):
    pts = np.column_stack([np.asarray(x_src).ravel(), np.asarray(y_src).ravel()])
    vals = np.asarray(z_src).ravel()
    good = np.isfinite(pts[:, 0]) & np.isfinite(pts[:, 1]) & np.isfinite(vals)
    pts = pts[good]
    vals = vals[good]
    tree = cKDTree(pts)
    d, idx = tree.query(np.column_stack([xq, yq]), k=min(k, len(vals)))
    d = np.atleast_2d(d)
    idx = np.atleast_2d(idx)
    w = 1.0 / np.maximum(d, eps) ** 2
    zq = np.sum(w * vals[idx], axis=1) / np.sum(w, axis=1)
    return zq


def sample_wrf_profile(wrf_path, utm_epsg, lidar_xy, half_length_m, n_samples, mode="wind", wind_from_deg=None):
    x, y, hgt = read_wrf_terrain(wrf_path, utm_epsg)
    xp, yp, s, xlabel = build_profile_points(lidar_xy, half_length_m, n_samples, mode, wind_from_deg)
    z = idw_sample(x, y, hgt, xp, yp, k=6)
    return s, z, xlabel


def sample_stl_profile(stl_path, lidar_xy, half_length_m, n_samples, mode="wind", wind_from_deg=None):
    xs, ys, zs = read_stl_vertices(stl_path)
    xp, yp, s, xlabel = build_profile_points(lidar_xy, half_length_m, n_samples, mode, wind_from_deg)
    z = idw_sample(xs, ys, zs, xp, yp, k=10)
    return s, z, xlabel


def save_csv(path: Path, s, curves: dict[str, np.ndarray]):
    path.parent.mkdir(parents=True, exist_ok=True)
    names = list(curves.keys())
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["distance_m", *names])
        for i in range(len(s)):
            writer.writerow([float(s[i]), *[float(curves[n][i]) for n in names]])



# ============================================================================
# ALL ORIGINAL TRANSECT GROUPS -> paired Site1/Site2 1x2 SCI figures
# ============================================================================
# The original V2 file contains 4 profile definitions per site (= 8 transects).
# They are paired below by the same selection logic/source.
PAIR_GROUPS = [
    {
        "name": "G1_OBS_ALIGNED_PERIOD1",
        "left":  ("Site 1", "1000_1100"),
        "right": ("Site 2", "0400_0500"),
    },
    {
        "name": "G2_OBS_ALIGNED_PERIOD2",
        "left":  ("Site 1", "1520_1600"),
        "right": ("Site 2", "2000_2100"),
    },
    {
        "name": "G3_WRF_CFD_WD_ALIGNED",
        "left":  ("Site 1", "1000_1100_wrf_cfd_wd"),
        "right": ("Site 2", "0400_0500_wrf_cfd_wd"),
    },
    {
        "name": "G4_WRF_NUDGE_CFD_WD_ALIGNED",
        "left":  ("Site 1", "1000_1100_wrf_nudge_cfd_wd"),
        "right": ("Site 2", "0400_0500_wrf_nudge_cfd_wd"),
    },
]

OUTDIR = Path(__file__).resolve().parent / "paper2_terrain_profile_outputs_ALL4_1x2"
OUTDIR.mkdir(parents=True, exist_ok=True)


def _find_profile(cfg: dict, tag: str):
    for p in cfg["profiles"]:
        if str(p.get("tag", "")) == str(tag):
            return p
    raise KeyError(f"Profile tag not found: {tag}")


def _sample_curves(site_name: str, cfg: dict, profile: dict):
    lidar_xy = cfg["lidar_xy"]
    half_length = float(cfg["half_length_m"])
    n_samples = int(cfg["n_samples"])
    mode = cfg["profile_mode"]
    wind_from_deg = float(profile["wind_from_deg"])
    utm_epsg = int(cfg["utm_epsg"])

    curves = {}
    s_ref = None
    xlabel = None

    for label, key in [
        (cfg["wrf_case1_label"], "wrf_case1_path"),
        (cfg["wrf_case3_label"], "wrf_case3_path"),
    ]:
        try:
            s, z, xlabel = sample_wrf_profile(
                cfg[key], utm_epsg, lidar_xy,
                half_length, n_samples, mode, wind_from_deg
            )
            curves[label] = z
            s_ref = s
        except Exception as e:
            warnings.warn(f"{site_name} {profile['period']}: failed to sample {label}: {e}")

    try:
        s, z, xlabel = sample_stl_profile(
            cfg["cfd_stl_path"], lidar_xy,
            half_length, n_samples, mode, wind_from_deg
        )
        curves[cfg["cfd_label"]] = z
        if s_ref is None:
            s_ref = s
    except Exception as e:
        warnings.warn(f"{site_name} {profile['period']}: failed to sample CFD terrain: {e}")

    if not curves or s_ref is None:
        raise RuntimeError(f"No valid terrain curves for {site_name}, {profile['period']}")

    return s_ref, curves, xlabel


def _short_source_text(profile: dict) -> str:
    """Compact source label so the two panel titles never collide."""
    src = str(profile.get("direction_source", "OBS"))
    src = src.replace(" (~101 m)", "")
    src = src.replace(" (~100 m)", "")
    src = src.replace(" (101 m)", "")
    src = src.replace(" (100 m)", "")
    return src


def _draw_panel(ax, site_name: str, cfg: dict, profile: dict,
                s: np.ndarray, curves: dict, xlabel: str):
    styles = {
        cfg["wrf_case1_label"]: dict(linewidth=2.2),
        cfg["wrf_case3_label"]: dict(linewidth=2.2),
        cfg["cfd_label"]: dict(linewidth=2.0),
    }
    order = [
        cfg["wrf_case1_label"],
        cfg["wrf_case3_label"],
        cfg["cfd_label"],
    ]

    for name in order:
        if name in curves:
            ax.plot(
                s, curves[name],
                label=name,
                **styles.get(name, {})
            )

    ymin = min(np.nanmin(v) for v in curves.values())
    ymax = max(np.nanmax(v) for v in curves.values())

    ax.vlines(0.0, ymin, ymax, color="k", linewidth=1.1)
    ax.text(
        0.0 + 0.03*(s.max()-s.min()),
        ymax - 0.075*(ymax-ymin),
        "LiDAR",
        fontsize=14.2
    )

    ax.text(
        0.02, 0.035, "Upstream",
        transform=ax.transAxes,
        ha="left", va="bottom",
        fontsize=12.8
    )
    ax.text(
        0.98, 0.035, "Downstream",
        transform=ax.transAxes,
        ha="right", va="bottom",
        fontsize=12.8
    )

    ax.set_xlabel(xlabel, labelpad=7)
    ax.set_ylabel("Elevation (m)", labelpad=7)

    # Two-line title is deliberate:
    # line 1 = site/time; line 2 = WD/source.
    # This keeps the font large without overlap between the two panels.
    src = _short_source_text(profile)
    height_txt = "101 m" if site_name == "Site 1" else "100 m"
    ax.set_title(
        f"{site_name}, {profile['period']} LT\n"
        f"WD = {float(profile['wind_from_deg']):.1f}° "
        f"({src}, {height_txt})",
        fontsize=14.7,
        pad=10
    )

    if cfg["elevation_ylim"] is not None:
        ax.set_ylim(*cfg["elevation_ylim"])

    ax.grid(True, alpha=0.22)
    ax.legend(
        loc="best",
        frameon=False,
        fontsize=12.0,
        borderaxespad=0.55,
        handlelength=2.35,
        handletextpad=0.6,
        labelspacing=0.30
    )


def _save_pair(group: dict):
    pair = []
    for side_key in ["left", "right"]:
        site_name, tag = group[side_key]
        cfg = CFG[site_name]
        profile = _find_profile(cfg, tag)
        s, curves, xlabel = _sample_curves(site_name, cfg, profile)
        pair.append((site_name, cfg, profile, s, curves, xlabel))

        # Keep a CSV for every original transect used in the pair.
        safe = f"{site_name.replace(' ', '')}_{tag}"
        save_csv(OUTDIR / f"{group['name']}_{safe}.csv", s, curves)

    # One SCI-style 1x2 figure: Site1 left, Site2 right.
    fig, axes = plt.subplots(1, 2, figsize=(14.8, 5.8), squeeze=False)
    axes = axes[0]

    for ax, block in zip(axes, pair):
        _draw_panel(ax, *block)

    # More top room than the previous version because titles are two lines.
    fig.subplots_adjust(
        left=0.075, right=0.985,
        bottom=0.16, top=0.84,
        wspace=0.22
    )

    stem = OUTDIR / f"{group['name']}_Site1_left_Site2_right_1x2"
    fig.savefig(stem.with_suffix(".png"), dpi=SAVE_DPI, bbox_inches="tight")
    fig.savefig(stem.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)

    print(f"Done: {group['name']}")
    print(f"  PNG: {stem.with_suffix('.png')}")
    print(f"  PDF: {stem.with_suffix('.pdf')}")
    return pair


def _save_overview(all_pairs):
    """Optional review sheet: all four groups in one 4x2 overview."""
    fig, axes = plt.subplots(4, 2, figsize=(14.8, 20.5), squeeze=False)

    for ri, (group, pair) in enumerate(zip(PAIR_GROUPS, all_pairs)):
        for ci, block in enumerate(pair):
            _draw_panel(axes[ri, ci], *block)

    fig.subplots_adjust(
        left=0.075, right=0.985,
        bottom=0.055, top=0.97,
        hspace=0.42, wspace=0.22
    )
    stem = OUTDIR / "ALL4_GROUPS_overview_4x2"
    fig.savefig(stem.with_suffix(".png"), dpi=600, bbox_inches="tight")
    fig.savefig(stem.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def main():
    print("=" * 96)
    print("Paper 2 terrain profiles — ALL original V2 groups")
    print("Each output is 1x2: Site 1 left, Site 2 right")
    print(f"Total paired groups: {len(PAIR_GROUPS)}")
    print("=" * 96)

    all_pairs = []
    for group in PAIR_GROUPS:
        all_pairs.append(_save_pair(group))

    # Also produce one overview sheet for quick checking.
    _save_overview(all_pairs)

    print("\nOutputs written to:")
    print(f"  {OUTDIR}")
    print("Four separate 1x2 SCI figures + one 4x2 overview were produced.")


if __name__ == "__main__":
    main()
