#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Rewrite sampled vector data by adding synthetic fluctuations consistent with target
TKE k, producing a timeVaryingFixedMapped-compatible file.

Small modification for WRF inlet correction:
- k is NOT modified.
- Synthetic fluctuation generation is kept the same as the original script.
- Only the mean inlet velocity components are corrected before adding fluctuations.
- Horizontal mean wind is corrected by wind-speed factor and wind-direction rotation.

Usage:
    ./data_rewrite_new_newtest_org_modbc.py <oldVectorFile> <kFile> <newFile> [seed]

The diagnostic values needed from the MATLAB 100 m 1h-profile diagnostic are written
in the CONFIG block below. Fill them there before running.
"""

from __future__ import print_function
import sys
import random
import math
import os

# =============================================================================
# CONFIG 1: synthetic fluctuation setting, unchanged from the original script
# =============================================================================
A_X, A_Y, A_Z = 1.0, 0.8, 0.5
SUM_A2 = A_X**2 + A_Y**2 + A_Z**2            # = 1.89
# For X ~ U(-1,1), Var[X] = 1/3  => choose F = sqrt(6 / SUM_A2)
F_CONST = math.sqrt(6.0 / SUM_A2)            # approximately 1.781

# =============================================================================
# CONFIG 2: mean WRF inlet correction from LiDAR 100 m diagnostic
# =============================================================================
# This is the small-change correction mode for the inlet mean wind.
# True  : correct mean U/V by wind speed + wind direction before adding fluctuations.
# False : use the original mean U/V/W directly.
APPLY_MEAN_WS_WD_CORRECTION = True

# The following four values should come from MATLAB 100 m, 1h-profile diagnostic.
# Model reference used here: LES/DDES, not LES/DDES shifted.
# This follows the user's request to use the unshifted 1h LES/DDES profile diagnostic.
#
# Required diagnostic values:
#   DIAG_OBS_WS_100M        = OBS wind speed at 100 m
#   DIAG_MODEL_WS_100M      = LES/DDES wind speed at 100 m
#   DIAG_OBS_WD_100M_DEG    = OBS wind direction at 100 m, meteorological degree
#   DIAG_MODEL_WD_100M_DEG  = LES/DDES wind direction at 100 m, meteorological degree
#
# The script will calculate:
#   WS_FACTOR    = DIAG_OBS_WS_100M / DIAG_MODEL_WS_100M
#   DELTA_WD_DEG = circular difference OBS_WD - MODEL_WD
#
# IMPORTANT:
# - These values should come from the same logic as the original 100 m k diagnostic:
#   1h profile, time 20-21 in the WRF code / same as the profile figures.
# - They should NOT come from RADIR*.csv instantaneous time series.
# - Do not use signed u/v/w ratios here. Wind direction is handled by rotation.

def _optional_float_env(name):
    """Read an authorized, case-specific diagnostic value from the environment."""
    value = os.environ.get(name, "").strip()
    return float(value) if value else None

DIAG_OBS_WS_100M = _optional_float_env("PAPER2_OBS_WS_100M")
DIAG_MODEL_WS_100M = _optional_float_env("PAPER2_MODEL_WS_100M")
DIAG_OBS_WD_100M_DEG = _optional_float_env("PAPER2_OBS_WD_100M_DEG")
DIAG_MODEL_WD_100M_DEG = _optional_float_env("PAPER2_MODEL_WD_100M_DEG")

# Optional direct override. Leave as None when using the four diagnostic values above.
# If these two are both numbers, they will be used directly and the DIAG_* values are ignored.
DIRECT_WS_FACTOR = _optional_float_env("PAPER2_DIRECT_WS_FACTOR")  # optional override
DIRECT_DELTA_WD_DEG = _optional_float_env("PAPER2_DIRECT_DELTA_WD_DEG")  # optional override

# Vertical mean velocity correction.
# For wind speed + wind direction correction, U/V are corrected by WS_FACTOR and DELTA_WD_DEG.
# W does not control horizontal wind direction. A conservative default is to keep W unchanged.
# Set W_MEAN_FACTOR = 'same_as_ws' if you want W mean to be scaled by WS_FACTOR.
W_MEAN_FACTOR = 'same_as_ws'     # scale W by the same factor as horizontal WS; set to 1.0 to keep W unchanged

# Supply case-specific diagnostic values privately via environment variables.
# No observation-derived values are distributed in this repository.
# =============================================================================


def _read_int_first_nonempty(fid):
    """Read first non-empty line and parse int."""
    line = '\n'
    while line == '\n':
        line = fid.readline()
        if line == '':
            raise ValueError("Unexpected EOF when reading count line.")
    return int(line.strip())


def _maybe_skip_open_paren(fid):
    """If the next non-empty line is '(' then consume it."""
    pos = fid.tell()
    line = '\n'
    while line == '\n':
        line = fid.readline()
        if line == '':
            return
    s = line.strip()
    if s != '(':
        fid.seek(pos)


def _read_vectors_file(path):
    """
    Read OpenFOAM-style vectors:
        N
        (
        (x y z)
        ...
        )
    Return list of [Ux, Uy, Uz].
    """
    vecs = []
    with open(path, 'r') as f:
        n = _read_int_first_nonempty(f)
        _maybe_skip_open_paren(f)
        for i in range(n):
            line = f.readline()
            if line == '':
                raise ValueError("Unexpected EOF while reading vectors at i=%d" % i)
            s = line.strip()
            if s.startswith('('):
                s = s.lstrip('(')
            if s.endswith(')'):
                s = s.rstrip(')')
            parts = s.split()
            if len(parts) < 3:
                raise ValueError("Bad vector line at i=%d: %r" % (i, line))
            ux, uy, uz = float(parts[0]), float(parts[1]), float(parts[2])
            vecs.append([ux, uy, uz])
    return vecs


def _read_scalars_file(path):
    """
    Read OpenFOAM-style scalars:
        N
        (
        s1
        s2
        ...
        )
    Return list of floats, length N.
    """
    vals = []
    with open(path, 'r') as f:
        n = _read_int_first_nonempty(f)
        _maybe_skip_open_paren(f)
        for i in range(n):
            line = f.readline()
            if line == '':
                raise ValueError("Unexpected EOF while reading scalars at i=%d" % i)
            s = line.strip()
            if s.startswith('(') and s.endswith(')'):
                s = s[1:-1].strip()
            if not s:
                raise ValueError("Empty scalar line at i=%d" % i)
            vals.append(float(s))
    return vals


def _write_vectorAverageField(path, vectors, average="(0 0 0)"):
    """Write vectorAverageField file compatible with OpenFOAM timeVaryingFixedMapped."""
    n = len(vectors)
    with open(path, 'w') as fid:
        fid.write('/*--------------------------------*- C++ -*----------------------------------*\\\n')
        fid.write('| =========                 |                                                 |\n')
        fid.write('| \\\\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox           |\n')
        fid.write('|  \\\\    /   O peration     | Version:  1.6                                   |\n')
        fid.write('|   \\\\  /    A nd           | Web:      http://www.OpenFOAM.org               |\n')
        fid.write('|    \\\\/     M anipulation  |                                                 |\n')
        fid.write('\\*---------------------------------------------------------------------------*/\n')
        fid.write('FoamFile\n')
        fid.write('{\n')
        fid.write('    version     2.0;\n')
        fid.write('    format      ascii;\n')
        fid.write('    class       vectorAverageField;\n')
        fid.write('    object      values;\n')
        fid.write('}\n')
        fid.write('// * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * * //\n\n')
        fid.write('// Average\n')
        fid.write(str(average))
        fid.write('\n\n\n')
        fid.write(str(n) + '\n')
        fid.write('(\n')
        for i in range(n):
            ux, uy, uz = vectors[i]
            fid.write('({0} {1} {2})\n'.format(repr(ux), repr(uy), repr(uz)))
        fid.write(')\n')


def _circ_diff_deg(target_deg, model_deg):
    """Circular angle difference target - model in degrees, range [-180, 180)."""
    return (target_deg - model_deg + 180.0) % 360.0 - 180.0


def _met_wd_from_uv(ux, uy):
    """
    Meteorological wind direction, same convention as the MATLAB script:
        WD = mod(270 - atan2(v,u)*180/pi, 360)
    """
    return (270.0 - math.degrees(math.atan2(uy, ux))) % 360.0


def _uv_from_met_ws_wd(ws, wd_deg):
    """
    Build u/v from horizontal wind speed and meteorological wind direction.
    This is the inverse of WD = mod(270 - atan2(v,u)*180/pi, 360).
    """
    wd_rad = math.radians(wd_deg)
    ux = -ws * math.sin(wd_rad)
    uy = -ws * math.cos(wd_rad)
    return ux, uy


def _get_correction_factors():
    """Return ws_factor, delta_wd_deg, w_factor."""
    if not APPLY_MEAN_WS_WD_CORRECTION:
        return 1.0, 0.0, 1.0

    if DIRECT_WS_FACTOR is not None and DIRECT_DELTA_WD_DEG is not None:
        ws_factor = float(DIRECT_WS_FACTOR)
        delta_wd_deg = float(DIRECT_DELTA_WD_DEG)
    else:
        needed = [
            DIAG_OBS_WS_100M,
            DIAG_MODEL_WS_100M,
            DIAG_OBS_WD_100M_DEG,
            DIAG_MODEL_WD_100M_DEG,
        ]
        if any(v is None for v in needed):
            raise ValueError(
                "Mean WS/WD correction is enabled, but diagnostic values are not filled.\n"
                "Set PAPER2_OBS_WS_100M and PAPER2_MODEL_WS_100M,\n"
                "PAPER2_OBS_WD_100M_DEG and PAPER2_MODEL_WD_100M_DEG in your environment,\n"
                "or set PAPER2_DIRECT_WS_FACTOR and PAPER2_DIRECT_DELTA_WD_DEG."
            )
        if float(DIAG_MODEL_WS_100M) == 0.0:
            raise ValueError("DIAG_MODEL_WS_100M is zero; cannot calculate WS_FACTOR.")
        ws_factor = float(DIAG_OBS_WS_100M) / float(DIAG_MODEL_WS_100M)
        delta_wd_deg = _circ_diff_deg(float(DIAG_OBS_WD_100M_DEG), float(DIAG_MODEL_WD_100M_DEG))

    if isinstance(W_MEAN_FACTOR, str):
        if W_MEAN_FACTOR.lower() == 'same_as_ws':
            w_factor = ws_factor
        else:
            raise ValueError("W_MEAN_FACTOR must be a number or 'same_as_ws'.")
    else:
        w_factor = float(W_MEAN_FACTOR)

    return ws_factor, delta_wd_deg, w_factor


def _correct_mean_velocity(ux0, uy0, uz0, ws_factor, delta_wd_deg, w_factor):
    """
    Correct mean inlet velocity:
    1) convert old U/V to horizontal WS and meteorological WD;
    2) scale WS;
    3) rotate WD by delta_wd_deg;
    4) rebuild U/V;
    5) scale W separately.
    """
    ws_old = math.sqrt(ux0 * ux0 + uy0 * uy0)

    if ws_old > 0.0:
        wd_old = _met_wd_from_uv(ux0, uy0)
        ws_new = ws_factor * ws_old
        wd_new = (wd_old + delta_wd_deg) % 360.0
        ux_new, uy_new = _uv_from_met_ws_wd(ws_new, wd_new)
    else:
        ux_new, uy_new = 0.0, 0.0

    uz_new = w_factor * uz0
    return ux_new, uy_new, uz_new


def _mean(vals):
    return sum(vals) / float(len(vals)) if vals else float('nan')


def main(argv):
    if len(argv) < 4:
        print('Usage:  ./data_rewrite_new_newtest_org_modbc.py <oldVectorFile> <kFile> <newFile> [seed]')
        sys.exit(1)

    old_vec_file = argv[1]
    k_file       = argv[2]
    new_file     = argv[3]

    if len(argv) >= 5:
        try:
            seed = int(argv[4])
        except Exception:
            seed = None
        if seed is not None:
            random.seed(seed)

    print('sys = ', argv)

    # Read inputs
    base_vecs = _read_vectors_file(old_vec_file)     # [[Ux,Uy,Uz], ...]
    k_vals    = _read_scalars_file(k_file)           # [k1, k2, ...]

    n_vec = len(base_vecs)
    n_k   = len(k_vals)
    if n_vec != n_k:
        raise ValueError("Vector count ({}) and k count ({}) mismatch.".format(n_vec, n_k))

    ws_factor, delta_wd_deg, w_factor = _get_correction_factors()

    # Build fluctuated vectors with the original k-based fluctuation logic.
    # Only the mean velocity is corrected before adding fluctuations.
    out_vecs = []
    mean_vecs = []
    for i in range(n_vec):
        Ux0, Uy0, Uz0 = base_vecs[i]
        k = k_vals[i]

        # Correct the WRF inlet mean velocity first.
        Ux_mean, Uy_mean, Uz_mean = _correct_mean_velocity(Ux0, Uy0, Uz0, ws_factor, delta_wd_deg, w_factor)
        mean_vecs.append([Ux_mean, Uy_mean, Uz_mean])

        # Legacy behavior: if k < 0, use abs(k). k itself is not corrected.
        if k < 0.0:
            k = -k

        # Common scale = F * sqrt(k), with F ensuring sum var = 2k for U(-1,1).
        scale = F_CONST * math.sqrt(k)

        # Independent uniforms per component, same as the original script.
        rx = random.uniform(-1.0, 1.0)
        ry = random.uniform(-1.0, 1.0)
        rz = random.uniform(-1.0, 1.0)

        u_prime = A_X * scale * rx
        v_prime = A_Y * scale * ry
        w_prime = A_Z * scale * rz

        out_vecs.append([Ux_mean + u_prime, Uy_mean + v_prime, Uz_mean + w_prime])

    # Write output
    _write_vectorAverageField(new_file, out_vecs, average="(0 0 0)")

    # Console summary
    old_ws_mean = _mean([math.sqrt(v[0] * v[0] + v[1] * v[1]) for v in base_vecs])
    new_ws_mean = _mean([math.sqrt(v[0] * v[0] + v[1] * v[1]) for v in mean_vecs])

    print('')
    print('Number of data entries (original) = ', n_vec)
    print('Number of data entries (new)      = ', len(out_vecs))
    print('')
    print('Mean inlet correction summary:')
    print('  APPLY_MEAN_WS_WD_CORRECTION = ', APPLY_MEAN_WS_WD_CORRECTION)
    print('  WS_FACTOR                   = ', ws_factor)
    print('  DELTA_WD_DEG                = ', delta_wd_deg)
    print('  W_MEAN_FACTOR used          = ', w_factor)
    print('  Mean horizontal WS before   = ', old_ws_mean)
    print('  Mean horizontal WS after    = ', new_ws_mean)
    print('')
    print('k is not modified; it is only used to generate synthetic fluctuations.')
    print('Done ->', new_file)


if __name__ == "__main__":
    main(sys.argv)
