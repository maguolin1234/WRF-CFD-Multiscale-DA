# Run order, dependencies and environment

| Stage | Key scripts | External requirement / constraint |
|---|---|---|
| 1 WRF nudging | `wrf/observational_nudging/{01,02,03}_*.py` and helpers | legal observation access, WPS/WRF and WRFDA input formatting dependencies; third_party licenses |
| 2 WRF runs | `wrf/representative_runs/**/namelist.*` | WRF/WPS; these are **representative**, not the complete production matrix |
| 3 WRF to CFD | `coupling/WRFextraction_mod2/Makefile`, `wrftoof.F` | netCDF-Fortran, compiler, OpenFOAM boundary point descriptors |
| 4 inlet/boundary preprocessing | `coupling/MMC_processing/preRun_test_k.sh`, `data_rewrite_new_newtest_org_modbc.py` | Python 2 as written, site-dependent shell/HPC paths, random fluctuations, original observation-derived constants |
| 5 LES+DA | `openfoam/terrainSolver_mod2_new5/`, `Make/files`, `Make/options` | OpenFOAM 2.3.1, custom model `oneEqEddyABL`, `libGoldWindNUAA.so` and other site-native libraries, mesh, restart field, true observations |
| 6 VTK extraction | `analysis/vtk/01_extract_four_times.py` | 4 solver outputs per case, actual HPC sampleDict plus original time resolver |
| 7 VTK 40-minute mean/export | `analysis/vtk/02_plot_four_times.py` | extracted numerical VTK surfaces and time manifests |
| 8 local comparative cloud figures | `analysis/vtk/03_compare_clouds_local_four_times.py` | exported NPZ for the same four solver outputs |
| 9 profiles/statistics | `analysis/section_3_{1,2,3,4}/` | private authorized input, output CSV method registry; may **not** match VTK averaging window |

The checked files do not include complete private HPC meshes, 7050-second restart fields, boundary interpolator library build sources, etc. This is intentionally a curated code audit bundle and must not be misrepresented as a turnkey numerical reproduction.
