# Changes relative to the internal review archive

All numerical solvers, objective functions and case-specific 40-minute mappings are preserved.
Paths, packaging, and only confidential runtime inputs were changed.

| File or scope | Public transformation |
|---|---|
| `README.md` | Internal README replaced with complete public README |
| `analysis/matlab_reference/validated_readers/Yushe_TI_TKE_OBS_CFD_consistent_noIsotropy.m` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `analysis/section_3_1/paper2_3_1_v9_4_windows_longpath_fixed.py` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `analysis/section_3_1/paper2_3_1_v9_6_3_SELECTED_TKE_MODK_SCI_3x3_KEEP_SITE1_COMPACT_WS_WD.py` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `analysis/section_3_2/paper2_3_2_single_multi_level_cfd_nudging_v40_TKE_PLUS_COMPACT_WS_WD_METRICS_2x3.py` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `analysis/section_3_3/paper2_3_3_COMPARE_LOCAL_3FIGS_SCI_V3_BIGGER_FONTS_COMPASS.py` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `analysis/section_3_3/paper2_3_3_inflow_bias_CFD_response_FIRST_LAYER_v2_STRICT_LATEST.py` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `analysis/section_3_3/paper2_3_3_streamwise_extract_v6_5CASES.py` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `analysis/section_3_3/paper2_3_3_streamwise_plot_v6_EXPORT_LOCAL_COMPARE.py` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `analysis/section_3_4/paper2_3_4_inlet_correction_FINAL.py` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `analysis/terrain/paper2_terrain_profile_site1_site2_ALL4groups_1x2_SCI_STANDALONE.py` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `analysis/vtk/01_extract_four_times.py` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `analysis/vtk/02_plot_four_times.py` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `analysis/vtk/03_compare_clouds_local_four_times.py` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `coupling/MMC_processing/data_rewrite_new_newtest_org_modbc.py` | Only: externalize 4 observation-derived inputs and optional 2 overrides; preserve WS/WD/W and TKE logic |
| `coupling/MMC_processing/data_rewrite_new_newtest_org_modbc2.py` | Historical experimental branch excluded from public canonical mod1 pipeline |
| `coupling/MMC_processing/data_rewrite_new_newtest_org_modbc3.py` | Historical experimental branch excluded from public canonical mod1 pipeline |
| `coupling/MMC_processing/preRun_test_k.sh` | Machine-specific and/or destructive production runner; user must configure locally |
| `coupling/MMC_processing/wrfPreprocess.py` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `coupling/WRFextraction_mod2/Makefile` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `docs/SOURCE_SHA256_MANIFEST.csv` | Internal absolute original source inventory: replace with public SHA256 manifest |
| `docs/patches` | Internal patches often quote non-public original paths: replace with public transformation log |
| `docs/publication-checklist.md` | Internal checklist replaced with release limitations |
| `docs/说明_中文.md` | Internal review note replaced with GitHub documentation |
| `openfoam/case_template/run_test1.sh` | Machine-specific and/or destructive production runner; user must configure locally |
| `openfoam/case_template/run_test2.sh` | Machine-specific and/or destructive production runner; user must configure locally |
| `openfoam/case_template/setUp` | Machine-specific and/or destructive production runner; user must configure locally |
| `openfoam/case_template/setUpPre.original` | Machine-specific and/or destructive production runner; user must configure locally |
| `openfoam/case_template/system/changeDictionaryDict.TVMIO.bdCoupled.Wmostly4` | Case-specific site geometry/sampling/solver-run metadata: not suitable as generic public template |
| `openfoam/case_template/system/controlDict` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `openfoam/case_template/system/controlDict.endTime1` | Case-specific site geometry/sampling/solver-run metadata: not suitable as generic public template |
| `openfoam/case_template/system/controlDict.endTime2` | Case-specific site geometry/sampling/solver-run metadata: not suitable as generic public template |
| `openfoam/case_template/system/controlDict.endTime3` | Case-specific site geometry/sampling/solver-run metadata: not suitable as generic public template |
| `openfoam/case_template/system/sampleDict` | Case-specific site geometry/sampling/solver-run metadata: not suitable as generic public template |
| `openfoam/case_template/system/sampleDict_paper2_3_2_3case_cloud` | Case-specific site geometry/sampling/solver-run metadata: not suitable as generic public template |
| `openfoam/case_template/system/sampling` | Case-specific site geometry/sampling/solver-run metadata: not suitable as generic public template |
| `openfoam/case_template/system/snappyHexMeshDict` | Case-specific site geometry/sampling/solver-run metadata: not suitable as generic public template |
| `openfoam/case_template/system/topoSetDict.disk.0D` | Case-specific site geometry/sampling/solver-run metadata: not suitable as generic public template |
| `wrf/observational_nudging/third_party` | Not shipped pending individual redistribution-rights assessment; install separately |
| `wrf/representative_runs/site1_representative_refined_da/namelist.wps` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `wrf/representative_runs/site2_representative_baseline_da/namelist.wps` | Redacted machine-specific absolute path/user root (no arithmetic changes) |
| `wrf/representative_runs/site2_representative_refined_da/namelist.wps` | Redacted machine-specific absolute path/user root (no arithmetic changes) |

Additional analysis substitutions (privacy only):

- `analysis/metrics/paper2_COMBINED_3x3_WS_WD_TKE_METRICS.py`: redacted exact coordinates, measured WD constants and/or nested machine paths; no numerical algorithm changes.
- `analysis/section_3_3/paper2_3_3_COMBINED_3CASES_STANDALONE_FINAL_600DPI.py`: redacted exact coordinates, measured WD constants and/or nested machine paths; no numerical algorithm changes.
