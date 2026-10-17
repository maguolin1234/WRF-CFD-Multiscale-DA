# WRF–CFD/LES coupling and multiscale data assimilation over complex terrain

**Research source code accompanying Paper 2:** *Improving WRF–CFD Wind Simulation over Complex Terrain Through a Multiscale Data Assimilation Framework* (working manuscript title; replace with accepted title when available).

This repository organizes the study's WRF observational nudging, WRF–CFD inflow generation, modified NREL MMC/SOWFA-oriented coupling tools, terrain-resolving CFD/LES solver, mean-inflow correction and analysis/visualization scripts. It is a **research source-code release candidate**, not a fully validated, turnkey simulation or a substitute for access-controlled field data.

## What is original / what is built on NREL work?

**NREL's MMC/SOWFA and the OpenFOAM infrastructure form part of the upstream foundation.** The research implemented additional WRF-to-LES turbulence processing (`TKE_PBL` → `knew`), TKE-driven inlet fluctuations and an alternative measured-TKE vertical treatment, the final Site 2 wind-speed/wind-direction **mod1** inflow correction, observational nudging within the CFD momentum equations, and case-specific 40-minute CFD visualization/evaluation workflows. These components are **not a claim that all MMC source was authored by this study**. See [detailed upstream credits and extensions](docs/UPSTREAM_AND_MODIFICATIONS.md). Existing original author and GPL headers have been retained. NREL and other contributors are attributed in the upstream README and relevant source files.

## Repository map

```text
wrf/
  observational_nudging/   WRF observation input preparation (external converter not bundled)
  representative_runs/     Representative WRF/WPS case settings (not the raw forcing)
coupling/
  WRFextraction_mod2/    WRF to OpenFOAM converter, including TKE_PBL/knew extensions
  MMC_processing/       Modified MMC boundary preparation and final mod1 inlet correction
openfoam/
  terrainSolver_mod2_new5/ Modified terrain CFD/LES solver, Make files and source headers
  commonAlgorithms/      OpenFOAM-related custom helpers
  case_template/         Limited nonconfidential starting template (NOT ready to run)
analysis/
  section_3_1/...section_3_4/ Study results / comparisons, site cases, TKE
  vtk/                   Four-output CFD cloud extraction, rendering and comparison
  matlab_reference/      Historical MATLAB processing kept separate from Python workflow
config/                   Case-to-output registry, example paths and inlet inputs
scripts/                  Minimal check commands
tests/                    40-minute static case tests and synthetic mod1 checks
docs/                     Method/data/credit/source and release limitations
```

## Case selection and 40-minute handling

The **CFD VTK cloud plots** use an average of exactly **four 10-minute CFD output blocks**, i.e. **40 min block support**, for each of the eight cases. Time directories are case-specific output indices (not interchangeable clock times). See [eight-case registry](config/forty_min_case_registry.csv) and [40-minute conventions](docs/40min-policy.md). The 3.3 streamwise four-block analyses are cross-checked.

**Important:** Some additional observation–WRF/CFD statistical comparisons in Sections 3.1, 3.2 or 3.4 use 60-minute windows or specific snapshots; those were NOT changed because that would alter the original science and manuscript statistics. Do not describe them as 40-minute CFD block means without recalculation.

## Software and execution requirements

- The historical CFD setup targets **OpenFOAM 2.3.1** plus nonstandard SOWFA/custom SGS and boundary libraries (historically `libGoldWindNUAA.so`; **not bundled**). `wmake`, an appropriate C++ toolchain and your model libraries are needed.
- `coupling/WRFextraction_mod2` needs a Fortran compiler and NetCDF Fortran installation. Read its upstream README and source headers; the `wrftoof` tool was extended in this study.
- WRF and WPS installed for the observational nudging chain; original site forcing, LiDAR time series and WRF executable/model inputs are not included. Some legacy preprocessors require Python 2; most visualization scripts use Python 3 with NumPy/Pandas/Matplotlib and optional VTK/PyVista and scientific libraries.
- Install per-script Python requirements in your own environment; this archive has not been installed/run on the originating HPC, and paths remain **editable placeholders**. The production simulation is **not runnable directly** without authorized inputs and model components.

## Getting started

### 1. Inspect the source and run code-only checks

```bash
python3 -m unittest discover -s tests -v
python3 scripts/check_public_release.py
```

### 2. Set up paths and private data

Copy `config/paths.example.env` and `config/inlet_mod1.env.example` to untracked local configuration, supply your own authorized data and environment, and update the paths required by each legacy script. Both `*.env` and WRF/CFD raw outputs are ignored by `.gitignore`. Plotting that refers to the original LiDAR map locations or on-site mean directions also requires `PAPER2_S1_LIDAR_X`, `PAPER2_S1_LIDAR_Y`, `PAPER2_S2_LIDAR_X`, `PAPER2_S2_LIDAR_Y`, `PAPER2_S1_15_OBS_WD_DEG`, `PAPER2_S2_04_OBS_WD_DEG`, and `PAPER2_S2_20_OBS_WD_DEG` from your separately authorized local inputs; no true measurement site coordinates or corresponding measured directions are published.

`data_rewrite_new_newtest_org_modbc.py` accepts either four site-specific 100 m diagnosis variables via `PAPER2_OBS_WS_100M`, `PAPER2_MODEL_WS_100M`, `PAPER2_OBS_WD_100M_DEG`, `PAPER2_MODEL_WD_100M_DEG` or **both** direct correction values `PAPER2_DIRECT_WS_FACTOR`, `PAPER2_DIRECT_DELTA_WD_DEG`. Real numerical diagnostics are deliberately absent. The wind-speed scaling, wind-direction rotation, mean vertical velocity scaling and synthetic TKE fluctuations are unchanged. See [inlet module instructions](coupling/MMC_processing/README.md).

### 3. Build, run, and analyze (with your authorized data)

1. Build/prepare WRF observation nudging inputs using `wrf/observational_nudging`; use representative WPS/WRF namelists as **examples**, not proofs of every production case.
2. Build `wrftoof` with NetCDF Fortran; use MMC boundary tools to produce site-specific OpenFOAM inlet files. The original machine-specific/destructive HPC orchestration is deliberately not included.
3. With OpenFOAM 2.3.1 and required custom libraries installed, build `openfoam/terrainSolver_mod2_new5` with `wmake`. A complete mesh, `ABLProperties`, boundary data and restart state must be provided privately.
4. Execute `analysis/vtk/01_extract_four_times.py` → `02_plot_four_times.py` → `03_compare_clouds_local_four_times.py` for case-specific four-block CFD mean figures.
5. Run `analysis/section_3_1` through `section_3_4` analyses using their corresponding authorized input data and clearly described statistical windows.

See [data availability & limitations](docs/DATA_AND_REPRODUCIBILITY.md) and [release verification status](docs/RELEASE_READINESS.md).

## Attribution and licensing

Research extensions were developed by the study authors **on top of** NREL MMC/SOWFA and OpenFOAM software; this work must not be presented as wholly independent of those foundations. NREL SOWFA: https://github.com/NatLabRockies/SOWFA. NREL/A2e MMC: https://mmc.readthedocs.io/en/latest/. A full [component attribution table](docs/UPSTREAM_AND_MODIFICATIONS.md) and [rights clarification](docs/LICENSING_AND_CREDITS.md) are included. OpenFOAM and GPL-covered SOWFA derivative files remain subject to their existing GPL notices; the included `COPYING` provides GPL v3 text. Third-party files of unverified permission have been excluded where identified, and license clearance for other contributions remains a required author check.

## What is not provided

No restricted LiDAR or in situ time series, confidential observational correction coefficients, original observation-driven `ABLProperties`, real boundary mapping data, exact mesh/restart states, precompiled solver, or full raw WRF/CFD outputs are supplied. Numerical agreement with the paper has **not yet been revalidated** on the original HPC.

If you use or extend the work, cite the accepted Paper 2 publication when its full metadata is available, and separately credit NREL/SOWFA/OpenFOAM for the upstream software and scientific foundation.
