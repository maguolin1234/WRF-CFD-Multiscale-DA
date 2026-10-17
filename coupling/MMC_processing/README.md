# MMC / WRF-to-LES processing and this research's modifications

This directory includes NREL MMC-era/SOWFA-inspired preparation modules **and substantial research extensions**. See [upstream contributions](../../docs/UPSTREAM_AND_MODIFICATIONS.md).

## Main code paths

- `inflowPrepMMC.py` (Matt Churchfield, NREL 2017): retains original author credit and provides boundary point/grid transformations.
- `wrfPreprocess.py`: applies the boundary coordinate conversion to local case boundaries.
- `data_rewrite.py`: base sampled-field rewrite.
- `data_rewrite_new_newtest_org.py`: new synthetic inlet velocity fluctuation generation using TKE.
- `data_rewrite_new_newtest_mod_tke.py`: research alternative using observed profile interpolation and upper-layer TKE extrapolation; must only be used with authorized measurements.
- `data_rewrite_new_newtest_org_modbc.py`: **final Site 2 mod1** mean velocity correction + synthetic fluctuations. Confidential calibration numbers are not in this archive.
- `points_org.py` and related point transformations: boundary point formatting utilities.

The original HPC `preRun_test_k.sh` is intentionally omitted: it hard-coded real site directories and included destructive `rm -rf` commands. To run conversion on authorized data, configure boundary paths for your OpenFOAM and WRF builds, invoke `WRFextraction_mod2/wrftoof` with WRF NetCDF files, and call the boundary-rewrite code for each sampled field. A safe, full orchestrator remains subject to rebuilding and runtime validation.

## Final mod1 example, with **synthetic data values only**

```bash
export PAPER2_OBS_WS_100M=7
export PAPER2_MODEL_WS_100M=10
export PAPER2_OBS_WD_100M_DEG=150
export PAPER2_MODEL_WD_100M_DEG=165
python2 data_rewrite_new_newtest_org_modbc.py old_U k_input corrected_U 42
```

With these *synthetic* values the transformation multiplies the mean wind speed by 0.7, applies a −15° meteorological direction shift, scales mean W by 0.7 (as in the selected production method), and adds TKE-based stochastic fluctuations reproducibly with seed 42. Do not commit your real environment variables to GitHub.
