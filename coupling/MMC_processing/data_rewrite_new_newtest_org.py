#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Rewrite sampled vector data by adding synthetic fluctuations consistent with target
turbulent kinetic energy (k), producing a timeVaryingFixedMapped-compatible file.

Usage:
    ./data_rewrite.py <oldVectorFile> <kFile> <newFile> [seed]

Inputs
------
oldVectorFile : OpenFOAM 'sample' output for velocity, format like:
    <N>
    (
    (Ux Uy Uz)
    ...
    )
kFile : lines:
    <N>
    (
    k1
    k2
    ...
    )
newFile : output path (vectorAverageField)

Notes
-----
- Fluctuation per point: u' = a_i * F * sqrt(k) * X_i, with X_i ~ U(-1,1) independent,
  a = [1.0, 0.8, 0.5], F = sqrt(6 / sum(a_i^2)) so that
  E[u'^2+v'^2+w'^2] = 2 k (since Var[X]=1/3 for U(-1,1)).
- If k < 0, take k = abs(k) to be consistent with the legacy script behavior.
"""

from __future__ import print_function
import sys
import random
import math

# ---------------- Config ----------------
A_X, A_Y, A_Z = 1.0, 0.8, 0.5
SUM_A2 = A_X**2 + A_Y**2 + A_Z**2            # = 1.89
# For X ~ U(-1,1), Var[X] = 1/3  => choose F = sqrt(6 / SUM_A2)
F_CONST = math.sqrt(6.0 / SUM_A2)            # ≈ 1.781
# ----------------------------------------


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
            # EOF: nothing to skip
            return
    s = line.strip()
    if s != '(':
        # not an opening parenthesis; rewind to allow the caller to read it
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
            # allow both "(a b c)" and "a b c"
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
    Return list of floats (length N).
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
            # allow "val" or "(val)"
            if s.startswith('(') and s.endswith(')'):
                s = s[1:-1].strip()
            if not s:
                raise ValueError("Empty scalar line at i=%d" % i)
            vals.append(float(s))
    return vals


def _write_vectorAverageField(path, vectors, average="(0 0 0)"):
    """
    Write vectorAverageField file compatible with OpenFOAM timeVaryingFixedMapped.
    """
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


def main(argv):
    if len(argv) < 4:
        print('Usage:  ./data_rewrite.py <oldVectorFile> <kFile> <newFile> [seed]')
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

    # Build fluctuated vectors with strict energy match and anisotropy ratios
    out_vecs = []
    for i in range(n_vec):
        Ux0, Uy0, Uz0 = base_vecs[i]
        k = k_vals[i]

        # Legacy behavior: if k < 0, use abs(k)
        if k < 0.0:
            k = -k

        # common scale = F * sqrt(k), with F ensuring sum var = 2k (for U(-1,1))
        scale = F_CONST * math.sqrt(k)

        # independent uniforms per component (avoid perfect correlation)
        rx = random.uniform(-1.0, 1.0)
        ry = random.uniform(-1.0, 1.0)
        rz = random.uniform(-1.0, 1.0)

        u_prime = A_X * scale * rx
        v_prime = A_Y * scale * ry
        w_prime = A_Z * scale * rz

        out_vecs.append([Ux0 + u_prime, Uy0 + v_prime, Uz0 + w_prime])

    # Write output
    _write_vectorAverageField(new_file, out_vecs, average="(0 0 0)")

    # Console summary
    print('')
    print('Number of data entries (original) = ', n_vec)
    print('Number of data entries (new)      = ', len(out_vecs))
    print('Done ->', new_file)


if __name__ == "__main__":
    main(sys.argv)
