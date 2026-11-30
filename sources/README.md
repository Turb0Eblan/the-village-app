# Team source files

Results of the team studies that the app compares against or takes parameters from (published with the team's agreement).
The app does not read these files at run time: their numbers are typed into
`village/params.py` (parameters and `HOMER_REF`), and each parameter names its source.

| file | what it is | used for |
|---|---|---|
| `eco_district/BE_eco_district_results.md` | eco-district study notes (costs, hydro, break-even) | eco-district costs, tariffs, break-even distance |
| `eco_district/ECO_results.csv`, `ECO2_results.csv`, `ECO2_results_summary_001.csv` | HOMER, isolated eco-district | `HOMER_REF` 2020 |
| `eco_district/ECO+grid_results.csv`, `ECO3+grid_results.homer_summary_001.csv`, `report_eco3.docx` | HOMER, eco-district + grid | `HOMER_REF` 2025 |
| `full_res/FullRES_report.docx`, `FullRES.csv`, `FullRES_final.homer` | HOMER, Full RES 2030 (village + ski + eco off-grid) | `HOMER_REF` 2030 |
| `full_res/RUN_4_Grid_adjust_summary_001.csv` | earlier Full RES run (grid adjusted) | cross-check |

The village LV layout (22 x 160 kVA transformers, 533 connections) is in
`data/lv_coordinates.txt`, which the app does read.
