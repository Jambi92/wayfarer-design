@echo off
rem Saurin RP6 pass 9c diagnostics (not a bake): END_MUFAHI (u2) hip_flex70_xpos refit from it3 with the motion ramp now also on the thigh families
rem (BAKE_MOTION_RAMP, BAKE_MOTION_RAMP_FAM=1). Grid-only refits all failed motion (0.1667 +0.183, 0.2 +0.816, 1/3 +0.455; 0.4 / 0.5 not converging).
rem tools14 = tools13 + sa6_bake.py (family ramp). Stops the grid experiment first.
cd /d "%~dp0"
powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'exp_mufahi_grid_it4' -and $_.CommandLine -notmatch 'powershell' } | ForEach-Object { Write-Output ('stop ' + $_.ProcessId); Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }"
if not exist tools14\sa6_bake.py xcopy /Q /I /Y tools13 tools14 >nul
copy /Y data9c\t14\*.py tools14\ >nul
set STD_REPO=repo9
set STD_TOOLS=tools14
start "Saurin RP6 END_MUFAHI ramp exp" cmd /c ""..\SaurinRP6_fits\venv\Scripts\python.exe" exp_grid_v2.py END_MUFAHI hip_flex70_xpos out_std_b9f3b808_u2\END_MUFAHI\it3 data9c\extra_it4_END_MUFAHI.json data9c\union\pleat_union_END_MUFAHI.npz exp_mufahi_ramp_it4 0.25:0.5,0.25:0.8,0.25:1,0.33333:0.8,0.16667:0.8 & pause"
