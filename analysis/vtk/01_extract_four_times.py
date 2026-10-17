#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Paper 2 Section 3.3 — streamwise CFD-response extraction V6
===========================================================

What V6 fixes
-------------
1) Cases are hard-coded in RUN_CASES: no --case is needed. Site 1 10–11 is intentionally excluded.
2) Site-1 15:00–16:00 CFD-DA3 uses the user-confirmed nested case directory.
3) OpenFOAM utilities are launched through the original HPC OpenFOAM-2.3.1
   environment, avoiding the bare-PATH "Permission denied: sample" problem.
4) Decomposed-only cases are detected from processor0.  Only the selected
   times are reconstructed before serial sampling.
5) Site-1 15:00–16:00 CFD-DA3 uses the CURRENT Section-3.2 v36 MODE_ALIGNED
   set/time mapping: 2981, 3581, 4181, 4781.
6) SourceU is sampled only when it truly exists at every selected time.
7) Reruns automatically skip cases whose requested VTK surfaces/times already exist;
   a completion marker is written only after successful sampling.
8) The unused S2_20_WRF_CFD_DA3 case is removed from the configured workflow.

Outputs
-------
For every successfully processed case:
  system/sampleDict_paper2_3_3_streamwise
  paper2_3_3_streamwise_sampling_manifest.txt
  postProcessing/... VTK produced by OpenFOAM sample

Python 3.8 compatible.
"""

from __future__ import print_function

import argparse
import math
import re
import shlex
import subprocess
from pathlib import Path


# =============================================================================
# 0. Paths / site configuration
# =============================================================================
ROOT_S1 = Path("/path/to/hpc_user/ask/goldwind")
ROOT_S2 = Path("/path/to/hpc_user/ask/nudging/mile/les")

SITE_PERIOD = {
    "S1_15": {
        "site": "Site 1",
        "period": "15:00-16:00",
        "lidar_xy": (float(__import__('os').environ.get('PAPER2_S1_LIDAR_X','nan')), float(__import__('os').environ.get('PAPER2_S1_LIDAR_Y','nan'))),
        "obs_wd_deg": 330.0,
        "ground_z_fallback": 1675.0,
        "da_heights_agl": (40.0, 101.0, 143.0),
    },
    "S2_04": {
        "site": "Site 2",
        "period": "04:00-05:00",
        "lidar_xy": (float(__import__('os').environ.get('PAPER2_S2_LIDAR_X','nan')), float(__import__('os').environ.get('PAPER2_S2_LIDAR_Y','nan'))),
        "obs_wd_deg": 157.16,
        "ground_z_fallback": None,
        "da_heights_agl": (40.0, 100.0, 160.0),
    },
    "S2_20": {
        "site": "Site 2",
        "period": "20:00-21:00",
        "lidar_xy": (float(__import__('os').environ.get('PAPER2_S2_LIDAR_X','nan')), float(__import__('os').environ.get('PAPER2_S2_LIDAR_Y','nan'))),
        "obs_wd_deg": float(__import__('os').environ.get('PAPER2_S2_20_OBS_WD_DEG','nan')),
        "ground_z_fallback": None,
        "da_heights_agl": (40.0, 100.0, 160.0),
    },
}

# NOTE: requested_times are the exact current MODE_ALIGNED blocks used for the
# streamwise/cloud-map comparison.  They are not inferred from wall-clock time.
CASE_CFG = {
    "S1_15_NoDA": dict(sp="S1_15", label="NoDA", case_dir=ROOT_S1 / "yushe_2022_12_22_15_with_nudging_new_k_les", requested_times=(1790.,2390.,2990.,3600.), is_da=False),
    "S1_15_DA": dict(sp="S1_15", label="DA3", case_dir=ROOT_S1 / "yushe_2022_12_22_15_with_nudging_new_k_les_mod_test3_newtest19" / "yushe_2022_12_22_15_with_nudging_new_k_les_mod_test3_newtest9", requested_times=(2981.,3581.,4181.,4781.), is_da=True),
    "S1_15_IC": dict(sp="S1_15", label="DA3 + IC", case_dir=ROOT_S1 / "yushe_2022_12_22_15_with_nudging_new_k_les_mod_test3_newtest9_mod3", requested_times=(2981.,3581.,4181.,4781.), is_da=True),
    # Extra independent case from Section 3.2: Site 2 04:00–05:00 WRF-Nudge-CFD (mod_k_inflow)
    "S2_04_NoDA": dict(sp="S2_04", label="WRF-Nudge-CFD", case_dir=ROOT_S2 / "mile_2023_09_17_04_LES_k_new_method_suc_with_nudging_wrf", requested_times=(5300.,5900.,6500.,7100.), is_da=False),
    "S2_04_modk_inflow": dict(sp="S2_04", label="WRF-Nudge-CFD (mod_k_inflow)", case_dir=ROOT_S2 / "mile_2023_09_17_04_LES_k_new_method_suc_with_nudging_wrf_mod_k_inflow", requested_times=(5390.,5990.,6590.,7190.), is_da=False),
    "S2_20_NoDA": dict(sp="S2_20", label="NoDA", case_dir=ROOT_S2 / "mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf", requested_times=(5390.,5990.,6590.,7190.), is_da=False),
    "S2_20_DA": dict(sp="S2_20", label="DA3", case_dir=ROOT_S2 / "mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf_da_cfd", requested_times=(5390.,5990.,6590.,7190.), is_da=True),
    "S2_20_IC": dict(sp="S2_20", label="DA3 + IC", case_dir=ROOT_S2 / "mile_2023_09_17_20_LES_k_new_method_suc_with_nudging_wrf_da_cfd_bc_mod1", requested_times=(5390.,5990.,6590.,7190.), is_da=True),
}
# Paper 2 reproduction policy: exactly four output blocks per case.
for _case_key, _cfg in CASE_CFG.items():
    if len(_cfg["requested_times"]) != 4:
        raise ValueError("Expected exactly four CFD times for %s" % _case_key)

# Order matters only for log readability. Previously completed cases will still be skipped automatically.
RUN_CASES = [
    "S1_15_NoDA", "S1_15_DA", "S1_15_IC",
    "S2_04_NoDA", "S2_04_modk_inflow",
    "S2_20_NoDA", "S2_20_DA", "S2_20_IC",
]

PREFERRED_FIELDS = (
    "U", "UMean", "uuRTotal", "RMean", "k", "kMean", "SourceU",
)
DICT_NAME = "sampleDict_paper2_3_2_3case_cloud"
MANIFEST_NAME = "paper2_3_3_streamwise_sampling_manifest.txt"
COMPLETE_MARKER_NAME = ".paper2_3_2_3case_cloud_COMPLETE"
SURFACE_NAMES = (
    "obsWind_verticalPlane",
    "horizontal_LiDAR_040mAGL",
    "horizontal_LiDAR_101mAGL",  # Site 1 only; ignored for Site 2
    "horizontal_LiDAR_100mAGL",  # Site 2 only; ignored for Site 1
    "horizontal_LiDAR_143mAGL",  # Site 1 only; ignored for Site 2
    "horizontal_LiDAR_160mAGL",  # Site 2 only; ignored for Site 1
)
TIME_MATCH_TOL = 30.0

# Exact HPC OpenFOAM environment supplied by the user.
OPENFOAM_BASHRC = Path("/path/to/hpc_user/software/openfoam/2.3.1/OpenFOAM-2.3.1/etc/bashrc")
OPENFOAM_INTEL_MODULE = "intel/2017u5"
WRF_DEPS_LIB = "/path/to/site_software/wrf/deps-icc/lib"
FOAM_USER_LIBBIN_FIXED = "/path/to/hpc_user/software/GoldWindNUAA/lib/linux64IccDPOpt"
AUTO_RECONSTRUCT_DECOMPOSED = True


# =============================================================================
# 1. General helpers
# =============================================================================
def parse_args():
    p = argparse.ArgumentParser(description="Paper2 3.3 streamwise extraction V6")
    p.add_argument("--no-run", action="store_true", help="only write dictionaries/manifests")
    p.add_argument("--list-cases", action="store_true")
    return p.parse_args()


def resolve_case_dir(cfg):
    """Resolve current case path; never silently invent a different case."""
    direct = cfg.get("case_dir")
    if direct is not None:
        p = Path(direct)
        if p.exists():
            return p

    for p in cfg.get("case_dir_candidates", []):
        p = Path(p)
        if p.exists():
            print("  auto-resolved case path:", p)
            return p

    pattern = cfg.get("case_glob")
    if pattern:
        root = ROOT_S1 if str(cfg.get("sp", "")).startswith("S1") else ROOT_S2
        hits = sorted(p for p in root.glob(pattern) if p.is_dir())
        valid = [p for p in hits if (p / "system").exists() and (p / "constant").exists()]
        if len(valid) == 1:
            print("  auto-discovered case path:", valid[0])
            return valid[0]
        if len(valid) > 1:
            raise RuntimeError(
                "Multiple possible case directories found; choose the correct one:\n  "
                + "\n  ".join(str(x) for x in valid)
            )
        if hits:
            raise RuntimeError(
                "Name matches were found, but none look like complete OpenFOAM cases:\n  "
                + "\n  ".join(str(x) for x in hits)
            )

    wanted = direct if direct is not None else cfg.get("case_dir_candidates", ["<unset>"])[0]
    raise RuntimeError("Case directory does not exist: %s" % wanted)


def numeric_time_dirs(root):
    vals = []
    root = Path(root)
    if not root.exists():
        return vals
    for p in root.iterdir():
        if not p.is_dir():
            continue
        try:
            vals.append((float(p.name), p))
        except ValueError:
            pass
    return sorted(vals, key=lambda x: x[0])


def time_storage_root(case_dir):
    if numeric_time_dirs(case_dir):
        return case_dir, "reconstructed"
    p0 = case_dir / "processor0"
    if p0.exists() and numeric_time_dirs(p0):
        return p0, "decomposed"
    raise RuntimeError(
        "No numeric time directories under case root or processor0: %s" % case_dir
    )


def resolve_times(time_root, requested_times):
    available = numeric_time_dirs(time_root)
    if not available:
        raise RuntimeError("No numeric time directories under %s" % time_root)

    out = []
    used_actual = set()
    for req in requested_times:
        t, p = min(available, key=lambda pair: abs(pair[0] - req))
        diff = abs(t - req)
        if diff > TIME_MATCH_TOL:
            raise RuntimeError(
                "No time within %.1f s of requested %.3f under %s; nearest %.3f (diff %.1f s)"
                % (TIME_MATCH_TOL, req, time_root, t, diff)
            )
        if t in used_actual:
            raise RuntimeError("Two requested slots mapped to same actual time %.3f" % t)
        used_actual.add(t)
        out.append((float(req), float(t), p, float(diff)))
    return out


def fields_in_time_dir(time_dir):
    names = set()
    for p in Path(time_dir).iterdir():
        if p.is_dir():
            continue
        name = p.name[:-3] if p.name.endswith(".gz") else p.name
        names.add(name)
    return names


def common_fields(resolved):
    field_sets = [fields_in_time_dir(p) for _, _, p, _ in resolved]
    common = set.intersection(*field_sets)
    return [f for f in PREFERRED_FIELDS if f in common]


def read_text_maybe(path):
    try:
        return Path(path).read_text(errors="ignore")
    except Exception:
        return ""


def source_dimensions(time_dir):
    for name in ("SourceU", "SourceU.gz"):
        p = Path(time_dir) / name
        if p.exists():
            txt = read_text_maybe(p)
            m = re.search(r"dimensions\s+(\[[^;]+\])\s*;", txt)
            return m.group(1) if m else "present; dimensions not parsed"
    return "not present"


def discover_ground_z(case_dir, sp):
    candidates = [
        case_dir / "setUp",
        case_dir / "system" / "setUp",
        case_dir / "setUpPre",
    ]
    pattern_name = re.compile(r"probe(\d+)\s+RADIR(\d+(?:\.\d+)?)\s*;")
    for f in candidates:
        if not f.exists():
            continue
        raw = read_text_maybe(f)
        for m in pattern_name.finditer(raw):
            probe_no = m.group(1)
            agl = float(m.group(2))
            loc_pat = re.compile(
                r"probe%sLocation\s*\(\s*([-+0-9.Ee]+)\s+([-+0-9.Ee]+)\s+([-+0-9.Ee]+)\s*\)"
                % probe_no
            )
            lm = loc_pat.search(raw)
            if lm:
                return float(lm.group(3)) - agl, str(f)

    fb = sp.get("ground_z_fallback")
    if fb is not None:
        return float(fb), "configured fallback"
    raise RuntimeError("Could not determine LiDAR ground elevation for %s" % case_dir)


def meteorological_to_flow_to_unit(wd_deg):
    th = math.radians(float(wd_deg) % 360.0)
    return (-math.sin(th), -math.cos(th))


def plane_normal_from_flow(flow_to):
    ex, ey = flow_to
    return (-ey, ex)


def fmt_num(x):
    return ("%.8f" % float(x)).rstrip("0").rstrip(".")



def _path_numeric_values(path):
    vals = []
    for part in Path(path).parts:
        try:
            vals.append(float(part))
        except Exception:
            pass
    return vals


def _vtk_time_from_path(path):
    vals = _path_numeric_values(path)
    return vals[-1] if vals else None


def expected_surface_names(sp):
    names = ["obsWind_verticalPlane"]
    for h in sp["da_heights_agl"]:
        names.append("horizontal_LiDAR_%03dmAGL" % int(round(float(h))))
    return names


def existing_vtk_coverage(case_dir, resolved, sp):
    """Check whether this exact sampling request has already produced VTKs.

    This is intentionally based on VTK products, not on the manifest/sampleDict,
    because those files are written before `sample` runs and therefore do not
    prove successful extraction.
    """
    files = sorted(Path(case_dir).rglob("*.vtk"))
    if not files:
        return False, "no VTK files"

    surfaces = expected_surface_names(sp)
    missing = []
    for _, actual, _, _ in resolved:
        for surf in surfaces:
            hit = False
            for p in files:
                if surf.lower() not in str(p).lower():
                    continue
                t = _vtk_time_from_path(p)
                if t is not None and abs(float(t) - float(actual)) <= 1.0e-6:
                    hit = True
                    break
            if not hit:
                missing.append("%s@%s" % (surf, format(actual, ".15g")))
    if missing:
        return False, "missing " + ", ".join(missing[:8]) + (" ..." if len(missing) > 8 else "")
    return True, "all requested surfaces/times already have VTK output"


def completion_signature(case_key, resolved, sp):
    times = ",".join(format(actual, ".15g") for _, actual, _, _ in resolved)
    surfaces = ",".join(expected_surface_names(sp))
    return "case=%s\ntimes=%s\nsurfaces=%s\n" % (case_key, times, surfaces)


def completion_marker_matches(case_dir, case_key, resolved, sp):
    marker = Path(case_dir) / COMPLETE_MARKER_NAME
    if not marker.exists():
        return False
    try:
        return marker.read_text(errors="ignore") == completion_signature(case_key, resolved, sp)
    except Exception:
        return False


def mark_complete(case_dir, case_key, resolved, sp):
    marker = Path(case_dir) / COMPLETE_MARKER_NAME
    marker.write_text(completion_signature(case_key, resolved, sp))
    return marker


# =============================================================================
# 2. OpenFOAM environment / utilities
# =============================================================================
def foam_bashrc():
    if OPENFOAM_BASHRC.exists():
        return OPENFOAM_BASHRC
    raise RuntimeError("OpenFOAM bashrc not found: %s" % OPENFOAM_BASHRC)


def run_foam_utility(case_dir, utility, utility_args):
    """Run an OpenFOAM utility in the exact HPC environment supplied by the user.

    The simulation executable itself is NOT launched here.  We only use standard
    OpenFOAM utilities such as reconstructPar and sample.  setUpPre is sourced
    when present because the original cases use it to define case-specific
    environment variables / boundaryData links.
    """
    bashrc = foam_bashrc()
    args_txt = " ".join(shlex.quote(str(x)) for x in utility_args)

    shell_lines = [
        "set -e",
        "module load %s" % shlex.quote(OPENFOAM_INTEL_MODULE),
        "source %s" % shlex.quote(str(bashrc)),
        "export LD_LIBRARY_PATH=%s:${LD_LIBRARY_PATH:-}" % shlex.quote(WRF_DEPS_LIB),
        ". $WM_PROJECT_DIR/bin/tools/RunFunctions",
        "export FOAM_USER_LIBBIN=%s" % shlex.quote(FOAM_USER_LIBBIN_FIXED),
        "export LD_LIBRARY_PATH=%s:${LD_LIBRARY_PATH:-}" % shlex.quote(FOAM_USER_LIBBIN_FIXED),
        # Source the same case setup file used by the original solver runs, but
        # do not fail cases where it is absent because sampling reconstructed
        # fields does not necessarily require it.
        "if [ -f ./setUpPre ]; then source ./setUpPre; fi",
        "if [ -n \"${FOAM_APPBIN:-}\" ] && [ -x \"$FOAM_APPBIN/%s\" ]; then" % utility,
        "  EXE=\"$FOAM_APPBIN/%s\"" % utility,
        "elif command -v %s >/dev/null 2>&1; then" % utility,
        "  EXE=\"$(command -v %s)\"" % utility,
        "else",
        "  echo 'OpenFOAM utility not found after sourcing environment: %s' >&2" % utility,
        "  exit 127",
        "fi",
        "if [ ! -x \"$EXE\" ]; then echo \"OpenFOAM utility is not executable: $EXE\" >&2; ls -l \"$EXE\" || true; exit 126; fi",
        "echo OPENFOAM_EXE: $EXE",
        "\"$EXE\" %s" % args_txt,
    ]
    shell = "\n".join(shell_lines)
    print("RUN[OpenFOAM]:", utility, args_txt)
    subprocess.check_call(["bash", "-lc", shell], cwd=str(case_dir))


def reconstruct_selected_times(case_dir, resolved):
    """For decomposed-only cases, reconstruct only the four selected times."""
    for _, actual, _, _ in resolved:
        if any(abs(t - actual) < 1e-8 for t, _ in numeric_time_dirs(case_dir)):
            continue
        run_foam_utility(case_dir, "reconstructPar", ["-time", format(actual, ".15g")])

    root_vals = [t for t, _ in numeric_time_dirs(case_dir)]
    missing = [
        actual for _, actual, _, _ in resolved
        if not any(abs(t - actual) < 1e-8 for t in root_vals)
    ]
    if missing:
        raise RuntimeError("reconstructPar completed but root times remain missing: %s" % missing)


def run_sample(case_dir, dict_path, resolved):
    for _, actual, _, _ in resolved:
        run_foam_utility(
            case_dir,
            "sample",
            ["-dict", str(dict_path), "-time", format(actual, ".15g")],
        )


# =============================================================================
# 3. sampleDict
# =============================================================================
def build_sample_dict(sp, ground_z, fields):
    lidar_x, lidar_y = sp["lidar_xy"]
    normal = plane_normal_from_flow(meteorological_to_flow_to_unit(sp["obs_wd_deg"]))

    surfaces = [
        """    obsWind_verticalPlane
    {
        type cuttingPlane;
        planeType pointAndNormal;
        pointAndNormalDict
        {
            basePoint    (%s %s 0);
            normalVector (%s %s 0);
        }
        interpolate true;
    }"""
        % (fmt_num(lidar_x), fmt_num(lidar_y), fmt_num(normal[0]), fmt_num(normal[1]))
    ]

    for h in sp["da_heights_agl"]:
        z = ground_z + float(h)
        name = "horizontal_LiDAR_%03dmAGL" % int(round(h))
        surfaces.append(
            """    %s
    {
        type cuttingPlane;
        planeType pointAndNormal;
        pointAndNormalDict
        {
            basePoint    (%s %s %s);
            normalVector (0 0 1);
        }
        interpolate true;
    }"""
            % (name, fmt_num(lidar_x), fmt_num(lidar_y), fmt_num(z))
        )

    return """/*--------------------------------*- C++ -*----------------------------------*\\
| =========                 |                                                 |
| \\      /  F ield         | OpenFOAM                                        |
|  \\    /   O peration     | Paper 2 Section 3.3 streamwise sampling         |
|   \\  /    A nd           |                                                 |
|    \\/     M anipulation  |                                                 |
\\*---------------------------------------------------------------------------*/
FoamFile
{
    version     2.0;
    format      ascii;
    class       dictionary;
    object      sampleDict_paper2_3_2_3case_cloud;
}

surfaceFormat vtk;
interpolationScheme cellPoint;

fields
(
%s
);

surfaces
(
%s
);

// ************************************************************************* //
""" % ("\n".join("    %s" % f for f in fields), "\n\n".join(surfaces))


# =============================================================================
# 4. Case processing
# =============================================================================
def process_case(case_key, no_run=False):
    cfg = CASE_CFG[case_key]
    sp = SITE_PERIOD[cfg["sp"]]
    case_dir = resolve_case_dir(cfg)

    time_root, storage_mode = time_storage_root(case_dir)
    resolved = resolve_times(time_root, cfg["requested_times"])

    # Rerun protection: skip cases that have already been successfully sampled.
    # A manifest alone is NOT enough, because it is written before OpenFOAM sample.
    if completion_marker_matches(case_dir, case_key, resolved, sp):
        print("\nCASE:", case_key)
        print("  dir:", case_dir)
        print("  SKIP: completion marker matches the same times/surfaces.")
        return "skipped"
    covered, cover_note = existing_vtk_coverage(case_dir, resolved, sp)
    if covered:
        marker = mark_complete(case_dir, case_key, resolved, sp)
        print("\nCASE:", case_key)
        print("  dir:", case_dir)
        print("  SKIP:", cover_note)
        print("  wrote completion marker:", marker)
        return "skipped"

    fields = common_fields(resolved)

    if "UMean" not in fields:
        raise RuntimeError("UMean is not common to all selected times for %s" % case_key)
    if cfg["is_da"] and "SourceU" not in fields:
        print("WARNING: DA/IC case but SourceU is missing; SourceU plot will be marked unavailable.")

    ground_z, ground_source = discover_ground_z(case_dir, sp)

    system_dir = case_dir / "system"
    system_dir.mkdir(parents=True, exist_ok=True)
    dict_path = system_dir / DICT_NAME
    dict_path.write_text(build_sample_dict(sp, ground_z, fields))

    manifest = case_dir / MANIFEST_NAME
    lines = [
        "Paper 2 Section 3.3 streamwise sampling manifest V5",
        "case_key = %s" % case_key,
        "label = %s" % cfg["label"],
        "site = %s" % sp["site"],
        "period = %s" % sp["period"],
        "case_dir = %s" % case_dir,
        "time_storage_mode = %s" % storage_mode,
        "time_scan_root = %s" % time_root,
        "LiDAR_xy = %s" % (sp["lidar_xy"],),
        "LiDAR_ground_z = %.8f (%s)" % (ground_z, ground_source),
        "OBS_mean_WD_deg_FROM = %.8f" % sp["obs_wd_deg"],
        "DA_heights_AGL_m = %s" % (sp["da_heights_agl"],),
        "fields = %s" % ", ".join(fields),
        "is_da = %s" % cfg["is_da"],
        "",
        "requested -> resolved times:",
    ]
    for req, actual, p, diff in resolved:
        lines.append(
            "  requested=%.3f resolved=%.3f diff=%.3f path=%s SourceU_dimensions=%s"
            % (req, actual, diff, p, source_dimensions(p))
        )
    manifest.write_text("\n".join(lines) + "\n")

    print("\nCASE:", case_key)
    print("  dir:", case_dir)
    print("  period:", sp["period"], "OBS WD:", sp["obs_wd_deg"])
    print("  time storage:", storage_mode, "| scanned:", time_root)
    print("  fields:", fields)
    for req, actual, _, diff in resolved:
        print("  time %.1f -> %.1f (diff %.1f s)" % (req, actual, diff))
    print("  wrote:", dict_path)
    print("  wrote:", manifest)

    if no_run:
        return

    if storage_mode == "decomposed":
        if not AUTO_RECONSTRUCT_DECOMPOSED:
            raise RuntimeError("Decomposed-only case; automatic reconstruction disabled.")
        print("  decomposed-only case detected -> reconstructing ONLY selected four times")
        reconstruct_selected_times(case_dir, resolved)

    run_sample(case_dir, dict_path, resolved)

    # Only mark complete after every requested sample call returns successfully.
    covered, cover_note = existing_vtk_coverage(case_dir, resolved, sp)
    if not covered:
        raise RuntimeError("sample returned successfully but VTK completeness check failed: %s" % cover_note)
    marker = mark_complete(case_dir, case_key, resolved, sp)
    print("  COMPLETE:", marker)


def main():
    args = parse_args()

    if args.list_cases:
        for k in RUN_CASES:
            cfg = CASE_CFG[k]
            sp = SITE_PERIOD[cfg["sp"]]
            path_desc = cfg.get("case_dir", cfg.get("case_dir_candidates", ["AUTO"])[0])
            print("%-24s | %-6s | %-11s | %-28s | %s" %
                  (k, sp["site"], sp["period"], cfg["label"], path_desc))
        return

    print("=" * 106)
    print("Section 3.3 streamwise extraction V6 — RUN_CASES are hard-coded")
    print("Number of configured cases:", len(RUN_CASES))
    print("OpenFOAM utilities: auto-source HPC OpenFOAM-2.3.1 environment")
    print("Decomposed cases: auto-detect + reconstruct only selected times")
    print("no-run:", args.no_run)
    print("=" * 106)

    failures = []
    skipped = []
    for i, key in enumerate(RUN_CASES, 1):
        print("\n[%d/%d] %s" % (i, len(RUN_CASES), key))
        try:
            status = process_case(key, no_run=args.no_run)
            if status == "skipped":
                skipped.append(key)
        except Exception as exc:
            failures.append((key, str(exc)))
            print("ERROR %s: %s" % (key, exc))

    if skipped:
        print("\nSKIPPED ALREADY-COMPLETE CASES:")
        for key in skipped:
            print("  %s" % key)

    if failures:
        print("\nFAILED CASES:")
        for key, msg in failures:
            print("  %s: %s" % (key, msg))
        raise SystemExit(2)

    print("\nAll configured cases completed.")


if __name__ == "__main__":
    main()
