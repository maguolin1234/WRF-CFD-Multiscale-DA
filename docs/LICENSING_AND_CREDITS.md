# Licensing, upstream code, and redistribution boundaries

**This is a public-facing release candidate; the research authors retain responsibility for confirming they can publish every component.** Do not represent all files as exclusively new or unencumbered by third-party copyrights.

* The solver and `commonAlgorithms` source carry the original OpenFOAM Foundation GPL license notices (GPL v3 or later). Those notices must not be removed. The historic NREL SOWFA source tree also distributes a GPL `COPYING`; consult its repository for copyright and conditions.
* `coupling/WRFextraction_mod2` comes from/modifies the SOWFA WRF extraction work. The local README retains upstream contributor attribution. The research extension is documented in `UPSTREAM_AND_MODIFICATIONS.md`.
* `inflowPrepMMC.py` explicitly credits Matt Churchfield (NREL, 2017); it is not attributed entirely to the paper's authors. Further independent permission verification is advised if this file originated outside GPL-covered SOWFA distributions.
* The WRF observational nudging `third_party/` utility directory was not bundled because separate provenance / redistribution rights were not established for each file. Obtain authorized upstream equivalents through your WRF installation or their authors; see `wrf/observational_nudging/README.md`.
* The custom OpenFOAM library used by the historical HPC environment (`libGoldWindNUAA.so`) is not included and no redistribution rights are asserted.
* The **new contributions** by this study's authors are presented alongside attributed upstream foundations. A release-wide licence choice for files with no headers must be confirmed by their actual rights holders. A GPL COPYING file here documents obligations for GPL-derived files; it is **not** a blanket assignment of third-party content to the authors.
* Authors should preserve appropriate notices and document changes; if publishing a derivative of GPL-covered code, satisfy the GPL's corresponding-source requirements for that distributed work.

Before making a repository public, confirm copyright permissions for the `inflowPrepMMC.py` source and any files obtained under partner contracts. Do not publish controlled LiDAR measurements, boundary data, site-resolved observation profiles, or research partner confidential outputs.
