# Release readiness

This archive is designed to be suitable for **manual GitHub review / initial publication after the final author permissions check**. It is not a turnkey self-contained simulation, and is not a verified artifact of the manuscript's published numerical results.

**Already done**
- Removed real `ABLProperties`, `*_bc.dat`, binary solver outputs and the precompiled executable at the internal-review stage.
- Removed production HPC shell scripts with destructive operations, site-specific sampling/mesh dictionaries, and separately unaudited WRF conversion utilities.
- Removed source machine username/home folder prefixes and swapped Windows drive roots for local placeholders.
- Site 2 final `mod1` four confidential calibration numbers converted to **required environment inputs**, with identical numerical correction functions.
- Preserved the 8-case four-time VTK mapping and test coverage.
- Preserved SOWFA / OpenFOAM / NREL attribution and the original source license headers.

**Still the authors' responsibility before advertising "fully reproducible"**
- Verify custom SGS/boundary library provenance, build prerequisites, and whether source is redistributable.
- Verify permissions for NREL-origin MMC helper and each auxiliary third-party source not covered by existing source notices.
- Perform an actual OpenFOAM `wmake`/solver test on the target HPC, then regenerate representative plots/metrics using authorized data and compare with manuscript outputs.
- Provide a permanent release archive and citation metadata once title, author order, journal, DOI and accepted manuscript version are final.

This document is meant to prevent a claim of complete runtime validation where only static checks were possible.
