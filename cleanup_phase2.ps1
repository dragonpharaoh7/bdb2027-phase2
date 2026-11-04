# Phase II cleanup (2026-11-03). Run from the repo root. Deletes only; `git checkout -- <path>` or a revert restores anything.
$remove = @(
  'idea1/00_smoothing_check.ipynb', 'idea1/01_break_physics.ipynb', 'idea1/01_route_phases.ipynb',
  'idea2/02_combine_drill_review.ipynb', 'idea2/03_drop_drill_features.ipynb', 'idea2/04_set_vs_pressure.ipynb',
  'idea2/05_reversals.ipynb', 'idea2/06_reliability_gates.ipynb', 'idea2/07_link.ipynb',
  'idea2/08_pressure_threads.ipynb', 'idea2/09_poe_combine_link.ipynb',
  'shared/break_viewer.py', 'shared/routes.py',
  'figures/idea1_smoothing_check.html', 'figures/idea1_break_physics.html',
  'figures/idea2_rework_reliability_link.png', 'figures/drill_review', 'figures/checkin'
)
foreach ($p in $remove) { if (Test-Path $p) { git rm -r -q --ignore-unmatch $p; if (Test-Path $p) { Remove-Item -Recurse -Force $p } ; Write-Host "removed $p" } }
git add idea2/02_poe_combine_link.ipynb idea2/decisions.md PHASE2_GUIDE.md BDB2027_PhaseII_TwoIdeas.pptx
git commit -m "Phase II scope reset: idea 2 = POE vs Combine tracking; remove unused notebooks and figures; add guide and deck"
git push
