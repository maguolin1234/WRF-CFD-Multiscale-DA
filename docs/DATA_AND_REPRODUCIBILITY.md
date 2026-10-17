# Data policy and reproducibility

**Not distributed:** proprietary LiDAR or site measurement time series, original 90-record `ABLProperties`, observation-derived `*_bc.dat` files, `wrfout`/ERA/CFD binary runs and restart fields, meshes/precise site-sampling coordinates, observation-calibrated `mod1` numeric diagnostics, large derived plots/metrics containing underlying proprietary series.

**The user must supply:** authorized WRF/WPS input forcing and geography, an appropriate LiDAR-derived observational nudging input subject to its use agreement, complete mesh and production model input state, the required OpenFOAM 2.3.1/SOWFA-style dependencies, actual Site 1 and Site 2 CFD outputs, and optional original reference figures for numerical regression.

The public paths are illustrative; raw code still contains site-specific file-layout assumptions. Search for `PAPER2_DATA` / `/path/to/hpc_user` and configure for your machine. DO NOT run historical shell scripts from the internal archive: they contained recursive delete/copy operations in fixed working directories. The release candidate excludes those scripts.

**Mod1 correction parameters:** export `PAPER2_OBS_WS_100M`, `PAPER2_MODEL_WS_100M`, `PAPER2_OBS_WD_100M_DEG`, and `PAPER2_MODEL_WD_100M_DEG` (not committed); or the two direct factor/angle overrides. The transformation uses the same correction algorithm as the production source; only how confidential numbers are loaded has changed. Reproducible random inlet fluctuations require passing an integer seed in the fourth CLI position.

**Verification status:** static Python AST/compile and four-block case-contract tests can pass without proprietary data. They do not prove OpenFOAM compilation, valid atmospheric forcing, HPC runtime stability, or numerical identity with published figures. Those must be verified by the original study authors against authorized original data.

**Precise study site geolocations and observed wind direction metadata:** reference LiDAR UTM positions and period-specific observed wind directions in Python analysis scripts have been replaced with private environment lookups. Missing variables return NaN placeholders, which MUST be populated before valid plotting. This substitution does not change formulas but means the public code alone will not generate valid site-specific panels.

**Embedded research scripts:** two self-contained analysis scripts contain compressed Python source. These embedded sources were independently decompressed, scanned, had the same private-location/path substitutions applied, and were recompressed without changing their computational algorithms. See the source audit.
