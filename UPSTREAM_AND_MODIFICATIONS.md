# Upstream attribution and changes made for this research

This repository **does not claim the NREL MMC / SOWFA / OpenFOAM coupling infrastructure as entirely original work**. It contains research modifications and extensions to historical third-party tools. Source-level provenance is stated conservatively: these items were identified from local source and published upstream material, but this is **not yet a complete line-by-line upstream Git diff**.

| Component in this repository | Foundation / attribution | Research changes identifiable in the supplied files | Source file |
|---|---|---|---|
| WRF to OpenFOAM | NREL SOWFA `WRFextraction/wrftoof.F`; upstream `README` credits J. Michalakes (2009), M. Churchfield (2014), E. Quon (2017), R. Thedin (2021) | The uploaded fork handles `TKE_PBL`, interpolates turbulence kinetic energy, writes `knew`, and uses a separate absolute-style time conversion function. Upstream comparison confirms the original lacks `knew` and `TKE_PBL` fields. | `coupling/WRFextraction_mod2/wrftoof.F` |
| WRF-boundary geometry | `inflowPrepMMC.py` header: Matt Churchfield, NREL, 25 Aug 2017 | Local site/rotation/coupling orchestration and `wrfPreprocess.py` integration. Do **not** assign all lines of `inflowPrepMMC.py` to this study without a verified upstream diff. | `coupling/MMC_processing/inflowPrepMMC.py`, `wrfPreprocess.py` |
| Turbulent inlet generation | OpenFOAM sampled-patch boundary rewriting process and MMC preprocessing tools | New methods of adding random velocity fluctuations based on a specified TKE field, and a further measured TKE profile interpolation/aloft trend extrapolation branch | `coupling/MMC_processing/data_rewrite_new_newtest_org.py`, `data_rewrite_new_newtest_mod_tke.py` |
| Corrected mean inflow (Site 2 final `mod1`) | Preceding TKE-aware boundary conversion branch | Correct mean horizontal wind speed and meteorological wind direction; optionally scale vertical mean velocity, then retain same TKE-based fluctuation algorithm. The restricted diagnostic input values are user-supplied at run time in this release. | `coupling/MMC_processing/data_rewrite_new_newtest_org_modbc.py` |
| Terrain CFD/LES solver and nudging | OpenFOAM/SOWFA atmospheric LES methods and standard OpenFOAM solver framework, under their respective source notices | Wind measurement target time interpolation; height-targeted, horizontally and vertically tapered nudging weights; local velocity/momentum adjustment in `terrainSolver_mod2_new5`; retained research-specific turbulence and terrain models | `openfoam/terrainSolver_mod2_new5/`, especially `readABLProperties.H`, `createSourceTerms.H`, `correctSourceTerms.H` |
| Wind evaluation / visualization | Original numerical analysis by study contributors, with scientific software dependencies noted in documentation | 3.1–3.4 analyses; 8-case VTK four-block 40 min averaging, wind speed/direction/TKE plots, sitewise comparisons | `analysis/` |

## Links / original rights

- SOWFA repository: https://github.com/NatLabRockies/SOWFA
- SOWFA historical project documentation: https://github.com/NatLabRockies/SOWFA/blob/master/README.SOWFA
- Upstream WRFTOOF: https://github.com/NatLabRockies/SOWFA/blob/master/tools/WRFextraction/wrftoof.F
- NREL / A2e MMC project documentation: https://mmc.readthedocs.io/en/latest/
- OpenFOAM: https://openfoam.org/

The original OpenFOAM- and SOWFA-derived source files retain their existing GPL copyright/license headers. The accompanying `COPYING` contains GPL v3 terms. See `docs/LICENSING_AND_CREDITS.md` for scope and unverified dependencies. Authors must verify any other redistribution permissions before publication.
