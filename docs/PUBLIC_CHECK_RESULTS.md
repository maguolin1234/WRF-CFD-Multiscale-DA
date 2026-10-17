# Public candidate code-only validation

- 9 / 9 unittest tests passed (7 four-output static mapping tests + 2 synthetic-mod1 correction tests).
- Original confidential 100 m mod1 calibration literal values absent from the public tree.
- Precise study site LiDAR UTM source coordinates and period-specific observed WD values replaced by user-provided environment variables.
- Python source with compressed embedded scripts was decoded, privacy-scrubbed and re-compressed, with AST syntax validation (without executing the embedded code).
- All Python 3-readable scripts pass static AST parsing; original Python 2 helper programs were **not** converted to Python 3.
- No executable, compiled library, raw observed ABLProperties or boundary data are included.
- Actual OpenFOAM compilation, WRF–CFD integration, numeric regression, data licensing, and upstream contributor permissions are **not verified**.
