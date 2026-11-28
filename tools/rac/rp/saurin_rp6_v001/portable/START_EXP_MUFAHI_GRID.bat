@echo off
rem Saurin RP6 pass 9c diagnostics (not a bake): END_MUFAHI (u2, dense allowance) hip_flex70_xpos refit from it3 with the it4 sample list on five motion
rem key grids in parallel, each checked on that pose (motion local rule, sweep 0.025, dense 0.0025). u2 it3 (step grid) failed motion only: +0.146 cm.
cd /d "%~dp0"
set STD_REPO=repo9
set STD_TOOLS=tools13
start "Saurin RP6 END_MUFAHI grid exp" cmd /c ""..\SaurinRP6_fits\venv\Scripts\python.exe" exp_grid_v2.py END_MUFAHI hip_flex70_xpos out_std_b9f3b808_u2\END_MUFAHI\it3 data9c\extra_it4_END_MUFAHI.json data9c\union\pleat_union_END_MUFAHI.npz exp_mufahi_grid_it4 0.5,0.4,0.33333,0.2,0.16667 & pause"
