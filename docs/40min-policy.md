# Four-block (40-minute) handling policy

For the primary CFD/VKT flow visualizations, **four representative output blocks at nominal 10-minute separation** are used for the mean; each case retains its own solver-time indexing. This is an average over four successive output blocks, not a statement that 2400 seconds elapses between the first and fourth timestamp. See `config/forty_min_case_registry.csv`.

The canonical 8-case source of truth is the VTK extraction and plot pair under `analysis/vtk/`. The associated local comparison script must also use the four-block means; **six-block mean files are not accepted for these plots**. Section 3.3 streamwise extraction also uses four-block means in its corresponding cases.

**Important distinction:** Other evaluation scripts in 3.1/3.2/3.4 may perform one-hour (six-bin) comparisons or compare specific snapshots for RMSE, wind direction, and TKE. These methods are not numerically identical to four-block CFD-cloud means, and their observational statistics have NOT been silently redefined. Changing all statistics to 40 minutes would require a scientific decision and recalculation of figures and manuscript values.

Case S2_04_modk_inflow uses 5390/5990/6590/7190 s, while S2_04_NoDA uses 5300/5900/6500/7100 s; the physical-time correspondence has **not** been verified from the originating run logs. Never treat these case-specific model timestamps as universal clock times.
