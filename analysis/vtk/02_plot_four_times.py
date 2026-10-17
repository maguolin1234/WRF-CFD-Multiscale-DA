#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Paper 2 Section 3.3 - streamwise response / cloud-map / SourceU plotting V6
========================================================================

Input
-----
VTK surfaces produced by paper2_3_3_streamwise_extract_v6_5CASES.py (or the already-completed V5 extraction outputs).

Outputs for one case
--------------------
1) Streamwise vertical cloud maps (40-min mean of the four MODE_ALIGNED blocks):
   mean WS, total LES TKE, and SourceU magnitude when available.
2) Profile-evolution figure arranged as three 1x7 rows (WS, WD, TKE),
   with one independent axis per streamwise station, plus one full-width terrain row.
   The seven mini-panels are horizontally aligned with their physical stations on the terrain row.
3) CSV of every extracted profile and SourceU summary diagnostics.

Local-comparison export
-----------------------
This HPC script does NOT build controlled-comparison figures.  It exports the
numerical cloud fields (NPZ) and streamwise-profile CSVs needed by the separate
Windows/local comparison script.

Important
---------
* The first/last CFD profiles are sampled just inside the vertical-plane domain
  and are labelled "Near inlet (CFD)" / "Near outlet (CFD)". They are NOT falsely called
  the exact WRF boundary profile.
* To overlay the exact prescribed WRF inlet, pass --inlet-profile-csv with
  columns z_agl, WS, WD (and optional TKE). This should be exported from the
  actual OpenFOAM boundaryData / WRF-to-CFD mapping.
* SourceU units are treated as m s^-2 only if the solver field uses acceleration
  dimensions; the extraction manifest records the actual OpenFOAM dimensions.
* Vertical-section fields are interpolated from duplicate-safe scattered (s,z)
  points to a regular grid using scipy.griddata with KDTree/IDW fallback. The
  OpenFOAM VTK triangle connectivity and matplotlib.tri/TriFinder are NOT used.
"""

from __future__ import annotations

import argparse
import math
import re
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

try:
    import pyvista as pv
except ImportError as exc:
    raise SystemExit("pyvista is required: pip install pyvista") from exc

try:
    from scipy.interpolate import griddata
    from scipy.spatial import cKDTree
except Exception:
    griddata = None
    cKDTree = None


# =============================================================================
# CONFIG: must match extraction script
# =============================================================================
ROOT_S1 = Path("/path/to/hpc_user/ask/goldwind")
ROOT_S2 = Path("/path/to/hpc_user/ask/nudging/mile/les")

SITE_PERIOD = {
    "S1_15": dict(
        site="Site 1", period="15:00-16:00",
        lidar_xy=(float(__import__('os').environ.get('PAPER2_S1_LIDAR_X','nan')), float(__import__('os').environ.get('PAPER2_S1_LIDAR_Y','nan'))),
        obs_wd_deg=float(__import__('os').environ.get('PAPER2_S1_15_OBS_WD_DEG','nan')),
        da_heights=(40.0, 101.0, 143.0),
        profile_zmax_agl=150.0,
        cloud_zmax_agl=220.0,
    ),
    "S2_04": dict(
        site="Site 2", period="04:00-05:00",
        lidar_xy=(float(__import__('os').environ.get('PAPER2_S2_LIDAR_X','nan')), float(__import__('os').environ.get('PAPER2_S2_LIDAR_Y','nan'))),
        obs_wd_deg=float(__import__('os').environ.get('PAPER2_S2_04_OBS_WD_DEG','nan')),
        da_heights=(40.0, 100.0, 160.0),
        profile_zmax_agl=220.0,
        cloud_zmax_agl=260.0,
    ),
    "S2_20": dict(
        site="Site 2", period="20:00-21:00",
        lidar_xy=(float(__import__('os').environ.get('PAPER2_S2_LIDAR_X','nan')), float(__import__('os').environ.get('PAPER2_S2_LIDAR_Y','nan'))),
        obs_wd_deg=float(__import__('os').environ.get('PAPER2_S2_20_OBS_WD_DEG','nan')),
        da_heights=(40.0, 100.0, 160.0),
        profile_zmax_agl=220.0,
        cloud_zmax_agl=260.0,
    ),
}

# Must stay identical to extraction V6 (five-case workflow).
CASE_CFG = {
    "S1_15_NoDA": dict(sp="S1_15", label="NoDA", case_dir=ROOT_S1 / "yushe_2022_12_22_15_with_nudging_new_k_les", requested=(1790.,2390.,2990.,3600.)),
    "S1_15_DA": dict(sp="S1_15", label="DA3", case_dir=ROOT_S1 / "yushe_2022_12_22_15_with_nudging_new_k_les_mod_test3_newtest19" / "yushe_2022_12_22_15_with_nudging_new_k_les_mod_test3_newtest9", requested=(2981.,3581.,4181.,4781.)),
    "S1_15_IC": dict(sp="S1_15", label="DA3 + IC", case_dir=ROOT_S1 / "yushe_2022_12_22_15_with_nudging_new_k_les_mod_test3_newtest9_mod3", requested=(2981.,3581.,4181.,4781.)),
    # Extra independent case from Section 3.2: Site 2 04:00–05:00 WRF-Nudge-CFD (mod_k_inflow)
    "S2_04_NoDA": dict(sp="S2_04", label="WRF-Nudge-CFD", case_dir=ROOT_S2 / "mile_2023_09_17_04_LES_k_new_method_suc_with_nudging_wrf", requested=(5300.,5900.,6500.,7100.)),
    "S2_04_modk_inflow": dict(sp="S2_04", label="WRF-Nudge-CFD (mod_k_inflow)", case_dir=ROOT_S2 / "mile_2023_09_17_04_LES_k_new_method_suc_with_nudging_wrf_mod_k_inflow", requested=(5390.,5990.,6590.,7190.)),
    "S2_20_NoDA": dict(sp="S2_20", label="NoDA", case_dir=ROOT_S2 / "mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf", requested=(5390.,5990.,6590.,7190.)),
    "S2_20_DA": dict(sp="S2_20", label="DA3", case_dir=ROOT_S2 / "mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf_da_cfd", requested=(5390.,5990.,6590.,7190.)),
    "S2_20_IC": dict(sp="S2_20", label="DA3 + IC", case_dir=ROOT_S2 / "mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf_da_cfd_bc_mod1", requested=(5390.,5990.,6590.,7190.)),
}
# Default behavior: run all configured cases. This includes the extra Site-2 04:00–05:00 mod_k_inflow case.
# Paper 2 reproduction policy: exactly four output blocks per case.
for _case_key, _cfg in CASE_CFG.items():
    if len(_cfg["requested"]) != 4:
        raise ValueError("Expected exactly four CFD times for %s" % _case_key)

RUN_CASES = [
    "S1_15_NoDA", "S1_15_DA", "S1_15_IC",
    "S2_04_NoDA", "S2_04_modk_inflow",
    "S2_20_NoDA", "S2_20_DA", "S2_20_IC",
]
DEFAULT_OUTPUT_ROOT = Path.cwd() / "paper2_CFD_3case_cloud_HPC"

# Strongly separated, station-consistent colors.
STATION_COLORS = {
    "IN":  "#6A3D9A",
    "U2":  "#1F78B4",
    "U1":  "#00A6D6",
    "LD":  "#009E73",
    "D1":  "#E6AB02",
    "D2":  "#E66101",
    "OUT": "#D01C8B",
}

# Optional exact prescribed WRF-inlet profiles. Leave empty until boundaryData
# is exported. The script will NEVER relabel the near-inlet CFD slice as exact WRF.
EXACT_INLET_PROFILE_CSV = {
    # "S1_15_NUDGE_CFD": Path("/path/to/exact_wrf_inlet.csv"),
}

MANIFEST = "paper2_3_3_streamwise_sampling_manifest.txt"
SURF_VERT = "obsWind_verticalPlane"
TIME_TOL = 30.0
DPI = 500
N_LEVELS = 45
REGGRID_NS = 560
REGGRID_NZ = 300
UNIQUE_SZ_DECIMALS = 7

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 11.5,
    "axes.labelsize": 12.5,
    "axes.titlesize": 12.5,
    "legend.fontsize": 9.5,
    "xtick.labelsize": 10.5,
    "ytick.labelsize": 10.5,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def case_outputs_complete(outdir: Path, case_key: str) -> bool:
    """Skip expensive re-processing when the core outputs already exist."""
    outdir = Path(outdir)
    required = [
        outdir / (case_key + '_streamwise_profiles.csv'),
        outdir / (case_key + '_cloud_fields.npz'),
        outdir / (case_key + '_VERTICAL_CLOUDMAPS.png'),
        outdir / (case_key + '_README.txt'),
    ]
    return all(p.exists() for p in required)


# =============================================================================
# CLI / metadata
# =============================================================================
def parse_args():
    p = argparse.ArgumentParser(description="Plot Section 3.3 streamwise response")
    p.add_argument("--case", choices=sorted(CASE_CFG.keys()))
    p.add_argument("--vtk-root", type=Path, default=None,
                   help="Optional explicit VTK root for --case only")
    p.add_argument("--output-dir", type=Path, default=None)
    p.add_argument("--inlet-profile-csv", type=Path, default=None,
                   help="Exact WRF inlet profile: z_agl,WS,WD[,TKE]")
    p.add_argument("--list-cases", action="store_true")
    return p.parse_args()


def read_manifest(case_dir):
    p = case_dir / MANIFEST
    if not p.exists():
        return {}
    out = {}
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def source_dimensions_from_manifest(case_dir):
    """Return the unique SourceU OpenFOAM dimensions strings recorded by extraction V5."""
    p = Path(case_dir) / MANIFEST
    if not p.exists():
        return []
    vals = []
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.search(r"SourceU_dimensions=(.+?)\s*$", line)
        if not m:
            continue
        raw = m.group(1).strip()
        if raw and raw.lower() not in ("none", "n/a", "not_found", "missing"):
            vals.append(raw)
    return sorted(set(vals))


def source_unit_label(case_dir):
    dims = source_dimensions_from_manifest(case_dir)
    # OpenFOAM acceleration dimensions [0 1 -2 0 0 0 0]
    if len(dims) == 1 and re.sub(r"\s+", " ", dims[0]).strip() == "[0 1 -2 0 0 0 0]":
        return "m s$^{-2}$", dims
    if dims:
        return "OpenFOAM source units", dims
    return "OpenFOAM source units", dims


def manifest_resolved_times(case_dir, fallback_requested):
    p = case_dir / MANIFEST
    if not p.exists():
        return list(map(float, fallback_requested))
    vals = []
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.search(r"requested=([-+0-9.Ee]+)\s+resolved=([-+0-9.Ee]+)", line)
        if m:
            vals.append(float(m.group(2)))
    return vals if vals else list(map(float, fallback_requested))


def meteorological_to_flow_to_unit(wd_deg):
    th = math.radians(float(wd_deg) % 360.0)
    return np.array([-math.sin(th), -math.cos(th)], float)


# =============================================================================
# VTK discovery / field loading
# =============================================================================
def time_from_path(path):
    vals = []
    for part in Path(path).parts:
        try:
            vals.append(float(part))
        except Exception:
            pass
    return vals[-1] if vals else None


def discover_vtks(root):
    files = sorted(Path(root).rglob("*.vtk"))
    if not files:
        raise RuntimeError("No VTK files under %s. Run extraction first." % root)
    return files


def files_for_time_surface(all_files, target, surface=SURF_VERT):
    hits = []
    for p in all_files:
        if surface.lower() not in str(p).lower():
            continue
        t = time_from_path(p)
        if t is not None:
            hits.append((abs(t-target), t, p))
    if not hits:
        return None, []
    hits.sort(key=lambda x: x[0])
    d, actual, _ = hits[0]
    if d > TIME_TOL:
        return None, []
    files = [p for dd, t, p in hits if abs(t-actual) < 1e-8]
    return actual, files


def _find_key(mesh, name):
    for k in mesh.point_data.keys():
        if str(k).lower() == name.lower():
            return k, mesh
    for k in mesh.cell_data.keys():
        if str(k).lower() == name.lower():
            mm = mesh.cell_data_to_point_data(pass_cell_data=True)
            for kk in mm.point_data.keys():
                if str(kk).lower() == name.lower():
                    return kk, mm
    return None, mesh


def load_field(vtk_files, field_name):
    ordered = sorted(vtk_files, key=lambda p: (0 if field_name.lower() in p.name.lower() else 1, len(str(p))))
    for p in ordered:
        try:
            mesh = pv.read(p).triangulate()
        except Exception:
            continue
        key, mesh = _find_key(mesh, field_name)
        if key is None:
            continue
        pts = np.asarray(mesh.points, float)
        arr = np.asarray(mesh.point_data[key], float)
        faces = np.asarray(mesh.faces)
        if faces.size == 0:
            continue
        faces = faces.reshape(-1, 4)
        tri = faces[faces[:,0] == 3, 1:4].astype(int)
        if len(tri):
            return pts, tri, arr, p
    return None


def align_array(ref_pts, pts, arr):
    if len(ref_pts) == len(pts) and np.allclose(ref_pts, pts, rtol=0.0, atol=1e-6):
        return arr
    if cKDTree is None:
        raise RuntimeError("VTK point order changed across times and scipy is unavailable for nearest-point alignment")
    tree = cKDTree(pts)
    d, idx = tree.query(ref_pts, k=1)
    if np.nanmax(d) > 1e-3:
        raise RuntimeError("VTK meshes differ across times; max nearest mismatch %.6g m" % np.nanmax(d))
    return np.asarray(arr)[idx]


def vector3(a):
    a = np.asarray(a, float)
    return a[:, :3] if a.ndim == 2 and a.shape[1] >= 3 else None


def symm_trace(a):
    a = np.asarray(a, float)
    if a.ndim != 2:
        return None
    if a.shape[1] == 6:  # xx xy xz yy yz zz
        return a[:,0] + a[:,3] + a[:,5]
    if a.shape[1] >= 9:
        return a[:,0] + a[:,4] + a[:,8]
    return None


def build_mean_bundle(case_key, vtk_root=None, selected_times=None):
    cfg = CASE_CFG[case_key]
    sp = SITE_PERIOD[cfg["sp"]]
    root = Path(vtk_root) if vtk_root is not None else Path(cfg["case_dir"])
    all_files = discover_vtks(root)
    times = list(map(float, selected_times)) if selected_times is not None else manifest_resolved_times(Path(cfg["case_dir"]), cfg["requested"])

    ref_pts = ref_tri = None
    U_list, tke_list, src_list = [], [], []
    actuals = []
    source_files = []

    for target in times:
        actual, files = files_for_time_surface(all_files, target)
        if actual is None:
            warnings.warn("No %s VTK within tolerance of t=%s" % (SURF_VERT, target))
            continue
        ures = load_field(files, "UMean")
        if ures is None:
            warnings.warn("UMean missing at t=%s" % actual)
            continue
        pts, tri, uarr, srcf = ures
        if ref_pts is None:
            ref_pts, ref_tri = pts, tri
        uarr = align_array(ref_pts, pts, uarr)
        U = vector3(uarr)
        if U is None:
            continue
        U_list.append(U)

        rres = load_field(files, "uuRTotal")
        if rres is not None:
            p2, _, rarr, _ = rres
            rarr = align_array(ref_pts, p2, rarr)
            tr = symm_trace(rarr)
            if tr is not None:
                tke_list.append(0.5 * tr)

        sres = load_field(files, "SourceU")
        if sres is not None:
            p3, _, sarr, sf = sres
            sarr = align_array(ref_pts, p3, sarr)
            S = vector3(sarr)
            if S is not None:
                src_list.append(S)
                source_files.append(str(sf))
        actuals.append(actual)

    if len(U_list) != len(times):
        raise RuntimeError("Incomplete UMean time coverage: %s expected %d, loaded %d" % (case_key, len(times), len(U_list)))
    if tke_list and len(tke_list) != len(times):
        raise RuntimeError("Incomplete uuRTotal/TKE sampling for " + case_key)
    if src_list and len(src_list) != len(times):
        raise RuntimeError("Incomplete SourceU sampling for " + case_key)
    if not U_list:
        raise RuntimeError("No usable UMean vertical-section records for %s" % case_key)

    U_stack = np.stack(U_list, axis=0)
    U_mean = np.nanmean(U_stack, axis=0)
    ws = np.hypot(U_mean[:,0], U_mean[:,1])
    wd = np.mod(270.0 - np.degrees(np.arctan2(U_mean[:,1], U_mean[:,0])), 360.0)

    tke = None
    if tke_list:
        tke = np.nanmean(np.stack(tke_list, axis=0), axis=0)

    source_mean_mag = source_net_mag = source_mean_vec = None
    if src_list:
        S_stack = np.stack(src_list, axis=0)
        source_mean_vec = np.nanmean(S_stack, axis=0)
        source_net_mag = np.hypot(source_mean_vec[:,0], source_mean_vec[:,1])
        source_mean_mag = np.nanmean(np.hypot(S_stack[:,:,0], S_stack[:,:,1]), axis=0)

    manifest = read_manifest(Path(cfg["case_dir"]))
    if "OBS_mean_WD_deg_FROM" in manifest:
        try:
            sp = dict(sp)
            sp["obs_wd_deg"] = float(manifest["OBS_mean_WD_deg_FROM"])
        except Exception:
            pass

    src_unit, src_dims = source_unit_label(Path(cfg["case_dir"]))

    return {
        "case_key": case_key,
        "cfg": cfg,
        "sp": sp,
        "root": root,
        "times": actuals,
        "pts": ref_pts,
        "tri": ref_tri,
        "U_mean": U_mean,
        "WS": ws,
        "WD": wd,
        "TKE": tke,
        "SourceU_mean_mag": source_mean_mag,
        "SourceU_net_mag": source_net_mag,
        "SourceU_mean_vec": source_mean_vec,
        "SourceU_files": source_files,
        "SourceU_unit_label": src_unit,
        "SourceU_dimensions": src_dims,
    }


# =============================================================================
# Coordinates / ground / interpolation
# =============================================================================
def vertical_coords(bundle):
    sp = bundle["sp"]
    flow = meteorological_to_flow_to_unit(sp["obs_wd_deg"])
    dxy = bundle["pts"][:,:2] - np.asarray(sp["lidar_xy"])[None,:]
    s = dxy @ flow
    z = bundle["pts"][:,2]
    return s, z


def estimate_ground(s, z, bins=600):
    s = np.asarray(s,float); z=np.asarray(z,float)
    good=np.isfinite(s)&np.isfinite(z); s=s[good]; z=z[good]
    edges=np.linspace(np.min(s),np.max(s),bins+1); ctr=0.5*(edges[:-1]+edges[1:])
    idx=np.clip(np.digitize(s,edges)-1,0,bins-1)
    zg=np.full(bins,np.nan)
    for i in range(bins):
        a=z[idx==i]
        if len(a): zg[i]=np.quantile(a,0.02)
    ok=np.isfinite(zg)
    if ok.sum()<10: raise RuntimeError("Could not estimate terrain from vertical VTK")
    i0,i1=np.where(ok)[0][0],np.where(ok)[0][-1]
    ctr=ctr[i0:i1+1]; zg=zg[i0:i1+1]; ok=np.isfinite(zg)
    zg=np.interp(ctr,ctr[ok],zg[ok])
    k=np.ones(11)/11.0
    for _ in range(3): zg=np.convolve(np.pad(zg,(5,5),mode="edge"),k,mode="valid")
    return ctr,zg


def _unique_section_samples(s, z, values, decimals=UNIQUE_SZ_DECIMALS):
    """Merge duplicate/near-duplicate projected (s,z) samples.

    OpenFOAM cuttingPlane VTK surfaces may contain duplicated vertices or faces.
    We therefore do not use the VTK triangle connectivity for interpolation.
    Coincident projected samples are averaged before scattered interpolation.
    This follows the robust strategy used in the user's validated CFD vertical-
    plane plotting workflow.
    """
    s = np.asarray(s, dtype=float).reshape(-1)
    z = np.asarray(z, dtype=float).reshape(-1)
    values = np.asarray(values, dtype=float).reshape(-1)
    n = min(len(s), len(z), len(values))
    s, z, values = s[:n], z[:n], values[:n]
    good = np.isfinite(s) & np.isfinite(z) & np.isfinite(values)
    if int(good.sum()) == 0:
        return np.empty((0, 2), dtype=float), np.asarray([], dtype=float)

    points = np.column_stack([s[good], z[good]])
    vals = values[good]
    rounded = np.round(points, decimals=int(decimals))
    unique_xy, inverse = np.unique(rounded, axis=0, return_inverse=True)
    sums = np.zeros(len(unique_xy), dtype=float)
    counts = np.zeros(len(unique_xy), dtype=float)
    np.add.at(sums, inverse, vals)
    np.add.at(counts, inverse, 1.0)
    unique_vals = sums / np.maximum(counts, 1.0)
    return unique_xy.astype(float), unique_vals


def _idw_interpolate_2d(src_xy, src_values, dst_xy, k=6):
    """TriFinder-free inverse-distance interpolation fallback."""
    src_xy = np.asarray(src_xy, dtype=float)
    src_values = np.asarray(src_values, dtype=float).reshape(-1)
    dst_xy = np.asarray(dst_xy, dtype=float)
    if len(src_xy) == 0 or len(src_values) == 0:
        return np.full(len(dst_xy), np.nan, dtype=float)

    if cKDTree is not None:
        kk = max(1, min(int(k), len(src_xy)))
        tree = cKDTree(src_xy)
        dist, ind = tree.query(dst_xy, k=kk)
        if kk == 1:
            return src_values[np.asarray(ind, dtype=int)]
        dist = np.asarray(dist, dtype=float)
        ind = np.asarray(ind, dtype=int)
        out = np.full(len(dst_xy), np.nan, dtype=float)
        exact = np.any(dist <= 1.0e-10, axis=1)
        if np.any(exact):
            rows = np.where(exact)[0]
            first_exact = np.argmax(dist[rows] <= 1.0e-10, axis=1)
            out[rows] = src_values[ind[rows, first_exact]]
        rows = np.where(~exact)[0]
        if len(rows):
            w = 1.0 / np.maximum(dist[rows], 1.0e-12) ** 2
            out[rows] = np.sum(w * src_values[ind[rows]], axis=1) / np.sum(w, axis=1)
        return out

    # Conservative NumPy nearest-neighbour fallback if SciPy KDTree is absent.
    out = np.full(len(dst_xy), np.nan, dtype=float)
    chunk = 512
    for i0 in range(0, len(dst_xy), chunk):
        q = dst_xy[i0:i0 + chunk]
        d2 = ((q[:, None, :] - src_xy[None, :, :]) ** 2).sum(axis=2)
        idx = np.argmin(d2, axis=1)
        out[i0:i0 + len(q)] = src_values[idx]
    return out


def _scattered_linear_with_idw_fallback(src_xy, src_values, dst_xy):
    """Linear scattered interpolation with robust IDW fill/fallback.

    Critically, this never calls matplotlib.tri/TriFinder and never relies on
    OpenFOAM VTK triangle connectivity.  This is the same strategy used by the
    user's CFD vertical-plane plotting script to avoid duplicated/degenerate
    cutting-plane faces.
    """
    src_xy = np.asarray(src_xy, dtype=float)
    src_values = np.asarray(src_values, dtype=float).reshape(-1)
    dst_xy = np.asarray(dst_xy, dtype=float)
    if len(src_xy) < 3:
        return _idw_interpolate_2d(src_xy, src_values, dst_xy)

    if griddata is not None:
        try:
            out = np.asarray(
                griddata(src_xy, src_values, dst_xy, method="linear"),
                dtype=float,
            ).reshape(-1)
            missing = ~np.isfinite(out)
            if np.any(missing):
                out[missing] = _idw_interpolate_2d(
                    src_xy, src_values, dst_xy[missing], k=6
                )
            return out
        except Exception as exc:
            warnings.warn(
                "Scattered linear interpolation failed (%s); falling back to KDTree/IDW." % exc
            )

    return _idw_interpolate_2d(src_xy, src_values, dst_xy, k=6)


def interpolate_scalar(bundle, values, sq, zq):
    """Interpolate a vertical-section scalar directly from scattered VTK points."""
    s, z = vertical_coords(bundle)
    src_xy, vals = _unique_section_samples(s, z, values)
    dst_xy = np.column_stack([
        np.asarray(sq, dtype=float).reshape(-1),
        np.asarray(zq, dtype=float).reshape(-1),
    ])
    if len(src_xy) == 0:
        return np.full(len(dst_xy), np.nan, dtype=float)
    out = _scattered_linear_with_idw_fallback(src_xy, vals, dst_xy)

    # Do not extrapolate beyond the sampled section's gross bounding box.
    outside = (
        (dst_xy[:, 0] < np.nanmin(src_xy[:, 0])) |
        (dst_xy[:, 0] > np.nanmax(src_xy[:, 0])) |
        (dst_xy[:, 1] < np.nanmin(src_xy[:, 1])) |
        (dst_xy[:, 1] > np.nanmax(src_xy[:, 1]))
    )
    out[outside] = np.nan
    return out


def regular_section_grid(bundle, values, ns=REGGRID_NS, nz=REGGRID_NZ):
    """Interpolate one vertical-section scalar to a regular (s,z) plotting grid."""
    s, z = vertical_coords(bundle)
    src_xy, vals = _unique_section_samples(s, z, values)
    if len(src_xy) < 3:
        raise RuntimeError("Too few unique finite (s,z) samples for regular-grid interpolation")

    sg, zg = estimate_ground(s, z)
    smin, smax = float(np.min(sg)), float(np.max(sg))
    zmin = float(np.min(zg))
    zmax = float(np.max(zg) + float(bundle["sp"].get("cloud_zmax_agl", 250.0)) + 30.0)
    if not (smax > smin and zmax > zmin):
        raise RuntimeError("Invalid regular-grid bounds")

    s_lin = np.linspace(smin, smax, max(120, int(ns)))
    z_lin = np.linspace(zmin, zmax, max(100, int(nz)))
    S, Z = np.meshgrid(s_lin, z_lin)
    dst_xy = np.column_stack([S.ravel(), Z.ravel()])
    V = _scattered_linear_with_idw_fallback(src_xy, vals, dst_xy).reshape(S.shape)

    # Remove non-fluid values below the terrain reconstructed from the same VTK.
    terrain = np.interp(s_lin, sg, zg, left=np.nan, right=np.nan)
    below = Z < terrain[None, :]
    V[below] = np.nan

    return {
        "S": S, "Z": Z, "values": V,
        "s_lin": s_lin, "z_lin": z_lin,
        "sg": sg, "zg": zg,
        "src_xy": src_xy,
    }


def station_positions(sg):
    smin=float(np.min(sg)); smax=float(np.max(sg))
    if not (smin < 0 < smax):
        raise RuntimeError("LiDAR (s=0) is not inside sampled vertical-plane extent")
    return np.array([0.97*smin,0.65*smin,0.30*smin,0.0,0.30*smax,0.65*smax,0.97*smax])


def station_labels():
    # Short labels used consistently in mini-panels and on the terrain row.
    return ["IN", "U2", "U1", "LD", "D1", "D2", "OUT"]


def extract_profiles(bundle):
    s,z=vertical_coords(bundle)
    sg,zg=estimate_ground(s,z)
    stations=station_positions(sg)
    labels=station_labels()
    zmax=float(bundle["sp"].get("profile_zmax_agl",250.0))
    z_agl=np.linspace(5.0,zmax,130)

    rows=[]
    for si,lab in zip(stations,labels):
        ground=float(np.interp(si,sg,zg))
        zabs=ground+z_agl
        sq=np.full_like(zabs,si)
        ux=interpolate_scalar(bundle,bundle["U_mean"][:,0],sq,zabs)
        uy=interpolate_scalar(bundle,bundle["U_mean"][:,1],sq,zabs)
        ws=np.hypot(ux,uy)
        wd=np.mod(270.0-np.degrees(np.arctan2(uy,ux)),360.0)
        tke=(interpolate_scalar(bundle,bundle["TKE"],sq,zabs) if bundle["TKE"] is not None
             else np.full_like(z_agl,np.nan))
        src=(interpolate_scalar(bundle,bundle["SourceU_mean_mag"],sq,zabs)
             if bundle["SourceU_mean_mag"] is not None else np.full_like(z_agl,np.nan))
        net=(interpolate_scalar(bundle,bundle["SourceU_net_mag"],sq,zabs)
             if bundle["SourceU_net_mag"] is not None else np.full_like(z_agl,np.nan))
        for j in range(len(z_agl)):
            rows.append(dict(case=bundle["case_key"],label=lab,s_m=si,ground_z_m=ground,z_agl_m=z_agl[j],
                             WS=ws[j],WD=wd[j],TKE=tke[j],SourceU_mean_mag=src[j],SourceU_net_mag=net[j]))
    return pd.DataFrame(rows), (sg,zg), stations, labels


# =============================================================================
# Plotting / exports
# =============================================================================
def finite_range(arr, qlo=0.01, qhi=0.99, zero=False):
    a=np.asarray(arr,float); a=a[np.isfinite(a)]
    if not len(a): return None
    lo=float(np.quantile(a,qlo)); hi=float(np.quantile(a,qhi))
    if zero: lo=0.0
    if hi<=lo: hi=lo+1e-12
    return lo,hi


def cloud_map(ax,bundle,values,title,cbar_label,cmap="viridis",vrange=None,stations=None):
    grid = regular_section_grid(bundle, values)
    V = np.asarray(grid["values"], dtype=float)
    finite = V[np.isfinite(V)]
    if len(finite) < 3:
        raise RuntimeError("No finite regular-grid values for %s" % title)
    if vrange is None:
        vrange = finite_range(finite, zero=("Source" in title or "TKE" in title))
    lo, hi = vrange
    levels = np.linspace(lo, hi, N_LEVELS)
    h = ax.contourf(grid["S"], grid["Z"], V, levels=levels, cmap=cmap, extend="both")

    sg, zg = grid["sg"], grid["zg"]
    ax.fill_between(sg, np.min(zg)-500, zg, facecolor="0.65", zorder=7)
    ax.plot(sg, zg, color="0.2", lw=1.0, zorder=8)
    ax.axvline(0, color="k", ls="--", lw=0.9, zorder=9)
    if stations is not None:
        for ss in stations:
            ax.axvline(ss, color="0.45", lw=0.45, alpha=0.40, zorder=8)
    ax.set_xlim(sg.min(), sg.max())
    ax.set_ylim(np.nanmin(zg)-15, np.nanmax(zg)+float(bundle["sp"].get("cloud_zmax_agl",250))+30)
    ax.set_title(title, pad=7.0)
    ax.set_xlabel("Along-wind distance from LiDAR, s (m)", labelpad=5.0)
    ax.set_ylabel("Elevation z (m)", labelpad=6.0)
    return h, cbar_label


def _wd_reference_deg(values):
    a = np.asarray(values, dtype=float)
    a = a[np.isfinite(a)]
    if len(a) == 0:
        return 0.0
    r = np.deg2rad(np.mod(a, 360.0))
    return float(np.degrees(np.arctan2(np.mean(np.sin(r)), np.mean(np.cos(r)))) % 360.0)


def _unwrap_wd_near_reference(values, reference_deg):
    a = np.asarray(values, dtype=float)
    out = np.full_like(a, np.nan, dtype=float)
    good = np.isfinite(a)
    if not np.any(good):
        return out
    u = np.rad2deg(np.unwrap(np.deg2rad(a[good])))
    med = float(np.nanmedian(u))
    u = u - 360.0 * round((med - float(reference_deg)) / 360.0)
    out[good] = u
    return out


def _profile_common_xlim(series_list, pad_fraction=0.07):
    vals = []
    for x in series_list:
        a = np.asarray(x, dtype=float)
        a = a[np.isfinite(a)]
        if len(a):
            vals.append(a)
    if not vals:
        return (0.0, 1.0)
    a = np.concatenate(vals)
    lo = float(np.nanmin(a)); hi = float(np.nanmax(a))
    if not np.isfinite(lo) or not np.isfinite(hi):
        return (0.0, 1.0)
    if hi <= lo:
        delta = max(abs(lo)*0.05, 1.0)
        return (lo-delta, hi+delta)
    pad = float(pad_fraction) * (hi-lo)
    return (lo-pad, hi+pad)


def _plot_profile_station_matrix(bundle, prof, terrain, stations, labels, outdir, inlet_csv=None):
    """Three 1x7 profile rows (WS/WD/TKE) plus one full-width terrain row.

    The horizontal center of each mini-axis is mapped from the station's actual
    streamwise coordinate, so every profile panel sits above its physical terrain
    position rather than merely using seven equal categorical columns.
    """
    sg, zg = terrain
    zmax = float(bundle["sp"].get("profile_zmax_agl", 250.0))

    # Prepare station-wise profile arrays once.
    station_data = {}
    all_wd = prof["WD"].to_numpy(float)
    wd_ref = _wd_reference_deg(all_wd)
    for lab in labels:
        d = prof[prof["label"] == lab].sort_values("z_agl_m")
        station_data[lab] = {
            "z": d["z_agl_m"].to_numpy(float),
            "WS": d["WS"].to_numpy(float),
            "WD": _unwrap_wd_near_reference(d["WD"].to_numpy(float), wd_ref),
            "TKE": d["TKE"].to_numpy(float),
        }

    row_specs = [
        ("WS", "Wind speed", "m s$^{-1}$"),
        ("WD", "Wind direction", "deg"),
        ("TKE", "TKE", "m$^2$ s$^{-2}$"),
    ]
    xlims = {
        var: _profile_common_xlim([station_data[lab][var] for lab in labels])
        for var, _, _ in row_specs
    }

    # Optional exact WRF inlet is drawn ONLY in the IN mini-panel.
    inlet = None
    if inlet_csv is not None and Path(inlet_csv).exists():
        try:
            inlet = pd.read_csv(inlet_csv)
        except Exception as exc:
            warnings.warn("Could not read exact inlet CSV %s: %s" % (inlet_csv, exc))
            inlet = None

    fig = plt.figure(figsize=(18.6, 12.7))
    fig.suptitle(
        "%s | %s | %s - streamwise profile evolution" %
        (bundle["sp"]["site"], bundle["sp"]["period"], bundle["cfg"]["label"]),
        y=0.985, fontsize=15.0,
    )

    # Manual placement lets mini-panels follow the actual s-coordinate above terrain.
    plot_left, plot_right = 0.072, 0.985
    panel_w, panel_h = 0.105, 0.168
    row_bottoms = [0.755, 0.515, 0.275]
    terrain_bottom, terrain_h = 0.060, 0.145

    smin, smax = float(np.min(sg)), float(np.max(sg))
    snorm = (np.asarray(stations, float) - smin) / max(smax-smin, 1.0e-12)
    center_left = plot_left + panel_w/2.0
    center_right = plot_right - panel_w/2.0
    centers = center_left + snorm * (center_right-center_left)

    for row_i, (var, row_name, unit) in enumerate(row_specs):
        y0 = row_bottoms[row_i]
        fig.text(plot_left, y0 + panel_h + 0.010,
                 "%s (%s)" % (row_name, unit),
                 ha="left", va="bottom", fontsize=12.8, fontweight="bold")
        for j, (ss, lab, xc) in enumerate(zip(stations, labels, centers)):
            ax = fig.add_axes([xc-panel_w/2.0, y0, panel_w, panel_h])
            d = station_data[lab]
            x = d[var]
            z = d["z"]
            color = STATION_COLORS[lab]
            if np.isfinite(x).any():
                ax.plot(x, z, lw=2.05, color=color)

            # Exact prescribed WRF inlet, if later supplied, belongs only to IN.
            if lab == "IN" and inlet is not None and var in inlet.columns and "z_agl" in inlet.columns:
                xin = inlet[var].to_numpy(float)
                if var == "WD":
                    xin = _unwrap_wd_near_reference(xin, wd_ref)
                ax.plot(xin, inlet["z_agl"].to_numpy(float), "k--", lw=1.7)

            for h in bundle["sp"].get("da_heights", ()):
                ax.axhline(float(h), color="0.65", ls=":", lw=0.65, zorder=0)
            ax.set_ylim(0.0, zmax)
            ax.set_xlim(*xlims[var])
            ax.grid(True, alpha=0.16, linewidth=0.55)
            ax.set_title(lab, color=color, fontsize=11.3, fontweight="bold", pad=4.0)
            ax.tick_params(axis="both", labelsize=8.6, pad=2.0)
            ax.locator_params(axis="x", nbins=3)
            if j == 0:
                ax.set_ylabel("Height AGL (m)", fontsize=10.2, labelpad=4.0)
            else:
                ax.tick_params(axis="y", labelleft=False)

            # Wind-direction labels are displayed modulo 360 even if unwrapped for continuity.
            if var == "WD":
                ticks = ax.get_xticks()
                ax.set_xticklabels(["%g" % (t % 360.0) for t in ticks])

    # Terrain spans the full width and uses the same physical streamwise coordinate.
    tax = fig.add_axes([plot_left, terrain_bottom, plot_right-plot_left, terrain_h])
    tax.plot(sg, zg, color="0.15", lw=1.9)
    tax.fill_between(sg, np.nanmin(zg)-120.0, zg, color="0.75", alpha=0.45)
    for ss, lab in zip(stations, labels):
        color = STATION_COLORS[lab]
        tax.axvline(ss, color=color, lw=1.05, alpha=0.82)
        tax.text(ss, 0.97, lab,
                 transform=tax.get_xaxis_transform(),
                 ha="center", va="top", fontsize=9.4, fontweight="bold", color=color,
                 bbox=dict(facecolor="white", edgecolor="none", alpha=0.72, pad=1.2))
    tax.axvline(0.0, color=STATION_COLORS["LD"], ls="--", lw=1.25, alpha=0.95)
    tax.set_xlim(smin, smax)
    tax.set_ylim(np.nanmin(zg)-25.0, np.nanmax(zg)+45.0)
    tax.set_ylabel("Terrain elevation (m)", fontsize=10.8)
    tax.set_xlabel("Along-wind distance from LiDAR, s (m)   [upstream <- 0 -> downstream]", fontsize=10.8)
    tax.set_title("Terrain and sampling stations", fontsize=12.0, pad=6.0)
    tax.grid(True, alpha=0.16, linewidth=0.55)

    stem = outdir / (bundle["case_key"] + "_PROFILE_EVOLUTION")
    fig.savefig(stem.with_suffix(".png"), dpi=DPI, bbox_inches="tight")
    fig.savefig(stem.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)

def export_local_compare_fields(bundle, prof, terrain, stations, labels, outdir):
    """Export numerical fields for the separate Windows/local comparison script.

    The NPZ deliberately contains regular-grid numerical fields rather than only
    rendered PNG/PDF panels, so the local comparison can enforce common color
    scales, larger SCI fonts, and station annotations without rereading VTK or
    requiring OpenFOAM/PyVista.
    """
    outdir.mkdir(parents=True, exist_ok=True)
    sg, zg = terrain

    payload = {
        "case_key": np.asarray(bundle["case_key"]),
        "site": np.asarray(bundle["sp"]["site"]),
        "period": np.asarray(bundle["sp"]["period"]),
        "case_label": np.asarray(bundle["cfg"]["label"]),
        "obs_wd_deg": np.asarray(float(bundle["sp"]["obs_wd_deg"])),
        "terrain_s": np.asarray(sg, dtype=float),
        "terrain_z": np.asarray(zg, dtype=float),
        "station_s": np.asarray(stations, dtype=float),
        "station_labels": np.asarray(labels, dtype="U8"),
        "profile_zmax_agl": np.asarray(float(bundle["sp"].get("profile_zmax_agl", 250.0))),
        "cloud_zmax_agl": np.asarray(float(bundle["sp"].get("cloud_zmax_agl", 250.0))),
        "SourceU_unit_label": np.asarray(str(bundle["SourceU_unit_label"])),
        "SourceU_dimensions": np.asarray(bundle["SourceU_dimensions"], dtype="U64"),
        "actual_times": np.asarray(bundle["times"], dtype=float),
    }

    def add_grid(prefix, values):
        if values is None:
            return
        g = regular_section_grid(bundle, values)
        payload[prefix + "_s"] = np.asarray(g["s_lin"], dtype=float)
        payload[prefix + "_z"] = np.asarray(g["z_lin"], dtype=float)
        payload[prefix + "_grid"] = np.asarray(g["values"], dtype=float)

    add_grid("WS", bundle["WS"])
    add_grid("TKE", bundle["TKE"])
    add_grid("SourceU_mean_mag", bundle["SourceU_mean_mag"])
    add_grid("SourceU_net_mag", bundle["SourceU_net_mag"])

    npz_path = outdir / (bundle["case_key"] + "_cloud_fields.npz")
    np.savez_compressed(npz_path, **payload)

    meta = pd.DataFrame([{
        "case": bundle["case_key"],
        "site": bundle["sp"]["site"],
        "period": bundle["sp"]["period"],
        "case_label": bundle["cfg"]["label"],
        "OBS_WD_FROM_deg": float(bundle["sp"]["obs_wd_deg"]),
        "actual_times": ";".join(format(float(x), "g") for x in bundle["times"]),
        "profile_csv": str(outdir / (bundle["case_key"] + "_streamwise_profiles.csv")),
        "cloud_npz": str(npz_path),
        "SourceU_available": bundle["SourceU_mean_mag"] is not None,
        "SourceU_unit_label": bundle["SourceU_unit_label"],
        "SourceU_dimensions": ";".join(bundle["SourceU_dimensions"]),
    }])
    meta.to_csv(outdir / (bundle["case_key"] + "_local_compare_export_meta.csv"),
                index=False, encoding="utf-8-sig")
    print("Exported local-compare numerical fields:", npz_path)


def plot_case(bundle,outdir,inlet_csv=None):
    outdir.mkdir(parents=True,exist_ok=True)
    prof,terrain,stations,labels=extract_profiles(bundle)
    prof.to_csv(outdir/(bundle["case_key"]+"_streamwise_profiles.csv"),index=False,encoding="utf-8-sig")
    export_local_compare_fields(bundle, prof, terrain, stations, labels, outdir)
    sg,zg=terrain


    # --- cloud maps: more vertical space, shorter station labels, no text outside the axes ---
    diags=[("WS",bundle["WS"],"Mean horizontal wind speed (40 min)","m s$^{-1}$","viridis")]
    if bundle["TKE"] is not None:
        diags.append(("TKE",bundle["TKE"],"Mean total LES TKE (40 min)","m$^2$ s$^{-2}$","viridis"))
    if bundle["SourceU_mean_mag"] is not None:
        diags.append(("SourceU",bundle["SourceU_mean_mag"],"Mean horizontal SourceU magnitude",bundle["SourceU_unit_label"],"magma"))

    fig,axes=plt.subplots(len(diags),1,figsize=(11.8,4.15*len(diags)),squeeze=False)
    for row_i,(ax,(tag,val,title,unit,cmap)) in enumerate(zip(axes[:,0],diags)):
        h,_=cloud_map(ax,bundle,val,title,unit,cmap,stations=stations)
        cb=fig.colorbar(h,ax=ax,pad=0.018,fraction=0.030,aspect=30)
        cb.set_label(unit, labelpad=7.0)
        # Short labels sit INSIDE the panel to prevent title/text overlap.
        for ss,lab in zip(stations,labels):
            if lab in ("IN","LD","OUT"):
                ax.text(ss,0.985,lab,
                        transform=ax.get_xaxis_transform(),
                        ha="center",va="top",fontsize=8.5,fontweight="bold",
                        color=STATION_COLORS[lab],
                        bbox=dict(facecolor="white",edgecolor="none",alpha=0.68,pad=1.0))
        if row_i < len(diags)-1:
            ax.set_xlabel("")
    fig.suptitle("%s | %s | %s"%(bundle["sp"]["site"],bundle["sp"]["period"],bundle["cfg"]["label"]),
                 y=0.975,fontsize=15.0)
    fig.subplots_adjust(left=0.085,right=0.885,bottom=0.075,top=0.915,hspace=0.52)
    fig.savefig(outdir/(bundle["case_key"]+"_VERTICAL_CLOUDMAPS.png"),dpi=DPI,bbox_inches="tight")
    fig.savefig(outdir/(bundle["case_key"]+"_VERTICAL_CLOUDMAPS.pdf"),bbox_inches="tight")
    plt.close(fig)

    # --- three 1x7 profile rows + one full-width terrain row ---
    _plot_profile_station_matrix(bundle,prof,terrain,stations,labels,outdir,inlet_csv)
    # --- SourceU summary ---
    if bundle["SourceU_mean_mag"] is not None:
        s,z=vertical_coords(bundle); ground=np.interp(s,sg,zg); agl=z-ground
        src=bundle["SourceU_mean_mag"]
        valid=np.isfinite(src)&np.isfinite(agl)&(agl>=0)&(agl<=bundle["sp"].get("profile_zmax_agl",250))
        near=valid&(np.abs(s)<=500.0)
        rows=[]
        def add(name,mask):
            a=src[mask]
            if len(a): rows.append(dict(region=name,N=len(a),mean=float(np.nanmean(a)),p95=float(np.nanquantile(a,0.95)),max=float(np.nanmax(a))))
        add("all_0_zmaxAGL",valid); add("within_500m_of_LiDAR",near)
        # exact source at LiDAR DA heights
        for h in bundle["sp"].get("da_heights",()):
            val=interpolate_scalar(bundle,src,np.array([0.0]),np.array([float(np.interp(0.0,sg,zg))+h]))[0]
            rows.append(dict(region="LiDAR_%gm_AGL"%h,N=1,mean=val,p95=val,max=val))
        pd.DataFrame(rows).to_csv(outdir/(bundle["case_key"]+"_SourceU_summary.csv"),index=False,encoding="utf-8-sig")

    readme=outdir/(bundle["case_key"]+"_README.txt")
    readme.write_text(
        "Section 3.3 streamwise diagnostics\ncase=%s\nsite=%s\nperiod=%s\nactual_times=%s\n"
        "OBS_WD_FROM=%s\nSourceU_files=%s\nSourceU_dimensions=%s\n"
        "First/last profiles are near-boundary CFD slices, not the exact WRF boundary profile.\n"
        "Use an exact inlet CSV only after exporting the actual prescribed boundaryData.\n"
        %(bundle["case_key"],bundle["sp"]["site"],bundle["sp"]["period"],bundle["times"],bundle["sp"]["obs_wd_deg"],bundle["SourceU_files"],bundle["SourceU_dimensions"]),
        encoding="utf-8"
    )
    print("Saved case outputs to",outdir)


def _complete_variant(path, export_key, expected_times):
    """Only skip when outputs exist AND recorded times match this variant."""
    path = Path(path)
    if not case_outputs_complete(path, export_key):
        return False
    npz = path / (export_key + "_cloud_fields.npz")
    try:
        with np.load(npz, allow_pickle=False) as data:
            actual = np.asarray(data["actual_times"], dtype=float)
        return len(actual) == len(expected_times) and np.allclose(
            actual, np.asarray(expected_times, float), rtol=0, atol=TIME_TOL
        )
    except Exception:
        return False


def _variants(key):
    """All configured individual times plus their full-period average."""
    vals = tuple(map(float, CASE_CFG[key]["requested"]))
    for t in vals:
        yield "set" + format(t, "g"), (t,)
    if len(vals) > 1:
        yield "mean%dsets" % len(vals), vals


def main():
    args = parse_args()
    if args.list_cases:
        for key, cfg in CASE_CFG.items():
            print(key, '|', cfg['case_dir'], '| times:', cfg['requested'])
        return

    cases = [args.case] if args.case else list(RUN_CASES)
    root_out = Path(args.output_dir) if args.output_dir else DEFAULT_OUTPUT_ROOT
    root_out.mkdir(parents=True, exist_ok=True)
    failures, rows = [], []
    for i, key in enumerate(cases, 1):
        print('\n[%d/%d] %s' % (i, len(cases), key))
        for tag, times in _variants(key):
            export_key = key + '_' + tag
            outdir = root_out / key / tag
            # For a --case override, the same --vtk-root applies to this case.
            vtk_root = args.vtk_root if args.case else None
            try:
                if _complete_variant(outdir, export_key, times):
                    print(' SKIP', export_key, ': output already complete with matching times')
                    rows.append(dict(case=key, variant=tag, requested_times=';'.join(map(str,times)),
                                     status='SKIPPED', npz=str(outdir/(export_key+'_cloud_fields.npz'))))
                    continue
                bundle = build_mean_bundle(key, vtk_root=vtk_root, selected_times=times)
                bundle['case_key'] = export_key
                inlet = args.inlet_profile_csv if args.case else EXACT_INLET_PROFILE_CSV.get(key)
                plot_case(bundle, outdir, inlet)
                rows.append(dict(case=key, variant=tag, requested_times=';'.join(map(str,times)),
                                 status='OK', npz=str(outdir/(export_key+'_cloud_fields.npz'))))
            except Exception as exc:
                print(' ERROR', export_key, ':', exc)
                failures.append((export_key, str(exc)))
                rows.append(dict(case=key, variant=tag, requested_times=';'.join(map(str,times)),
                                 status='FAILED: '+str(exc), npz=''))

    pd.DataFrame(rows).to_csv(root_out/'ALL_SET_VARIANTS_INDEX.csv', index=False, encoding='utf-8-sig')
    print('\nCompleted:', sum(r['status']=='OK' for r in rows),
          '| skipped:', sum(r['status']=='SKIPPED' for r in rows),
          '| failures:', len(failures))
    if failures:
        for key, error in failures: print('FAILED:', key, error)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
