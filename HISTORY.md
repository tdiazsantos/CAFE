# CAFE and CRETA — history

The history of CAFE and CRETA on my fork's `dev` branch: a summary of each milestone, the bugs, and the records of the tests. `PROJECT_BRIEF.md` holds the goal, the plan, the decisions and the open items; `DESIGN.md` describes the code as it is. The steps taken only to make the tests possible are in the work folder's `tests/TEST_LOG.md`.

Pointers to "Decisions", "Biases", "Commands" and "Awaiting my OK" lead to the brief, except that an entry moved from the brief's "Biases" is now under "Findings from the brief's "Biases"" in its milestone's test records here; pointers to "GOALS bugs found after M2" lead to "Bugs" below.

## Start: state at start, M0, M1 and the freeze

### State at start (first comparison, 2026-11-04: verify, don't trust)

- Fork `master` is **0 commits ahead of and 6 behind** GOALS `master`. Every fork branch is already merged into GOALS. `f50bd6e` is contained in both remotes.
- The GOALS-only commits:
  - `e890795` `simps`→`simpson` (cafe_lib.py, dustgrainfunc.py), merged via PR #91 (`0567234`).
  - `09f5df6` `'gamma'`→`'width'` in the gauss/drude lists in cafe.py.
  - `d60a4be` `trapz`→`trapezoid` **plus a large reformat** of cafe_io.py, cafe_lib.py, component_model.py and sourceSED.py, merged via PR #95 (`c57673d`).
  - `39e298b` install docs.
- My local work that exists nowhere else is **uncommitted edits in 25 tracked files** (verified in M0; `git status` has the full list). They include:
  - code: `CAFE/cafe.py`, `cafe_helper.py`, `cafe_io.py`, `cafe_lib.py`, `dustgrainfunc.py`, `sourceSED.py`, `CRETA/creta.py`, `CRETA/cube_preproc.py`;
  - options and inputs: `opt_parfiles/default_opt.cafe`, `inp_parfiles/inpars_jwst_miri_SB.ini`;
  - tables: `tables/lines.atomic_SB.txt` and further line tables;
  - CRETA param files;
  - 7 compiled `CRETA/__pycache__/*.pyc` files, which changed only because the code was run.
- What the local edits contain:
  - flux normalisation in `cubemod.fit_cube`: new `norm_factor` argument and `scale_flux_params()`;
  - photometry weights (`calc_phot_weights`);
  - `phot_dict` passed to `get_model_fluxes` where component fluxes are computed;
  - removal of the deprecated `specmod.save_result`;
  - CRETA changes.
- Untracked files in the local folder fall into three groups:
  - object-specific inputs: W2246, CYGNUS, VV114, SPITZER, NGC7469 tests;
  - generic tables that may be worth upstreaming: `tables/resolving_power/R_JWST_MIRI_LRS.txt`, `R_SPITZER_IRS_{SL1,SL2,LL1,LL2}.txt`, and the `SPITZER_lines.*` tables;
  - clutter: editor backups (`*~`), Syncthing `.sync-conflict-*` files, `__pycache__`.

#### Candidate issues to verify in M1 (from a first read, not a review)

1. Removed library functions:
   - fork `master` calls `scipy.integrate.simps` (removed in SciPy 1.14); local already uses `simpson`;
   - both fork and local call `np.trapz` (absent in recent NumPy 2.x);
   - so both fail on current library versions. GOALS master has fixed both.
2. Debugging leftovers (`ipdb`). Check all three versions:
   - local: module-level `import ipdb` in `cafe.py:28` and `cafe_lib.py:19`. That's an ImportError for anyone without ipdb, and it must not go upstream.
   - local: a live `ipdb.set_trace()` at `cafe_helper.py:304`, inside a bare `except:`, with its import commented out. Reaching it raises `NameError`.
   - GOALS master and fork: a live `ipdb.set_trace()` at `dustgrainfunc.py:247`, with its import commented out. Reaching that branch raises `NameError`.
3. The local `scale_flux_params` docstring says it scales `_FLX` and `_Peak` values, bounds and errors. The code scales only `_Peak` value and stderr. The inpars files describe `_FLX` as a flux *ratio* at the reference wavelength, so leaving `_FLX` unscaled may be correct. Check that, and check the `_Peak` bounds.
4. `cubemod.fit_cube(pattern=None)` passes `None` to `get_fit_sequence`, which handles only `'snr'` and `'spiral'`. Confirmed in isolation: it returns `None` for `None`, so the default call would fail when the result is unpacked. Check what callers actually pass.
5. `cafe_grinder`: the bare `except:` refers to `result`.
   - If `minimize` raises on the first iteration, `result` is undefined and an unrelated error is raised.
   - On refit iterations the previous `result` is silently reused.
6. `NPROC` is read from the options file but never used.
7. The cube "SNR image" that drives the fitting order is `nansum(flux[10:20])`, a flux sum over 10 channels, not an SNR.
8. GOALS `specmod.fit_spec` computes component fluxes without `phot_dict`. The local edits pass it. Check whether this matters when photometry is fitted.
9. specutils 2.x renamed `Spectrum1D` to `Spectrum` (the alias still exists). Check for deprecation warnings.
10. Packaging: `asdf` is imported but missing from `setup.py`, and `ipykernel` is listed as a runtime dependency. These are later-milestone items, not M1.

### M0 — Setup (no code changes)

1. Do this before anything else:
   - Create `.claude/settings.local.json` containing `{"attribution": {"commit": "", "pr": ""}}`, so no Claude attribution is added to commits or PRs (CLAUDE.md §2).
   - Add `.claude/`, `CLAUDE.md`, `PROJECT_BRIEF.md`, `DESIGN.md` and the environment files to `.git/info/exclude` in the pre-sync repo.
2. Check that `~/.claude/CLAUDE.md` is loaded (see CLAUDE.md §0).
3. GitHub, read-only checks: `gh auth status`, and `git ls-remote` on both remotes. Confirm my push rights on the fork and on GOALS **without pushing anything**.
4. Create the work folder and both conda envs with their environment files (CLAUDE.md §6). Python for `cafe-legacy`: propose a version (my local folder was last run with 3.11).
5. Smoke test: import CAFE and CRETA from GOALS master in `cafe-dev`, and from the fork and local versions in `cafe-legacy`. Download the NGC7469 tutorial spectrum (link in `notebooks/CAFE_tutorial_NGC7469_1D.ipynb`) directly into the work folder, not through astropy's download cache in `~/.astropy`.
6. Fill in "Commands" below.

**Exit:** wait for my go-ahead.

**M0 smoke-test snapshots** (read-only export from the pre-sync repo; M1.2 replaces them with worktrees)
```
mkdir -p /Users/tanio/pywork/cafe_work/smoke/goals-master-39e298b /Users/tanio/pywork/cafe_work/smoke/fork-master-377cfef
git -C /Users/tanio/Sync/pywork/CAFE_presync_2026-11 archive 39e298b | tar -x -C /Users/tanio/pywork/cafe_work/smoke/goals-master-39e298b
git -C /Users/tanio/Sync/pywork/CAFE_presync_2026-11 archive 377cfef | tar -x -C /Users/tanio/pywork/cafe_work/smoke/fork-master-377cfef
```

### M1 — Code comparison (no code changes)

1. **Snapshot** *(done 2026-11-04)*. In the pre-sync repo, branch `local-wip-2026-11` (commit `135aa70`, parent `f50bd6e`) holds my 25 modified tracked files exactly as they were, including the 7 tracked `.pyc` files. No untracked files; not pushed.
2. **Comparison setup** *(done 2026-11-04)*. In the work folder: a clone of the fork at `cmp/fork-master` (fork master), with remotes `upstream` and `presync` (push disabled for both), and worktrees `cmp/goals-master` (GOALS master) and `cmp/local-wip` (`local-wip-2026-11`). Nothing was written into the pre-sync repo. The `presync` remote was called `legacy` and pointed to `/Users/tanio/Sync/pywork/CAFE` until the freeze (2026-11-06).
3. **Compare the `.py` files** of GOALS master, my fork and my local version: the diffs, read line by line. This includes the check that the `d60a4be` reformat changes no behaviour, by comparing ASTs after normalising the `trapz`/`simps` renames *(done 2026-11-04: identical)*.
4. **Report the differences, then STOP.** For each difference: what changed, and the findings on it (severity, file:line, evidence).

**Exit:** wait for my decision on what happens next. *(Decided 2026-11-05; the next steps are under "Decisions".)*

### Freeze (end of M1), 2026-11-06

Decided 2026-11-06 and corrected the same day. A new session follows step 4.

**Legacy** means the stable synced version, not my work in progress.

1. **Tag** *(done 2026-11-06)*.
   - Annotated tag `legacy-2026-11` on `7299306`: my fork's `master`, equal to GOALS `master` after PR #99. Tagger: me.
   - Pushed to my fork with my OK (tag object `81315ba`). Not on GOALS.
   - An earlier `legacy-2026-11` on `135aa70` (tag object `f75b678`) was deleted locally and on my fork, with my OK.
     - While it existed, `135aa70` was public on my fork.
     - GitHub may keep that commit reachable by its hash until it garbage-collects it.
   - No tag on `377cfef`: that state is already in the history.
2. **Work in progress** stays on branch `local-wip-2026-11` (`135aa70`) in the old folder. It's the source for M3. Pushed to my fork as a backup with my OK (2026-11-06). Not on GOALS.
3. **Rename and clone.** I do this myself, after closing the session in the old folder:
   ```
   mv /Users/tanio/Sync/pywork/CAFE /Users/tanio/Sync/pywork/CAFE_presync_2026-11
   git clone https://github.com/tdiazsantos/CAFE.git /Users/tanio/Sync/pywork/CAFE
   ```
4. **New session in `/Users/tanio/Sync/pywork/CAFE`.** I start it there. It reads this brief from `/Users/tanio/Sync/pywork/CAFE_presync_2026-11/PROJECT_BRIEF.md` until the copy below exists. *(Done 2026-11-06: `master` = `upstream/master` = `7299306`, tag `legacy-2026-11` (object `81315ba`) → `7299306`; `dev` pushed to my fork with my OK.)*
   1. Check that `~/.claude/CLAUDE.md` is loaded (CLAUDE.md §0).
   2. Add the GOALS remote and check the starting point: `git remote add upstream https://github.com/GOALS-survey/CAFE.git`, `git fetch upstream`.
      - `master` and `upstream/master` should both be at `7299306` (or later, if GOALS has moved).
      - The clone should have the tag `legacy-2026-11` → `7299306`.
   3. Create `dev` from `master`: `git switch -c dev master`.
   4. Copy from `/Users/tanio/Sync/pywork/CAFE_presync_2026-11`: `CLAUDE.md`, `PROJECT_BRIEF.md`, `DESIGN.md`, `environment-dev.yml`, `environment-legacy.yml` and `.claude/settings.local.json`. The settings file keeps Claude attribution off (see "Decisions").
   5. Add `.claude/` to `.git/info/exclude`. `.claude/` is not committed.
   6. Update this brief for the new layout:
      - the old working copy is now `/Users/tanio/Sync/pywork/CAFE_presync_2026-11`, read only (CLAUDE.md §5);
      - in the work-folder clone, point the `legacy` remote there, and rename it `presync`, since "legacy" now means the synced version:
        - `git -C /Users/tanio/pywork/cafe_work/cmp/fork-master remote set-url legacy /Users/tanio/Sync/pywork/CAFE_presync_2026-11`
        - `git -C /Users/tanio/pywork/cafe_work/cmp/fork-master remote rename legacy presync`
      - the "Commands" that use the old local path now use `CAFE_presync_2026-11`.
   7. Commit `CLAUDE.md`, `PROJECT_BRIEF.md`, `DESIGN.md` and both environment files on `dev`. Stage them by explicit path; my identity; no trailer.
   8. Ask before pushing `dev` to my fork.
   - `dev` contains the project files. Branches meant for GOALS therefore still start from `upstream/master`, never from `dev` (CLAUDE.md §2).

#### Results recorded with the commands

**Smoke test: import every CAFE and CRETA module** (`scripts/smoke_import.py` in the work folder; exit status = number of failed imports)
Result 2026-11-04, re-run after adding scikit-learn: 18/18 modules import in each of the three (the CAFE and CRETA packages plus 9 and 7 modules; first reported as 19 by miscount, corrected 2026-11-05), and the script also imports and prints `sklearn` 1.9.1. The only warnings are the `'\,'` escapes (see "Biases"). Output is in `logs/smoke_{goals-master,fork-master,local}.txt` in the work folder. `PYTHONDONTWRITEBYTECODE=1` keeps `__pycache__` out of the checkouts; the repo's `git status` was identical before and after. Re-run 2026-11-06 on the pre-sync path: 18/18, output identical to `logs/smoke_local.txt` apart from the path, pre-sync `git status` unchanged.

**Smoke test on the sync branch** (step 2, only to catch typos from the rewrite; worktree `cmp/sync-local` in the work folder)
```
cd /Users/tanio/pywork/cafe_work
env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/sync-local ~/miniforge3/envs/cafe-dev/bin/python scripts/smoke_import.py /Users/tanio/pywork/cafe_work/cmp/sync-local
```
Result 2026-11-05: 18/18 import, 0 failed. The output is identical to the GOALS master run apart from the path (`logs/smoke_sync-local.txt`).

### Findings from the brief's "Biases", 2026-11-04 to 2026-11-06

- 2026-11-04: The cube fitting order uses a flux sum as its "SNR" (candidate issue 7), which favours bright spaxels over high-SNR ones. Not acted on.
- 2026-11-04: `read_spec` writes `./dummy.fits` into the current directory.
- 2026-11-04: GOALS has open PRs that may overlap the M1 sync PR: #98 (hexagon aperture for extraction, 2026-10-24), #93 (draft, YAML conversion), #56 (PAH EQW), #47 (tutorial notebook). Not acted on.
- 2026-11-04: Invalid escape sequence `'\,'` in strings: GOALS `cafe_lib.py:1499–1514` (SyntaxWarning on 3.12), fork `cafe_lib.py:1137–1140`. A future Python will make this an error. For a later milestone.
- 2026-11-04: Correction to an M0 statement. `cafe-legacy` has had scikit-learn 1.9.1 since it was created, because conda-forge's photutils 1.10.0 build requires `scikit-learn>=1.0`. So the first sklearn decision's "neither env has it" was wrong for `cafe-legacy`. The old `cafe_env` (pip-installed photutils) had no scikit-learn.
- 2026-11-06: After a `git stash` / `git stash pop` in the worktree `cmp/m2-fixes`, its index was empty: every file was listed as deleted and untracked. No data was lost. The working tree matched the stash byte for byte, and the commits were intact. `git read-tree HEAD` rebuilt the index. The cause is unknown; the worktree's git data lives in the Syncthing-synced `.git` (see the first entry). `git stash` is no longer used here.

## Milestones

What each milestone planned and did, and what changed on `dev` (behaviour and shipped defaults), with its commit range. git's log on `dev` holds every commit with its reason. The decisions still in force are in the brief, "Decisions"; the tests are under "Test records" below.

### M0, M1 and the freeze, 2026-11-04 to 2026-11-06

- **Repositories at the start:** GOALS `master` @ `39e298b` (2026-06-08); my fork's `master` @ `377cfef` (2025-02-10); the pre-sync folder on branch `make_contparcube` @ `f50bd6e` (2024-04-05) with uncommitted edits, committed on 2026-11-04 as `local-wip-2026-11` (`135aa70`). After my PRs, GOALS `master` and my fork's `master` went `7299306` (PR #99), `3147e2a` (#100), `788be50` (#101) and `ca10c84` (#102).
- **M1 (2026-11-04 to 2026-11-05):** first planned as a check, sync and freeze with regression runs (GOALS master's tables and input files for every version, so that differences reflect code only). Reduced the same day to a comparison of the `.py` files only (diffs read line by line, and the AST check that GOALS's reformat `d60a4be` changes no behaviour), with no code changes, no tests and no fits; my local tables, inpars, opt and CRETA parameter files stayed personal. The snapshot `135aa70` includes the 7 tracked `CRETA/__pycache__/*.pyc` files, so it is exact. Report: `reports/M1_py_differences_2026-11-05.md` (work folder).
- **After the M1 report (2026-11-05 to 2026-11-06):**
  - my fork's `master` fast-forwarded to GOALS `master` (`377cfef`→`39e298b`);
  - branch `sync-local-2026-11` from GOALS `master` with my small local fixes (`waveOpt` sorting, `float32` contcube wavelengths, the hidden-file filter in `read_inst`, two `sourceSED` fixes) and three no-effect changes (`phot_dict` to `get_model_fluxes`, `w.celestial` in CRETA, the `save_result` removal), written in GOALS's layout without the debugging leftovers. Under a one-off exception to the testing rule, checked only with the import smoke test. The live `ipdb.set_trace()` at `dustgrainfunc.py:247` stayed out (it became M2's #14);
  - PR #99, "Small (inconsequential) fixes": 8 commits `fd50066`..`c086c34`, 5 files, +11/−57, approved by me hunk by hunk, opened with my text (`reports/PR_sync-local-2026-11_body.md`) and merged by me on GitHub (merge `7299306`, 2026-11-06 09:52 UTC). My fork's `master` then fast-forwarded to `7299306`.
- **Freeze (2026-11-06):** first planned with the tag on `135aa70` and the old folder renamed `CAFE_legacy`; corrected the same day:
  - tag `legacy-2026-11` on `7299306`, the stable synced version (tag object `81315ba`); the earlier tag on `135aa70` was deleted locally and on my fork;
  - work in progress on branch `local-wip-2026-11` (`135aa70`), pushed to my fork as a backup;
  - the old folder renamed `CAFE_presync_2026-11` (read only); a fresh clone of my fork at `/Users/tanio/Sync/pywork/CAFE`, with `dev` from `master` holding the project and environment files (3 commits, tip `5812048`), and push to `upstream` disabled in both clones;
  - Claude attribution: off until M3; from M3, commit attribution on for commits that stay on my fork, never on anything for GOALS (CLAUDE.md §2).
- **Changes on GOALS `master`:** PR #99, as above.

### M2 — Bugs in the synced version (GOALS), 2026-11-06

- **Plan:** the bugs of the M1 report and the candidate list sorted into (a) bugs in the synced version and (b) bugs only in my local changes (`reports/M2_bug_list_2026-11-06.md`, work folder). Each (a) fix minimal and tested, on a branch from `upstream/master`, then a PR to GOALS after my line-by-line review, with my own 2–3-sentence description and no Claude attribution. The six fixes of the first round, being evident, were checked by reading and the import smoke test only (a one-off exception to the testing rule; the data tests already started stayed in `tests/m2/`).
- **Rounds:**
  - first: #1, #2, #4, #5, #9 and #3 (a spaxel at `max_nfev` prints a warning and the refit loop continues, instead of stopping the cube; changed twice in review). PR #100, "Additional small fixes to CAFE and CRETA", 6 commits, merge `3147e2a`;
  - second: #8, #12, #14, #17, evident fixes checked by reading, a static check and the import smoke test. PR #101, "More small fixes to CAFE and CRETA", 4 commits, merge `788be50`;
  - last, physics decisions #13, #6 (a temporary `nansum` image for the fitting sequence) and #7 (a line's strength as an integrated flux, as `line_table` computes it). PR #102, "Last small fixes to CAFE", 3 commits, merge `ca10c84`.
  - Deferred: #11 to M3 (with `norm_factor`); #10, #16, #18 and the rest to later; #15 (`NPROC`) to cube-fit performance.
  - After each merge, my fork's `master` fast-forwarded to GOALS `master`, and the branches, worktrees and stale refs were removed with my OK. Branch names describe their content from PR #100 on.
- **Changes on GOALS `master` (merged into `dev` with `c2915e9`, 2026-11-14):** CRETA uses `np.nan`; `'snr'` is `fit_cube`'s default pattern; a fit at `max_nfev` warns instead of stopping; `read_spec` applies `wave_min` and `wave_max`; `plot_cafefit` reads `'gamma'`; CRETA's paths get their trailing slash (PR #100). `cafe_grinder` lets lmfit's error through; CRETA filters hidden files without editing the list it loops over; `grainEQTemp` raises a clear error instead of calling ipdb; raw strings for `cafeplot`'s temperature labels (PR #101). The PAH peak's lower bound when `EPSPEAK_PAH` is set; the fitting-sequence image sums all channels; a line's strength is saved in W m⁻² (PR #102).

### M3 — My local changes, 2026-11-14 to 2026-11-15 (`c2915e9..6b9136c`)

- **Plan:** `dev` merged GOALS `master` (`c2915e9`), then my local changes from `local-wip-2026-11`, the local-only bugs and #11, in groups (`reports/M3_plan_2026-11-14.md`, work folder), each change shown hunk by hunk with its reason and approved before the next group. Decisions D1–D8 taken as each group came up (see "Decisions" in the brief, and the settled entries under "Test records", M3).
- **On the way:**
  - a short GOALS round for G3 and G1 on `GOALS-photometry-fixes-2026-11`, never pushed: on 2026-11-14 the plan changed to no more pushes or PRs to GOALS, and the two commits went onto `dev`;
  - the photometric weighting tested on W2246 (option C kept), and the spectral error budget tested on synthetic known-truth spectra (the 1% floor chosen);
  - the normalisation, after which the non-unique convergence (rounding-level inputs end elsewhere) became a finding for M4;
  - CRETA's grid fixed (G4–G9, G12); G10, G11 and their related problems became one item, "CRETA aperture-correction path", for when CRETA's PSF cubes are found;
  - the naming rule (CLAUDE.md §9), applied to M3's code;
  - at the end, the milestone split: M4 spectra alone, M5 photometry, M6 cube-fit performance, M7 clean-up.
- **Changes on `dev`:** `read_spec(flux_scale, ignore_DQ)`; `fitParsErr` in the `.asdf`; extinguished and intrinsic profiles in the continuum cube (`fCON`), built on the fit's grid with the photometry; `fFTS0`; the fit figure's y-range includes the photometry; photometric weights R₀·Δλ/λ; the spectral error floor (`SPEC_UNC_FLOOR`); the per-spectrum normalisation; CRETA's `stitch_band`. GOALS bugs fixed: G1, G3, G4–G9, G12. Variables renamed under the naming rule.

### M4 — Fitting a JWST spectrum alone, 2026-11-16 to 2026-11-19 (`6b9136c..9b381cd`)

- **Plan (with the plan's recommended choices):** NGC7469's MIRI spectrum (R1), NGC3256 nuc1 from my extraction (R2) and synthetic S1; 10 fits per setup with rounding-level input perturbations; S1's noise at the floored errors; Δχ² < 1 in the floored χ² as "the same fit". Stage 1 plain fits; stage 2 diagnostics (tighter FTOL and restarts on R1, R2 with `FIT_CHK` off, S1 rebuilt with only the lines the fit keeps); stage 3 reruns of R1, R2 and S1c (plain, restart, `x_scale='jac'` + restart; stop when 5 restarts together lower χ² by < 1) after G14 and the temperature ranges; then the baseline (plain fits of R1 and R2 as M6's reference).
- **On the way:** the freeze of parameters that no longer affect the model; G14; non-overlapping dust temperature ranges (reverted for COO and WRM on 2026-12-01); no change to the shipped fit settings, no restarts and no `x_scale` by default (from the stage 3 cost tables); the `flux0` fix, then `flux0` as the median |flux|; `mask_spec` keeping channels < 0 (G15) and the new `init_feats` peak estimate. Closed 2026-11-19, with R2's fits at the 50 K wall as M6's first item and the M4 baseline to be rerun at the start of M6.
- **Changes on `dev`:** `check_fit_pars` fixes the parameters that no longer affect the model; `grain_totemissivity` interpolates between the bracketing grid temperatures (G14); dust temperature ranges in the shipped inpars (since reverted for COO and WRM); `flux0` is the median |flux| of the 20 channels around λ₀; `mask_spec` keeps channels < 0 (G15); `init_feats` estimates a line's peak from its profile above a continuum that avoids the other candidate lines.

### M5 — Fits with real photometry, 2026-11-19 to 2026-12-04 (`9b381cd..e3a1a55`)

- **NGC7469 NIRSpec + MIRI (2026-11-19 to 2026-11-22):** CRETA's single extraction (the `wcsfix` NIRSpec cubes, all three gratings, centring at 5.4 µm, r = 1.5″, reference ch1-short); 10 plain fits, which found (a) CRETA's DQ over the square, (b) lines on the first table's resolving power, (c) HOT heated by the ISRF. (a) and (b) fixed; carbon grains kept to 1750 K; the shipped optical depths start at 0.1 and `DSK_TAU` became free up to 0.5 (run sets `hot1750`, `tau01`, `dskfree`). Closed 2026-11-22: NIRSpec removes M4's MIRI-only valley.
- **W2246, MIRI only (2026-11-23 to 2026-11-24):** a test of CAFE and CRETA on a faint point source. It led to CRETA's per-plane background for point sources, its FWHM-scaled cone, and its fixed-width ring; to the spectrum-only fit setup; and to finding 1 (CRETA's errors too small). Closed 2026-11-24, with no more W2246 runs; the PSF-based aperture correction became part of the new M8.
- **Photometry and comments (2026-11-24 to 2026-11-25):** G16; the photometry conventions (HST and ALMA, monochromatic, labels that identify the filter) and `read_phot`'s checks; G17; the comment rule (CLAUDE.md §11) and the audit of `dev`'s comments.
- **GOALS JWST-only tests (2026-11-26 to 2026-12-04):** 11 regions in five fields, NIRSpec + MIRI single extractions at r = 0.25″. They led to CRETA's per-instrument centring, its stitching check, the NIRSpec aperture without an FWHM law, the AGN heating of HOT in the two NIRSpec + MIRI AGN inpars, `HOT_TMP` ≤ 1521.3 K, the return of `COO_TMP` and `WRM_TMP` to GOALS master's ranges, the opacity features in the NIRSpec + MIRI inpars and their prominent-line tables. The fits moved to starlight on 2026-12-01 (CLAUDE.md §12).
- **GOALS fits with photometry and the lines (2026-12-03 to 2026-12-04):** photometric points with a positive width that sets their weight; the `+phot` NIRSpec + MIRI inpars files, with the cold dust and the old stars free; lines kept dimmed by the PAH extinction; lines fitted only above 2 × their noise, the pooled σ of their continuum windows, with 1σ upper limits and rest wavelengths in the line table.
- **Closed 2026-12-04.** The refit of my pre-sync fits on a G14 jump and the HOT–STB degeneracy with near-IR photometry moved to the brief's "Later"; the open photometry conventions (WISE W4 for red sources) were dropped, since WISE is not supported.
- **Changes on `dev`:**
  - CRETA: the single extraction's DQ over the circle (`a1ff60a`); per-plane background, FWHM-scaled cones and the fixed-width ring for point sources (`9017022`, `2818075`, `2383c67`); NIRSpec apertures without an FWHM law (`e7689df`); per-instrument centring (`8468f03`, `ee068a1`); the stitching check and its S/N from the flux scatter (`712ca70`, `7c08580`); messages that say what the code expects (`a220844`).
  - CAFE: each line's resolving power from its band, with `bandname` an optional keyword, and an error for a band without a table (`9e8ccd5`, `5f3a533`, `fb585da`); carbon grains sublimate at 1750 K (`076adbd`); G16 (`6e7aee1`); `read_phot` checks, G17 and their comments (`95aef4d`, `71ae6e1`, `52ac944`, `fd0ebbf`); `dustgrainfunc`'s custom-SED error (`0fa77e5`); photometric points with a positive width, which also sets their weight (`4763670`); lines fitted only above 2 × their noise, with 1σ upper limits in the line table (`368e29a`); that noise as the continuum windows' pooled standard deviation, and each line's rest wavelength on every row of the line table, which is sorted by it (`7314d07`).
  - Shipped inpars: the G140H and G235H tables in SB_and_AGN (`173f758`); optical depths from 0.1, `HOT_TMP` up to 1750 K (`9ffc4b7`), then 1521.3 K (`c2c4e64`); `DSK_TAU` free up to 0.5 (`72e9edd`); HOT heated by the AGN in `nirspec-miri_AGN` (`657f29d`) and `SB_and_AGN` (`ed12ff2`); `COO_TMP` and `WRM_TMP` back to GOALS master's lines (`ac4724d`); in the three NIRSpec + MIRI files, the water-ice, CO₂, HAC and CO absorption (`efb5fdb`, `8c4a471`), the prominent-line tables (`29b082e`), and He I broad in SB, O I 1.1290 in AGN, optical depths up to 5 and broad lines up to 5000 km/s in AGN (`4052193`); the three `+phot` NIRSpec + MIRI files, with the cold dust and the old stars free (`ad547aa`).
  - CRETA parameter files: `point_source` and `lambda_ap` described with the README's wording (`527e70a`).

### M6 — Cube-fit performance and parallelisation, 2026-12-04 to 2026-12-09 (`cca7ca1..66fd47a`)

- **First steps (2026-12-04):** the M4 baseline rerun with the current code (test record below), and candidates for the benchmark cube.
- **`init_feats`' continuum windows (2026-12-05, `ea1f922`):** each side ends before the first channel within 2 FWHM of another candidate line, so it never passes a neighbour; a side of fewer than 2 channels is not used, and a line with no usable side is not measured. In R1, [Mg VII] 5.503 µm is fitted again (test record below).
- **CRETA's grid extraction gets the single extraction's options (2026-12-05 to 2026-12-07, `0b023a1`):** per-instrument centring, `nirspec_offset`, `stitch_check` per spaxel and the centring record, with the code shared between the two extractions (test record below).
- **Model cache, step 1 (2026-12-07, `bec0508`):** the dust emissivities cached within a fit; the fits stay bit-identical (test record below).
- **G19 fixed (2026-12-07, `dd342c8`):** `Draine_Or_OHMc = 'Draine'` stopped CAFE (Bugs).
- **G20 fixed (2026-12-07, `2696a0a`):** `get_fit_sequence`'s 'spiral' order could fit spaxels twice and leave others out (Bugs).
- **Model cache, step 2, not merged (2026-12-07):** every part of the model cached within a fit through one generic mechanism, `fit_cached`; the fits stay bit-identical, and the benchmark cube fits 1.86× faster than with step 1 alone (test record below). Not adopted, since it makes `get_model_fluxes` too hard to follow for its gain; it is an option under the brief's "Later".
- **Benchmark cube, reference run and profile (2026-12-07):** the cube made with `stitch_check = False`; `fit_cube` converges in all 25 spaxels in 35 min, almost all of it in the model evaluations of the fits (test record below).
- **Fitting by levels in parallel (2026-12-07 to 2026-12-08, `229cbb7`):** `fit_cube`'s `ncores` (by default half of the computer's cores) is the only setting. With more than 1, the levels are fitted one after another and the spaxels of a level at the same time, in spawned processes that import only CAFE, each with one BLAS thread and its messages written as they are printed; a lost process, an error or an interrupt stops the fit at once. The fits are identical to the plain loop's; on starlight, 5 processes took 1,132 s and one 2,701 s, run together beside eight other jobs (test record below). `NPROC` removed (#15, Bugs). Since `e8dd25c`, the pool processes also end on their own when the calling process ends abruptly (killed, or a notebook's kernel that dies).
- **Dust temperatures in order (2026-12-08, `da3bfe9`):** `PAH_TAU` is free, as a screen, in the shipped inpars files, and COO and WRM are relabelled after a fit that ends with COO warmer. In the benchmark cube, every spaxel ends in order (8 of 25 were out of order with the tie to `WRM_TAU`), and the cube's χ² is 3.9% lower (test record below).
- **Function arguments, CLAUDE.md §13 (2026-12-08 to 2026-12-09, `160553e`):** 7 places in CAFE and CRETA now compute, in a named variable before the call, a value that a call's argument list built from another function's result; no result changes (test record below).
- **Fitting order by brightness (2026-12-09, `17242d9`):** the order stays by brightness, by design (#6). `get_fit_sequence`'s `'snr'` mode is renamed `'brightness'`, also as `fit_cube`'s default, and `'snr'` now stops with the unknown-mode error. The fitting orders and parents are unchanged (test record below).
- **Closed 2026-12-09.** The synthetic cube with known truth and a cheaper `get_model_fluxes` for building the continuum cube moved to the brief's "Later"; the revisit of the shipped fit settings' cost (no restarts, no `x_scale`) in cube fits was dropped. The benchmark cube, the bit-identical speed-ups first, and fitting by levels in parallel stay in the brief's "Decisions".

### M7 part 1 — The user-facing clean-up and packaging, 2026-12-09 (`e6ad209..5527517`)

- **`fit_cube`'s unused `fit_pattern` argument removed, and its message names the first, brightest spaxel (2026-12-09, `5413542`)** (test record below).
- **`Spectrum` in place of `Spectrum1D` (#16; 2026-12-09, `21359d6`):** the class's specutils 2 name in CAFE and CRETA, which now need specutils ≥ 2.0; no result changes (test record below).
- **G21 fixed (2026-12-09, `88447df`):** `plot_cube_fit` with `savefig` stopped (Bugs).
- **`Orion_H2O` removed (2026-12-09, `1d140a5`):** the switch, which loaded a table that does not exist, is gone from the code and the three shipped opt files, and the two Orion tables that nothing read are deleted; `ICE3_TAU`'s profile is always the IDL 3 µm table, as with the switch off (test record below).
- **[S IX], [S VIII] and [Si X] in the line tables (2026-12-09, `1d712d6`):** the masked `SiIX 1.2520` row is [S IX], now at NIST's 1.2523 µm; [S VIII] 0.9916 and [Si X] 1.43049 µm are new rows, from NIST; `lines.atomic_prominent_AGN.txt` fits all three. The wavelengths of the four prominent tables were checked against NIST, the MPE ISO lists and Gemini's H₂ list; [Si VI] keeps MPE's 1.9634 µm, and the differences left are in the brief's "Biases" (test records below).
- **`read_inst` matches table names regardless of case, and the reg inpars file is deleted (2026-12-09, `8903181`):** a `RESOLUTIONS` name in mixed case (e.g. `JWST_NIRSpec_G395H`) stopped the fit, since only the names were upper-cased; `inpars_jwst_NGC7469_NIRSpec+MIRI_reg.ini`, in an older format that could not be loaded, is gone (test record below).
- **`setup.py`'s dependencies and version (2026-12-09, `2c491e1`; #10, #18):** only the packages the code imports, ipykernel removed and asdf and scikit-learn added, with the minimum versions of the brief's Packaging decision; version 1.1.0. Through photutils 3.1.0, CAFE needs Python ≥ 3.12 (test record below).
- **Closed 2026-12-09.** Every result of the shipped setups is unchanged, apart from [S VIII] and [S IX], now fitted with the AGN prominent-line tables. Left as they are, in the brief's "Biases": the line-table wavelengths and EPs that differ from their references, and the files pip does not install. M7 part 2 comes last, after M8; composite cubes and the Onion option are to be planned next.

## Bugs

- **G numbers:** the GOALS bugs found after M2, in GOALS `master` (`ca10c84`) as well as in `dev`. Their fixes went only into `dev`.
- **#1–#18:** the M2 bug list (`reports/M2_bug_list_2026-11-06.md` in the work folder, items a1–a18). The fixes went to GOALS `master` through my PRs #100–#102 and reached `dev` with the merge `c2915e9` (2026-11-14).
- **(a)–(c):** the findings of the NIRSpec + MIRI fits of 2026-11-19 (M5 test records).
- **b1–b11:** the bugs only in my local changes (the same report, part b).

### G bugs

| Bug | What | Status | Fixing commit(s) | Where the fix is planned |
|---|---|---|---|---|
| G1 | `read_phot` keeps the file order; unsorted photometry truncates the model grid | fixed 2026-11-14 | `39c930a` | — |
| G2 | `make_profcube`'s `'Feat'` branch cannot run | fixed 2026-12-16 (met again 2026-12-15 as G39) | `887c88a` | — |
| G3 | `synphot` with `DoFilter = True` converts the model to f_λ in place, once per filter | fixed 2026-11-14 | `88d648b` | — |
| G4 | CRETA's grid passes the 3-D WCS to `aperture_photometry` | fixed 2026-11-15; the unused copy `sliceGridExtractionPhotometry` is left | `5c7085a`, `56b4c75` | unused copy: M7 (dead code) |
| G5 | CRETA with `parameter_file=False` stops with a `NameError` | fixed 2026-11-15 (the path is removed and raises a `ValueError`) | `8177bb6` | — |
| G6 | The grid extraction puts the PSF files into the data file list | fixed 2026-11-15 | `82539c1` | — |
| G7 | The grid extraction calls `plt.cm.get_cmap` | fixed 2026-11-15 | `d41e6b1` | — |
| G8 | The grid extraction reads the photometry columns `xcenter`/`ycenter` | fixed 2026-11-15 | `1e66caf` | — |
| G9 | The grid's PSF loading passes an undefined name `r` | fixed 2026-11-15 | `744dc2a` | — |
| G10 | With `convolve`, the grid calls `fixConvolved` before the PSFs are loaded | open; deferred 2026-11-15 until CRETA's PSF cubes are found | — | CRETA aperture-correction path |
| G11 | The aperture correction reads `self.creta_path`, which is never set | open; deferred 2026-11-15 (same item) | — | CRETA aperture-correction path |
| G11, related 1 | The single extraction looks for PSF centroids in `centroids/`; the repo has `PSF_centroids/` | open; deferred 2026-11-15 (same item) | — | CRETA aperture-correction path |
| G11, related 2 | The writers for missing PSF tables write relative to the current directory | open; deferred 2026-11-15 (same item) | — | CRETA aperture-correction path |
| G12 | The single extraction's metadata records the background annulus from the keywords | fixed 2026-11-15 | `1fc4f5a` | — |
| G13 | `save_asdf` uses an undefined `self` when `file_name` is None | open; logged 2026-11-15 | — | M7 (clean-up) |
| G14 | The dust emissivity jumps in temperature: nearest grid temperature, not the bracketing ones | fixed 2026-11-18 | `93a90dc` | — |
| G15 | `mask_spec` drops every channel with flux < 0 | fixed 2026-11-19 | `3fd7e7e` | — |
| G16 | `get_model_fluxes` stops with a `NameError` when `PAH_FLX = 0` and lines are in the fit | fixed 2026-11-24 | `6e7aee1` | — |
| G17 | `read_phot` stops on a photometry file with a single point | fixed 2026-11-25 | `71ae6e1` | — |
| G18 | The single extraction's "contains all NaNs" warning tests one plane per band | open; logged 2026-11-27 | — | M7 (clean-up) |
| G19 | Any `Draine_Or_OHMc` other than `'OHMc'` stops CAFE | fixed 2026-12-07 | `dd342c8` | — |
| G20 | The 'spiral' fitting sequence could fit spaxels twice and leave others out | fixed 2026-12-07 | `2696a0a` | — |
| G21 | `plot_cube_fit` with `savefig` stops with an `AttributeError` | fixed 2026-12-09 | `88447df` | — |
| G22 | With `Onion = True`, a ratio of optical depths that ends at its lower bound of 1 stops the fit | fixed 2026-12-10 | `2104bd8` | — |
| G23 | With `Onion = True`, a ratio of optical depths that does not end at 1 stops the fit with a `KeyError` | fixed 2026-12-10 | `2104bd8` | — |
| G24 | `parcube2parobj` without a starting parameter object stops with a `NameError` when an expression names a later parameter (`Onion = True`) | fixed 2026-12-10 | `501421d` | — |
| G25 | `init_feats` keeps PAHs inside a gap between bands, and can take its reference PAH there | fixed 2026-12-10 | `2445f58` | — |
| G26 | CRETA writes `CTYPE2 = 'DEC---TAN'`, which astropy cannot read | fixed 2026-12-10 | `b5efb86` | — |
| G27 | A spectrum with none of the five reference PAHs (e.g. ch4 alone) stops `init_feats`, and a cube fit with it | fixed 2026-12-10 | `6b16370` | — |
| G28 | `fit_spec`'s products stop at the PAH table when no PAH was fitted | fixed 2026-12-10 | `d8f1cfe` | — |
| G29 | `cafeplot`'s flux axis gets a negative lower limit when a spectrum holds a negative flux, and the figure is unreadable | fixed 2026-12-10 | `bf15f4d` | — |
| G30 | `fit_cube` makes the parcube's planes from the brightest spaxel's spectrum, so a spaxel with a parameter that spectrum lacks stops the run | fixed 2026-12-11 | `01db8a9`, `c96933e` | — |
| G31 | The grid extraction with `aperture_correction=True` stops with an `IndexError` in `checkStitchRatios` | open; logged 2026-12-10 | — | M8, with the PSF cubes (my decision) |
| G32 | A spectrum with no channel at 8.5–11 µm rest stops its fit with a `ValueError` in `get_model_fluxes` | fixed 2026-12-14 | `fe9e0d6` | — |
| G33 | A fit whose model is NaN in every channel is taken as a perfect fit | fixed 2026-12-14 | `96d8681` | — |
| G34 | `make_map` stops for every continuum parameter except VGRAD | fixed 2026-12-16 | `0b7f445` | — |
| G35 | `make_map` and `make_profcube` use the cube's own header for their outputs, and `make_map` changes it | fixed 2026-12-16 | `0b7f445` | — |
| G36 | `make_map` cannot map a parameter cube loaded without its data cube | fixed 2026-12-16 | `0b7f445` | — |
| G37 | `make_profcube` stops on every data cube | fixed 2026-12-16 | `0b7f445` | — |
| G38 | `make_profcube` uses spaxel (0, 0)'s spectrum and continuum profiles for every spaxel | fixed 2026-12-16 | `ac8122d` | — |
| G39 | `make_profcube`'s `'Feat'` option stops with a `NameError` (the same bug as G2) | fixed 2026-12-16 | `887c88a` | — |
| G40 | An optical depth set to exactly 0 after a fit takes the ice, HAC, CO₂ and CO absorption off its component, so the stored model differs from the fitted one | fixed 2026-12-16 | `f2229c5` | — |
| G41 | A component whose reference wavelength falls in a gap of the spectrum is normalised at a value interpolated across the gap, so its `_FLX` is not its flux at that wavelength | fixed 2026-12-16 | `6102407` | — |
| G42 | A broad line component's smallest width is 2.9 times the resolution in a spaxel started from a parent and 0.95 times in a starting spaxel | fixed 2026-12-16 | `141c15d` | — |

### M2 bug list

| Bug | What | Status | Fixing commit (GOALS PR) | Where the fix is planned |
|---|---|---|---|---|
| #1 | CRETA uses `np.NaN`, removed in NumPy 2 | fixed 2026-11-06 | `151ea38` (#100) | — |
| #2 | `fit_cube`'s default `pattern=None` fails | fixed 2026-11-06 | `360d6e3` (#100) | — |
| #3 | One spaxel at `max_nfev` stops the whole cube fit | fixed 2026-11-06 (a warning; the refit loop handles it) | `a0c8cf5` (#100) | — |
| #4 | `read_spec` ignores `wave_min` and `wave_max` | fixed 2026-11-06 | `c6d6245` (#100) | — |
| #5 | `plot_cafefit` reads `'width'`; `save_asdf` writes `'gamma'` | fixed 2026-11-06 | `7221d60` (#100) | — |
| #6 | The cube's fitting-order "SNR image" is a flux sum over 10 channels | partly fixed 2026-11-06 (a sum over all channels); closed 2026-12-09: the order is by brightness, by design, and the mode is named `'brightness'` | `74385d6` (#102); `17242d9` | — |
| #7 | The line `'strength'` in the `.asdf`: wrong width factor, mixed units | fixed 2026-11-06 (W m⁻²) | `f3d81f2` (#102) | — |
| #8 | `cafe_grinder`'s bare `except` hides or misreports lmfit's errors | fixed 2026-11-06 | `a2d2ba1` (#101) | — |
| #9 | CRETA's trailing-slash lines discard their result | fixed 2026-11-06 | `40cac7c` (#100) | — |
| #10 | `setup.py` allows NumPy 1.x; CAFE needs NumPy ≥ 2 | fixed 2026-12-09 (NumPy ≥ 2.0) | `2c491e1` | — |
| #11 | `check_fit_pars` uses an absolute 10⁻⁵ tolerance at lower bounds | fixed 2026-11-15 by the normalisation: the tolerance is now relative to the median \|flux\| | `476c6ef` | — |
| #12 | CRETA's hidden-file loops remove items from the list they loop over | fixed 2026-11-06 | `ae383a7` (#101) | — |
| #13 | The PAH peak's lower bound uses `1.*` instead of `1.+` | fixed 2026-11-06 | `02fae32` (#102) | — |
| #14 | A live `ipdb.set_trace()` in `dustgrainfunc.py` | fixed 2026-11-06 (a clear error instead) | `357303c` (#101) | — |
| #15 | `NPROC` is read but never used | fixed 2026-12-08: removed, replaced by `fit_cube`'s `ncores` | `229cbb7` | — |
| #16 | `Spectrum1D` is deprecated in specutils 2 | fixed 2026-12-09 (`Spectrum`) | `21359d6` | — |
| #17 | Invalid `'\,'` escapes in `cafe_lib.py` | fixed 2026-11-06 | `f76a4c0` (#101) | — |
| #18 | Packaging: `setup.py` lacks `asdf` and `scikit-learn`, and lists `ipykernel` | fixed 2026-12-09 | `2c491e1` | — |

### Findings (a)–(c) of the NIRSpec + MIRI fits

| Bug | What | Status | Fixing commit(s) | Where the fix is planned |
|---|---|---|---|---|
| (a) | CRETA's single extraction takes the DQ over the aperture's bounding box, not the pixels it covers | fixed 2026-11-20 | `a1ff60a` | — |
| (b) | A line takes the first resolving-power table that covers it, not its band's | fixed 2026-11-20 for spectra with band names | `9e8ccd5`, `5f3a533`, `fb585da`, `173f758` | — |
| (c) | The shipped `nirspec-miri_AGN` inpars heats HOT with the ISRF | fixed 2026-11-27 (my decision) | `657f29d` | — |

### Bugs only in my local changes

| Bug | What | Status | Commit |
|---|---|---|---|
| b1 | Module-level `import ipdb` | not ported (debugging leftover) | — |
| b2 | `ipdb.set_trace()` around the reference-PAH `argmin` | not ported (debugging leftover) | — |
| b3 | `fit_spec`'s products off by 1/`norm_factor` | not ported; the normalisation replaces `norm_factor` | `476c6ef` |
| b4 | `calc_phot_weights` un-sorts wrongly on NumPy 1.x | the function is replaced by `np.gradient` | `d7f07bb` |
| b5 | `scale_flux_params` scales `o_*_Peak` (optical depths) | not ported; `scale_peaks` scales only line and PAH peaks | `476c6ef` |
| b6 | Peak bounds not scaled, so lmfit clips the peaks | fixed in the normalisation | `476c6ef` |
| b7 | `read_spec(ignore_DQ=True)` uses an undefined `spec` | fixed in the port | `b51b5b9` |
| b8 | The contcube's `prof_names` repeat `fHOT`, `fWRM`, `fCOO` | fixed in the port | `2263c17` |
| b9 | The `'fCon'` → `'fCON'` rename could break readers | not a bug: nothing reads `'fCon'` | `2263c17` |
| b10 | The parcube's MIN and MAX left in normalised units | fixed | `476c6ef` |
| b11 | `scale_flux_params`'s docstring is wrong | not ported | `476c6ef` |

### GOALS bugs found after M2 (logged 2026-11-14)

Each was found in GOALS `master` (`ca10c84`) as well as in `dev`. Line numbers are for `dev` before the fixes. Since 2026-11-14, fixes go only into `dev`, with my approval (CLAUDE.md §2).
- **G1: the photometry file's line order changes the model grid.** `read_phot` (`cafe.py:644`) keeps the file order, and `CAFE_prof_generator` (`cafe_helper.py:805`, `:813`) extends the model grid from `phot_dict['wave'][0]` for the bluest band and `[-1]` for the reddest.
  - Failing case: `tests/M3/test_G1_unsorted_phot.py` (work folder), with the same 3 points in ascending and in descending order (stubbed fit).
    - Ascending: the grid runs from 1.5 to 231 µm.
    - Descending: the grid stops at 30 µm, and the 70 and 160 µm points both get the model's value at 30 µm (3.35 Jy, `np.interp`'s end value), without a warning.
  - When: any photometry file that is not in ascending wavelength order.
- **G2: the `'Feat'` branch of `make_profcube` cannot run** (`cafe_helper.py:1171–1181`).
  - It uses an undefined `param`, adds a string to a list (`prof_pars+'_Wave'`), and creates a `ValueError` without raising it.
  - No caller asks for a `'Feat'` profile: `save_products` asks only for `'Comp'` and `'Comp_0'`, and so do my pre-sync scripts. So it doesn't break the normal workflow.
  - *(Deferred 2026-11-14 as dead code; fixed on `dev` 2026-12-16 with G39, commit `887c88a`. No PR to GOALS.)*
- **G3: `synphot` with `DoFilter = True` converts the model to f_λ in place, once per filter** (`cafe_lib.py:295`, `flux *= 2.998e14 / wave**2`, inside the loop over filters).
  - Each filter after the first gets the conversion again. The caller's model array (`fluxMod`) is also changed.
  - Failing case: `tests/M3/test_G3_synphot_dofilter.py`, synthetic flat f_ν = 1 Jy model and three box filters. Result: 1.0116, 6.7×10¹⁰ and 1.9×10²⁰, instead of the formula's 1.0116, 1.0324 and 1.0566. Each filter on its own is right. The input array ends between 3.7×10²⁸ and 2.7×10⁴³.
  - My local version (`135aa70`) has the same line.
  - When: every fit with the shipped `photometry_opt.cafe` (`DoFilter = True`) and two or more photometric points with non-zero widths.
  - Effect in a real fit (M3 group 2 real fit, 2026-11-14): the fit drove the whole model to about 0 (spectral χ²/N = 1.6×10⁷). This breaks the normal workflow.
- **G4: CRETA's grid extraction fails with the current photutils** (logged 2026-11-15). `doGridPhotometry` (`cube_handler.py:202–203`) passes the cube's 3-D WCS to `aperture_photometry`. photutils 3.1.1 (`cafe-dev`) uses it to compute the apertures' sky positions, which raises `TypeError: WCS projection has 3 dimensions…`. photutils 1.10.0 (`cafe-legacy`) runs. The single extraction passes `w.celestial` there (`cube_preproc.py:346`) and runs in both. This breaks the normal workflow on the current stack. It also corrects the M1 note on R2 ("photutils ignores `wcs` for pixel apertures"), which no longer holds.
  - **Fixed on `dev`**, commit `5c7085a` (2026-11-15, with the co-author trailer): both calls in `doGridPhotometry` pass `self.wcs.celestial`. The sums don't use the WCS (pixel apertures); CRETA reads only the sums and the pixel centres.
  - Failing case first: in `cafe-dev`, the grid extraction on `beb8cf6` stops at `cube_handler.py:202` with that `TypeError`.
  - After the fix, the photometry passes in `cafe-dev` and the run stops at G7, then at G8. With test-side stand-ins for both (`g4_run_dev.py`; nothing in the repo changed), the `cafe-dev` grid run completes. `g4_compare.py`: 14/14 checks pass.
    - `cafe-legacy`: the outputs after the fix are bit-identical to those before it (`grid_all`, `grid_all_ch1s`, `_cube.fits` too).
    - `cafe-dev`: with `stitch_band = ch1-short` each spaxel's stitched spectrum and errors are the default ones times one constant (0.58–1.74, spread ≤ 9×10⁻¹⁶), and ch1-short keeps its own flux.
    - Information: `cafe-dev` and `cafe-legacy` outputs differ, because photutils changed (see "Biases", 2026-11-15).
  - Smoke test: 0 failed.
  - The same 3-D WCS went to `aperture_photometry` in `doPSFGridPhotometry` (`cube_handler.py:222`, the grid's aperture-correction path, where G6 also applies). **Fixed on `dev`**, commit `56b4c75` (2026-11-15): it passes `self.wcs.celestial`. Its real path stays untested until G6 is fixed. Test `tests/M3/test_psf_grid_photometry.py` (synthetic, known truth: a uniform cube with a 3-D RA/DEC/WAVE WCS and squares on pixel boundaries, called on a stand-in object): failing case first, in `cafe-dev` the code at `d58797b` raises the `TypeError`; after the fix the sums are the true ones (18, 32, 18) in both envs, and in `cafe-legacy` bit-identical to the code before.
  - `sliceGridExtractionPhotometry` (`:355–356`, not called) also passes the 3-D WCS: left for the dead-code clean-up (my decision, 2026-11-15).
- **G5: CRETA with `parameter_file=False` cannot run** (logged 2026-11-15). `sel_cubes` and `files_sort` are set only when a parameter file is read (`creta.py:101–131`, `:777–792`, lines at `087c0a1`), so `singleExtraction` stops with a `NameError` at `params.append(str(sel_cubes))`, and `gridExtraction` when it loads the cubes. Not fixed.
  - Uses (checked 2026-11-15): none. CRETA itself never calls the extractions. All 29 live calls in my notebooks and scripts in the pre-sync folder (21 single, 8 grid) pass `parameter_file=True` explicitly, as do the shipped `CRETA/notebooks/IIZw096_MIRI_spec_CRETA.ipynb` and the 3 commented-out calls in `script/`. The only `parameter_file=False` are the two examples in `CRETA/README.md` ("parametrized via command line"), which could not run anyway: they leave out the required `data_path` and `parfile_path`.
  - Making the path work would be a feature: there is no keyword for `cubes` (or `stitch_band`), the file listing and sorting sit inside the parameter-file block of both functions, and the grid has no keyword branch at all.
  - Options shown to me 2026-11-15; decided the same day: (a).
  - **Fixed on `dev`**, commit `8177bb6` (2026-11-15, with the co-author trailer): `parameter_file=False` raises a `ValueError` in both extractions (`else: raise …` on the parameter-file block); the single extraction's keyword branch is removed, and so are the grid's now always-true condition on copying the parameter file (its block dedented, old commented-out lines included) and the two README examples. The keyword stays, so every existing call works. The comment on `@parameter_file` says it must be True.
  - Test `tests/M3/test_parameter_file.py`: failing case first, on `744dc2a` both extractions stop with `UnboundLocalError` (`sel_cubes`, `files_sort`); now both raise the `ValueError`. The real single and grid extractions (`single_all`, `grid_all`, `cafe-dev`) are bit-identical to before (`_cube.fits` too), and the parameter-file copy is written and identical. Smoke test: 0 failed.
  - Left as they are, for the API clean-up: several keywords of both functions are always overridden by the parameter file (e.g. `point_source`, `lambda_ap`, `centering`, `background` in the single; `centering`, `lambda_cent`, `nx_steps`, `ny_steps`, `step_size`, `user_center` in the grid), and the README's tables of keyword defaults.
- **G6: the grid extraction puts the PSF files into the data file list** (logged 2026-11-15). With `aperture_correction` or `convolve`, `gridExtraction` appends the matching PSF files to `files_sort` instead of `PSF_files_sort` (`creta.py:800–802` at `087c0a1`). Found by reading.
  - Confirmed 2026-11-15 with a real NGC7469 grid extraction with `aperture_correction=True` in `cafe-dev` (`g6_run.py`). CRETA's PSF cubes (the 218-plane cubes that `CRETA/PSF_centroids` and `CRETA/PSF_infaps` were made from) are not on this machine: not in the repo, its history, the pre-sync folder or the data folders. The webbPSF models in `/Volumes/Gluon/lowz/jwst/PSFs/MIRI/` (735×735 px, detector coordinates) and the simulated point-source cubes there (850 planes) don't match those tables. The simulated cubes stand in as PSF files (symlinks in `tests/M3/inputs/psf_sim/`): their names match `cubes`, which is all G6 needs.
  - Failing case: on `25af335`, the grid looks for the PSF cube among the data: `FileNotFoundError: …/NGC7469/Level3_ch1-short_s3d.fits` at `creta.py:851`.
  - **Fixed on `dev`**, commit `82539c1` (2026-11-15, with the co-author trailer): the PSF files go to `PSF_files_sort`, and the PSFs are loaded from that list (sorted like the data), as in the single extraction, instead of from every file in the PSF folder in directory order.
  - Tests: the grid with aperture correction now loads the 12 NGC7469 cubes as data ("Last cube is: ch4_LONG") and stops at the PSF loading on G9. `g6_lists.py` (a test-side value for the undefined name, to reach the PSF call): the data list holds the 12 NGC7469 cubes only, and the PSF list the same 12 bands in the same order. The default grid (no aperture correction) is bit-identical to `1e66caf`, `_cube.fits` too. Smoke test: 0 failed.
- **G9: the grid's PSF loading passes an undefined name `r`** (logged 2026-11-15; `creta.py:927` at `82539c1`, `user.getSubCubes(PSFs_path, PSF_files_sort, r, …)`). With `aperture_correction` (or `convolve`), `gridExtraction` stops there with `NameError: name 'r' is not defined`. It is a typo: `r` was meant to be `r_ap`, the radius the grid gives its data cubes, so the PSF is measured in the same aperture as the data, as an aperture correction requires (recorded 2026-11-15 as a typo fix, not a physics decision; my decision).
  - **Fixed on `dev`**, commit `744dc2a` (with the co-author trailer).
  - Rerun (`g6_run.py`, stand-in PSF files): the PSF cubes load and the grid photometry runs for all 12 bands; the run then stops at G11 (`creta.py:988` at `744dc2a`). Nothing is written into the repo. The default grid is bit-identical to `1e66caf`, `_cube.fits` too. The path stays untested end to end until CRETA's PSF cubes are found.
- **CRETA aperture-correction path** (G10, G11 and G11's two related problems; grouped 2026-11-15, my decision). To be fixed and tested end to end together once CRETA's PSF cubes are found, not with stand-in PSFs. So far the path has been run only as far as G11 (G6 and G9 were tested with stand-in PSF files, for the file handling only). Lines at `8177bb6` unless noted. Not fixed.
  - G10 (found by reading, logged 2026-11-15): with `convolve`, `gridExtraction` calls `fixConvolved` with `PSF_all` (`creta.py:918–920` at `82539c1`) before the PSF cubes are loaded (`:924–927`). The README says `convolve` is not supported.
  - G11 (logged 2026-11-15): the aperture-correction code reads `self.creta_path`, which is never set; `__init__` sets `self.creta_dir`. `creta_path` came in with my commit `0327e64` ("directory-changes", 2023). With aperture correction, both extractions stop with `AttributeError: 'creta' object has no attribute 'creta_path'`: the grid at `creta.py:972` (run, after G9), the single at `:251` (by reading, the same expression).
  - Related to G11: the single extraction looks for the PSF centroids in `centroids/`, while the repo folder is `PSF_centroids/`.
  - Related to G11: the writers for missing PSF tables (`userAPI.py:130`, `:152`, `:187`) write to paths relative to the current directory.
- **G14: the dust emissivity jumps in temperature** (logged 2026-11-17; found in M4 stage 2). `grain_totemissivity` (`dustgrainfunc.py`, non-FASTTEMP branch) interpolates log j linearly in log T between the two grid temperatures nearest to T (`np.argsort(tdiff)[:2]`), not the two that bracket T. The grid (`cafe_helper.py`: `geomspace(33, 1780, 30) − 30`) is not uniform in log T, so in part of each interval the code extrapolates from the pair on one side, and j jumps where the pair changes, at T = √(T₍ᵢ₋₁₎T₍ᵢ₊₁₎): 28 temperatures. Median jump over R1's observed range: a factor 17 at 6.35 K, 46% at 12.5 K, 13% at 19.1 K, 5% at 26.6 K, 1% at 56 K, 0.2% at 649.5 K. Fits stop on the jumps (M4 stage 2: R2's HOT_TMP at 649.49 K; R1's lowest χ² with COO_TMP at 6.35 K). Same code and grid in GOALS `master` (`ca10c84`). Failing case: `tests/M4/emissivity_jumps.py` (work folder). *(Fixed on `dev` 2026-11-18, commit `93a90dc`; test `tests/M4/test_G14_emissivity.py`. No PR to GOALS.)*
- **G15: `mask_spec` drops every channel with flux < 0** (logged 2026-11-19; first noted 2026-11-18, see "Biases"). Both branches (cube, `cafe_lib.py:91`; 1-D, `:104`, at `84dc4c1`) add `(data.fluxes < 0)` to the mask, which was never intended. In a faint spectrum or spaxel whose noise reaches below 0, the fit sees only the channels where the noise is positive and fits data biased high, more so the fainter the source. Same code in GOALS `master` (`ca10c84`, `cafe_lib.py:90`, `:103`). Failing case and test in `tests/mask_spec/` (work folder): at S/N 1 per channel `mask_spec` dropped 16% of the channels and the level fitted to the rest was 1.29× the truth (2.02× at S/N 0.5, 1.03× at S/N 2, 1.00 from S/N 5 up); three CAFE fits of a faint synthetic spectrum (S/N 1) gave a continuum 1.23–1.28× the truth before the fix and 0.95–0.99× after. *(Fixed on `dev` 2026-11-19, commit `3fd7e7e`. No PR to GOALS.)*
- **G16: `get_model_fluxes` stops with a `NameError` when `PAH_FLX = 0` and lines are in the fit** (logged 2026-11-24; found by reading, from the W2246 test's finding 3).
  - With the PAH component off, `extPAH` was set only when `comps` was True (`cafe_lib.py:872` at `c946aab`).
  - But `fLIN = extPAH ×` the Gaussians (`:1013`) needs it in both paths, so the fit's objective (`comps=False`) raised `UnboundLocalError`.
  - Same code in GOALS `master` (`ca10c84`, `cafe_lib.py:873`). No shipped file sets `PAH_FLX = 0`.
  - Fix: `extPAH = 1` in that branch for both paths, as the `comps=True` path already set it. So with PAH_FLX = 0 the lines are not dimmed, in both paths.
  - Failing case and test in `tests/pah_flx_zero/` (work folder), on a noiseless synthetic continuum with one line, PAH_FLX = 0:
    - before the fix: the `NameError`;
    - after it: the `comps=False` model equals the sum of the `comps=True` components exactly; fPAH = 0; extPAH = 1; fLIN equals the line's unextincted Gaussian exactly;
    - with `PAH_FLX = 1`, the model is bit-identical before and after.
  - *(Fixed on `dev` 2026-11-24, commit `6e7aee1`. No PR to GOALS.)*
- **G17: `read_phot` stops on a photometry file with a single point** (logged 2026-11-25; found by reading).
  - `np.genfromtxt` returns a 1-D array for one row, so `tab[:,1]` raised an `IndexError` (`cafe.py:676` at `52ac944`).
  - Same code in GOALS `master` (`ca10c84`, `cafe.py:643–644`).
  - Fix: `np.atleast_2d`, which makes it one row of five columns.
  - Failing case and test in `tests/read_phot_checks/` (work folder):
    - before: an `IndexError` for a single valid point, and for a single point whose width the checks should refuse;
    - after: the single point reads with its exact values (0.75 µm, 2.5e-5 Jy, 1e-6 Jy at z = 1), the single bad point raises the width `ValueError`, and the five-point file reads exactly as before.
  - *(Fixed on `dev` 2026-11-25, commit `71ae6e1`. No PR to GOALS.)*
- **G18: the single extraction's "contains all NaNs" warning tests one plane per band** (logged 2026-11-27; found in the stitching-check test).
  - `final_apers` (`creta.py:422–437` at `712ca70`) collects plane j of each band, j being the aperture's index, since `apers` is planes × apertures. The check then reads `final_apers[i]` as band i's spectrum.
  - So it reports band i as all NaN when that one plane is NaN, and says nothing when other planes are NaN. In the test, ch1-medium with 42 of 486 planes flagged was reported as all NaN.
  - Same code in GOALS `master` (`ca10c84`, `creta.py:411–422`). Not acted on.
- **G19: any `Draine_Or_OHMc` other than `'OHMc'` stops CAFE** (logged 2026-12-07; my report).
  - `load_grain_emissivity` and `load_grain_opacity` (`cafe_helper.py:895` and `:967` at `bec0508`) set the scale column of `ohmc_scale.txt` to `np.ones(scaleOHMc.shape[1])`, the number of columns (4) instead of rows (117), so the assignment raises a `ValueError`.
  - Same code in GOALS `master` (`ca10c84`, `cafe_helper.py:849` and `:921`).
  - Fix: `scaleOHMc[:,1] = 1`, a scale of 1 at every tabulated wavelength, so Draine's silicate cross sections are used unscaled.
  - Failing case and test (`tests/M6/draine_fix/` and `tests/M6/model_cache/`, work folder), R2 with `default_opt.cafe`'s options but `Draine_Or_OHMc = 'Draine'`:
    - before: building the starting model stops with that `ValueError`;
    - after: the starting model builds, and the fit on starlight runs to the end (2 minimize calls, 27 s; χ² 286,891 against 288,051 with OHMc; COO 37.4 K < WRM 60.2 K < HOT 562 K).
  - *(Fixed on `dev` 2026-12-07, commit `dd342c8`. No PR to GOALS.)*
- **G20: the 'spiral' fitting sequence could fit spaxels twice and leave others out** (logged 2026-12-07; my report).
  - `get_fit_sequence` (`get_fit_sequence.py:71–107` at `1453e16`) walked a spiral from the brightest spaxel only until a straight step left the image, then passed on the whole array of spaxel indices: the spiral's positions followed by the leftover entries of the SNR order, which could repeat the spiral's spaxels and leave others out. Its length check compared that array with the image size and could never fail. An unknown `sorting_seq` returned None, which `fit_cube` then failed to unpack.
  - Same code in GOALS `master` (`ca10c84`, `get_fit_sequence.py:71–107`).
  - Fix: the spiral continues as if the grid had no edges, skipping positions outside it, until it has reached every spaxel; only its order goes to the 'snr' step, which drops masked spaxels and picks each spaxel's initialising neighbour. An unknown `sorting_seq` raises an error.
  - Failing case and test (`tests/M6/fit_sequence/`, work folder, no fit), on synthetic 5 × 5 images and the benchmark cube:
    - before: with the brightest spaxel off-centre, the 'spiral' sequence had 25 entries but 22 distinct spaxels (3 fitted twice, 3 never); an unknown mode gave a `TypeError`;
    - after: every spaxel once, each initialised by a neighbour fitted earlier; the order equals a spiral traced by hand; the benchmark cube's 'snr' and 'spiral' orders and initialising neighbours are unchanged; an unknown mode raises an error naming it.
  - *(Fixed on `dev` 2026-12-07, commit `2696a0a`. No PR to GOALS.)*
- **G21: `plot_cube_fit` with `savefig` stops** (logged 2026-12-09; found by the check of `Spectrum`, M7 part 1).
  - `cubemod.plot_cube_fit` (`cafe.py:585` at `0f135d2`) calls `savefig` on what `cafeplot` returns, the tuple `(fig, ax1, ax2)`, so a call with `savefig` stops with `AttributeError: 'tuple' object has no attribute 'savefig'`. `plot_spec_fit` saves `cafefig[0]`.
  - Same code in GOALS `master` (`ca10c84`, `cafe.py:421`).
  - Fix: `cafefig[0].savefig(savefig)`.
  - Failing case and test (`tests/M7/plot_cube_fit/`, work folder, no fit), the M6 benchmark cube with its reference fit with the shipped settings (`screen_n5`), at the central spaxel:
    - before: the call stops with that `AttributeError`;
    - after: the file is written and equals, byte for byte, the same figure saved by the test script; it is the fit's figure.
  - *(Fixed on `dev` 2026-12-09, commit `88447df`. No PR to GOALS.)*
- **G22: with `Onion = True`, a ratio of optical depths that ends at its lower bound of 1 stops the fit** (logged 2026-12-09; found by the Onion test).
  - With `Onion = True`, `make_cont_pars` adds the free ratios `HOT_WRM` and `WRM_COO`, each between 1 and infinity, and sets `HOT_TAU = HOT_WRM * WRM_TAU` and `COO_TAU = WRM_TAU / WRM_COO`. `check_fit_pars` (`cafe_lib.py:2054–2074` at `7009922`) raises a `RuntimeError`, "Onion parameter … failed, rerunning fit without Onion constrains", when a ratio ends at 1. Nothing catches it, and the line after the `raise` that would turn Onion off never runs, so the fit stops.
  - Same code in GOALS `master` (`ca10c84`, `cafe_lib.py:2045–2065`).
  - Failing case: R2 with `Onion = True` (test record, "The Onion option"): `HOT_WRM` ends at 1 after the first attempt, and the fit stops.
  - Fix (my decision, 2026-12-10): a ratio that ends at 1 is fixed there, as any parameter at a bound, with a warning that the fit ended with the optical depths at the edge of the nested order. Both ratios start at 5, instead of the ratio of the inpars' starting optical depths (1 with the shipped files).
  - Test, no fit (`tests/M7/onion/onion_check.py`, work folder): with the shipped files the ratios start at 5, so `HOT_TAU` starts at 0.5 and `COO_TAU` at 0.02; a ratio at 1 is fixed with the warning and the fit goes on; a ratio at 3 stays free. With fits: the Onion test's rerun (test records, "The Onion option").
  - *(Fixed on `dev` 2026-12-10, commit `2104bd8`. No PR to GOALS.)*
- **G23: with `Onion = True`, a ratio of optical depths that does not end at 1 stops the fit with a `KeyError`** (logged 2026-12-09; found by the Onion test).
  - The same check compares the ratio with `self.inpars["CONTINUA INITIAL VALUES AND OPTIONS"][par][0]` (`cafe_lib.py:2063` at `7009922`), a starting value that no inpars file has: the ratios are made by `make_cont_pars`. The fit stops with `KeyError: 'HOT_WRM'`.
  - Same code in GOALS `master` (`ca10c84`, `cafe_lib.py:2054`).
  - Failing case: the M6 benchmark cube with `Onion = True` (test record, "The Onion option"): the first spaxel's second attempt converges, and `fit_cube` stops.
  - Fix: the comparison is removed, with G22's fix. Test: as for G22.
  - *(Fixed on `dev` 2026-12-10, commit `2104bd8`. No PR to GOALS.)*
- **G24: `parcube2parobj` without a starting parameter object stops with a `NameError` when an expression names a later parameter** (logged 2026-12-10; found by the Onion test's rerun).
  - Without `init_parobj`, `parcube2parobj` (`cafe_helper.py:1352` at `7eb74e9`) adds the parcube's parameters in order, each with its expression. With `Onion = True`, `COO_TAU`'s expression names `WRM_TAU` and `WRM_COO`, and `HOT_TAU`'s names `HOT_WRM`, all later in the parcube, so lmfit stops with `NameError: name 'WRM_TAU' is not defined`. That path writes `fit_spec`'s products (`save_products`, from `make_profcube` on) and `fit_cube`'s init file, and draws `plot_spec_fit` and `plot_cube_fit`. A spaxel started from its parent's values passes `init_parobj` and is not affected.
  - Same code in GOALS `master` (`ca10c84`, `cafe_helper.py:1308`).
  - Fix: every parameter is added first, and the expressions are set afterwards.
  - Failing case and test (`tests/M7/parobj/parobj_check.py`, work folder, no fit), on saved parameter cubes: before, the Onion rerun's cubes (R2, and the benchmark cube's 25 spaxels) stop with that `NameError`; after, they build, with every value equal to the parcube's, and without Onion (`screen_R2`, `screen_n5`) the parameter objects are identical to those of `e400a25`. With fits: the Onion products test (test records, "The Onion option").
  - *(Fixed on `dev` 2026-12-10, commit `501421d`. No PR to GOALS.)*
- **G25: `init_feats` keeps PAHs inside a gap between bands, and can take its reference PAH there** (logged 2026-12-10; found by the composite-cube checks).
  - `init_feats` (`cafe_helper.py:330–346` at `e400a25`) keeps every PAH of the table within the spectrum's overall range, so a PAH inside a gap between bands is fitted with no data under it. The reference PAH, which scales every PAH's starting peak, is the first of 6.22, 11.33, 7.6, 3.3 and 17.0 µm within that range; its peak is interpolated from the data at the PAH and at ±10,000 km/s from it, across a gap if there is one. The code says "Cannot deal with spectrum with gaps".
  - Same code in GOALS `master` (`ca10c84`, `cafe_helper.py:284–298`).
  - Fix (my decision, 2026-12-10): a PAH with no channel within its FWHM (λ₀ ± FWHM/2) is also left out (spectra only; with `RESOLUTIONS = PHOTOMETRY`, the range alone). The reference is chosen as before, but a reference whose PAH was left out is skipped.
  - Failing case and test (`tests/M7/pah_gaps/pah_check.py`, work folder, no fit), the starting parameters from `make_parobj` (as fitted, and with `get_all=True`) against those of `e400a25`:
    - the composite-cube strip's spaxel 21 (no data at 8.63–11.51 µm rest; `inpars_jwst_nirspec-miri_SB_and_AGN.ini`): before, its PAHs at 11.02, 11.24 and 11.36 µm are kept and the reference is 11.36 µm, in the gap; after, those three are left out and the reference is 7.60 µm, which makes every PAH's starting peak 5.5 times larger;
    - R2, the benchmark cube's 25 spaxels and the strip's 23 other spaxels with data: identical;
    - the strip's central spaxel cut to five ranges without gaps whose end lies between a reference wavelength and the table's nearest PAH (e.g. 7.28–11.35 µm): identical, or the same `ValueError` (G27) in one of them.
  - *(Fixed on `dev` 2026-12-10, commit `2445f58`. No PR to GOALS.)*
- **G26: CRETA writes `CTYPE2 = 'DEC---TAN'`, which astropy cannot read** (logged 2026-12-10; found by the composite-cube checks).
  - The grid and single extractions' `_cube.fits` (`userAPI.py:425` and `:579` at `e400a25`; the same line in the uncalled `write_grid_fitscube.py:126` and `write_single_fitscube.py:106`) have one hyphen too many: the projection code starts at the sixth character, not the fifth. astropy stops with `InconsistentAxisTypesError` ("Unrecognized projection code (-TA in CTYPE2)").
  - Same code in GOALS `master` (`ca10c84`, `userAPI.py:389` and `:542`, and the same lines in the other two files).
  - Fix: `'DEC--TAN'` in all four.
  - Failing case and test (`tests/M7/ctype2/ctype_check.py`, work folder, Mac): the strip's cube, extracted before the fix, stops astropy as above; after it, a 3 × 3 grid extraction (G395H and ch1-short) has a WCS that astropy reads, with its corner spaxels 0.6″ apart in RA and in Dec, two steps of 0.3″. The single extraction's cube still cannot be read, for another reason: `CDELT1 = CDELT2 = 0` make a singular matrix (DESIGN.md).
  - *(Fixed on `dev` 2026-12-10, commit `b5efb86`. No PR to GOALS.)*
- **G27: a spectrum with none of the five reference PAHs stops `init_feats`, and a cube fit with it** (logged 2026-12-10; found by the test of G25).
  - When none of 6.22, 11.33, 7.6, 3.3 and 17.0 µm has its PAH in the spectrum (before G25's fix, in its range), `init_feats` raises `ValueError: Input spectrum does not contain any PAH band available to perform the PAH component scaling.` (`cafe_helper.py:367` at `e400a25`). In a cube, an error in any spaxel stops `fit_cube`.
  - Same code in GOALS `master` (`ca10c84`, `cafe_helper.py:321`).
  - Failing case (`tests/M7/pah_gaps/pah_check.py`, no fit): the strip's spaxel 0 cut to its ch4 channels (17.69–28.17 µm rest) stops so, before and after G25's fix. 255 of the 753 spaxels with data in the composite-cube grid have ch4 alone (test records, "Composite cubes").
  - Fix (my decision, 2026-12-10): such a spectrum gets no PAH features, as with `FITPAHS = False`, so no PAH is fitted; everything else is fitted as usual. In a cube, that spaxel's PAH values stay unfitted (NaN).
  - Test, no fit (`tests/M7/g27/g27_check.py`), against the code at `2445f58`: the 102 parameter objects (as fitted, and with `get_all=True`) of R2, the benchmark cube's 25 spaxels and the strip's 24 spaxels with data, which cover a reference PAH, are identical; the ch4-only spectrum, which stopped, now gets 61 parameters, none of them a PAH's. With a fit (starlight, `tests/M7/g27/g27_fit.py`, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`): the ch4-only spectrum is fitted in 19 s, with every product and `plot_spec_fit`'s figure (after G28's fix; the PAH table is skipped). None of its 5 attempts returns error bars, so CAFE returns the last one, and it ends with COO_TMP 617.5 K above HOT_TMP 320.8 K. Its figure is unreadable (G29).
  - *(Fixed on `dev` 2026-12-10, commit `6b16370`. No PR to GOALS.)*
- **G28: `fit_spec`'s products stop at the PAH table when no PAH was fitted** (logged 2026-12-10; found by the test of G27's fix).
  - `cafeio.pah_table` sets `wave` only inside its loop over the PAHs, and later uses it (`cafe_io.py:710` at `5279e2d`), so with no PAH parameter it stops with `UnboundLocalError`; its PAH-complex part also indexes an empty list. `save_products` calls it for every fit, so `fit_spec` stops after the fit, before the line table. This happens with `FITPAHS = False`, and with G27's fix.
  - Same code in GOALS `master` (`ca10c84`, `cafe_io.py:414` and `:710`; the call at `cafe.py:783`).
  - Fix: `save_products` writes the PAH table only when a PAH was fitted, and otherwise says so.
  - Failing case and test: G27's fit on starlight, before (it stops in `pah_table`, after writing the parcube, continuum cube, init file, asdf file and figure) and after (it also writes the line table and the plot).
  - *(Fixed on `dev` 2026-12-10, commit `d8f1cfe`. No PR to GOALS.)*
- **G29: `cafeplot`'s flux axis gets a negative lower limit when a spectrum holds a negative flux** (logged 2026-12-10; found by the test of G27's fix).
  - The limits are 0.1 times the smallest and 2 times the largest flux of `flux[np.r_[0:5, -5:len(flux)]]` (`cafe_lib.py:1693–1702` at `5279e2d`). That reads as the first and last 5 channels, but selects every channel: `np.r_` turns `-5:len(flux)` into −5, …, len − 1. So any negative channel gives a negative lower limit; on the log axis it spreads the axis over some 40 decades, and the figure is unreadable.
  - Same code in GOALS `master` (`ca10c84`, `cafe_lib.py:1667–1675`).
  - Failing case: the ch4-only fit of G27's test, and the strip's outermost spaxels with data (x = 0, 1, 23, 24), with 26–53 channels at or below 0.
  - Fix (my decision, 2026-12-10): the lower limit is 0.1 times the smallest positive flux; the upper limit is unchanged, written directly as 2 times the largest flux.
  - Test, no fit (`tests/M7/g29/g29_check.py`, the starting-model figures of `plot_cube_ini` with `inpars_jwst_nirspec-miri_SB_and_AGN.ini`), on those four strip spaxels and on G27's ch4-only spectrum: before, lower limits of −1.9×10⁻⁴ to −3.1×10⁻⁴ Jy and unreadable figures; after, 3.7–4.0 decades and readable figures.
  - *(Fixed on `dev` 2026-12-10, commit `bf15f4d`. No PR to GOALS.)*
- **G30: `fit_cube` makes the parcube's planes from the brightest spaxel's spectrum, so a spaxel with a parameter that spectrum lacks stops the run** (logged and fixed 2026-12-10; found by reading, while planning the composite cubes).
  - `fit_cube` builds the parcube from `make_parobj(get_all=True)` on the brightest spaxel's spectrum (`cafe.py:335–354` at `91349d7`), so it has planes only for the lines, PAHs and opacity features within that spectrum's channels. A spaxel whose spectrum covers wavelengths the brightest one lacks (a band, or a gap the brightest spaxel has) can fit a parameter with no plane. Storing it (`parobj2parcube`) stops `fit_cube` with a `ValueError`.
  - Same code in GOALS `master` (`ca10c84`, `cafe.py:199` and `:217`).
  - Fix (my decisions, 2026-12-10 and 2026-12-11): the planes depend only on the wavelengths the cube covers, so they come from `make_parobj(get_all=True)` on a placeholder spectrum over every channel where some spaxel has data, with a flux and uncertainty of 1: every continuum parameter, and every line, PAH and opacity feature the inpars select within the cube's range. With `get_all=True`, `init_feats` no longer measures the reference PAH, and every line and PAH kept starts with a peak of 1 (a peak of 0 gave limits of 0 to 0 with `EPSPEAK_LIN` or `EPSPEAK_PAH` above 0, which lmfit refuses; found by the review); G27's check (no reference PAH covered, no PAH) stays. `init_feats` runs with `get_all=True` only where `fit_cube` and `fit_spec` build the parameter cube, which uses only the parameters' names. Each spaxel stores only the parameters it fitted; its other planes stay empty. Channels with no data in any spaxel are left out: they would extend the range to wavelengths no spaxel can fit.
  - Failing cases and test, no fit (the no-fit stub, one process; `tests/M7/parcube/`), the M6 benchmark cube with `inpars_jwst_nirspec-miri_AGN.ini`, its brightest spaxel (x = 2, y = 2) without G140H (`make_input.py`):
    - with spaxels (1, 0), (0, 1) and (1, 1) emptied, so that (0, 0), with G140H, starts on its own: before (a copy of the code at `91349d7`), storing (0, 0) stops `fit_cube` with `ValueError: Parameter in parameter object is not in parameter cube` (its `g_Paschen73_10052N_Wave`); after, it finishes;
    - with no spaxel emptied: before, the 8 neighbours of the brightest spaxel fail (`parcube2parobj` finds their G140H lines missing in the parcube; they are listed, as `fit_cube` now does), their children start on their own, and storing the first one stops `fit_cube` with the same `ValueError`; after, it finishes;
    - after, also with ch1-medium (with the 6.22 µm PAH) emptied in every spaxel: it finishes;
    - in the three cases after the change (`parcube_check.py`): no spaxel fails, every spaxel with data is stored, and each spaxel's values in the five extensions are exactly the parameters it fitted, with its other planes empty; the spaxels fit 63 parameters that the brightest one lacks (G140H lines, and lines it does not detect).
  - The benchmark cube, the strip (with `inpars_jwst_nirspec-miri_SB_and_AGN.ini`) and R2 (`fit_spec`, `inpars_jwst_miri_SB.ini`), before and after: the parameter cubes' parameters (337, 337 and 241), their values in the five extensions and their expressions are identical, with no plane added, and the init files are identical.
  - The parameter objects (`parobj_check.py`, against the copy of `cafe_helper.py` at `91349d7`), on R2, the benchmark cube's 25 spaxels, the strip's 25 and the strip's spaxel 0 with only ch4 (52 spectra): as fitted, identical in every field; with `get_all=True`, the same names in the same order and every field identical except the line and PAH starting peaks (now 1; 4,293 changed).
  - The starting peaks of 1, with `EPSPEAK_LIN` and `EPSPEAK_PAH` set to 0.5 (copies of `inpars_jwst_nirspec-miri_AGN.ini` and `inpars_jwst_miri_SB.ini`): before (peaks of 0, `01db8a9`), `fit_cube` on the benchmark cube and `fit_spec` on R2 stop while building the parameter cube (`cafe.py:356` and `:923`) with lmfit's `Parameter 'g_SVIII_9916N_Peak' has min == max` (R2: `g_FeII_48891N_Peak`); after, both finish, with 337 and 241 planes and every spaxel stored. With the shipped settings, the parameter cubes of the benchmark, the strip and R2 are identical to before (`parcube_check.py`).
  - *(Fixed on `dev` 2026-12-11, commits `01db8a9` and `c96933e`. No PR to GOALS.)*
- **G31: the grid extraction with `aperture_correction=True` stops with an `IndexError` in `checkStitchRatios`** (logged 2026-12-10; found by the review of the stitching changes).
  - In the grid, `spectrum_PSF_corrected` holds one spectrum (1-D), but `checkStitchRatios` (since `0b023a1`, on `dev` only) and now `bandFlux` index it as `[idx, :]`. `calculateStitchRatios` reads it right. `aperture_correction` reaches `gridExtraction` only as a keyword (the parameter file's line is commented out), so the normal workflow is not affected.
  - Not in GOALS `master`, which has no `checkStitchRatios`.
  - Not fixed (my decision, 2026-12-11): nothing related to the PSF changes before the PSF cubes of M8. A fix: `bandFlux` returns the whole 1-D spectrum in the grid with aperture correction.
- **G32: a spectrum with no channel at 8.5–11 µm rest stops its fit with a `ValueError` in `get_model_fluxes`** (logged 2026-12-12; found by the composite test).
  - `get_model_fluxes` normalises the grain opacity (carbonaceous plus silicate) to its maximum within 8.5–11 µm on the model grid, `waveMod` (`cafe_lib.py:620–622` at `267704c`). `CAFE_prof_generator` builds `waveMod` from the spectrum's channels, extended down to 1.5 µm when the spectrum starts at or above 1.5 µm, up to 30 µm when it ends at or below 30 µm, and to the photometry, with no point added inside a gap (`cafe_helper.py:845–878`). A spectrum with channels on both sides of 8.5–11 µm and none within (e.g. NIRSpec and MIRI ch3–ch4, without ch1–ch2) has no grid point there, and `np.nanmax` of the empty selection raises `ValueError: zero-size array to reduction operation fmax which has no identity` at the first model evaluation. `fit_spec` calls the same function.
  - The normalisation also depends on how the grid samples 8.5–11 µm: the data's channels where the spectrum covers it, the extension's coarser grid (a quarter of the spectrum's mean sampling) where the spectrum starts above 11 µm.
  - Same code in GOALS `master` (`ca10c84`, `cafe_lib.py:606–607`, `cafe_helper.py:786–805`).
  - Failing case: the composite grid's 14 spaxels with NIRSpec and ch3 or ch4 but no ch1–ch2, 2.2–3.2″ from the nucleus; `fit_cube` leaves them unfitted and lists them.
  - Fix (my decision, 2026-12-14): `load_grain_opacity` computes the two peaks once per spectrum, on a grid of their own, `waveMod`'s two ends and 251 points over 8.5–11 µm; `make_cont_profs` passes them to `get_model_fluxes` (`kAbsTot0`, `kExtTot0`). The ends keep `grain_opacity`'s internal grid the same as for `waveMod`: with a grid of 8.5–11 µm alone, the peaks moved by 0.11% and full-coverage models by up to 0.5%.
  - Test, no fit (Mac, `tests/M7/fixes/g32/g32_model.py`; each model at the parameters `fit_spaxel` starts the spectrum from): the 14 spaxels raise the `ValueError` with the code at `8e143c2` and give models with no NaN after; the full-coverage spaxels (15, 16) and (14, 16) give models within 2.2×10⁻⁴ of the old code's (median 7×10⁻⁶), (12, 4), with ch3 alone, a normalisation within 5×10⁻⁶.
  - Test, fit (starlight, `tests/M7/fixes/g33/g33_refit.py`, with the fix as first written, on a 2501-point grid, whose peaks differ from 251 points' by 5×10⁻⁵): (17, 23), from its composite parent (17, 22), runs to the end in 10 min with no NaN; its 5 attempts all stop at the evaluation limit (38,200), as about half of the outer spaxels do.
  - Also corrected: 14 other composite spaxels have channels at 8.5–11 µm only at the window's edges (8.50–8.63 µm in 12 of them), so their opacities were normalised by 41% of the peak at 9.96 µm (95% and 99.9% in the other two; `partial_window.py`). Their optical depths now mean the same as elsewhere, up to 2.4 times the old values.
  - The second `grain_opacity` call adds 0.5 s to `make_cont_profs` (7.0 to 7.6 s for the central spaxel).
  - *(Fixed on `dev` 2026-12-14, commit `fe9e0d6`. No PR to GOALS.)*
- **G33: a fit whose model is NaN in every channel is taken as a perfect fit** (logged 2026-12-12; found by the composite test's review).
  - `cafe_grinder` runs lmfit with `nan_policy='omit'` (`cafe.py:161` at `267704c`), which drops the residuals where the model is NaN. Where the model is NaN in every channel, the residual is empty and χ² is 0, the lowest possible, so `least_squares` stops there (`gtol`) and reports success, with `ndata` 0. `check_fit_pars` then fixes the parameters without error bars, and a later attempt can accept the fit with every parameter fixed.
  - Same in GOALS `master` (`ca10c84`, `cafe.py:57`).
  - Failing case: in the composite test, 5 outer spaxels had an attempt that ended with `ndata` 0. Spaxel (12, 4), with ch3 alone, started from (13, 5)'s fit (COO_TMP 31.9 K); its first attempt went to COO_TMP = 0.0053 K, where its model is NaN in all 1,085 channels (40 K gives none; `tests/M7/composite/nan_check/nan_model.py`, no fit), and its second attempt was accepted with every parameter fixed. It is stored with that NaN model. (9, 5) was accepted from such an attempt, with every parameter fixed, though its model at the stored values is finite. No attempt dropped only some channels.
  - Fix (my decision, 2026-12-14): `nan_policy='propagate'`. scipy's trust-region solver rejects a trial step whose residuals are not finite (`scipy/optimize/_lsq/trf.py:519–521`), and a fit whose start or finite-difference derivative has a NaN model stops with an error (in `fit_cube`, the spaxel fails and is listed).
  - Test, fit (starlight, `tests/M7/fixes/g33/`; a copy of the code at `8e143c2` against the same copy with the change alone): started at (12, 4)'s stored values (COO_TMP 0.0053 K), the old code ends after 23 evaluations with success, an empty residual, χ² = 0 and all 22 free parameters fixed; the new code stops with `ValueError: Residuals are not finite in the initial point`. The 5 spaxels refitted from their composite parents never met a NaN model on starlight, whose CPU differs from quasar's, so their paths differ from the composite's; their results are identical with and without the change. The step rejection rests on scipy's code, not on a fit; not refitted on quasar (my decision).
  - A channel with a NaN uncertainty, or a zero uncertainty where the flux is 0, now also stops a fit. The composite cube has none.
  - *(Fixed on `dev` 2026-12-14, commit `96d8681`. No PR to GOALS.)*
- **G34–G39: the map and component-cube functions** (logged 2026-12-15; found by the map test on the composite's parameter cube, "Composite cubes"; line numbers at `dafa247`). G34, G35, G36, G38 and G39 are also in GOALS `master` (`ca10c84`); G37 is not.
  - **G34:** `cubemod.make_map` with a continuum parameter (`COO_TMP`, `WRM_TMP`, `HOT_TMP`, `HOT_FLX` and `PAH_TAU` tried) stops with `UnboundLocalError: cannot access local variable 'parmap_unit'` (`cafe_helper.py:1337`): a unit is set only for a feature's Wave, Peak, Flux, Sigma and FWHM and for VGRAD.
  - **G35:** `make_map` gives the map the cube's `FLUX` header itself (`cafe_helper.py:1336`), so the two-dimensional map has a third, wavelength axis (`CTYPE3` WAVE) and the extension name `FLUX`, and writing the map's unit changes the loaded cube's `BUNIT` (from Jy/pix to km/s after a map of VGRAD). The map's sky coordinates are right. `make_profcube`'s extensions get the same header, whose wavelength axis is the data cube's and not that of their planes, which are on the model's wavelengths (the `WAVE` extension has the right ones).
  - **G36:** `read_parcube_file` alone, then `make_map('VGRAD')`, stops with `AttributeError: 'cubemod' object has no attribute 'header'` (`CAFE_cube_generator.__init__`), although the parameter cube holds all that a map needs.
  - **G37:** `make_profcube` on a data cube stops with `AttributeError: 'cubemod' object has no attribute 'phot_dict'` (`cafe_helper.py:1250`, since `2063569`, M3). `fit_spec`'s continuum cube is not affected, since `specmod` has it.
  - **G38:** `make_profcube` builds the spectrum, the model's wavelengths and each component's reference flux (`flux0`) from spaxel (0, 0), and uses them for every spaxel. With G37 avoided, the composite stops with `ValueError: zero-size array to reduction operation fmax`, since its (0, 0) has no data; in the benchmark cube, HOT at 3.5 µm comes out 87 times too low in (2, 2) and 1.8 times too high in (4, 4). The PAHs, which do not use `flux0`, are right. A spectrum has only spaxel (0, 0), so `fit_spec`'s continuum cube is right.
  - **G39:** the `'Feat'` option, for one line or PAH, stops with `NameError: name 'param' is not defined` (`cafe_helper.py:1278`): G2, logged 2026-11-14.
  - Fix of G34–G37 (2026-12-16): `make_map` gives a unit to every parameter (K for the temperatures, none for the dimensionless ones); maps and component cubes get a copy of the parameter cube's header without its third axis (`sky_header`), and maps the extension name `IMAGE`; the cube generator takes the data cube's attributes only where it uses them; `cubemod` has `phot_dict`, `None`.
  - Test of G34–G37, no fit (Mac): `maps_test.py` on the composite's parameter cube: all 18 maps run, `COO_TMP`, `WRM_TMP`, `HOT_TMP`, `HOT_FLX` and `PAH_TAU` included, with the parameter cube's values (within 2×10⁻⁸), their units, two axes and the cube's sky coordinates, and the loaded cube's `BUNIT` unchanged; `make_map('VGRAD')` runs from the parameter cube alone. `g37_check.py`: `make_profcube` runs on the benchmark cube. `spectrum_test.py`: R2's continuum cube is identical to before, without photometry, with three photometric points and with the PHOTOMETRY setting, apart from the header's third axis.
  - *(G34–G37 fixed on `dev` 2026-12-16, commit `0b7f445`. No PR to GOALS.)*
  - Fix of G38 (my decision, 2026-12-16): the profiles are built once, on every channel where a fitted spaxel has data, and each spaxel gets its own reference fluxes from its own spectrum (`reference_fluxes`, the lines of `make_cont_profs` moved into a function).
  - Fix of G39 (2026-12-16): the option takes VGRAD and the feature's own parameters, so the profile is shifted as in the fit; a spaxel fitted without the feature stays NaN. `make_profcube` stops with a `ValueError` that names the feature when it is not in the parameter cube (`a2d3a53`).
  - Test of G38 and G39, no fit (Mac, `tests/M7/fixes/item2/`), component cubes of the continuum, HOT (observed and intrinsic), the PAHs, the lines, [Ne II] narrow, [O IV] broad and the 11.24 µm PAH, against each spaxel's own model, built from its own profiles:
    - the benchmark cube: within 9×10⁻⁶ in the 25 spaxels; R2's products are identical (33 of 33 arrays);
    - the composite (513 spaxels): the single features within 0.9% of their peak; the total within 1% in 473 spaxels, and off by more than 1% in 40, 14 of them by more than 10%, at worst 380 times too bright in (22, 20). In 37 of the 40, a component's reference wavelength lies in a gap of the spaxel's spectrum, where the fit normalises it otherwise (G41). In the other three, (12, 7), (16, 23) and (24, 10), the total differs by 3–6% in a few channels, with the same χ²;
    - a misspelt feature name stops before any profile is built (`name_check.py`).
  - Cost: 1,847 s of CPU for the composite's 8 component cubes, since the model is computed once per component and spaxel.
  - *(G38 and G39 fixed on `dev` 2026-12-16, commits `ac8122d`, `887c88a` and `a2d3a53`. No PR to GOALS.)*
- **G40: an optical depth set to exactly 0 after a fit takes the absorption features off its component** (logged 2026-12-15; found by the composite fit with `dafa247`).
  - `check_fit_pars` sets a continuum parameter that ends within 10⁻⁵ of its lower limit to that limit. `get_model_fluxes` dims a component by its optical depth plus that of the absorption features (water ice, HAC, CO₂, CO, silicates and the Gaussian opacities) only when its `_TAU` is above 0 (`cafe_lib.py:732–1002`), so an optical depth moved from, e.g., 4×10⁻⁶ to 0 also removes the absorption features from that component. The stored parameters then no longer give the model the fitter reached, and a child spaxel starts from them.
  - Same in GOALS `master` (`ca10c84`, `cafe_lib.py:715–979` and `:1995`).
  - Failing case, no fit (Mac, `tests/M7/fixes/g40/tau_zero.py`): the composite's spaxel (8, 20) was accepted with `HOT_TAU` = 4.3×10⁻⁶ and `ICE3_TAU` = 1.0, and is stored with `HOT_TAU` = 0: χ² 1,844,913 against the 131,349 of its accepted attempt, 14 times higher. 33 of the 513 fits are stored with a χ² more than 1% above that of the attempt they come from (12 above 10%), among them (15, 15) in the nucleus (18%) and (12, 19) in the ring (68%). With the component optical depths that are exactly 0 set to 10⁻⁶, χ² is the attempt's in 31 of the 33; in (22, 10) and (22, 11), where some of them were already 0 during the kept attempt, it is not. The rerun with `766e3cd` has 34 such fits.
  - Fix (my decision, 2026-12-16): `get_model_fluxes` always computes a component's extinction, so the absorption features dim it also when its `_TAU` is 0 and the model is continuous there. `1 − e^(−τ)` in the mixed geometry becomes `expm1`, since it rounds to 0 at tiny τ. `check_fit_pars` fixes a component's `MIX` and `COV` only when its `_TAU` and every absorption feature are 0. The comment in the nine inpars files says the same.
  - Test, fits (starlight, `tests/M7/fixes/g40/`): the 33 fits refitted from their parents' stored values (the composite's cube, z = 0.0163, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, `default_opt.cafe`, no photometry). The stored χ² equals the kept attempt's within 2×10⁻⁵ in all 33 (before, 1.2% to 14 times higher); 28 keep exactly the composite's parameters; (22, 10) and (22, 11), where an optical depth was already 0 during the attempt, also end with a χ² 6% lower; 29 are accepted, as before; the dust temperatures are in order in all. R2 and the central 5 × 5 have the same attempts and stored values as before; in 8 of the 25 spaxels the stored χ² was 0.2–18% above the fit's, and now equals it. These fits ran before the `expm1` change, which acts only where a component's `_MIX` is above 0: in none of them, among the components with flux.
  - Test, no fit (Mac, `continuity.py`): the model changes in proportion to `_TAU` near 0, where before some channels jumped by up to about 5 times; for `_TAU` above 0 it is the same within 2×10⁻¹⁵.
  - The composite fit stored before the fix: with the new model, the stored χ² of 15 of the 513 fits is still more than 1% off their attempt's (33 before), since an optical depth was at 0 during those attempts; only a refit makes them consistent.
  - *(Fixed on `dev` 2026-12-16, commit `f2229c5`. No PR to GOALS.)*
- **G41: a component's normalisation when its reference wavelength falls in a gap of the spectrum** (logged 2026-12-16; found by G38's test).
  - `get_model_fluxes` scales a component to `_FLX` × `flux0` at its reference wavelength with its profile interpolated there on the model grid (`jX0 = np.interp(log(wave0), logWaveMod, jX)`). The grid has no point inside a gap, so in a gap the profile is interpolated between the gap's two edges, and `_FLX` is not the component's flux at the reference wavelength. The model fits the data as well, but its `_FLX` means something else there, and passes to the spaxels started from it. Same in GOALS `master` (`ca10c84`, `cafe_lib.py:776`, `:817`).
  - Failing case, no fit (Mac, `tests/M7/fixes/item2/gap_reference.py`): in 43 of the composite's 513 spaxels a component with flux has its reference wavelength in a gap. In 37 of them the component cubes of `make_profcube`, whose grid has the other spaxels' channels there, differ from the spaxel's own model by more than 1%, at worst 380 times in (22, 20) (HOT at 3.5 µm and STB at 2 µm).
  - Fix (my decision, 2026-12-16): `CAFE_prof_generator` adds to the model's wavelength grid every reference wavelength that lies within the grid and more than 0.1% from each of its wavelengths, i.e. in a gap. Adding all of them would stop a fit with a channel almost equal to a reference wavelength, found by a fresh review. The grid of a spectrum without such a gap does not change.
  - Test, no fit (Mac, `tests/M7/fixes/item3/g41_check.py`, the composite's stored parameters): the component cubes differ from the spaxel's own model by more than 1% in 6 of the 513 spaxels and by more than 10% in 2 (before, 40 and 14): (22, 20) 49%, (15, 23) 11%, (12, 7) 6.2%, (16, 23) 5.6%, (24, 10) 3.1% and (20, 24) 1.7%. Those parameters were fitted with the old normalisation, so in gap spaxels their `_FLX` are only right after a refit.
  - Test, fits (starlight; the composite's cube, z = 0.0163, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, `default_opt.cafe`, no photometry): the 12 worst gap spaxels, each refitted from its parent's stored values. 9 agree within 1%; (15, 23) differs by up to 3.9%, in 2 channels, (20, 24) by 1.8% and (19, 24) by 1.3%. χ² is within −1.5% and +0.5% of the composite's. 8 are accepted, 9 before: (24, 6) lost its error bars, with χ² 0.5% higher (no action taken, my decision). The dust temperatures are in order in all.
  - What remains (`g41_residual.py`): `get_model_fluxes` shifts the opacities by VGRAD with an interpolation on the model's grid, which smears them across a gap. With VGRAD at 0, four of the six spaxels above agree within 1%, (15, 23) within 1.6% and (22, 20) within 10%.
  - R2 and the benchmark's central 5 × 5 are identical to `blue300_R2` and `blue300_n5`. The fix changes the grid of 127 of the composite's 513 spaxels and of none of the benchmark's 25.
  - *(Fixed on `dev` 2026-12-16, commit `6102407`. No PR to GOALS.)*
- **G42: a broad line component's smallest width** (logged 2026-12-16; found by the narrow [Ne V] and [O IV] of the composite's north-west).
  - `make_feat_pars` sets a width's lower limit in three places (`cafe_helper.py:663–669` at `a2d3a53`). In a spaxel started from a parent, the broad component's is its own starting width, 3 times the resolution, divided by 1.05; in a starting spaxel, and without an upper limit (`EPSGamma_LIN_B = 0`), the resolution divided by 1.05, the narrow component's own limit. Same in GOALS `master` (`ca10c84`, `cafe_helper.py:564–569`).
  - Failing case: in the composite's (17, 18), (16, 19) and (18, 19), [Ne V] 14.32 and [O IV] 25.89 µm are 260–340 km/s wide, and the broad component that takes them cannot be narrower than 385 and 578 km/s ("Composite cubes").
  - Fix (my decision, 2026-12-16): the broad component's minimum width is 2 times the narrow component's starting width, which is the instrumental one, in every case. The narrow component's stays the resolution divided by 1.05.
  - Test (starlight; the composite's cube, z = 0.0163, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, `default_opt.cafe`, no photometry; `tests/M7/fixes/item3/`): 23 spaxels, the three north-west ones and 20 over the nucleus, the inner region and the ring, each refitted from the same start with the code before and after the fix (12–131 free parameters at the first attempt, with the absorption rule's refits).
    - The north-west: the broad [O IV] goes from 578 km/s to 456 (17, 18), 408 (16, 19) and 405 km/s (18, 19), and the χ² within 500 km/s of the line falls by 37%, 54% and 51%. The broad [Ne V] hardly changes: 398 → 400 and 385 → 357 km/s, and in (18, 19) it still fits the continuum (3,523 km/s wide). The narrow components stay at 0, and the blue wings stay without a component.
    - All 23 have error bars before and after. χ² after over before: median 0.9998; more than 1% higher in (17, 18) (1.0%), (18, 16) (1.2%) and (14, 18) (4.9%: another dust solution, HOT_TMP at 1521 K instead of 252 K), and nowhere more than 1% lower.
    - Of the 227 broad components with flux, 57 ended at the old limit of 2.86 times the narrow width, and 43 end at the new one of 2 (32 of the ring's 88). 16, all in spaxels that start afresh, had ended narrower than 2 times; none does now. The median width over the narrow one's goes from 11.85 to 11.84 in the nucleus, 5.75 to 4.94 in the inner region and 2.86 to 2.34 in the ring.
    - The dust temperatures are in order in all.
  - R2 (`g42_R2`): χ² 285,794 (285,781 before), the temperatures within 0.2 K; only Humphreys β's broad component changes, with 1.5 times its flux. The benchmark's central 5 × 5 (`g42_n5`): 25 of 25 accepted in 29 attempts (31 before); χ² is within 1% in 19 spaxels, and its changes range from −9.4% in (0, 1) to +4.5% in (0, 2) (no action taken, my decision); HOT_TMP changes by more than 5 K in 7. The dust temperatures are in order in all.
  - *(Fixed on `dev` 2026-12-16, commit `141c15d`. No PR to GOALS.)*
- **G13: `save_asdf` uses an undefined `self`** (logged 2026-11-15; found by the static name check). `cafe_io.save_asdf(cafe, …)` writes to `self.cafe_dir + "output/last_unnamed_cafefit.asdf"` when `file_name` is None (`cafe_io.py:1138`, GOALS code, 2023), so that call raises a `NameError`; it would also write into the repo's `CAFE/output/`. `save_products` always passes `file_name`, so the normal workflow is not affected. Not fixed.
- **G12: the single extraction's metadata records the background annulus from the keywords** (logged 2026-11-15; found by reading). `meta_dict` (`creta.py:351–353` at `8177bb6`) takes `bkg_r_in` and `bkg_an_w` from the keywords `r_ann_in` and `ann_width` (default `None`), not from the parameter file's values (`r_in`, `width`). Metadata only.
  - Failing case (real single extraction, `single_all_bkgmeta.txt` = `single_all.txt` with `r_ann_in = 0.8`, `ann_width = 0.3`, background subtraction off; on `eb89a4f`): the metadata string in the `.fits` table header records `'bkg_r_in': None, 'bkg_an_w': None`.
  - **Fixed on `dev`**, commit `1fc4f5a` (2026-11-15, with the co-author trailer): `"bkg_r_in":r_in, "bkg_an_w":width`, the values read from the parameter file (arcsec) and used for the background subtraction.
  - Rerun (`g12_meta.py`): 0.8 and 0.3 for `single_all_bkgmeta`, 0.0 and 0.0 for `single_all`; data and `_cube.fits` bit-identical to `after_single_all` in both. Smoke test: 0 failed. The grid's metadata writes fixed values (no background subtraction in the grid), which is right.
  - The keywords `r_ann_in` and `ann_width` now have no effect at all: for the API clean-up, with the other keywords the parameter file overrides (see G5).
- **G7: the grid extraction calls `plt.cm.get_cmap`** (logged 2026-11-15; `creta.py:1055`), which matplotlib 3.9 removed (`cafe-dev` has 3.11.2; `cafe-legacy`'s 3.8.2 still has it). In `cafe-dev` the grid run stops there with an `AttributeError`, after the photometry. It only picks the colours of the grid plot; `plt.get_cmap('hsv', n)` works in both. This breaks the normal workflow on the current stack.
  - **Fixed on `dev`**, commit `d41e6b1` (2026-11-15): `plt.get_cmap('hsv', …)`, the same colours in matplotlib 3.8.2 and 3.11.2, with no deprecation warning in either. Failing case first: the `cafe-dev` grid run on `56b4c75` stops at `creta.py:1055` with the `AttributeError`.
- **G8: the grid extraction reads the photometry columns `xcenter`/`ycenter`** (logged 2026-11-15; `creta.py:1092–1093`), which photutils 3.0 renamed `x_center`/`y_center`. photutils 3 still maps the old names on the table, with a deprecation warning, but not on a table row, which is what CRETA indexes. So in `cafe-dev` the grid run stops with `KeyError: 'xcenter'`. The values become the sub-cubes' `.xys`. This breaks the normal workflow on the current stack.
  - **Fixed on `dev`**, commit `1e66caf` (2026-11-15): `xx, yy = all_aps[i][j].positions[grid_point_idx]`, the same values from the aperture itself, with any photutils version (checked: the aperture positions equal the table's centre columns in 1.10.0 and 3.1.1). The grid stores them in `.xys`, which nothing downstream in the grid reads. Failing case first: the `cafe-dev` grid run on `d41e6b1` stops at `creta.py:1092` with `KeyError: 'xcenter'`.
  - Tests for G7, G8 and the PSF path (real NGC7469 grid, `grid_dev_compare.py`): 18/18 checks pass.
    - `cafe-dev`, with no test-side stand-ins: the grid extraction runs. Its outputs are bit-identical to the run with the stand-ins (`g4_run_dev.py`), `_cube.fits` too, and the D6 grid checks pass (with `stitch_band = ch1-short` each spaxel is the default × one constant, 0.58–1.74, spread ≤ 9×10⁻¹⁶; ch1-short keeps its own flux).
    - `cafe-legacy`: the outputs are bit-identical to those at `5c7085a` and at `be4201c`, `_cube.fits` too.
    - Smoke test: 0 failed.

## Test records

### M2 — Bugs in the synced version (GOALS)

- **First step once I approve M2:** list which bugs from the M1 report (`reports/M1_py_differences_2026-11-05.md` in the work folder) and from "Candidate issues to verify in M1" are in the synced version (`legacy-2026-11` = GOALS `master`), and which exist only in my local changes. *(Done 2026-11-06: `reports/M2_bug_list_2026-11-06.md` in the work folder, items #1–#18 = a1–a18. Scope decided the same day; see "Decisions".)*
- **Scope (2026-11-06):** fix #1, #2, #3, #4, #5 and #9 on one branch from `upstream/master`, one commit per fix. Tests stay in the work folder; the PR contains only the fixes. *(Fixes done 2026-11-06 on branch `m2-fixes-2026-11`, worktree `cmp/m2-fixes` in the work folder: 6 commits `151ea38`..`40cac7c` on `7299306`, 4 files, +17/−17. Checked by reading and the import smoke test. Full diff in `reports/M2_m2-fixes-2026-11.diff`. All 10 hunks approved line by line. Pushed to my fork with my OK. PR opened with my OK: https://github.com/GOALS-survey/CAFE/pull/100. I merged it on 2026-11-06 (merge commit `3147e2a`), and my fork's `master` was synced to it with my OK.)*
- **Second GOALS round (2026-11-06):** fix #8, #12, #14 and #17 on branch `GOALS-small-fixes-2026-11` from `upstream/master` (`3147e2a`), one commit per fix. Checked by reading, a static check and the import smoke test, with no data runs. Then the full diff for my line-by-line review. Not pushed. *(Fixes done 2026-11-06 in worktree `cmp/GOALS-small-fixes`: 4 commits `a2d2ba1`..`f76a4c0` on `3147e2a`, 4 files, +16/−24, 6 hunks. Static checks and the smoke test pass. Diff in `reports/GOALS-small-fixes-2026-11.diff`. All 6 hunks approved line by line. Pushed to my fork with my OK. PR opened with my OK: https://github.com/GOALS-survey/CAFE/pull/101. I merged it on 2026-11-06 (merge commit `788be50`). The worktree, local branch and stale ref are removed.)*
- **Last GOALS round (2026-11-06):** fix #13, #6 (temporary) and #7 on branch `GOALS-physics-fixes-2026-11` from `upstream/master` (`788be50`), one commit per fix. Checked by reading, a static check and the import smoke test, with no data runs. Then the full diff for my line-by-line review. Not pushed. #11 waits for M3, together with `norm_factor`. *(Fixes done 2026-11-06 in worktree `cmp/GOALS-physics-fixes`: 3 commits `02fae32`..`f3d81f2` on `788be50`, 3 files, +10/−4, 3 hunks. At my request, the #7 formula keeps its multi-line layout and the outdated "Should add integrated gauss" comment is dropped (amended from `70002f2`, `32ba98f`, `11b8c65`). Checks and the smoke test pass. Diff in `reports/GOALS-physics-fixes-2026-11.diff`. All 3 hunks approved line by line. Pushed to my fork with my OK. PR opened with my OK: https://github.com/GOALS-survey/CAFE/pull/102. I merged it on 2026-11-06 (merge commit `ca10c84`).)*

#### Results recorded with the commands

**Smoke test on the M2 fix branch** (worktree `cmp/m2-fixes` in the work folder; removed 2026-11-06 after the merge)
```
cd /Users/tanio/pywork/cafe_work
env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/m2-fixes ~/miniforge3/envs/cafe-dev/bin/python scripts/smoke_import.py /Users/tanio/pywork/cafe_work/cmp/m2-fixes
```
Result 2026-11-06: 18/18 import, 0 failed. The output is identical to `logs/smoke_sync-local.txt` apart from the path (`logs/smoke_m2-fixes.txt`).

**Static checks and smoke test on the second GOALS round** (worktree `cmp/GOALS-small-fixes` in the work folder; removed 2026-11-06 after the merge)
```
cd /Users/tanio/pywork/cafe_work
env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python tests/GOALS-small-fixes/static_checks.py cmp/GOALS-small-fixes
env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/GOALS-small-fixes ~/miniforge3/envs/cafe-dev/bin/python scripts/smoke_import.py /Users/tanio/pywork/cafe_work/cmp/GOALS-small-fixes
```
`static_checks.py` scans all of CAFE and CRETA for the pattern behind each fix, and checks that `cafe_lib.py` parses to the same AST as on `upstream/master`. Result 2026-11-06, before the fixes: 1 try/except in `cafe_grinder`, 5 remove-while-iterating loops (all in `creta.py`), 1 live `ipdb`, 4 SyntaxWarnings; nothing else. After the fixes: 0 of each, and the AST is identical. Smoke test: 18/18 import, 0 failed. The output is identical to `logs/smoke_m2-fixes.txt` apart from the path, except that the four `'\,'` SyntaxWarnings are gone (`logs/smoke_GOALS-small-fixes.txt`).
**Checks and smoke test on the last GOALS round** (worktree `cmp/GOALS-physics-fixes` in the work folder; removed 2026-11-06 after the merge)
```
cd /Users/tanio/pywork/cafe_work
env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/GOALS-physics-fixes ~/miniforge3/envs/cafe-dev/bin/python tests/GOALS-physics-fixes/static_checks.py cmp/GOALS-physics-fixes
env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/GOALS-physics-fixes ~/miniforge3/envs/cafe-dev/bin/python scripts/smoke_import.py /Users/tanio/pywork/cafe_work/cmp/GOALS-physics-fixes
```
`static_checks.py` checks three things, with no data read:
- the `x/(1.*y)` pattern of #13 anywhere in CAFE or CRETA;
- that the fitting-sequence image of #6 is a `nansum` over all channels;
- that the #7 line strength, evaluated on three synthetic lines, equals the `line_table` formula and the integral over frequency of CAFE's own `gauss_prof` (known truth).

Result 2026-11-06:
- Before the fixes, all four checks fail: the old strength was off by a factor of about 10¹⁸.
- After the fixes, all pass. The new strength over the `line_table` formula is exactly 2√(2 ln 2)/2.35482 = 1 + 1.9e-8, because `save_asdf` and `gauss_prof` use the rounded 2.35482. The new strength over the `gauss_prof` integral is 0.9999 (narrow-line approximation and `gauss_prof`'s sampled profile).
- Smoke test: 18/18 import, 0 failed. The output is identical to `logs/smoke_GOALS-small-fixes.txt` apart from the path (`logs/smoke_GOALS-physics-fixes.txt`).

### M3 — My local changes

- **Group 1 (I/O and products) done 2026-11-14** on `dev`, 4 commits `6d62e73`..`2263c17` (with the co-author trailer):
  - 1a `read_spec(flux_scale=…)`;
  - 1b `read_spec(ignore_DQ=…)`, fixed to `np.zeros_like(masks)`;
  - 1c `fitParsErr` in the `.asdf`;
  - 1d extinguished and intrinsic contcube profiles, with distinct keys and `'fCON'`.
  - 1e (`read_cretacube` `nz`, no effect) skipped as planned.
  - Tests in `tests/M3/` (work folder) all pass; failing cases first, including the local version for 1b and 1d.
- **Group 2 (photometry) done 2026-11-14** on `dev`, after my decision on D2 (option C). 4 commits `2063569`..`d7f07bb` (with the co-author trailer):
  - 2a: the contcube is built on the fit's model grid with photometry (`make_profcube` passes the fit's `phot_dict`);
  - 2b: `fFTS0` in `CompFluxes_0`;
  - 2c: the `cafeplot` y-range includes the photometry;
  - 2d + 2e (one commit, so that no step leaves the weights computed but unused): the weights R₀·Δλ/λ (option C), computed once per fit in `cafe_grinder` in five lines with `np.gradient`, applied in `chisquare`.
  - Tests in `tests/M3/` (work folder) all pass. The failing cases were run first, including the local un-sort on NumPy 1.26.
  - Commit 4 redone the same day under CLAUDE.md §8: it was `57a8bf7`, with the 47-line `calc_phot_weights`. The weights are the same bit for bit in 2,001 cases, on NumPy 2.5.4 and 1.26.2.
  - Simplification check of groups 1–2 (2026-11-14): nothing else in the ported lines has a simpler form worth a change. Left as they are: `ignore_DQ == True` (1b; the file's own idiom, as `trim == True`) and the named `fFTS_0` (2b; like its neighbours `fDST_0`, `fSRC_0`).
  - Real fits with photometry (2026-11-14): the tutorial spectrum with `inpars_jwst_miri_AGN.ini` and 5 points (the 3 test points plus the 2 FAKE points of my notebook; `inputs/phot5_obs.txt`).
    - With the shipped `photometry_opt.cafe` (`DoFilter = True`): broken by GOALS bug G3. The fit drove the model to about 0 (spectral χ²/N = 1.6×10⁷; model photometry 0).
    - Also run with `DoFilter = False` (`inputs/opt_fitphot.cafe`), so that group 2 is tested end to end. Spectral χ²/N = 20,690, as in the fixture fit without photometry (≈ 21,000). Weights 870–2,300.
    - In that fit, the photometry adds 8.4×10⁵ to χ², against 2.0×10⁸ from the spectrum (0.4%), so the spectrum still decides the fit. The model is 18× and 109× below PACS70 and PACS160 (cold and cirrus dust are fixed to 0 in this inpars file), and 2.5–2.9× above the two near-IR points. This is the error-floor question under "Awaiting my OK".
  - Not pushed. The G3 and G1 fixes are on `dev` (see "GOALS bugs found after M2"). Group 3 waits for my go-ahead.
- **Spectral error floor** (my decision 2026-11-15, see "Decisions") on `dev`, commit `1f6bca0` (with the co-author trailer):
  - `cafe_grinder` hands `chisquare` the spectral uncertainties sqrt(unc² + (f·F)²), with F the observed flux and f = `SPEC_UNC_FLOOR` from `[FIT OPTIONS]`: 0.01 in the three shipped opt files, and 0.01 for opt files without the option. `check_fit_pars` and the products keep the quoted uncertainties.
  - Test `tests/M3/test_spec_unc_floor.py` (synthetic, no fit): failing case first, 6 of 23 checks fail on `31d84a7` (the fit got the quoted errors whatever the floor, and the opt files had no such option); after the change, 23/23 pass.
  - The M3 suite (1a–1d, 2a–2c, 2de, G1, G3) passes, and the smoke test imports 18/18.
  - Synthetic known-truth fit with `photometry_opt.cafe` (floor 0.01 from the opt file): the parameters, parcube, contcube, `.asdf`, `_fitpars.ini`, figure and PAH table are identical to the work-folder variant at 1% run on the code before the change. The line table has the same rows; two empty rows (lines not fitted) come out in a different order, as they already did between the earlier runs.
  - Recovery at 1% (true mismatch 1.5%): COO_TMP +0.9%, WRM_TMP +1.4%, COO_TAU −8.5%, WRM_TAU +3.4%, STB_TAU −4.2%; far-IR bands (70–250 µm) / truth 0.982–0.995. Photometry's share of χ² 10.5%; spectral χ²/N 1.53 with the floored errors.
  - The fallback is kept: opt files without the option get 0.01.
- **Group 3 (`norm_factor` and #11, D3a–e) started 2026-11-15:** D3 shown to me (options, current behaviour, recommendation). `dev` pushed with my OK (`f45a02b`→`1523059`). Decided 2026-11-15 (see "Decisions"); two commits, `fit_spec` then `fit_cube`, each shown and approved before the next.
  - Done as **one commit, `476c6ef`** (with the co-author trailer): `fit_spec` and `fit_cube` both fit through `cafe_grinder`, so the simplest form (CLAUDE.md §8) is one change there, which covers both, `init_parcube` and the neighbour initialisation. `cafe_grinder` divides the spectrum and photometry by the spectrum's median |flux|, scales the line/PAH peaks (value, min, max) and `cont_profs['flux0']` to match, and scales the peaks (with stderr) and `flux0` back after the fit, with a 7-line helper `scale_peaks`. Everything outside the fit stays physical.
  - Test `tests/M3/test_normalisation.py` (synthetic, no fit): failing case first, 17 of 33 checks fail on `6e81bfe`; after the change, 33/33 pass. Tests 2de and `test_spec_unc_floor.py` adapted to the normalised fit (their stubs now give `cont_profs` and a `Parameters` object, and expect the data divided by n). The M3 suite and the smoke test (18/18) pass.
  - Inputs (`scale_inputs.py`): for the tutorial spectrum at k = 10⁻⁴, 10⁴ and 1.0000001, what the fit sees equals k = 1 to 2×10⁻¹⁶ (spectrum, errors, `flux0`) and 10⁻¹³ (initial values); the bounds are identical.
  - 1D fits at k = 10⁻⁴, 1, 10⁴: χ²/N 21,723, 21,880, 21,687 (before: 77,611, 21,659, 23,950); line/PAH peaks at 0: 6, 7, 6 (before: 57, 8, 8). The products agree exactly with profiles rebuilt from the physical spectrum (contcube vs compdict fCON, ratio 1.0).
  - Cube (`cube_scale.py`, the 3×3 M1 grid cube) at k = 10⁻⁴, 1, 10⁴: all 9 spaxels fit in each. The first spaxel's MIN/MAX are identical across k (parcube fully physical); the other spaxels' bounds differ by ~10⁻³, because they are set around their neighbours' results, which differ.
  - The fits at different k are not identical, although their inputs agree to rounding: the fit amplifies rounding-level differences (see "Biases", 2026-11-15). A repeat at k = 1 is bit-identical; k = 1.0000001 gives STB_FLX 3.7×, COO_TMP +13%, peaks 5.4% (median), χ²/N −1.4%. So the fit is independent of the source's flux level in its inputs, not in its fitted values.
  - Changed in review: the comment says the fit does not depend on the source's flux level (it said "flux units"), and the helper's docstring says the peaks are in Jy. Amended as `476c6ef` (it was `91475a3`, not pushed); the amended hunk is shown to me before the push.
- **Group 4 (`cafe_helper` physics choices D4, D5) started 2026-11-15:** shown to me with the options, the current behaviour and a recommendation (see "Awaiting my OK"). `dev` pushed with my OK (`1523059`→`7880a8d`, 5 commits, all mine, each with the co-author trailer). Decided 2026-11-15: D4 (a) and D5 (a), dev kept; my local versions are not brought in. **Group 4 done, with no code change.**
- **Group 5 (CRETA `stitch_to_shortest`, D6) started 2026-11-15:** shown to me with the options, the current behaviour and a recommendation (see "Awaiting my OK"). Changed the same day to one general option for the reference band (see "Decisions").
  - Done as commit `be4201c` (with the co-author trailer), +18/−21 in `creta.py`, `cube_preproc.py` and the two generic parameter files. `stitch_band` in the parameter file names the reference band as in `cubes` (default: the last). `stitchSpectrum` multiplies band idx by `prod(ratios[idx:]) / prod(ratios[ref:])`. Single and grid extraction both pass the reference. The grid now stitches its last band like the others; it used to append it unstitched, which assumed the last band was the reference. `stitch_to_shortest` is not ported.
  - Test `tests/M3/test_stitch_band.py` (synthetic bands with known factors; all overlapping, one gap, two gaps, no valid data in one overlap; every reference band): failing case first, 25 of 26 checks fail on `087c0a1`; after the change, 26/26 pass. That includes, with the last band as reference and no gaps, output bit-identical to `087c0a1`.
  - Real extractions (`stitch_run.py`, `stitch_compare.py`; the 12 NGC7469 MIRI cubes, a 0.5″ aperture and a 3×3 grid of 0.5″ spaxels), before and after the change: 17/17 checks pass.
    - Default, all 12 bands: single and grid outputs bit-identical to before, `_cube.fits` products too.
    - `stitch_band = ch1-short`: each stitched spectrum (and its errors) is the default one times one constant (spread ≤ 9×10⁻¹⁶), and ch1-short keeps its own flux.
    - ch2-medium left out (a gap): the default changes only the bands before the gap, by one common factor (the chain from ch2-long to ch4-long). The bands from ch2-long on are bit-identical.
    - A name not in `cubes` stops the extraction with `ValueError: 'ch2-mediun' is not in list`.
  - The grid extraction runs only in `cafe-legacy`: in `cafe-dev` it fails before reaching the stitching (G4). The single extraction ran in `cafe-dev`. Smoke test: 0 failed.
  - Next: fix G4 on `dev`; G5 and G6 stay logged for later (my decision, 2026-11-15).
- **G4 fixed on `dev`** (my request, 2026-11-15): commit `5c7085a`; tests and the two further grid failures it uncovered (G7, G8) under "GOALS bugs found after M2".
- **`dev` pushed** 2026-11-15 with my OK (`7880a8d`→`beb8cf6`, the 5 commits shown to me).
- **The M3 list is done, apart from the `DESIGN.md` update** (checked 2026-11-15 against `reports/M3_plan_2026-11-14.md`): groups 1–5 done (1e skipped as planned), D1–D8 decided, and the spectral error floor added.
- **The grid extraction runs in `cafe-dev`** (my request, 2026-11-15): G7, G8 and the PSF-path half of G4 fixed on `dev`, 3 commits `56b4c75`, `d41e6b1`, `1e66caf` (with the co-author trailer); details and tests under "GOALS bugs found after M2".
- **`DESIGN.md` updated for all M3 changes** (2026-11-15, the last M3 step): the opt-file option, `read_spec`/`read_phot`, the normalisation, error floor and photometric weights in `cafe_grinder`, the products, a new section on CRETA's extraction and stitching (with the photutils dependence), and a list of the M3 commits. Updated again 2026-11-15 with G6, G9 and G5 and the cube flow's "M4 target" (my request). Waiting for my review. Not pushed.
- **Before M3 is marked complete: G5 and G6** (my request, 2026-11-15).
  - G6 fixed on `dev`, commit `82539c1`. G9 fixed, commit `744dc2a` (a typo fix: `r` was meant to be `r_ap`). G5 option (a), commit `8177bb6` (my decision). Details under "GOALS bugs found after M2". G9 and G5 wait for my approval. Not pushed.
  - The "CRETA aperture-correction path" item (G10, G11 and G11's two related problems) stays open, to be fixed and tested end to end together once CRETA's PSF cubes are found (my decision, 2026-11-15).
  - `dev` pushed 2026-11-15 with my OK (`beb8cf6`→`1926c7b`, 12 commits).
  - G12 fixed on `dev`, commit `1fc4f5a` (my request, 2026-11-15); details under "GOALS bugs found after M2". `DESIGN.md`'s M3 list gets it.
  - Naming rule (CLAUDE.md §9, my decision 2026-11-15) applied: `r_in` and `width` in `singleExtraction` renamed `bkg_ann_r_in` and `bkg_ann_width`, commit `2297264` (8 lines; no change in behaviour). The generic names that M3's commits introduced were listed with proposed names ("Awaiting my OK"); decided 2026-11-15 (see "Decisions") and applied, one commit per file area:
    - CRETA, commit `5b0b051`: `ref_band` and `stitchSpectrum`'s `ref` → `stitch_ref_idx`; `ratio` → `band_to_ref_multiplier`; `xx, yy` → `x_center_pix, y_center_pix`. Tests: the five real extractions (`single_all`, `single_all_ch1s`, `single_gap`, `grid_all`, `grid_all_ch1s`) give the same files as on `45a06f8` (FITS data and metadata, `.csv`, parameter-file copy), and `test_stitch_band.py` passes 26/26.
    - First CAFE commits (`dd2c22e`, `b4d547a`, both bit-identical on the seeded real fit) replaced the same day under the naming rule's addition (my decision): `par` stays `par`; `scale_peaks` takes `spec_norm_factor` and divides by it; `wave` and `R_0` stay, with the original comment. History rewritten from `5b0b051` (local commits only).
    - `a763bd4` (`scale_peaks` dividing by `spec_norm_factor`) replaced the same day (my decision): `scale_peaks(params, scaling_factor)` multiplies the peaks (value, bounds, stderr) by `scaling_factor`; the calls are `scale_peaks(params, 1 / spec_norm_factor)` going in and `scale_peaks(result.params, spec_norm_factor)` coming back; `par` stays. History rewritten again from `5b0b051` (local commits only). Its seeded run had moved the fit's end point; that run used the fake-photometry setup, so it showed only that the fit moved, not which end point is better (CLAUDE.md §10).
    - CAFE fit driver, commit `2ae9cb4` (`cafe.py`): `factor` → `scaling_factor` (`scale_peaks`); `norm` → `spec_norm_factor`, `k, v` → `comp_name, comp_flux0`, `floor` → `spec_unc_floor`, `spec_fit` → `spec_with_unc_floor`, `s` → `spec_phot_sort_idx`, `dl` → `spec_phot_delta_wave` (`cafe_grinder`); `par`, `wave` and `R_0` stay. The arithmetic is as before the renames.
    - CAFE output, commit `7f2988c` (`cafe_io.py`, was `b113094`): `p` → `par` in the `fitParsErr` comprehension.
    - Static check (`static_names.py`; stdlib `ast`, `symtable`, `tokenize`, as no linter is installed) of `scale_peaks`, `cafe_grinder`, `save_asdf`, `stitchSpectrum`, `singleExtraction` and `gridExtraction`: no undefined names, no leftover old names, no shadowing by an M3 name, and every M3 name bound once. In `cafe_grinder`, `spec` and `phot` are rebound on purpose to their normalised copies (the caller's dicts are not changed, except that `phot['weight']` is written into the caller's photometry dict before the rebinding; nothing in the products uses it), and `params` as before M3. The other hits are older code: G13 (below); `gridExtraction` reads `PSF_all` before it is set (G10, in the aperture-correction item); keyword arguments overwritten from the parameter file (API clean-up); local `time`, `user`, `preprocess` and a local import of `drude_int_fluxes` shadowing module names; generator-expression variables reusing loop-variable names.
    - Functional check against `45a06f8` (setup: `NGC7469_SingleExt_r1.5as_MIRI.dat`, z = 0.0163; shipped `inpars_jwst_miri_AGN.ini` and `photometry_opt.cafe`; the 5 fake points of `inputs/phot5_obs.txt`: IRAC1 3.55 µm 0.08 ± 0.008 Jy, PACS70 30 ± 3 Jy and PACS160 15 ± 1.5 Jy (synthetic M3 test points), FAKE1 2.5 µm 0.08 ± 0.01 Jy and FAKE2 32 µm 3.0 ± 0.2 Jy (from my notebook's `NGC7469_phot.dat`); 92 parameters free at the end; `PYTHONHASHSEED=0`): all 7 products bit-identical (`rename_compare.py`, 7/7). The synthetic M3 suite passes, 0 FAIL lines. Smoke test: 0 failed.
    - Tests (real single extractions, `cafe-dev`; `g12_meta.py`): with background subtraction on (`single_all_bkgsub.txt`: `r_ann_in = 0.8`, `ann_width = 0.3`), the output after the rename is bit-identical to the code before it (`7396590`, worktree `cmp/rename_before`), data, `_cube.fits` and metadata string; `single_all_bkgmeta` and `single_all` likewise against the G12 runs. Smoke test: 0 failed.
      - Command of the after run (moved from the brief's "Commands"; the before run used the removed worktree `cmp/rename_before`):
        ```
        cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python stitch_run.py /Users/tanio/Sync/pywork/CAFE single single_all_bkgsub.txt rn_after_bkgsub   # rename; rn_before_bkgsub with PYTHONPATH and checkout /Users/tanio/pywork/cafe_work/cmp/rename_before (7396590); likewise rn_after_bkgmeta, rn_after_single_all
        ```
- **M3 complete** (my decision, 2026-11-15). Everything in `reports/M3_plan_2026-11-14.md` is done or decided, `DESIGN.md` covers the M3 changes, and every M3 commit is approved. `dev` pushed to my fork with my OK (`1926c7b`→`6b9136c`, 10 commits). Carried over, not part of M3:
  - the "CRETA aperture-correction path" item (G10, G11 and its two related problems), to be fixed and tested end to end once CRETA's PSF cubes are found;
  - G13 (`save_asdf`'s undefined `self`);
  - the clean-up list, now M7 (dead and commented-out code, generic names, keywords the parameter file overrides, the line table's row order);
  - M4 to M7 (split 2026-11-15) each start only after my approval (CLAUDE.md §1).
- **GOALS round for G3 and G1 (2026-11-14).** Branch `GOALS-photometry-fixes-2026-11` from `upstream/master` (`ca10c84`), in the worktree `cmp/GOALS-photometry-fixes` (work folder). 2 commits, mine, no co-author trailer; 2 files, +3/−2, 2 hunks:
  - `f44f96e` G3: `synphot` puts the f_λ conversion into its own array (`flux_lam`). Rebinding `flux` instead would leave the input unchanged but still compound inside the loop (checked).
  - `c0bd2c6` G1: `read_phot` sorts the table by wavelength.
  - Failing cases first, on the branch: test G3 failed 3/3 before and passes 3/3 after, in `cafe-dev` and `cafe-legacy`; test G1 failed 2 of 3 checks before and passes 3/3 after. Smoke test: 18/18, the same output as the last GOALS round apart from the path.
  - Real fit on the branch with `photometry_opt.cafe` (`DoFilter = True`) and the 5 points: it converges. Spectral χ²/N = 20,700, as without photometry; model photometry 0.28, 0.26, 3.65, 1.80 and 0.17 Jy. GOALS has no photometry weights (D2), so the photometry adds 1,130 to a χ² of 2.0×10⁸.
  - Commands of the three runs on the branch (moved from the brief's "Commands"; they use the removed worktree, so they no longer run):
    ```
    cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/GOALS-photometry-fixes ~/miniforge3/envs/cafe-dev/bin/python test_G3_synphot_dofilter.py /Users/tanio/pywork/cafe_work/cmp/GOALS-photometry-fixes
    cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/GOALS-photometry-fixes ~/miniforge3/envs/cafe-dev/bin/python test_G1_unsorted_phot.py /Users/tanio/pywork/cafe_work/cmp/GOALS-photometry-fixes out/G1_goals_after
    cd /Users/tanio/pywork/cafe_work/tests/M3/out/realfit_phot5_goalsfix && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/GOALS-photometry-fixes ~/miniforge3/envs/cafe-dev/bin/python ../../realfit_phot5.py /Users/tanio/pywork/cafe_work/cmp/GOALS-photometry-fixes
    ```
  - Diff in `reports/GOALS-photometry-fixes-2026-11.diff`; draft PR title and description in `reports/PR_GOALS-photometry-fixes-2026-11_body.md` (work folder).
  - Not sent to GOALS (no more GOALS PRs; CLAUDE.md §2). Cherry-picked onto `dev` as `88d648b` (G3) and `39c930a` (G1), with the same changed lines.
  - The local branch is deleted; it was never pushed. Its worktree folder `cmp/GOALS-photometry-fixes` is detached at `c0bd2c6` and kept until I OK its removal. *(Removed 2026-11-27 with my OK: it held nothing that is not on `dev`, where its two commits are `88d648b` and `39c930a`.)* The draft PR text in `reports/` is obsolete.
  - On `dev` (`39c930a`): all M3 tests plus G1 and G3 pass (69 checks, with 2de and G3 also in `cafe-legacy`). Smoke test: 18/18, unchanged.
  - Real fit on `dev` with `photometry_opt.cafe` and the 5 points: it converges in 4,296 steps. Spectral χ²/N = 21,060; model photometry 0.27, 0.24, 3.41, 1.32 and 0.11 Jy.
  - With the D2 weights, the photometry adds 1.08×10⁶ to a χ² of 2.04×10⁸ (0.5%). Compared with the same fit without weights (on the GOALS branch), the photometry's unweighted χ² falls from 1,130 to 948, and the spectral χ² rises by 1.7%. The far-IR points are still 22× and 131× above the model: the error-floor question, and cold and cirrus dust are fixed to 0 in this inpars file.

#### Commands

**M3 shared fixture and tests** (work folder; code on `PYTHONPATH`, `cafe-dev`)
```
cd /Users/tanio/pywork/cafe_work/tests/M3/fixture
env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../make_fixture.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3/out/1a && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../test_1a_flux_scale.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3/out/1b && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../test_1b_ignore_DQ.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_1c_fitParsErr.py /Users/tanio/Sync/pywork/CAFE out/1c
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_1d_contcube.py /Users/tanio/Sync/pywork/CAFE out/1d /Users/tanio/pywork/cafe_work/cmp/local-wip
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_2a_profcube_phot.py /Users/tanio/Sync/pywork/CAFE out/2a
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_2b_fFTS0.py /Users/tanio/Sync/pywork/CAFE out/2b
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_2c_plot_ylim.py /Users/tanio/Sync/pywork/CAFE out/2c
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_2de_phot_weights.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/local-wip ~/miniforge3/envs/cafe-legacy/bin/python test_2d_local_unsort.py
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_G1_unsorted_phot.py /Users/tanio/Sync/pywork/CAFE out/G1
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_G3_synphot_dofilter.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3/out/realfit_phot5 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../realfit_phot5.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3/out/realfit_phot5_nofilter && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../realfit_phot5.py /Users/tanio/Sync/pywork/CAFE /Users/tanio/pywork/cafe_work/tests/M3/inputs/opt_fitphot.cafe
cd /Users/tanio/pywork/cafe_work/tests/M3/out/realfit_phot5_dev_fixed && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../realfit_phot5.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3/out/weighting/W2246_C && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../weighting_W2246.py /Users/tanio/Sync/pywork/CAFE C
cd /Users/tanio/pywork/cafe_work/tests/M3/out/weighting/W2246_B && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../weighting_W2246.py /Users/tanio/Sync/pywork/CAFE B
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python floor_rule.py out/weighting/W2246_C/summary.npz
cd /Users/tanio/pywork/cafe_work/tests/M3/out/weighting/W2246_Cfloor && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../weighting_W2246.py /Users/tanio/Sync/pywork/CAFE Cfloor 0.056
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python synth_make.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3/out/synth/C && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../synth_fit.py /Users/tanio/Sync/pywork/CAFE C
cd /Users/tanio/pywork/cafe_work/tests/M3/out/synth/Cfloor && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../synth_fit.py /Users/tanio/Sync/pywork/CAFE Cfloor
cd /Users/tanio/pywork/cafe_work/tests/M3/out/synth/Cscale && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../synth_fit.py /Users/tanio/Sync/pywork/CAFE Cscale
cd /Users/tanio/pywork/cafe_work/tests/M3/out/synth/Cfloor_0.0075 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../synth_fit.py /Users/tanio/Sync/pywork/CAFE Cfloor 0.0075
cd /Users/tanio/pywork/cafe_work/tests/M3/out/synth/Cfloor_0.03 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../synth_fit.py /Users/tanio/Sync/pywork/CAFE Cfloor 0.03
cd /Users/tanio/pywork/cafe_work/tests/M3/out/synth/Cfloor_0.01 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../synth_fit.py /Users/tanio/Sync/pywork/CAFE Cfloor 0.01   # run on 31d84a7, before the floor option
cd /Users/tanio/pywork/cafe_work/tests/M3/out/synth/dev_floor_0.01 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../synth_fit.py /Users/tanio/Sync/pywork/CAFE C   # 1f6bca0: the floor from photometry_opt.cafe
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python synth_compare.py C Cfloor_0.0075 dev_floor_0.01 Cfloor Cfloor_0.03 Cscale
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_spec_unc_floor.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3/out/scale/k_1e-4 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../scale_dep.py /Users/tanio/Sync/pywork/CAFE 1e-4   # likewise k_1 with 1, k_1e4 with 1e4
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python scale_compare.py k_1 k_1e-4 k_1e4
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_normalisation.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3/out/scale/inputs_check && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../scale_inputs.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3/out/scale/norm_k_1e-4 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../scale_dep.py /Users/tanio/Sync/pywork/CAFE 1e-4   # likewise norm_k_1, norm_k_1e4, norm_k_1_repeat (k = 1) and norm_k_1p1e-7 (k = 1.0000001)
cd /Users/tanio/pywork/cafe_work/tests/M3/out/cube_scale/k_1e-4 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../cube_scale.py /Users/tanio/Sync/pywork/CAFE 1e-4   # likewise k_1 and k_1e4
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python scale_compare.py norm_k_1 norm_k_1e-4 norm_k_1e4 norm_k_1_repeat norm_k_1p1e-7
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python cube_compare.py k_1 k_1e-4 k_1e4
cd /Users/tanio/pywork/cafe_work/tests/M3/out/d4 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../d4_pah_window.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3/out/d5 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../d5_phot_grid.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3/out/d6 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../d6_stitch.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_stitch_band.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python stitch_run.py /Users/tanio/Sync/pywork/CAFE single single_all.txt after_single_all   # likewise single_gap, single_all_ch1s, single_gap_ch1s, single_all_typo; before_* on 087c0a1
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-legacy/bin/python stitch_run.py /Users/tanio/Sync/pywork/CAFE grid grid_all.txt after_grid_all   # likewise grid_all_ch1s; cafe-legacy because of G4
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python stitch_compare.py
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python stitch_run.py /Users/tanio/Sync/pywork/CAFE grid grid_all.txt g4_before_dev   # G4 failing case, on beb8cf6 (log: logs/g4_before_dev_grid_all.txt)
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python g4_run_dev.py /Users/tanio/Sync/pywork/CAFE grid grid_all.txt g4_after_dev_grid_all   # likewise grid_all_ch1s; test-side stand-ins for G7 and G8
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-legacy/bin/python stitch_run.py /Users/tanio/Sync/pywork/CAFE grid grid_all.txt g4_after_legacy_grid_all   # likewise grid_all_ch1s, and single single_all.txt g4_legacy_single_all
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python g4_compare.py
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_psf_grid_photometry.py /Users/tanio/Sync/pywork/CAFE d58797b   # likewise in cafe-legacy
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python stitch_run.py /Users/tanio/Sync/pywork/CAFE grid grid_all.txt g8_after_dev_grid_all   # likewise grid_all_ch1s, and both in cafe-legacy (g8_after_legacy_*); no stand-ins
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python grid_dev_compare.py
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python g6_run.py /Users/tanio/Sync/pywork/CAFE grid_all.txt g6_after_dev   # G6; aperture correction with inputs/psf_sim/ (g6_before_dev on 25af335)
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python g6_lists.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python g6_run.py /Users/tanio/Sync/pywork/CAFE grid_all.txt g9_after_dev   # G9; and stitch_run.py grid grid_all.txt g9_after_dev_grid_all
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python stitch_run.py /Users/tanio/Sync/pywork/CAFE single single_all_bkgmeta.txt g12_after_bkgmeta   # G12; likewise single_all.txt g12_after_single_all (g12_before_bkgmeta on eb89a4f)
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python g12_meta.py g12_after_bkgmeta single_all_bkgmeta.txt after_single_all
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python g12_meta.py rn_after_bkgsub single_all_bkgsub.txt rn_before_bkgsub
cd /Users/tanio/pywork/cafe_work/tests/M3/out/rename/after_phot5_seed0 && env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../../realfit_phot5.py /Users/tanio/Sync/pywork/CAFE   # names; before_phot5_seed0 with a git archive export of 45a06f8 as checkout; before_phot5, after_phot5 without the seed
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python rename_compare.py before_phot5_seed0 after_phot5_seed0   # likewise final_phot5_seed0 (2ae9cb4)
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python static_names.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python stitch_run.py /Users/tanio/Sync/pywork/CAFE single single_all.txt rnm_after_single_all   # names; likewise single_all_ch1s, single_gap, grid_all, grid_all_ch1s; rnm_before_* on 45a06f8
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_parameter_file.py /Users/tanio/Sync/pywork/CAFE 744dc2a   # G5; and stitch_run.py single single_all.txt g5_after_single_all, grid grid_all.txt g5_after_grid_all
```
- **Weighting test (2026-11-15):** `weighting_W2246.py` replaces only the χ² that `cafe_grinder` hands to lmfit (variants C, B, Cfloor). The W2246 tables reach `dev`'s code through `tests/M3/cafe_dir_W2246/` (symlinks to `dev`'s tables plus the five W2246 tables from the pre-sync folder), passed as `cafe_dir`.
- **Fixture:** made 2026-11-14 with code `21e0cbf`, which equals GOALS `master` `ca10c84`. It is the NGC7469 tutorial spectrum fitted with `inpars_jwst_miri_AGN.ini` and `default_opt.cafe` (z = 0.0163), in 42.5 s.
- **How the product tests use it:** they run the real `fit_spec` with only `cafe_grinder` replaced by the fixture's parameters (`tests/M3/common.py`), so all products are written by the code under test.
- **Test 1b:** uses a copy of the M1 CRETA cube with DQ = 1 on 10 channels of the centre spaxel. The original cube has no flagged channels.
- **Group 2 tests:**
  - `stub_fit_spec(..., phot=True)` adds 3 synthetic photometric points outside the spectrum (`inputs/phot3_obs.txt`) and uses `inputs/opt_fitphot.cafe` (`default_opt.cafe` with `FitPhot = True`).
  - Test 2de uses synthetic data only (no fit; lmfit's `Minimizer` and `get_model_fluxes` are replaced by stubs) and checks the weights that `cafe_grinder` sets. It also passes in `cafe-legacy` (NumPy 1.26).
  - The "before" runs use the detached worktree `cmp/dev-before` in the work folder.

#### Results recorded with the commands

**M3 shared fixture and tests** (work folder; code on `PYTHONPATH`, `cafe-dev`)
- **Result 2026-11-14:** all four tests pass. Smoke test: 18/18 (`logs/smoke_dev_M3g1.txt`).
- **Group 2 tests:**
  - Result 2026-11-14 on `d7f07bb`, after the redo of commit 4: all 8 M3 tests pass (54 checks), and test 2de also in `cafe-legacy`. Smoke test: 18/18, the same output as group 1 (`logs/smoke_dev_M3g2b.txt`).

#### Findings from the brief's "Biases"

- 2026-11-14: Photometric weights (D2, now in `cafe_grinder`), end points: the first and last points of the combined spectral + photometric wavelength list get the full gap to their one neighbour as Δλ, while interior points get half the distance between their two neighbours. So an end photometric point (e.g. the longest far-IR band) gets about twice its share. Not acted on.
- 2026-11-14: Photometric weights (D2), R₀: it is estimated from the mean sampling over the whole spectrum, assuming 2 channels per resolution element. In the tutorial spectrum R₀ = 2,513, while the sampling at 24 µm gives 2,000. Not acted on.
- 2026-11-14: `cafeplot`'s residual panel uses the combined spectral + photometric arrays. So it joins the photometric residuals to the spectral ones with a line, and its ±4σ y-range includes them. Display only; seen in the M3 group 2 real fit. Not acted on.
- 2026-11-14: The contcube `WAVE` table is float32 (since M1 item H7). In the tutorial spectrum, the sub-band overlaps hold wavelengths only 2×10⁻⁷ µm apart, which float32 cannot separate. So 179 adjacent `WAVE` entries are equal; the fit's float64 grid is strictly increasing. This was already in the fixture contcube, before group 2. Not acted on.
- 2026-11-15: Spectral error floor: the parameters' uncertainties come from the fit, so they reflect the floored χ² (lmfit rescales the covariance by χ²/dof, `scale_covar=True`). That covers the parcube `STDERR` and the relative-error tests in `check_fit_pars` (`REL_ERR_*`); only its 0.5σ peak test uses the quoted spectral errors. Not acted on.
- 2026-11-15: The line table's empty rows (lines not fitted) come out in a different order from run to run; the rows themselves are the same. Seen in the synthetic fits. Not acted on. *(Cause found 2026-11-15: `line_table` builds its list of lines with `list(set(...))` (`cafe_io.py:897`), so their order follows Python's per-process string hashing; the fitted rows are then in wavelength order, the empty ones are not. With `PYTHONHASHSEED` fixed, two runs give identical tables. Reproducibility only; for the clean-up.)* *(2026-11-16, M4: the order also differed between fits with `PYTHONHASHSEED=0` when different lines ended at zero.)*
- 2026-11-15: **The fit amplifies rounding-level differences in its inputs.** The tutorial fit (normalised, `476c6ef`) is bit-identical when repeated, but with inputs that differ only by rounding (2×10⁻¹⁶; flux_scale 1.0000001) it ends elsewhere: STB_FLX 3.7×, HOT_FLX 0.79×, COO_TMP +13%, STB_TAU −35%, line/PAH peaks 5.4% (median of 77; 24 differ by >10%), χ²/N 21,583 vs 21,880. So it does not converge to a unique minimum (FTOL = 10⁻⁵, degenerate components such as STB/HOT/COO, ~100 free parameters). Consequences: any change in floating-point order (code, library versions, machine) can move results by this much; regression-test tolerances must allow for it (my decision); and differences of this size between fits, such as those among the synthetic floor variants 0.75–3% in the optical depths, may be within this spread. Logged as an important finding for M4 (see M4); fit settings are my decision. Not acted on.
- 2026-11-15: Two residual dependences on the source's flux level after the normalisation, both outside the fit: `init_feats` drops a line whose initial peak guess is below 10⁻¹⁰ Jy (an absolute threshold; only matters for sources that faint), and a spectrum whose median |flux| is 0 would divide by 0 (an all-zero spectrum). Neither seen in real data. Not acted on.
- 2026-11-15: **CRETA's extracted fluxes and errors depend on the photutils version.** Same code (`5c7085a`) and NGC7469 cubes, `cafe-dev` (photutils 3.1.1) against `cafe-legacy` (1.10.0), from `g4_compare.py`:
  - Rectangular apertures (the grid's spaxels): photutils 1.10 has no exact overlap for rectangles. With `method='exact'` it samples 32×32 subpixels, so areas come in steps of 1/1024 px² (a 2.46 px square at (20.37, 19.61) gets 6.0947 px² instead of 6.0516). 3.1.1 computes the exact area. Grid fluxes, dev/legacy: 0.972–1.032 (median 1.000). The circular aperture of the single extraction agrees to 10⁻¹⁵.
  - Errors: 1.10 sums σ²·w over the aperture, 3.1.1 sums σ²·w² (w = the fraction of the pixel inside the aperture), so 3.1.1 gives smaller errors wherever partial pixels count. Errors, dev/legacy: grid 0.68–0.95 (median 0.85); single 0.89–0.99 (median 0.98). Which is right depends on how correlated the cube's pixels are (the cubes are resampled): a physics choice, mine to make.
  - Not acted on.
- 2026-11-14: `CAFE_prof_generator` assumes the photometry is sorted by wavelength. It extends the model grid from `phot_dict['wave'][0]` and `[-1]`, and `read_phot` doesn't sort. With an unsorted photometry file, the grid may stop short of the bluest or reddest band. Not acted on. *(Logged as GOALS bug G1 the same day, with a failing case; see "GOALS bugs found after M2".)*

#### Questions settled during M3

- M3 decisions, from `reports/M3_plan_2026-11-14.md` (2026-11-14). For each, when we reach its group: show me the options, the current GOALS behaviour and your recommendation.
  - D3a–e: flux normalisation and #11: a relative lower-bound test in `check_fit_pars`; what `scale_flux_params` scales (line and PAH `_Peak` value, stderr and bounds; not `o_*_Peak` or `_FLX`); a parcube fully in physical units; products from continuum profiles rebuilt from the unscaled spectrum; whether `norm_factor` is still needed after #11.
    - 2026-11-15, shown to me with options and a recommendation. *(Decided 2026-11-15: D3e (c), D3a (c), D3b–d as proposed; see "Decisions".)* Measured on `dev` (`1f16eb7`, work folder, no code change): the tutorial fit (fixture setup, now with the 1% floor) on the same spectrum read with `read_spec(flux_scale=k)`. The χ² surface is the same for every k.
    - k = 10⁻⁴ (peaks ~10⁻⁶–10⁻⁵ Jy, as in a faint spaxel): spectral χ²/N 77,611; 57 of 84 line/PAH peaks at 0 (56 fixed at the lower bound by #11); 54 parameters free at the end. The optimiser itself drove bright features to ~0 before #11 fixed them ([O IV] 25.9 µm: 0.20 Jy at k = 1, 6×10⁻⁷ Jy here, divided by k). So fixing #11 alone would not rescue this fit.
    - k = 1: χ²/N 21,659; 8 peaks at 0 (7 fixed by #11); 102 free. k = 10⁴: χ²/N 23,950; 8 peaks at 0 (3 fixed by #11); 101 free. Yet against k = 1, STB_FLX is 0.53×, VGRAD 5.9 instead of 15.4 km/s, HOT_FLX 1.13×, and the peaks differ by 11% (median of 74). The optimiser does not give the same fit at every flux level: SciPy `least_squares` (TRF) with `x_scale = 1`, and a finite-difference step that is absolute (1.5×10⁻⁸) for parameters below 1. *(Corrected 2026-11-15: a fit whose inputs differ from k = 1 only by rounding (k = 1.0000001, normalised) differs by as much (STB_FLX 3.7×), so this k = 10⁴ difference is not evidence of a dependence on the source's flux level. The k = 10⁻⁴ failure is: 57 peaks at 0 and χ²/N 3.6× higher, gone with the normalisation.)*
    - The plan's D3a (a relative lower-bound test) is withdrawn: the peaks' lower bounds are 0, a relative tolerance around 0 is 0, and `least_squares` never lands exactly on a bound, so the test would never fire.
    - Recommended: automatic normalisation of each spectrum (each spaxel) by its own median |flux| before the fit, scaled back after; no new argument. The #11 tolerance then acts relative to the spectrum's median |flux|, with no change in `check_fit_pars`. Scope: spectrum and photometry divided; only the line/PAH `_Peak` value, stderr, min and max scaled; parcube fully physical; `cont_profs['flux0']` scaled back for the products.
  - D4: the reference-PAH continuum window (±γ_PAH or ±10,000 km/s).
    - 2026-11-15, shown to me with options and a recommendation. *(Decided 2026-11-15: (a), dev kept; see "Decisions".)* `init_feats` takes the first PAH of the order 6.22, 11.33, 7.6, 3.3, 17.0 µm inside the spectrum as the reference (6.2123 µm for any spectrum that covers 6.2 µm), guesses its peak as F(λ₀) minus the mean of F at λ₀(1 ± d), and scales every PAH's template peak to it. Only the starting values change: the bounds stay [0, ∞) in all 7 shipped inpars (`EPSPeak_PAH = −1`). dev: d = 10,000 km/s / c = 0.0334. Local: d = γ of the reference PAH. Measured with `d4_pah_window.py` (work folder, no fit); guess / truth:
    - One Drude PAH on a linear continuum: dev 0.95, 0.93, 0.70, 0.97, 0.51 (6.2, 11.3, 7.6, 3.3, 17.0 µm); local 0.80 for all (a Drude is at 20% of its peak at ±1 FWHM).
    - The whole PAH template on a linear continuum, through `init_feats` with the fixture's line tables: dev 1.39, 0.98, 0.55, 0.17, 0.90; local 0.95, 0.83, 0.75, 0.79, 0.80. At 6.2 µm, dev's window lands on the broad 6.27 µm component; at 17.0 µm, on the 16.45 µm band.
    - NGC7469 tutorial spectrum, against its fit (`476c6ef`, fitted peak 0.145 Jy; 0.143 Jy in the rounding-perturbed fit): dev 1.04 × fitted, local 0.81 ×; over the 23 PAHs fitted above 0, median guess / fitted 0.94 (dev) and 0.73 (local).
    - Options: (a) keep dev; (b) the local ±γ; (c) ±γ divided by 0.8, which removes the 20% for an isolated Drude: 1.19, 1.04, 0.93, 0.99, 1.00 on the template, 1.01 × fitted on NGC7469. (b) and (c) also need the comment ("10000 km/s") changed.
    - Recommended: (a). In the usual case (6.2 µm reference) dev's guess on real data is as good as (c) and better than (b). The poor dev cases (7.6 and 17.0 µm references) arise only for spectra that miss 6.2 and 11.3 µm. A different start ends at a different point (non-unique convergence, see "Biases"), so any change shifts every fit without a gain I can show.
  - D5: the photometry-only model grid density.
    - 2026-11-15, shown to me with options and a recommendation. *(Decided 2026-11-15: (a), dev kept; see "Decisions".)* With `resolutions = 'PHOTOMETRY', R` the model is computed on a grid from the bluest to the reddest band and interpolated at the band centres (no filter integration). dev: 250 points per decade (spacing 0.92%; "R~100" in the comment). Local: R × λ_min[µm] per decade; it also fails (IndexError) when no R is given, which `read_inst` allows (default 50). No shipped inpars uses this mode. My HERUS fits (2024) used 250 per decade.
    - Measured with `d5_phot_grid.py` (work folder, no fit): the same parameters on each grid (30 PAHs, strong; `init_feats` keeps no lines from the photometry), against a 5,000-per-decade grid. Bands J–SPIRE 500 (1.25–500 µm) and SDSS u + the same (0.355–500 µm).
    - dev: within 0.30% at every band, at R = 50 and 100, for both band sets.
    - Local: 62 and 17.5 points per decade at R = 50 for the two band sets (3.7% and 13% spacing): up to 3.0% (2 of 16 bands > 1%) and 25% (19 of 21 bands > 1%). At R = 100: 0.66% and 1.9% (4 of 21 > 1%).
    - Options: (a) keep 250 per decade; (b) the local formula; (c) 2 points per resolution element at R, 2 ln(10) R per decade (231 at R = 50): within 0.62% at R = 50 and 0.13% at R = 100.
    - Recommended: (a). It is within 0.3% everywhere tested, well below photometric errors. (b) ties the density to the bluest band's wavelength, with no physical reason, and fails without R. (c) ties it to R, which here sets only the widths of lines, and the model had none; R above 100 is not tested.
  - D6: `stitch_to_shortest` at no-overlap gaps.
    - 2026-11-15, shown to me with options and a recommendation. *(Changed 2026-11-15: one general option for the reference band, with D6 (a) at gaps; see "Decisions".)* CRETA's single extraction scales each band by the median ratio in its overlap with the next band. A ratio of exactly 1.0 (no overlap, or a NaN median in the overlap) ends a chain. Default (dev = GOALS): each band is chained forward to the first 1.0, so each group of overlapping bands ends at its own last band's level. My local `stitch_to_shortest` (single extraction only, not the grid) chains from the first band through every band, multiplying through the 1.0s.
    - Measured with `d6_stitch.py` (work folder; dev's code and the local `cube_preproc.py` from `135aa70`, run as they are): synthetic bands of a known spectrum, with known band factors 1.00, 1.05, 0.97, 1.10; stitched / truth per band.
    - Contiguous overlaps: default 1.10 for all (the last band), `stitch_to_shortest` 1.00 for all (the first band). Both right, each to its own reference.
    - One gap after two bands: default 1.05, 1.05 | 1.10, 1.10; `stitch_to_shortest` 1.00, 1.00 | 0.924, 0.924. The second group gets the first group's chain factor (1.00/1.05) on top of its own first band's 0.97. Stopping at gaps would give 1.00, 1.00 | 0.97, 0.97.
    - When gaps arise: G395H (to ~5.27 µm) and MIRI ch1S (from ~4.9 µm) overlap, so a full NIRSpec + MIRI set has none (the M1 report's "NIRSpec→MIRI" example holds only when a band is missing). Gaps come from a missing band, or from an overlap with no valid data in one band.
    - Options: (a) port as it is; (b) port, stopping at gaps: each group starts from its own first band, the mirror of the default; (c) don't bring the option in.
    - Recommended: (b). No information crosses a gap, so no factor should. (b) is one line in `stitchSpectrum` (the last 1.0 at or before the band, as the default looks for the first at or after it). The console print of the growing ratio list is left out; the cumulative factors can be printed by calling `stitchSpectrum` itself.
- 2026-11-15: **Generic names introduced in M3's commits, with proposed names** (naming rule, CLAUDE.md §9).
  - `cafe.py`, `scale_peaks`: `factor` → `peak_multiplier`; `par` → `fit_param`.
  - `cafe.py`, `cafe_grinder`, normalisation: `norm` → `spec_median_abs_flux`; the dict comprehensions' `k, v` (over `cont_profs['flux0']`) → `comp_name, comp_flux0`.
  - `cafe.py`, `cafe_grinder`, error floor: `floor` → `spec_unc_floor` (the option's name); `spec_fit` → `spec_floored_unc`.
  - `cafe.py`, `cafe_grinder`, photometric weights: `R_0` → `spec_resolving_power`; `wave` → `spec_phot_wave`; `s` → `spec_phot_sort_idx`; `dl` → `spec_phot_delta_wave`.
  - `cafe_io.py`, `.asdf` output: `p` in `{p: fitPars[p].stderr for p in fitPars}` → `par_name`.
  - `creta.py`: `ref_band` (it holds an index) → `stitch_ref_idx`. `cube_preproc.py`, `stitchSpectrum`: the argument `ref` → `stitch_ref_idx`.
  - Kept, as they identify what they hold: `flux_scale`, `ignore_DQ`, `flux_lam`, `fFTS_0` (the module's naming), `bkg_ann_r_in`, `bkg_ann_width`.
  - Older generic names on lines M3 rewrote (not introduced by M3): `ratio` in `stitchSpectrum` → `band_to_ref_multiplier`; `xx, yy` in the grid (G8) → `x_center_pix, y_center_pix`; `tab` in `read_phot` (5 lines) → `phot_table`; `flux` in `cafeplot`; `cmap` in the grid; `aper` in `doPSFGridPhotometry`; `idx`, `ratio_list`, `spectrum` (`stitchSpectrum`'s other arguments). Proposed: rename `ratio` and `xx, yy` with the M3 names (their lines were written in M3), and put the rest on the clean-up list.
  - Not listed: loop indices (`i`, `j`) of loops M3 did not write.
  - *(Decided 2026-11-15: as proposed, except `norm` → `spec_norm_factor` and `spec_fit` → `spec_with_unc_floor`; `ratio`, `xx` and `yy` renamed too; the other older names go on the clean-up list. Amended the same day under the rule's addition: `par`, `wave` and `R_0` stay; `scale_peaks` takes `spec_norm_factor` and divides by it. See "Decisions".)*
- 2026-11-15: **G5 (`parameter_file=False`): fix or remove** (my request: tell me whether the path is used, then propose the simplest fix or its removal). Nothing uses it (see G5).
  - (a) Remove the path, keep the keyword: `parameter_file=False` raises a `ValueError` saying the extraction reads its parameters from the parameter file; the single extraction's keyword branch (19 lines) and the README's two "parametrized via command line" paragraphs go. Every existing call (all pass `True`) keeps working.
  - (b) Make it work: add `cubes` and `stitch_band` keywords, move the file listing and sorting out of the parameter-file block, and give the grid a keyword branch. Its keyword defaults (e.g. the aperture radius) would be physics defaults to decide.
  - (c) Remove the keyword too: breaks every existing call, since all 29 of mine and the shipped notebook pass `parameter_file=True`.
  - Recommended: (a). *(Decided 2026-11-15: (a); see "Decisions".)*
- 2026-11-15: **G9: the aperture of the grid's PSF photometry.** *(Settled 2026-11-15: a typo fix, `r` was meant to be `r_ap`; not a physics decision. See G9.)* Recommended: `r_ap`, the radius the grid gives its data cubes, as the single extraction gives the PSF cubes its data radii. The path can't be tested end to end here without CRETA's PSF cubes.
- A separate physics decision, for later (noted 2026-11-14 with D2): add a systematic error floor to the spectral uncertainties? In the tutorial fit (the M3 fixture), the median quoted error is 0.028% of the flux, while the model misses the data by 1.2% (median), so χ²/N ≈ 21,000. With errors like these, the spectrum outweighs everything else in the fit, photometry included. *(Decided 2026-11-15: a 1% floor; see "Decisions".)*
- 2026-11-15: **Photometry weighting scheme: tested on real data (my request); my decision pending.** *(Decided 2026-11-15: option C stays; see "Decisions".)* No code change on `dev`; variants run from the work folder.
  - Case: W2246 (unresolved), as in my notebook `myCAFE_1D+photo_CYGNUS.ipynb`: MRS spectrum `W2246_SingleExt_r0.5as.fits` (z = 4.6, 11,197 channels, 0.88–5.1 µm rest, median SNR 57), 13 photometric points (1.5–882 µm observed, median SNR 12), `inpars_jwst_miri+phot_W2246.ini` with its five W2246 tables, `photometry_opt.cafe`.
  - NGC7469 left out: no matching-aperture photometry.
  - (a) option C (`dev`): spectral χ²/N 23.6; photometry 13% of the minimised χ².
  - (b) formula B: 24.2; photometry 76% (SNR factor (57.2/12.3)² = 21.5).
  - (c) option C + 5.6% floor in quadrature (in the χ² only): 24.4 with the quoted errors, 3.4 with the floored ones; photometry 51%.
  - The fit is nearly the same in all three: each point's residual changes by at most 0.1σ, and only 14 parameters vary. So W2246 cannot tell the schemes apart.
  - Floor rule: "χ²/N = 1 from the residuals of a fit without a floor" gives 27% on W2246. It is driven by the low-SNR blue end (0.9–1.5 µm rest: χ²/N 4–9, errors too small by 2–3×) and the 3.3 µm feature (15–23% misfit), not by a fractional systematic. Not usable as a general rule.
  - Proposed rule instead: the instrument's documented calibration uncertainty, added in quadrature, as the photometric errors include calibration (MRS: 5.6 ± 0.7%, Argyriou et al. 2023, A&A 675, A111; Law et al. 2025, AJ 169, 67, refine the calibration without one headline number).
  - Open with it: a calibration error is mostly a common scale, which a per-channel floor only approximates; and whether `check_fit_pars` (which zeroes features below 0.5σ) should see the floored errors.
- 2026-11-15: **Spectral error budget: synthetic known-truth test done; my decision pending.** *(Decided 2026-11-15: a 1% floor; see "Decisions".)*
  - Truth: the M3 fixture model (NGC7469 tutorial fit) on the tutorial spectrum's 9,695 channels with its quoted errors (SNR ~3,500). Spectrum = 1.05 × truth × (1 + 1.5% rms sinusoidal ripple in log λ, 15 cycles) + noise. 8 photometric points (2.2, 3.6, 4.5, 24 [inside the spectrum], 70, 100, 160, 250 µm), 5% or 7% errors. One noise realisation (seed 20261115). Fits with `inpars_jwst_miri_AGN.ini` and `photometry_opt.cafe`.
  - Variant (2) uses a 1.5% floor, equal to the injected mismatch: the best case, since in real data the level is not known.
  - Photometry's share of χ²: (1) 0.26%, (2) 18%, (3) 0.16%. Spectral χ²/N with the quoted errors: 2,363, 2,518, 2,358; (2) is 0.70 with its floored errors.
  - Shape parameters (truth → error): WRM_TMP −9.2%, +1.3%, −10.3%; COO_TMP −2.3%, +0.9%, −1.2%; COO_TAU +17%, −9%, +18%; WRM_TAU −24%, −4%, −43%; STB_TAU −76%, +4%, −60%.
  - Model at the far-IR bands (70–250 µm) / truth: (1) 1.13–1.17, (2) 0.98–0.99, (3) 1.11–1.14. Near-IR bands (2.2, 3.5 µm): (1) 0.86, 0.82; (2) 1.01, 1.03; (3) 0.94, 0.86.
  - Absolute fluxes / truth, cool dust (28% of the truth's flux), warm dust (24%), starburst (41%): (1) 0.98, 1.10, 0.84; (2) 1.05, 1.03, 0.87; (3) 0.98, 1.08, 0.93. Feature peaks (median of 79): 1.01, 1.05, 1.00.
  - (3): the scale stays at its prior, s = 1.007 ± 0.044 (truth 1.05). Without a floor, the mismatch dominates the spectral χ², and the photometry has too little leverage to set s.
  - (2) recovers the shape and the far-IR, but everything tied to the spectrum keeps the 5% calibration offset (features +4.8%, dust fluxes +3–5%, the 4.4 and 24 µm bands +5–7%). Floor plus scale together (not run) is the obvious candidate to remove it.
  - In all three, the hot dust (3.4% of the truth's flux) is poorly recovered (fHOT 1.3–2.6×; HOT_TMP at its upper bound in (2)), and the AGN disc (0.002%) is unconstrained. This is a degeneracy, not an error-budget effect.
- 2026-11-15: **Floor sensitivity (my request): true mismatch 1.5%, fitted with floors of 0.75%, 1.5% and 3%; my decision on the floor pending.** *(Decided 2026-11-15: a 1% floor; see "Decisions".)* Same data and code as above; only the floor changes (`synth_fit.py <checkout> Cfloor <floor>`; logs `synth_Cfloor_0.0075.txt`, `synth_Cfloor_0.03.txt`).
  - Photometry's share of χ²: 6.7%, 18%, 44%. Spectral χ²/N with the floored errors: 2.69, 0.70, 0.18 (quoted errors: 2,483, 2,518, 2,555). Option C alone: 0.26%.
  - The recovery holds across the factor of 4. COO_TMP +0.7%, +0.9%, +0.8%; WRM_TMP +1.1%, +1.3%, −0.0%; COO_TAU −8.6%, −9.1%, −9.3%. Far-IR bands (70–250 µm) / truth: 0.984–0.997, 0.978–0.994, 0.976–0.993 (option C alone: 1.13–1.18). 2.2 µm: 1.01 in all three.
  - It weakens at 3%, twice the mismatch: WRM_TAU +4%, −4%, −17%; STB_TAU −6%, +4%, +14%. The spectrum's hold on the silicate absorption loosens.
  - The 3.5 and 4.4 µm bands (just blueward of the spectrum) follow their noisy photometric points more as the floor grows: model/truth 1.02, 1.03, 1.04 and 1.05, 1.07, 1.08, where the data are 1.04 and 1.09 × truth. This is photometric noise being fitted, not a bias.
  - Unchanged by the floor: the 5% calibration offset in what the spectrum pins down (24 µm band 1.049, cool dust 1.05, feature-peak median 1.04, 1.05, 1.03), and the hot-dust / AGN-disc degeneracy (fHOT 2.0–2.6×, HOT_TMP 1,022–1,027 K vs 695 K).
  - Not tested: floors between 0 and 0.75%, where the photometry's leverage falls from 6.7% to 0.26%; other noise realisations (differences of ~1% between the runs may be noise).
  - Cost (information only): 30,004 fit steps at 0.75%, 8,227 at 1.5%, 7,405 at 3%.

### M4 — Fitting a JWST spectrum alone

- **Important finding (logged 2026-11-15): the fit does not converge to a unique minimum.** In the tutorial fit (`476c6ef`), inputs that differ only by rounding (2×10⁻¹⁶) move STB_FLX by 3.7×, COO_TMP by 13% and the line/PAH peaks by ~5% (median), while a repeat is bit-identical (see "Biases", 2026-11-15).
  - Fit settings (`FTOL`, `MAX_LOOPS`, `FIT_CHK`, `max_nfev`, method) stay my decision (CLAUDE.md §4).
- **Stage 1 plan** (see "Decisions"). `dev` @ `fa348d8` in `cafe-dev`, no code change. Tests in `tests/M4/` (work folder); they only record what lmfit returns. `PYTHONHASHSEED=0`. Every setup uses the shipped `default_opt.cafe` (FTOL 10⁻⁵, `SPEC_UNC_FLOOR` 0.01, `FIT_CHK` True, `MAX_LOOPS` 5, `FitPhot` False) and no photometry.
  - R1 (AGN): the NGC7469 tutorial spectrum `NGC7469_SingleExt_r1.5as_MIRI.dat`, z = 0.0163, `inpars_jwst_miri_AGN.ini`; 129 parameters free at the start.
  - R2 (starburst): NGC3256 nuc1, my extraction `my_notebooks/extractions/NGC3256_nuc1_SingleExt_r0.15as_cube.fits` (pre-sync folder; MIRI, 0.15″ cone), z = 0.009354, `inpars_jwst_miri_SB.ini`; 88 free at the start.
  - S1 (known truth): R1's plain-fit model on R1's wavelengths, plus one realisation of Gaussian noise at the floored errors √(σ_quoted² + (0.01 F)²). Fitted with the quoted errors and R1's inpars and options, from the inpars' starting values.
  - Each setup is fitted 10 times, with `read_spec(flux_scale = 1 + j·10⁻⁷)`, j = 0…9: inputs that differ only by rounding; j = 0 is the plain fit.
  - Measured: how each fit stops; χ² with the floored and the quoted errors; the spread of every parameter, of the component fluxes over the observed range, of the PAH and line fluxes and of the model, against the fit's stderr; for S1, also against the truth. "The same fit" means Δχ² < 1 in the floored χ².
  - Report: one short summary table per setup (stop reasons, χ² spread, spread of the key parameters and of the in-range component fluxes against their stderr, classification), with the details in a report file in the work folder. Then stop.
  - Stage 2 (the cause, with diagnostic fit settings) and a NIRSpec + MIRI spectrum are decided after stage 1.
- **Stage 1 done 2026-11-16.** Report: `reports/M4_stage1_2026-11-16.md` (work folder). All 31 fits (10 per setup, plus a repeat of R1 j = 0, bit-identical) wrote every product, and every last `minimize` stopped on `ftol`.
  - The end points are not the same fit. In R1 and R2 only the best fit is within Δχ² < 1 of the best; the others end up to Δχ² = 1,300 (R1) and 3,100 (R2) above it. S1: up to 25.
  - R1: no refits, all parameters free to the end, and the fits that run longer reach a lower χ² (rank correlation −0.98).
  - R2: STB_FLX goes to 0 in every fit; lmfit then returns no error bars and the refit loop ends in different models (57–66 free); 3 fits end without error bars.
  - The fit's stderr understates the spread (R1 up to 2.3×, R2 up to 59×).
  - S1's truth is out of the fit's reach: `init_feats` dropped three of the truth's lines on S1's data (+811 in χ²), so S1 cannot show whether the optimiser reaches the minimum.
  - Waiting for my review. Stage 2 not started.
- **M4 order from here** (decided 2026-11-17; stop after each step):
  1. The zero-flux freeze (see "Decisions", 2026-11-17), and a check whether opacity features need the same. Diff hunk by hunk with reason paragraphs and tests; wait for my approval.
     - *(Done 2026-11-17: commit `d6bd782`, `check_fit_pars` fixes every other parameter of a component whose `_FLX` is at 0, by name prefix.)*
     - Synthetic test (`test_zero_flux_freeze.py`; all 7 shipped inpars, every component, with and without error bars): 98/126 cases before (`STB_100`, `STB_010`, `PAH_MIX`, `PAH_COV` left free), 126/126 after.
     - R2 rerun (10 fits): refits 30 → 10; fits ending without error bars 3 → 0; none uses all 5 loops. The χ² spread is unchanged (Δχ² up to 3,110): the freeze does not touch the convergence problem. R1 and S1 can't change: no `_FLX` reached its lower bound there.
     - Opacity features (`o_`) need nothing new: when their peak reaches 0, `check_fit_pars` already fixes their Wave and Gamma (the branch shared with lines and PAHs). Two related questions were decided 2026-11-17 (see "Decisions").
     - *(Follow-up done 2026-11-17: commit `672749d`. One rule after the other checks replaces `d6bd782`'s block: every free parameter that no longer affects the model is fixed (all other parameters of a component whose `_FLX` is 0; the MIX and COV of a component whose `_TAU` is 0, also when the TAU is set by an expression), except one that another component's expression uses.)*
     - Synthetic test, extended (`test_zero_flux_freeze.py`; cases FLX, TAU reaching 0, TAU fixed at 0, a synthetic tie `HOT_COV = COO_COV`, and none at 0; 7 inpars, with and without error bars): 294/490 cases before (on `d6bd782`: `WRM_TAU` fixed when `WRM_FLX` is 0; MIX and COV left free when a TAU is 0; the tie not respected), 490/490 after. Import smoke test: 0 failed.
     - R1, R2 and S1 can't change, so no rerun: in their logs the only TAU at 0 is `HOT_TAU` (R1 j = 1, 2, 9 and every R2 fit), and `HOT_MIX` and `HOT_COV` are fixed in all 7 inpars; `WRM_FLX` never reached 0; and the components fixed at 0 in their inpars have all their other parameters fixed there too.
  2. From the stage 1 fits (no new runs): which `_FLX` ended at their 0 or 2 bounds, and how far each component's reference wavelength is from the observed range, so that I can decide whether the `flux0` fix comes before the stage 2 diagnostics.
     - *(Done 2026-11-17, waiting for my decision on the order: `step2_flx_bounds.py`, from the saved stage 1 fits on `fa348d8`, no new fits.)*
     - No `_FLX` ended at 2 in any of the 30 fits. The highest values: `HOT_FLX` 0.84 (R2), `WRM_FLX` 0.90 (R1), `STB_FLX` 0.68 (R1).
     - At 0: `STB_FLX` in all 10 R2 fits (fixed there by `check_fit_pars`). `DSK_FLX` in R1 ends at 1.1–4.6 × 10⁻⁵, just above the 10⁻⁵ tolerance, and is fixed as unconstrained in all 10 fits. The rest are fixed in the inpars (CIR, CLD, STR at 0, DSK at 0 in SB, PAH at 1).
     - Reference wavelengths against the observed range (rest frame; R1 and S1 4.88–28.14 µm, R2 4.85–27.64 µm): COO 24, WRM 14, DSK 10 and PAH 6.22 µm inside. Outside, with `flux0` = the edge channel: HOT 3.5 µm (1.39× below the first channel), STB 2 µm (2.4×), STR 1.6 µm (3.0×); CLD 70 µm (2.5× above the last channel), CIR 450 µm (16×).
     - The model uses `_FLX` only through `_FLX × flux0`, so `flux0` sets the scale of `_FLX` and where its upper limit 2 lies, not the lower bound 0. In stage 1 the limit 2 never bound, and STB's zero in R2 does not depend on `flux0`.
  3. Stage 2 (convergence diagnostics on R1 and R2) and the S1 rebuild.
     - *(Done 2026-11-17. Report: `reports/M4_stage2_2026-11-17.md` (work folder). `dev` @ `3fd0498`; diagnostic option copies in `tests/M4/inputs/`, no default changed; 10 fits per set, as in stage 1.)*
     - Sets: R1 restart (each `minimize` restarted from its end point until a restart lowers χ² by < 1), R1 FTOL 10⁻⁸ (SciPy's default `ftol`), R2 the same with `FIT_CHK` off, S1b plain and restart. `x_scale='jac'` (with restarts) on R2 and R1, as both were inconclusive: R2's end points stayed in separate groups, R1's chains were still falling when they stopped.
     - R1: the default fit stops on `ftol` partway along a long, shallow valley (HOT_FLX up, STB_FLX down, COO_TMP and COO_TAU down, STB_TAU up). Restarts take every fit 534–1,837 below stage 1 (COO_TMP 23.4 K in all 10) and were still falling ~2 per restart when they stopped; FTOL 10⁻⁸ stops on `xtol` 82–262 above them.
     - R2: two separate minima, with the cool and warm dust temperatures swapped (30.5/59.4 K and 59.4/29.5 K, Δχ² ≈ 3,000); restarts and FTOL 10⁻⁸ leave each fit where it is. `x_scale='jac'` reaches the better one in all 10 fits; 8 of them end lower than any fit without it (best 288,938, 123 below the best without it).
     - G14 (see "GOALS bugs found after M2"): the dust emissivity jumps in temperature, and fits stop on the jumps: R2's HOT_TMP at 649.49 K in 21 of 40 fits; every R1 fit below χ² ≈ 117,000 (all with `x_scale='jac'`, down to 105,009 with COO_TMP at 6.35 K) has a dust temperature on a jump.
     - S1b (S1 rebuilt so the truth has only lines the fit keeps; χ²(truth)/N 0.986): the shipped settings reach the minimum to within the noise (χ²(fit) − χ²(truth) = −139 to −135, expected ≈ −128 ± 16); every key parameter within 1 stderr of the truth; component fluxes within 1% except fHOT 0.96–0.97 and fSTB 1.06; line and PAH peaks median 0.999.
     - HOT_FLX against STB_FLX at equal χ²: R1, 3 fits within Δχ² < 1: rank correlation −1.0, fHOT + fSTB 6–10× steadier than either, but HOT_FLX spans only 0.788–0.790. Across all R1 fits (−0.99) the trade-off runs along the valley, with χ² changing. R2: STB_FLX at 0 in 29 of 40 fits. S1b: −0.83 (6 fits), with the sum as variable as the parts (~1%).
  4. The G14 fix (decided 2026-11-18; see "Decisions"), and a proposal of non-overlapping dust T ranges for each shipped inpars file. No inpars file changes until I choose them.
     - *(Done 2026-11-18: commit `93a90dc`, `grain_totemissivity` takes the two grid temperatures that bracket T (`np.searchsorted`; the end pair outside the grid). No PR to GOALS.)*
     - Failing case `emissivity_jumps.py` on `5ddb29d` (real E_COO, E_WRM, E_HOT on R1's wavelengths): 28 jumps, median a factor 17 at 6.35 K, 46% at 12.5 K, 5% at 26.6 K. After: 10⁻⁸–10⁻⁷ across each former jump (the slope over 2×10⁻⁹ in T); j at every grid temperature and at 1, 2.5, 1800 and 3000 K bit-identical to before.
     - Synthetic test `test_G14_emissivity.py` (known answer: the grid values, the log–log line between the bracketing grid temperatures, the end-pair line outside the grid; two sets of grain fractions): 526/586 cases before (the 28 points just above each former jump and 2 inside the extrapolated bands fail, by up to 54%), 586/586 after. Import smoke test: 0 failed.
     - T ranges proposed (see "Awaiting my OK").
     - *(Done 2026-11-18: commit `4ab23ea`, COO 3–50 K, WRM 50–200 K, HOT 200–1027.2 K in the six shipped inpars files other than IIZw096; COO starts at 40 K in the two AGN files. Checked: all parse with these bounds and every start lies inside its range.)*
  5. Stage 3: rerun R1, R2 and S1 regenerated (S1c), with the fixed model and the new ranges, before the `flux0` fix (see "Decisions").
     - *(Done 2026-11-18, reviewed 2026-11-18. Report: `reports/M4_stage3_2026-11-18.md` (work folder). `dev` @ `ffb257a`, shipped `default_opt.cafe`; 90 fits: R1, R2 and S1c × plain, restart (stop when 5 successive restarts together lower χ² by < 1), `x_scale='jac'` + restart, 10 each.)*
     - S1c: truth = R1's stage 3 plain fit (j = 0) with [Al VI] 9.12, [Ar V] 13.10 and broad Na VIII 5.18 µm at 0 (`init_feats` drops them on S1c's data); after that, every true line (74 peaks > 0) is in the fit's set.
     - G14 and the ranges: no end temperature on a former jump (90 fits). R2 no longer swaps (all at COO 30.5, WRM 59.4 K); its plain fits now agree (9 of 10 within Δχ² < 1 of each other; spread 3,103 in stage 1).
     - R1 has two end states. A (restart, all 10): HOT 665 K, STB_FLX ≈ 0.001. B (`x_scale` + restart, 9 of 10), 773 lower: **HOT_TMP at its 200 K lower bound**, HOT_FLX 0.11, STB_FLX 0.58, COO 16 K, WRM 71 K; B gains 5,215 in channel 4C (24.4–28.8 µm observed) and loses ~4,400 elsewhere. The plain fits stop on `ftol` between them, 1,246–2,549 above B, as in stage 1: R1's plain-fit problem is not G14.
     - `x_scale='jac'` + restart: best on R1, worse than plain on R2 (8 of 10 end 26–353 above the best, plain 19.5–21.3), as good as restart alone on S1c.
     - S1c: plain fits 9 of 10 at −143 to −127 below χ²(truth) (expected ≈ −127 ± 16), one at −85; restart and `x_scale` sets −147 to −136. The converged fits agree with each other but sit 2–3 stderr from the truth in COO_TMP, COO_TAU and WRM (one noise realisation). HOT_FLX and STB_FLX anticorrelated within equal-χ² groups (ρ −0.96 to −1.0): fHOT 0.75–0.96, fSTB 0.70–1.23 of the truth.
     - Cost (information): 3 h 05 min at 4 at a time, 12.0 h of fit time.
  6. The `flux0` fix (decided 2026-11-18): each component's `flux0` is the median flux of the 20 channels around its reference wavelength, one-sided at the data edges. Diff hunk by hunk with its reason paragraph and its test; then stop. No more diagnostics in M4.
     - *(Done 2026-11-18: commit `c071ab1`, `make_cont_profs` (`cafe_helper.py`) takes each `flux0` as the median of the 20 channels around λ₀ (10 below, 10 at or above; the first or last 20 near or beyond an edge); DESIGN.md updated. No PR to GOALS.)*
     - Test `tests/M4/test_flux0.py` (work folder; `make_cont_profs` on synthetic spectra F ∝ λ², shipped AGN inpars and options): on `880551b` it fails 3 of 4 checks, on `c071ab1` it passes 4/4. flux0 equals the median of the expected 20 channels (inside, below, above, and 1–2 channels from an edge); noise-free within 10⁻⁴ of F(λ₀); at 10% noise its scatter falls from 0.062–0.078 (one channel) to 0.025–0.028; zeros at λ₀ or at the first channel no longer set `flux0` to 0. Import smoke test: 0 failed.
     - On R1 and R2 (information, no fit): new / old `flux0` is 0.99–1.02 for every component except CLD and CIR, which use the last channels (1.077 in R1, 0.963 in R2; both fixed at 0 in the shipped inpars).
  7. The baseline, the last M4 step (decided 2026-11-18): plain fits only with the shipped settings, R1 and R2, 10 each with `read_spec(flux_scale = 1 + j × 10⁻⁷)`, j = 0…9, as the reference for M6. Report the χ² spread and the key parameters; then bring DESIGN.md up to date with all M4 changes, show what a push of `dev` to my fork would publish, and stop.
     - *(Done 2026-11-18, reviewed 2026-11-19. Report: `reports/M4_baseline_2026-11-18.md` (work folder). `dev` @ `5ef8463` (code as `c071ab1`), shipped `default_opt.cafe`, no photometry; 20 fits, 3 at a time.)*
     - R1: Δχ² to the best (117,152.80) 0, 237, 290, 396, 408, 422, 423, 434, 772, 961; 1 of 10 the same fit; all stop on `ftol`, no refit. The fits lie along stage 1's valley (lower χ², higher HOT_FLX 0.50 → 0.88, lower STB_FLX 0.23 → 0.003 and COO_TMP 27.7 → 24.5 K); the best is 246 above stage 3's state A. Spread / median stderr: COO_TMP 2.0, STB_FLX 1.7, HOT_TMP 1.2; fHOT 34%, fSTB 38%, fCON 0.19%; model 0.18 of the floored error per channel (median).
     - R2: 8 of 10 within Δχ² 26 of the best (288,938.07; 3 within 2.1), every key dust parameter within 0.2%, model 0.006 of the floored error per channel (median); 146–174 below stage 3's plain fits. **2 of 10 (j = 1, 8) end 450,295 higher, with WRM_TMP at its 50 K lower bound and COO_TMP 48.3 K** (WRM_TAU 26.9, HOT 217 K); see "Biases", 2026-11-18.
     - Times (information; the machine also ran 8 Cloudy jobs, so not a timing baseline): R1 5.5–18.2 min, R2 6.6–9.2 min per fit.

#### Commands

**M4 stage 1** (work folder `tests/M4/`; setups in `m4_setups.py`; each fit single-threaded, `PYTHONHASHSEED=0`, `cafe-dev`, `dev` on `PYTHONPATH`; outputs in `out/<setup>/j<j>/`, logs in `logs/`)
```
cd /Users/tanio/pywork/cafe_work/tests/M4 && ./run_one.sh R1 0   # one fit: <setup> <j> [<run folder>]
cd /Users/tanio/pywork/cafe_work/tests/M4 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python s1_make.py   # S1, after R1 j0
cd /Users/tanio/pywork/cafe_work/tests/M4 && xargs -P 2 -L 1 ./run_one.sh < queue_stage1.txt   # the other 30 fits, with the repeat "R1 0 j0_repeat"
cd /Users/tanio/pywork/cafe_work/scratch/m4_plan && env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../tests/M4/s1_line_check.py /Users/tanio/Sync/pywork/CAFE
cd /Users/tanio/pywork/cafe_work/tests/M4 && ./m4_report.sh   # summary tables, figures and the report (with findings_stage1.md)
cd /Users/tanio/pywork/cafe_work/tests/M4 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_zero_flux_freeze.py /Users/tanio/Sync/pywork/CAFE   # step 1 synthetic test (logs/freeze_rules_{before,after}_raw.txt)
cd /Users/tanio/pywork/cafe_work/tests/M4 && xargs -P 4 -L 1 ./run_one.sh < queue_freeze_R2.txt   # step 1: R2 with the freeze (out/R2/freeze_j<j>)
cd /Users/tanio/pywork/cafe_work/tests/M4 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python freeze_compare.py   # R2 before / after the freeze
cd /Users/tanio/pywork/cafe_work/tests/M4 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python step2_flx_bounds.py /Users/tanio/Sync/pywork/CAFE > logs/step2_flx_bounds.txt   # step 2: _FLX bounds, reference wavelengths
cd /Users/tanio/pywork/cafe_work/scratch/m4_stage2 && env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../tests/M4/s1b_make.py /Users/tanio/Sync/pywork/CAFE S1b ../../tests/M4/out/R1/j0   # stage 2: S1b and its truth
cd /Users/tanio/pywork/cafe_work/tests/M4 && xargs -P 3 -L 1 ./run_stage2.sh < queue_stage2_R.txt   # stage 2: R1 restart/tight, R2 nochk_restart/nochk_tight (also queue_stage2_S1b.txt, queue_stage2_R2_xjac.txt, queue_stage2_R1_xjac.txt)
cd /Users/tanio/pywork/cafe_work/scratch/m4_stage2 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../tests/M4/emissivity_jumps.py /Users/tanio/Sync/pywork/CAFE ../../tests/M4/logs/emissivity_values_after_G14.npz ../../tests/M4/logs/emissivity_values_before_G14.npz   # G14's jumps; j at the grid temperatures against the pre-fix values
cd /Users/tanio/pywork/cafe_work/tests/M4 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python test_G14_emissivity.py /Users/tanio/Sync/pywork/CAFE   # G14 synthetic test
cd /Users/tanio/pywork/cafe_work/tests/M4 && ~/miniforge3/envs/cafe-dev/bin/python stage2_summary.py > logs/stage2_summary.txt && ./m4_report_stage2.sh   # stage 2 summary and report
cd /Users/tanio/pywork/cafe_work/tests/M4 && ./stage3_launch.sh > logs/stage3_launch.txt 2>&1   # stage 3: R1 plain j0, then S1c (s1b_make.py <checkout> S1c ../../tests/M4/out/R1/s3_plain_j0, log logs/s1c_make.txt), then all 90 fits, 4 at a time (queue_worker.sh, run_stage3.sh <setup> <j> <variant>)
cd /Users/tanio/pywork/cafe_work/tests/M4 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python stage3_summary.py > logs/stage3_summary.txt && ./m4_report_stage3.sh   # stage 3 summary and report
cd /Users/tanio/pywork/cafe_work/scratch/m4_flux0 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../tests/M4/test_flux0.py /Users/tanio/Sync/pywork/CAFE   # flux0 fix test (logs/test_flux0_{before,after}.txt)
cd /Users/tanio/pywork/cafe_work/tests/M4 && (for setup in R1 R2; do for j in 0 1 2 3 4 5 6 7 8 9; do echo "$setup $j"; done; done) | xargs -n 2 -P 3 ./run_baseline.sh   # M4 baseline: 20 plain fits, 3 at a time (out/<setup>/base_j<j>, logs/<setup>_base_j<j>.txt)
cd /Users/tanio/pywork/cafe_work/tests/M4 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python baseline_summary.py > logs/baseline_summary.txt && ./m4_report_baseline.sh   # baseline summary and report
cd /Users/tanio/pywork/cafe_work/tests/M4 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python stage3_cost.py > logs/stage3_cost.txt   # stage 3 cost (nfev, wall time) and restart-chain convergence, read-only (2026-11-19)
cd /Users/tanio/Sync/pywork/CAFE && mkdir -p /Users/tanio/pywork/cafe_work/cmp/dev_84dc4c1 && git archive 84dc4c1 CAFE | tar -x -C /Users/tanio/pywork/cafe_work/cmp/dev_84dc4c1   # before the mask_spec fix; cmp/dev_maskfix = the same with 3fd7e7e's cafe_lib.py
cd /Users/tanio/pywork/cafe_work/tests/mask_spec && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python mask_level.py > logs/mask_level.txt   # G15: what mask_spec hands to the fit, S/N 0.5-10, before/after
cd /Users/tanio/Sync/pywork/CAFE && mkdir -p /Users/tanio/pywork/cafe_work/tests/pah_flx_zero/checkout_before && git archive c946aab CAFE | tar -x -C /Users/tanio/pywork/cafe_work/tests/pah_flx_zero/checkout_before   # G16: the code before the fix (deleted after the test; recreate to rerun)
cd /Users/tanio/pywork/cafe_work/tests/pah_flx_zero && for checkout in checkout_before /Users/tanio/Sync/pywork/CAFE; do label=$([ $checkout = checkout_before ] && echo before || echo after); env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$checkout ~/miniforge3/envs/cafe-dev/bin/python -W ignore pah_flx_zero_test.py $(cd $checkout && pwd) $label > log_$label.txt 2>&1; done   # G16: before, the NameError (exit 1); after, the checks pass (exit 0); then compare model_pah_flx_1_before.npy and _after.npy (identical)
cd /Users/tanio/Sync/pywork/CAFE && mkdir -p /Users/tanio/pywork/cafe_work/tests/read_phot_checks/checkout_before && git archive ca3f3f0 CAFE | tar -x -C /Users/tanio/pywork/cafe_work/tests/read_phot_checks/checkout_before   # read_phot checks: the code before the change (ca3f3f0 for the three checks, 52ac944 for G17's single point; deleted after the test; recreate to rerun)
cd /Users/tanio/pywork/cafe_work/tests/read_phot_checks && for checkout in checkout_before /Users/tanio/Sync/pywork/CAFE; do label=$([ $checkout = checkout_before ] && echo before || echo after); env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$checkout ~/miniforge3/envs/cafe-dev/bin/python -W ignore read_phot_test.py $(cd $checkout && pwd) $label > log_$label.txt 2>&1; done   # read_phot checks: before, the three invalid files read silently (exit 1); after, each raises a ValueError naming its point and the valid file reads exactly as before (exit 0); the cases single and single_width (G17): before 71ae6e1 an IndexError, after it pass
cd /Users/tanio/pywork/cafe_work/tests/comment_audit && ~/miniforge3/envs/cafe-dev/bin/python -I comment_audit.py /Users/tanio/Sync/pywork/CAFE > audit_raw.txt   # CLAUDE.md §11: every comment and docstring line added or changed in .py files since legacy-2026-11, for review
```

#### Findings from the brief's "Biases"

- 2026-11-16: **`flux0` outside the spectrum's range: the docs and the code disagree.** `CAFE_prof_generator` sets each component's `flux0` with `np.interp` (`cafe_helper.py:1010`), which returns the end values outside the spectrum's range. So for a MIRI spectrum HOT, STR and STB (reference wavelengths 3.5, 1.6 and 2 µm) take the flux of the bluest channel , and CIR and CLD (450 and 70 µm) that of the reddest. DESIGN.md ("Parameter naming") says `_FLX` is a ratio to the observed flux at the component's reference wavelength. The model is unaffected (only `_FLX` × `flux0` enters it), but those `_FLX` values rest on a single channel. Seen in M4. Not acted on.
- 2026-11-16: **`init_feats`' line selection depends on the noise.** It leaves out lines whose guessed peak is negative. On M4's S1 (R1's fit plus 1% noise) it left out three lines the truth has ([Al VI] 9.12 µm, [Ar V] 13.10 µm, the broad Na VIII 5.18 µm component; peaks 1.4–6.7 mJy) and kept two the truth lacks. Not acted on. *(2026-11-19: the peak estimate is now a profile fit over the line's core, with a continuum that avoids the other lines, commit `5e70c62`. The > 0 rule stays, and with it some dependence on the noise; see "Awaiting my OK", 2026-11-19.)*
- 2026-11-17: **The 0.5σ test in `check_fit_pars` also reaches opacity-feature peaks**, which are optical depths: it compares them with the (normalised) flux error at the feature's wavelength and sets those below half of it to 0. The units don't match, so the threshold has no meaning there; it only removes very small optical depths. No shipped setup fits opacity features (0 in R1 and R2). Not acted on.
- 2026-11-17: **The onion path in `check_fit_pars` looks up `HOT_WRM` and `WRM_COO` in the inpars**, where no shipped file has them, so with `Onion = True` it would stop with a KeyError (older code; `Onion = False` in all three opt files). Not acted on.
- 2026-11-17: **`PAH_FLX` only switches the PAH continuum component on or off.** The model uses `fPAH = jPAH`; the scaling by `PAH_FLX` is commented out (`cafe_lib.py`, PAH component). A free `PAH_FLX` would have no effect above 0. It is fixed at 1 in all 7 shipped inpars. Not acted on.
- 2026-11-17: **The expression exception keeps `WRM_TAU` free also when the PAH component is dropped** (`WRM_FLX` and `PAH_FLX` both 0), where it then has no effect. Not possible with the shipped inpars (`PAH_FLX` fixed at 1). Not acted on.
- 2026-11-17: **A `_FLX` or `_TAU` fixed at 0 in the inpars, with that component's other parameters (or MIX and COV) left free:** `check_fit_pars` fixes them only after the first fit, so that fit returns no error bars and one refit follows. No shipped inpars does this. Not acted on.
- 2026-11-17: **`flux0` is `np.interp` of one or two channels**, so their noise sets the scale of every `_FLX`. A channel ≤ 0 in a faint spaxel would stop that component from being positive: `_FLX` ≥ 0 times `flux0` ≤ 0 gives a component ≤ 0, which the model clips to 0. Not acted on (the `flux0` fix comes after M4 stage 2). *(Corrected 2026-11-18: every fit passes the data through `mask_spec`, which drops NaN channels and channels with flux < 0, so only an exact 0 can reach `flux0`; the noise point stands.)* *(2026-11-19: with the `mask_spec` fix, channels < 0 reach `flux0` again. Since `c071ab1` it is the median of 20 channels, which can be ≤ 0 in a faint spectrum or spaxel; see "Awaiting my OK", 2026-11-19.)* *(2026-11-19: `flux0` is now the median |flux| of the 20 channels, commit `688a02a`, so it is > 0 unless more than half of them are exactly 0.)*
- 2026-11-18: **`mask_spec` drops every channel with flux < 0** (`cafe_lib.py:91`, `:104`; also in GOALS `master`). In a faint spectrum or spaxel whose noise reaches below 0, the fit then sees only the channels where the noise is positive, so the data it fits are biased high, more so the fainter the source. Found while preparing the `flux0` fix (M4). Not acted on. *(2026-11-19: fixed on `dev`, commit `3fd7e7e`; GOALS bug G15.)*
- 2026-11-18: **R2's plain fit can end with COO and WRM pressed against their shared 50 K boundary** (M4 baseline). 2 of 10 fits end with WRM_TMP at its 50 K lower bound and COO_TMP at 48.3 K, χ² 2.6× the best (Δχ² 450,295), already in the first call. That is the direction of stage 1's COO/WRM swap (then about 3,000 higher), which the non-overlapping ranges now block at 50 K. None of stage 3's 30 R2 fits (same ranges, before the `flux0` fix) went there; 10 fits can't tell whether the `flux0` fix made it likelier. Not acted on (no more diagnostics in M4). *(2026-11-19: logged as M6's first item.)* *(2026-12-01: `COO_TMP` and `WRM_TMP` run from 0 to ∞ again in every shipped inpars file, as on GOALS master, so no range blocks the swap now.)*
- 2026-11-19: **At S/N 1 per channel, the fitted continuum sits 2–4% below the data's mean**, the same before and after the `mask_spec` fix (fitted / data mean 0.956–0.978 in both; 3 fits each, `tests/mask_spec/`, synthetic λ² power law). χ²(fit) − χ²(truth) is −30 to +24 with 74–106 free parameters, so either the fit stops before its minimum (as in M4) or CAFE's components cannot follow a pure λ² power law; this test cannot tell which. Not acted on. *(2026-11-19, my reading: likely because the lines and PAHs, whose peaks can only be ≥ 0, absorb positive noise. Logged, not acted on.)*
- 2026-11-19: **Intrinsically broad lines in `init_feats`' selection** (`5e70c62`). The continuum windows start 2 instrumental FWHM from λ₀, so a line broader than the instrument has its own wings in them, and the line's selection rests on its narrow core. In R1 the broad Na VIII 5.18 µm component is no longer kept. Logged, not acted on (my decision, 2026-11-19).
- 2026-11-19: **Where `flux0`'s window is dominated by noise, `flux0` measures the noise, not the signal** (`688a02a`). The median |flux| of 20 channels whose S/N is ≪ 1 is about 0.67 σ, and `flux0` sets each `_FLX`'s starting flux in Jy (`_FLX` × `flux0`) and its upper limit (2 × `flux0`, all 7 shipped inpars).
  - In the faint test (`tests/flux0_abs/`, S/N 0.16 per channel at 24 µm), COO's `flux0` was 12.5–22.7 mJy, where COO's true flux at 24 µm is 3.74 mJy. So COO started at 2.2–3.9× its true flux, with its limit 6.7–12× above it.
  - Where the 20 channels are > 0 nothing changes. Elsewhere the start and the limit can only rise, since median |F| ≥ median F.
  - Only the start and the limit change, not the model. Not acted on.
- 2026-11-17: **The cool and warm dust components can swap temperatures**: both TMP bounds are [0, ∞) in the shipped inpars, with no order between them. In R2 (M4 stage 2), 7 of 10 stage 1 fits end with COO at 59.4 K and WRM at 29.5 K, about 3,000 higher in χ² than the other state, because `PAH_TAU = WRM_TAU` makes the two labellings differ. Not acted on (see "Awaiting my OK").
- 2026-11-17: **The restart test in M4 stage 2 (stop when a restart lowers χ² by < 1) ended R1's chains while they were still falling ~2 per restart.** A diagnostic setting only; R1's minimum along the valley is not reached.
- 2026-11-17: **Line components at their lower bound stay there.** In R2, the end points within the better minimum differ by which narrow or broad component of H I Humphreys 9–6 (5.91 µm) and 7–6 (12.37 µm) sits at 0; restarts don't bring it back. TRF's step shrinks for parameters near a bound, which may hold them there (not tested). Not acted on.
- 2026-11-17: **In R2, two first `minimize` calls end on the evaluation limit** (47,200, j = 2 and 4, at χ² 4.1–4.7×10⁵, also in stage 1). The refit loop (or a restart) rescues them. Not acted on.
- 2026-11-18: **G14 affected my pre-sync fits.** In the 269 `fitpars.ini` files of my pre-sync folder (121 distinct fits), 51 fits have a free temperature on a G14 jump. CLD_TMP sits on the 6.351 K jump in 42 of the 91 fits where it was free, mostly in the CYGNUS (Spitzer U/LIRG) sample; the others are COO at 19.12 K, WRM at 83.38, 119.4 and 141.5 K, and HOT at several jumps (119–865 K). Those results would change with the fix. Not acted on.

#### Questions settled during M4

- 2026-11-17: **Candidate for the `flux0` fix:** the median over N channels around λ₀ (one-sided at the data edges). N is my decision. *(Decided 2026-11-18: N = 20; see "Decisions".)*
- 2026-11-17: **G14: fix the emissivity interpolation to the bracketing pair of grid temperatures?** (from M4 stage 2) A model change; it would shift every fit with a dust temperature between grid points. Stage 2's sets would be rerun after it. *(Decided 2026-11-18: fix it next; see "Decisions".)*
- 2026-11-17: **Constrain the order of the cool and warm dust temperatures** (e.g. WRM_TMP > COO_TMP)? (from M4 stage 2) Without it, R2 ends in either of two minima with the temperatures swapped. A physics choice. *(Decided 2026-11-18: non-overlapping T ranges in the inpars files, no code change; see "Decisions".)*
- 2026-11-17: **Fit settings after G14** (CLAUDE.md §4): `x_scale='jac'`, FTOL, restarts or another convergence test. In stage 2, `x_scale='jac'` found R2's better minimum in all 10 fits; in R1 its lower χ² came only with temperatures on G14's jumps. Stage 3 (2026-11-18, G14 fixed, new ranges): no setting is best on all three. `x_scale='jac'` + restart reaches R1's lowest end state in 9 of 10 fits but ends worse than plain on R2 in 8 of 10; restart alone takes R1 to its higher end state (A) and S1c to the noise level; the shipped plain fit stops 1,246–2,549 above R1's best and 4–63 above S1c's. *(Decided 2026-11-18: the shipped settings stay as they are; see "Decisions".)*
- 2026-11-18: **Dust T ranges for the shipped inpars files** (non-overlapping, my decision of 2026-11-18). Proposed, from my pre-sync `inpars_jwst_miri_SB.ini` (the only pre-sync JWST file with ranges; also used for my IIZw096, NGC3256 nuc1 and VV114 fits): COO 0–50 K, WRM 50–200 K, HOT 200–1027.2 K in all 7 files (now 0–∞, 0–∞, 100–1027.2). The two AGN files start COO at 75 K, outside that range: proposed start 40 K, as in the other files (R1's fits end at 23–29 K). CIR and CLD unchanged (fixed, flux 0). M4's fits lie inside these ranges (R1: COO 23–29, WRM 76–78, HOT 530–650 K; R2: 30.5, 59.4, 649 K), and R2's swapped state (COO 59.4 K) is excluded. My pre-sync IIZw096 fit with them ended at both lower bounds (WRM 50.0, HOT 200.0 K). Alternative from my pre-sync files: CLD 5–25, COO 25–100, WRM 100–300, HOT 300–1027.2 K (CYGNUS, MIRI + photometry), which would exclude R1's and R2's WRM (59–78 K). *(Decided 2026-11-18: COO 3–50, WRM 50–200, HOT 200–1027.2 K, all files but IIZw096; see "Decisions".)*
- 2026-11-18: **Rerun plan, M4 stage 3** (proposed). `dev` with G14 fixed and the new T ranges; shipped `default_opt.cafe`; no photometry; 10 fits per set with the stage 1 rounding-level inputs; new run names, stage 1 and 2 outputs kept. Setups: R1 and R2 as before (their inpars now with the new ranges), and S1c, built as S1b was but from the new R1 plain fit (j = 0), so S1b's files stay. Sets per setup: plain (shipped settings), restart, and `x_scale='jac'` + restart. To decide: the restart stop rule (recommended: stop when 5 successive restarts together lower χ² by < 1, as stage 2's single-restart rule stopped R1's chains while they still fell ~2 per restart). Measured as in stage 2, plus: end temperatures at a range edge, and none on a former G14 jump. *(Decided 2026-11-18: as proposed, with the 5-restart rule, before the `flux0` fix; see "Decisions".)*
- 2026-11-18: **R1's lowest χ² puts HOT at its 200 K lower bound** (from M4 stage 3). End state B (HOT_TMP 200 K fixed "at lower bound", HOT_FLX 0.11, STB_FLX 0.58, COO 16 K, WRM 71 K) lies 773 below A (HOT 665 K, STB_FLX ≈ 0.001, COO 23.7 K, WRM 77.1 K). B's net gain comes from channel 4C (24.4–28.8 µm observed: −5,215, against +4,400 elsewhere), which holds 39% of R1's χ² at B. So the fit wants a third dust component cooler than 200 K, and the short-wavelength continuum then goes to the stars instead of the hot dust. A physics choice for me: accept B as R1's fit, change HOT's range for this source, or look at channel 4C first. *(Decided 2026-11-18: HOT keeps 200–1027.2 K; R1's two end states and channel 4C go under "Later".)*
- 2026-11-18: **S1c: separate a bias from the noise?** (from M4 stage 3) On its one noise realisation, the converged S1c fits agree with each other but sit 2–3 stderr from the truth in COO_TMP (+4%), COO_TAU (+10–16%) and WRM (−1 to −7%); S1b showed the same pattern. Telling a bias from noise needs several noise realisations of the same truth (e.g. 10 seeds, restart set). Not run. *(Decided 2026-11-18: under "Later".)*
- 2026-11-17: **A component's TAU at 0: fix its MIX and COV too?** (from M4 step 1) The model skips a component's extinction when its TAU is 0 (`if p["STB_TAU"] > 0: … else: ext = 1`), so MIX and COV then have no effect, as the other parameters do when `_FLX` is 0. `check_fit_pars` fixes the TAU at 0 but leaves MIX and COV free: a free parameter with no effect, so no error bars and a refit. Free in the shipped inpars: `STB_COV` (SB, nirspec-miri SB, IIZw096). Recommended: yes, the same rule as for `_FLX`. *(Decided 2026-11-17: yes, under one principle; see "Decisions".)*
- 2026-11-17: **Keep a parameter free when another component's expression uses it?** (from M4 step 1) All 7 shipped inpars tie `PAH_TAU` to `WRM_TAU`. When `WRM_FLX` reaches 0, `check_fit_pars` fixes `WRM_TAU` (before and after `d6bd782`), although it still sets the PAH extinction. Recommended: the zero-flux (and zero-TAU) freeze leaves free any parameter that a parameter of another component uses in its expression. *(Decided 2026-11-17: yes, under one principle; see "Decisions".)*
- 2026-11-19: **Commit `688a02a` (`flux0` = the median |flux| of its 20 channels)**, with its diff, reason and test (`tests/flux0_abs/`, work folder). Not pushed. DESIGN.md: `f4af609`.
  - Bit-identical: 108 windows with all 20 channels > 0 (10 noisy synthetic spectra, R1, R2) give the same `flux0` bit for bit.
  - Faint truth: CAFE's own continuum at the AGN inpars' starting values, with no lines and no PAHs. The S/N per channel falls log-linearly from 10 to 0.1, so it is 0.16 at 24 µm. Seeds 4, 7 and 19 are the first three whose COO window median is ≤ 0.
  - Before the change: COO's `flux0` was −3.3 to −5.7 mJy and COO was lost (0 Jy) in all three fits. WRM (1.20–1.29×) and STB (4.7–10.2×) took its place, and the continuum ∫F_ν dν was 0.65–0.69× the truth.
  - After it: `flux0` > 0 everywhere. COO came out at 0.79–1.11× the truth (∫F_ν dν) and the continuum at 0.905–1.003×. Every component's flux at λ₀ was within 0.3 stderr of the truth. At this S/N only COO's stderr is below its true flux (46–85% of it); WRM, HOT, STB and DSK are unconstrained.
- 2026-11-19: **`init_feats`: which lines the continuum windows avoid.** I read "any other line in the line tables" as the other candidate lines: the table lines with mask 0 inside the data and the instrument ranges, the ones `init_feats` estimates. The tables also hold masked lines (mask 1) in the MIRI range: 43 of 81 atomic and 15 of 18 H recombination lines in the AGN tables, 61 of 81 and 26 of 31 in the SB tables. Avoiding them too would need their FWHM from the resolving-power tables (more code) and would push the continuum windows further out. *(Decided 2026-11-19: kept as implemented.)*
- 2026-11-19: **`init_feats`: the least-squares amplitude.** Implemented as Σ g (F − C) / Σ g², with g the line's Gaussian profile (peak 1) and equal weights per channel. Another reading of "weighted by the profile" is a fit with weights g, Σ g² (F − C) / Σ g³, which gives the line's centre more weight. The quoted uncertainties are not used (about constant over ±1 FWHM). *(Decided 2026-11-19: kept as implemented.)*
- 2026-11-19: **Other code that assumes positive flux** (listed with the `mask_spec` fix; not changed): *(Decided 2026-11-19: `flux0` becomes the median |flux|, commit `688a02a`; the rest stays as logged.)*
  - `flux0` (`make_cont_profs`): the median of 20 channels around λ₀ can now be ≤ 0 in a faint spectrum or spaxel. A component is `_FLX` (≥ 0) × `flux0`, and the model clips it to 0 (e.g. `fCOO[fCOO < 0] = 0.0`), so that component is lost from the fit.
  - `init_feats`' PAH scale: the reference PAH's peak is F(λ₀) minus the mean of F at λ₀(1 ± 0.033), one interpolated point each. If it is ≤ 0, every PAH starts at ≤ 0, which lmfit moves to the lower bound 0; if it is exactly 0, `init_feats` raises "Input spectrum does not contain any PAH band…".
  - `read_spec(..., read_columns=…, flux_unc=<fraction>)`: the uncertainty is the flux × the fraction, so a channel < 0 gets a negative uncertainty, and a channel near 0 an uncertainty near 0, which then dominates χ².
  - Plots with a log flux axis cannot show channels ≤ 0: `plot_spec` (`cafe.py`, both copies), `sedplot` and `cafeplot` (`cafe_lib.py`). The last two also set the lower y limit from the minimum flux (0.8 × the minimum; 0.1 × the minimum of the 5 channels at each end), which is ≤ 0 when a channel is.
  - Not affected: the normalisation (median |flux|), the error floor ((0.01 F)²), the line-peak rule (it works on F minus the continuum) and the cube's fitting order (the `nansum` of the raw cube, which `mask_spec` does not touch). No code takes the log of the data's flux.
  - Outside the fit, CRETA: `cube_preproc.py:387`, `:412` skip a centroid image whose sum is ≤ 0.

### M5 — Fits with real photometry

- **Step 1: NGC7469 NIRSpec + MIRI with CRETA's single extraction** (see "Decisions"). *(Done 2026-11-19; no fits. Work folder: `tests/M5/`, `extractions/NGC7469_NIRSpec+MIRI/`.)*
  - **Result:** 20,714 channels, 0.966–28.603 µm (observed).
    - CRETA's warning that the three NIRSpec bands "contain all NaNs" is false: it looks only at each band's first plane (see "Biases").
- **Step 2: 10 plain fits of the NIRSpec + MIRI spectrum** (see "Decisions"). *(Done 2026-11-19. Work folder: `tests/M5/` (`resolution_check.py`, `m5_fit.py`, `run_fit.sh`, `m5_summary.py`), fits in `out/j<j>/`, logs in `logs/`.)*
  - **Setup:**
    - `NGC7469_NIRSpec+MIRI_SingleExt_r1.5as_cube.fits` (step 1), z = 0.0163, `read_spec(ignore_DQ=True, flux_scale = 1 + j × 10⁻⁷)`, j = 0…9; 17,730 channels fitted.
    - Inpars: `tests/M5/params/inpars_jwst_nirspec-miri_AGN_M5.ini`, a copy of the shipped `inpars_jwst_nirspec-miri_AGN.ini` with two lines changed: `Source_HOT = 'AGN'`, `STR_FLX = 0.2, True, 0., 2.` (STR_TAU stays fixed at 0).
    - Shipped `default_opt.cafe`; no photometry; 222 free parameters at the start, 179 at the end (178 in one fit); `dev` @ `47f1fc9`.
  - **Pre-check:** the resolving-power tables cover every band; HOT and STB are free; STR is fixed at 0 in every shipped inpars. Read as shipped, CAFE drops ch1-short, ch1-long and all but 23 ch1-medium channels (15,279 channels reach the fit). See "Biases", (a)–(c).
  - **χ² (floored):** best 201,523.95 (χ²/N 11.37).
    - Δχ² to the best: 0, 0.5, 0.6, 1.4, 1.7, 2.4 (six fits) and 31.5, 31.9, 32.1, 34.0 (j = 5, 4, 3, 8). 3 of 10 are the same fit (Δχ² < 1). All stop on `ftol`; one refit (j = 0).
    - The two groups differ only in line and PAH peaks, by 0.1–1% (most in H I Pfund and Paschen lines, [Ne II], H₂ S(2)). In the four higher fits CAFE fixes the narrow [Si VIII] 5.29 µm component after the fit as unconstrained.
  - **HOT, STB, STR:** the same in all 10 fits to 4–5 digits.
    - HOT_FLX 0.1600–0.1601; **HOT_TMP at its upper bound, 1027.2** (fixed after the fit in 7); HOT_TAU 7.307–7.309.
    - STB_FLX 0.3182; STB_TAU 1.617; STB_010 at its upper bound, 1 (fixed after the fit in all 10).
    - **STR_FLX at 0** (fixed after the fit in all 10). DSK_FLX 0.2317, DSK_TAU 0.091.
    - Correlation within each fit (lmfit, first minimize call): HOT_FLX–STB_FLX +0.83, HOT_FLX–STR_FLX −0.60, STB_FLX–STR_FLX −0.79, HOT_FLX–HOT_TMP −0.33. Across the fits the values differ only at the rounding level, so a correlation across them means nothing.
  - **Fractions of the continuum over 5–6 µm rest** (∫F_ν dν), the same in all 10 fits: HOT 0.327, STB 0.080, STR 0, DSK 0.461, WRM 0.132.
    - R1 state A: HOT 0.515, STB 0.301, WRM 0.184, DSK 0. State B: HOT 0.197, STB 0.692, WRM 0.111, DSK 0.
    - With the 1–5 µm data the fit is in neither of R1's states: the AGN disc, at 0 in R1, takes 46%, HOT is at its upper temperature bound, and STB is small.
  - **χ² per band** (best fit): ch4-long 27% (χ²/N 79), G140H 20%, G235H 15%, ch3-short 12% (χ²/N 39); every other band ≤ 5%.
  - Cost (information only): 6.3–16.7 min per fit, 38 min for the 10 at 3 at a time; peak memory 0.8 GB.
- **Fixes (a) and (b), and the HOT_TMP check** (see "Decisions"). *(Done 2026-11-20. Work folder: `tests/M5/` (`dq_check.py`, `extract.py` with an output-folder argument, `dq_compare.py`, `resolving_power_test.py`, `hot_tmp_check.py`, `line_pedestal_check.py`); the redone extraction in `extractions/NGC7469_NIRSpec+MIRI_dqfix/`; logs in `logs/`.)*
  - **(a), commit `a1ff60a`:** `getApertureDQList` takes the maximum DQ over the pixels the aperture overlaps (`mask.cutout(DQ)[mask.data > 0]`).
    - Not `ApertureMask.get_values` as proposed: that weights each pixel by its overlap, so a half-covered pixel with DQ 513 gives about 250. The pixels are the same.
    - Synthetic DQ planes (21 × 21, r = 3 px): flagged pixels only in the square's corners give DQ 513 before the fix (the failing case) and 0 after. A flagged pixel inside the circle, or partly covered, gives 513 and a NaN flux; one outside gives 0.
    - NGC7469 extraction redone: every plane but DQ is bit-identical. Channels with DQ ≠ 0 go from 3,925 to 914, exactly the NaN-flux channels (ch1: 2,908 → 0; G140H, G235H, G395H: 336, 333, 334 → 305, 303, 303). The channels reaching the fit with the DQ used are bit-identical to step 2's with `ignore_DQ=True` (17,730).
  - **(b), commit `9e8ccd5`:** `CAFE_param_generator` takes the band names (`mask_spec`'s, passed at its five call sites in `cafe.py`). `init_feats` gives each line the table of the band of its nearest channel. Which lines are candidates does not change.
    - The table is found by the band's key (`ch1_SHORT` → `CH1S`, `G140H` → `G140H`) inside the inpars' table names, as `read_inst` matches file names, not by a fixed map: the shipped inpars write the names four ways (`g140h`, `MIRI_CH1S`, `JWST_MIRI_CH1S`, `miri_ch1s`). The band names reach the fit as plain strings (the proposal's `('G140H')` was wrong).
    - `UNKNOWN` bands, and bands with no table of their own in the inpars, keep today's rule (see "Awaiting my OK"). *(Changed 2026-11-20: such a band now stops the fit with an error, commit `fb585da`; see below.)*
    - Synthetic test (z = 0.05; G395H, ch1-short, -medium, -long; 33 lines): before the fix 13 lines were off their band's R by +9 to +29% (tables in the inpars' order) and 9 lines by −5 to −7% (order reversed). After it, every line is within 3×10⁻¹⁶ of its band's R in both orders; `UNKNOWN` bands give the old widths bit for bit; the same lines are kept.
    - NIRSpec + MIRI starting parameters: the widths of 9 of the 12 lines listed under (b) change, each to its band's R. [Fe II] 5.67 and H I 8.67 µm are in neither starting object (peak guess ≤ 0).
    - [S VII] 5.23 µm was not in the old starting object and enters the new one: with the right width its peak guess is > 0. So the proposal's "which lines are fitted stays as now" holds for the candidates, not for the guesser's choice.
    - Every other peak guess moves by ≤ 6×10⁻¹⁴ (`gauss_prof`'s tails; see "Biases").
    - R1: starting parameters identical.
    - R2 (CRETA cube, MIRI band names): [Ni II] 6.64 µm R 3734 → 3184 (ch1-long data, ch1-medium's table before) and [Ne III] 15.56 µm R 2607 → 2090 (ch3-long data, ch3-medium's table before). M4's R2 fits had these two narrow widths 15% and 20% too narrow.
    - Smoke tests: `specmod.plot_spec_ini` (NIRSpec + MIRI) and `cubemod.plot_cube_ini` (pre-sync `NGC7469_GridExt_3x3_s1.0as_cube.fits`, spaxel (1, 1)) run.
    - End to end: one plain fit (j = 0, step 2's setup, `tests/M5/out/fixb_j0/`) on the working tree before the commit. It runs (15.9 min, stops on `ftol`, 223 → 179 free parameters, [S VII] 5.23 µm the extra one). χ² 201,244.39, 279.6 below step 2's best; HOT, STB, STR and DSK as in step 2 to 4 digits (HOT_TMP at 1027.2).
  - **HOT_TMP (read-only):**
    - **Origin of 1027.2:** in every inpars since GOALS' first commit (`4e667dd`, Thomas Lai, 2023-01-04), with the comment `_HOT_TMP = 571.6 -> <HOT_TMP> = 1250K`, and in every pre-sync inpars. The fits saved in that commit's notebooks already stop at it.
      - No code uses it. It is not a grid temperature (996.9 and 1148.3 K on either side; 905.5 and 1127.9 in the original `geomspace(3, 1750, 30)`). Its derivation is not recorded. M4 changed only the lower bound (100 → 200 K).
    - **Meaning:** HOT_TMP is `T_bb`, the radiation field's intensity written as a blackbody temperature, σT_bb⁴/π, with the spectral shape of `Source_HOT`'s SED (`grainEQTemp`, `grain_emissivity`, `grain_totemissivity`). It is not a grain temperature.
      - Each grain size and species reaches its own T_eq by balancing what it absorbs from that field against its emission (Eq. 12 of Marshall et al. 2007, as the code says). Large grey grains sit near T_bb (10 µm grains: 0.96 T_bb for silicates, 1.02 T_bb for carbon); small grains are much hotter.
      - At T_bb = 1027.2 K (AGN SED) the surviving carbon grains have a mass-weighted mean T_eq of 1216 K; 10 µm silicates are at 984 K. The plot legend's "Hot (1027 K)" is T_bb.
    - **What the grid allows at the top:** the emissivity grid has 30 T_bb points from 3 to 1750 K (… 865.0, 996.9, 1148.3, 1322.0, 1521.3, 1750.0), interpolated in log j. `grainSizeDF` removes every grain with T_eq > 1400 K, so small grains go first as T_bb rises.
      - AGN SED: silicate mass kept 59% at 571.6 K, 9% at 750 K, ≈ 0 from 865 K. Carbon mass kept 72% at 571.6 K, 44% at 1027.2 K, 32% at 1148.3 K, 10% at 1322 K, none at 1521.3 K. The ISRF is similar.
      - HOT's shape as the fit sees it (AGN): its ν F_ν peak stays at 2.2–2.3 µm from 800 to 1148 K. F_ν(2 µm)/F_ν(5 µm) is 1.42 at 800 K, 1.66 at 1027.2 K and 1.71 at 1148.3 K. Above that it falls again (1.46 at 1200 K, 1.04 at 1322 K), as only the large grains are left. From 1521.3 K on, HOT is a flat F_ν (see "Biases"). ISRF: 1.77 at 1027.2 K, 1.84 at 1148.3 K.
      - So the bound sits near the hottest-looking HOT the model can make: raising it gains at most 3–4% in F_ν(2)/F_ν(5), up to 1148 K. No T_bb gives grains above 1400 K, because carbon is cut at the silicates' 1400 K and its own 1750 K (`sSubCar`) is unused (see "Biases"). *(Carbon is cut at 1750 K since `076adbd`; see below.)*
- **Review of (a) and (b); carbon at 1750 K; HOT_TMP up to 1750 K in a work-folder copy** (see "Decisions"). *(Done 2026-11-20. Work folder: `tests/M5/` (`resolving_power_test.py` section 4, `band_table_test.py`, `carbon_sublimation_test.py`, `hot1750_summary.py`; `m5_fit.py` and `run_fit.sh` take a run set); fits in `out/hot1750_j<j>/`; logs in `logs/`.)*
  - **`bandname` keyword, commit `5f3a533`:** `bandname=None` is the last keyword of `CAFE_param_generator` and of `init_feats`. `None` keeps today's rule (the first table whose range holds the line). The five call sites in `cafe.py` pass it by keyword.
    - Fix (b)'s test passes unchanged. Without `bandname`, the old arguments give the old NIRSpec + MIRI starting object bit for bit (511 parameters).
  - **NIRSpec tables in `SB_and_AGN`, commit `173f758`:** `g140h` and `g235h` before `g395h`.
    - On NGC7469 NIRSpec + MIRI, 35 lines enter the starting object (22 on G140H data, 13 on G235H) and none leaves. Three lines on G235H data that had G395H's table get their own, R +75% ([Si VII] 2.48, Br β 2.63, [Mg VIII] 3.03 µm). Every narrow width is at its band's R.
    - `_reg` is not changed: it cannot be loaded (see "Biases" and "Awaiting my OK").
  - **Error for a band with no table, commit `fb585da`:** `init_feats` raises a `ValueError` that names the band.
    - Synthetic spectrum (G395H, ch1 short, medium, long; no ch1-medium table): the error names `ch1_MEDIUM`. With all four tables there is no error. With `UNKNOWN` bands or no `bandname`, there is no error and the widths are as before, bit for bit.
    - Shipped inpars on NGC7469's 15 bands: `miri_AGN` and `miri_SB` stop with an error naming G140H (before, they ran without the lines below 4.9 µm); the others run. R1, R2 and the NGC7469 fit setup start as before, bit for bit.
  - **Carbon at 1750 K, commit `076adbd`:** `grainSizeDF` removes carbon grains with T_eq > `sSubCar` = 1750 K; silicates still go at `tSubSil` = 1400 K. Test for the AGN, ISRF, SB2Myr, SB10Myr and SB100Myr SEDs:
    - Silicate size distributions and emissivities identical, bit for bit; `grain_opacity` (T_bb = 0, as the fit calls it) identical.
    - The carbon size distribution equals the uncut one where T_eq ≤ 1750 K (≤ 1400 K before) and is 0 elsewhere. The carbon emissivity changes from T_bb = 420 K (SB2Myr), 486.3 K (AGN, SB10Myr) or 750 K (ISRF, SB100Myr) up. So WRM (≤ 200 K) and COO are unchanged in every shipped inpars but `IIZw096` (open bounds).
    - Carbon mass kept (AGN), before → after: 996.9 K 0.44 → 0.63; 1148.3 K 0.32 → 0.56; 1322 K 0.10 → 0.47; 1521.3 K 0 → 0.36; 1750 K 0 → 0.
    - HOT's shape (AGN), after: the ν F_ν peak is at 1.8–1.9 µm from 1000 K on (2.25 µm before). F_ν(2 µm)/F_ν(5 µm) is 2.55 at 1027.2 K (1.66 before), 2.83 at 1148.3 K, 3.26 at 1322 K, 3.31 at 1521.3 K and 2.15 at 1600 K; at 1750 K there is no emission. ISRF: 2.70 at 1027.2 K (1.77 before), 3.30 at 1521.3 K.
  - **10 plain fits with HOT_TMP up to 1750 K** (`hot1750`):
    - **Setup:** step 2's spectrum from fix (a)'s extraction, read with the DQ (`ignore_DQ=False`: step 2's 17,730 channels and errors), z = 0.0163, `flux_scale = 1 + j × 10⁻⁷`, j = 0…9.
      - Inpars: `tests/M5/params/inpars_jwst_nirspec-miri_AGN_M5_hot1750.ini`, step 2's copy with `HOT_TMP = 500.0, True, 200., 1750.`. Shipped `default_opt.cafe`; no photometry.
      - 223 free parameters at the start, 180 at the end (181 in 3). `dev` @ `bfce1a0` (j = 0–2) and `5073617` (j = 3–9): earlier versions of `076adbd` with the same tree (only the commit message differs).
      - Against step 2, three things change: fix (b), carbon to 1750 K, and HOT_TMP's bound. `fixb_j0` has fix (b) alone.
    - **χ² (floored):** best 200,549.87 (χ²/N 11.31), 974.1 below step 2's best and 694.5 below `fixb_j0`.
      - Δχ² to the best: 0, 1.0, 2.4, 3.0, 3.4, 4.4, 16.7 (7 fits) and 3,925.8, 3,926.2, 3,927.1 (j = 7, 8, 9). Spread 3,927.1 (step 2: 34.0). 1 of 10 is the same fit (step 2: 3). All stop on `ftol` after one minimize call.
    - **Two end states.** The 7 low fits have STR at 0, as in step 2. In j = 7–9: STR_FLX 0.443 (free to the end), DSK_FLX 0.189 and DSK_TAU 0.39 (0.232 and 0.091 in the low fits), HOT_FLX 0.144 (0.158). No step 2 fit ended there.
    - **HOT_TMP is 1519.8–1521.3 K in all 10 fits**, 0.04–1.5 K below the 1521.31 K grid point, and none is above it.
      - That grid point is where HOT's F_ν(2)/F_ν(5) peaks (3.31). Below it the shape hardly changes (3.26 at 1322 K); above it the shape flattens fast toward the empty 1750 K point.
      - So the fit takes the bluest HOT the grid offers, as step 2 took its bound. HOT_TMP's stderr there (± 310 K) means little.
      - HOT_FLX 0.158 and HOT_TAU 8.24 (step 2: 0.160, and 7.31 with HOT_TMP at its 1027.2 bound).
    - **Fractions of the 5–6 µm continuum** (∫F_ν dν):
      - Low fits: HOT 0.324, DSK 0.463, STB 0.081, WRM 0.133, STR 0. Step 2 and `fixb_j0`: 0.327, 0.461, 0.080, 0.132, 0.
      - j = 7–9: HOT 0.299, DSK 0.455, STR 0.033.
      - So HOT is bluer and more extincted, and its share and the disc's move by ≤ 0.003.
    - **χ² per band** (best fits, against `fixb_j0`): G235H −234, ch1-medium −233, G395H −94, ch4-long −57, ch2-medium −50, G140H −42, ch1-long +53. Against step 2, ch1-short also drops by 299, from fix (b) ([S VII] 5.23 µm).
    - Cost (information only): 10.0–48.5 min per fit, 3 at a time.
- **Second review round: shipped optical depths and HOT_TMP's bound** (see "Decisions"). *(Done 2026-11-20. Reviewed the same day: the 0.1 starts and HOT_TMP's bound are kept; DSK_TAU's fix is under review (see the next bullet). Work folder: `tests/M5/` (`inpars_tau_test.py`, `tau01_summary.py`, `tau01_check.py`; `m5_fit.py` run set `tau01`); fits in `out/tau01_j<j>/`; logs in `logs/`.)*
  - `5073617`'s message now says 61% at 1027.2 K: it is `076adbd`, same tree; the brief commit after it was recommitted (`29893bb`).
  - `_reg`'s `read_inst` fix is on hold: the file fails before `read_inst` (see "Biases" and "Awaiting my OK").
  - **Shipped inpars, commit `9ffc4b7`:** in all seven, every free COO_TAU, WRM_TAU, HOT_TAU and STB_TAU starts at 0.1. DSK_TAU is `0.0, False` in `miri_AGN`, `nirspec-miri_AGN` and `_reg` (bounds kept). HOT_TMP's upper bound is 1750 K.
    - Test (`inpars_tau_test.py`: each file as `read_inifile` reads it, against `29893bb`): only those entries change, and only in those fields. Every file's continuum parameter object builds, with its values within bounds. `_reg` keeps its CRLF line ends.
  - **10 plain fits with the new inpars** (`tau01`):
    - **Setup:** as `hot1750` (spectrum, channels, errors, z, flux_scale, options; no photometry), with `tests/M5/params/inpars_jwst_nirspec-miri_AGN_M5_tau01.ini`: the shipped `nirspec-miri_AGN` after `9ffc4b7` with step 2's two changes (`Source_HOT = 'AGN'`, STR_FLX free from 0.2).
      - Against `hot1750`'s copy: COO_TAU 2.0 → 0.1, HOT_TAU 0.5 → 0.1 and STB_TAU 0.5 → 0.1 at the start (WRM_TAU 0.1 in both); DSK_TAU fixed at 0 (free from 0.1).
      - 222 free parameters at the start, 177–178 at the end. `dev` @ `9ffc4b7`.
    - **χ² (floored):** best 254,887.81 (χ²/N 14.38), 54,337.9 above `hot1750`'s best (+27%).
      - Δχ² to the best: 0, 1.1, 6.0, 11.3, 16.9, 18.1, 18.1, 18.2, 18.8, 19.5. Spread 19.5 (`hot1750`: 3,927.1). 1 of 10 is the same fit. All stop on `ftol`.
    - **One end state in all 10 fits: the disc drops out** (DSK_FLX at 0, fixed after the fit).
      - HOT_TMP 710.7–714.7 K (± 23 K), between the 649.8 and 750 K grid points; HOT_FLX 0.39.
      - WRM_TMP 138 K; COO_TMP at its 50 K bound (fixed after the fit). STR_FLX 0.387 (free to the end); STB_FLX 0.56.
    - **Optical depths** (best fits, `tau01` / `hot1750`): COO_TAU 2.37 / 9.18; WRM_TAU (= PAH_TAU) 0.44 / 0.32; HOT_TAU 2.09 / 8.24; STB_TAU 1.36 / 1.63; DSK_TAU 0 (fixed) / 0.091. The 10 `tau01` fits agree to 1%.
    - **Fractions of the 5–6 µm continuum:** HOT 0.222, DSK 0, STR 0.028, STB 0.112, WRM 0.634, COO 0.004. `hot1750`'s low fits: 0.324, 0.463, 0, 0.081, 0.133, 0.
    - **χ² per band** (best fits, against `hot1750`): ch4-long +22,077, G395H +7,082, ch4-short +6,914, ch1-medium +5,225, G235H +3,230, ch3-short +2,827, ch3-medium +2,349, ch4-medium +2,084; G140H −456 and ch2-medium −862.
    - **Which change does it: not separated.** `hot1750`'s best with only DSK_TAU set to 0 gives χ² 3,921,068 (`tau01_check.py`, no refit; it rebuilds both best fits' χ² exactly). So that point does not tell whether the 0.1 starts or DSK_TAU = 0 lead to the new state. Fits with each change alone would.
    - Cost (information only): 9.9–20.5 min per fit, 3 at a time.
- **DSK_TAU free again: the candidate `0.1, True, 0., 0.5` (run set `dskfree`)** (see "Decisions"). *(Done 2026-11-20. Reviewed 2026-11-22: DSK_TAU's shipped default becomes this candidate, see the next bullet. Work folder: `tests/M5/` (`dskfree_summary.py`; `m5_fit.py` run set `dskfree`); fits in `out/dskfree_j<j>/`; log `logs/dskfree_summary.txt`.)*
  - **Setup:** as `tau01`, with `tests/M5/params/inpars_jwst_nirspec-miri_AGN_M5_dskfree.ini`: the `tau01` copy with `DSK_TAU = 0.1, True, 0., 0.5`. Only j = 0, 1 and 2 (my change, 2026-11-20).
    - Against `tau01`: only DSK_TAU. Against `hot1750`: the 0.1 starts of COO_TAU, HOT_TAU and STB_TAU, and DSK_TAU's upper bound (0.5 here, 2 there).
    - 223 free parameters at the start, 181 at the end. `dev` @ `3be2054` (code as at `9ffc4b7`).
  - **χ² (floored):** best 204,473.92 (χ²/N 11.53). Δχ² to the best: 0, 5.9, 6.2 (spread 6.2; 1 of 3 is the same fit). All stop on `ftol`.
    - 3,924 above `hot1750`'s best and 50,414 below `tau01`'s. Over the same j, `hot1750`'s spread is 2.3 and `tau01`'s 13.5.
  - **End state: all three end in the state of `hot1750`'s j = 7–9** (STR on). Their free parameters agree with `hot1750`'s j = 7 to 0.05% (median), and the best is 1.8 below it in χ². At the same j (0, 1, 2), `hot1750`'s fits ended in its lower state (STR at 0).
  - **Optical depths** (best fits, `dskfree` / `hot1750` / `tau01`): COO_TAU 8.93 / 9.18 / 2.37; WRM_TAU (= PAH_TAU) 0.25 / 0.32 / 0.44; HOT_TAU 8.30 / 8.24 / 2.09; STB_TAU 1.59 / 1.63 / 1.36; DSK_TAU 0.391 / 0.091 / 0 (fixed). DSK_TAU is not at its bound (0.5) in any of the three.
  - **HOT_TMP** 1518.9–1521.3 K, at the 1521.31 K grid point (± 411 K), as in `hot1750`. **COO_TMP** 36.4 K, not at a bound (`hot1750` 35.1 K; `tau01` at its 50 K bound). **DSK_FLX** 0.189 (`hot1750` 0.232; `tau01` 0).
  - **Fractions of the 5–6 µm continuum** (`dskfree` / `hot1750` best / `tau01` best): HOT 0.299 / 0.324 / 0.223; DSK 0.456 / 0.463 / 0; WRM 0.136 / 0.133 / 0.633; STR 0.033 / 0 / 0.028; STB 0.077 / 0.081 / 0.112.
  - **χ² per band** (best fits, `dskfree` − `hot1750`): ch4-long +918, G235H +869, G140H +678, ch2-medium +678, ch2-long +530, ch1-medium +362, G395H +315; ch4-medium −319.
  - **So DSK_TAU = 0 is what made the disc drop out in `tau01`.** With DSK_TAU free, the 0.1 starts reach `hot1750`'s STR-on state. The fits don't separate whether the 0.1 starts or DSK_TAU's 0.5 bound send them there rather than to the lower state. DSK_TAU ends at 0.39, inside both bounds. Three fits can't tell how often each state occurs.
  - Cost (information only): 57.7–60.8 min per fit, 3 at a time, on a machine loaded by other jobs (load average 21–29). That is 19,499–21,510 evaluations, against 16,360–17,255 for `hot1750`'s j = 0–2 (10.0–10.8 min). Peak memory 0.28–0.30 GB.
- **DSK_TAU's shipped default, commit `72e9edd` (decided 2026-11-22):** `DSK_TAU = 0.1, True, 0., 0.5` wherever DSK is free: `miri_AGN`, `nirspec-miri_AGN` and `SB_and_AGN`. `_reg` stays on the M7 list.
  - Test (`inpars_dsktau_test.py`: each file as `read_inifile` reads it, against `669ebe2`): only DSK_TAU changes, and only in those three files. Every file's continuum parameter object builds, with its values within bounds.
  - The shipped `nirspec-miri_AGN` now differs from the `dskfree` copy only by step 2's two changes (`Source_HOT`, STR_FLX).
- **NIRSpec + MIRI step closed (2026-11-22, my decision): NIRSpec removes M4's MIRI-only valley.** What is left is logged in "Biases" (2026-11-22): the two end states, and the dust optical depths bent toward a power law.
- **W2246, MIRI only: CRETA's single extraction (2026-11-23, my request; see "Decisions").** *(Stopped 2026-11-23: with both cube sets, CRETA's centring fails and one stitching ratio is negative. Step 3, the comparison with M3's spectrum and the photometry, not run. Work folder: `tests/M5/` (`extract_W2246.py`, `params/W2246_MIRI_r0.5as_params.txt`, `W2246/centring_diag.py`, `W2246/stitch_diag.py`, `W2246/mast_inventory.py`); cubes linked in `data/W2246/`; extractions in `extractions/W2246_MIRI/` (stage3) and `extractions/W2246_MIRI_c1003/`; logs in `tests/M5/logs/`.)*
  - **The centring fails in both sets.** In ch1-short at 5.4 µm, CRETA's 11×11-pixel box around W2246 sums to less than 0, although W2246 is there (peak 20–22 MJy/sr, 1–2 pixels from the start).
    - So both extractions stayed at M3's position, while CRETA's metadata says `Centering: True`.
  - **Stitching ratios** (CRETA's, band n+1 / band n over their overlap, ch1-short → ch4-long):
    - The negative one is ch1-medium → ch1-long (6.53–6.63 µm). Every band from ch1-long on is scaled through it, so the stitched spectrum changes sign from ch1-long on.
  - **CRETA's per-plane annulus for point sources, commit `9017022`** (2026-11-23, my request; see "Decisions").
    - **The change:** with `point_source = True` and background subtraction on, each plane's annulus starts at `r_ann_in` scaled with wavelength like the cone, and ends at the largest circle around the source inside the cube's field (`getFieldRadii`).
      - A plane whose annulus has fewer than 50 valid pixels, or no room, gets a NaN background and flux.
      - Extended sources keep the fixed annulus.
    - **Synthetic test** (`tests/M5/annulus/test_point_source_annulus.py`):
      - Setup: four MIRI-like bands of 41×41 pixels with small rectangular fields; a 1 mJy Gaussian point source (FWHM from Law et al. 2023); a flat background of +3, −3 or 0 MJy/sr × λ/5.4 µm, with and without noise of 1 MJy/sr per pixel; a 0.3″ cone at 5.4 µm with `r_ann_in = 0.6″`.
      - Result: 17/17 checks pass.
        - Background recovered to 4×10⁻¹⁶ MJy/sr, and the flux with the background on equals the flux with it off, to 3.6×10⁻⁸.
        - The NaN planes are exactly those with fewer than 50 annulus pixels, counted from the geometry: 147 of 281 in ch1-long and all 316 in ch2-short, which has no room.
        - With noise: the background error has mean +0.02 ± 0.04 and rms 1.02 × 1.25σ/√N; the flux error has mean +0.17 ± 0.08 µJy.
      - Before the change, CRETA stops on the same cubes with photutils' `'r_out' must be greater than 'r_in'`.
    - **Regression:** the real NGC7469 single extractions of M3 (`single_all.txt`, no background; `single_all_bkgsub.txt`, extended source with background) are identical before (`96dced6`) and after (`.fits`, `_cube.fits` and the `.csv` table).
    - **W2246, read only** (`W2246/annulus_fit_fwhm.py`; cone 0.28″ at 5.4 µm, multiple 2, centred at 8.0 µm):
      - The annulus fits in all 12 bands, in every plane with data: at least 98 valid pixels (ch4-long), 172–690 in the others.
      - The largest multiple with at least 50 pixels everywhere is 2.2, set by ch4-long.
    -
  - **CRETA scales point-source cones with the PSF's FWHM, commit `2818075`** (2026-11-23, my request; see "Decisions").
    - **The change:** r(λ) = r_ap × FWHM(λ) / FWHM(λ_ap) for the cone, and so for the annulus's inner radius, with the FWHM law chosen from each cube's `INSTRUME`.
      - MIRI MRS follows Law et al. 2023, with FWHM(λ_ap) from MIRI; a `lambda_ap` below 4.9 µm stops with a `ValueError`.
      - NIRSpec keeps FWHM ∝ λ, as before. Extended sources are unchanged.
    - **Synthetic test** (`tests/M5/fwhm/test_fwhm_cone.py`):
      - Setup: the 12 MRS bands and a NIRSpec G395H-like band, each sampled at FWHM/20 per pixel, 121×121 pixels, 0.05 µm per plane. A 1 mJy Gaussian, integrated over each pixel, with the FWHM of Law et al. (MIRI) or ∝ λ (NIRSpec). r_ap = 0.2842″ at 5.4 µm. No background, no noise.
      - At 0.05″ per pixel, the aperture's pixelisation reached 0.6% at 4.9 µm and 1.7% in the NIRSpec band, hence the finer sampling. The tolerance, 0.003, is unchanged.
      - **After the change** (all pass):
        - MIRI R_ap = r_ap × FWHM(λ)/FWHM(5.4) to 2×10⁻¹⁶″, so 1.000 FWHM in every band.
        - The flux in the cone is 0.9370–0.9372 in every MIRI band (a Gaussian's 0.9375 within pixelisation).
        - NIRSpec: R_ap = r_ap × λ/5.4, as before; flux in the cone 0.9367–0.9373.
        - With r_ann_in = 0.5684″, the annulus's inner radius is 2 FWHM(λ) in ch4-long.
        - `lambda_ap = 4.0 µm` with MIRI cubes stops with the `ValueError`.
      - **Before** (`bebd239`'s CRETA): the MIRI cone runs from 0.99 FWHM (ch1-short) to 1.42 FWHM (ch4-long), and the flux in it from 0.9232 to 0.9966. NIRSpec is the same as after.
    - **Regression:** NGC7469's M3 single extraction without background, with an extended-source background, the 3×3 grid, and M5's NIRSpec + MIRI extraction are byte-identical before (`bebd239`) and after (all `.fits` files; `.csv` tables identical). All use cylinders.
    - **W2246, read only** (`W2246/annulus_fit_fwhm.py`; r_ap = 0.2842″ and r_ann_in = 0.5684″ at 5.4 µm, centred at 8.0 µm):
      - The cone is 1.00 FWHM and the annulus starts at 2 FWHM in every band: 0.27–0.30″ and 0.54–0.59″ in ch1-short, up to 0.91–1.05″ and 1.82–2.11″ in ch4-long.
      - The annulus fits all 12 bands in every plane with data, with at least 213 valid pixels (ch4-long; 252–687 in the others).
      - Every band would also allow a multiple of 3 (the largest tested).
    -
  - **CRETA's fixed-width background ring for point sources, commit `2383c67`** (2026-11-23, my request; see "Decisions").
    - **The change:** for a point source, the ring is `ann_width` wide at every wavelength.
      - Its inner edge is `r_ann_in` at `lambda_ap`, scaled like the cone.
      - Where the ring would leave the largest circle around the source inside the field, it moves inward just enough to fit, but never inside the cone. A plane with no room outside the cone gets a NaN background and flux.
      - CRETA prints, per band, how many planes are pulled in and how many have no room.
      - `ann_width` must be > 0 (a `ValueError` otherwise), and `MIN_ANNULUS_PIXELS` is 20. Extended sources are unchanged.
    - **Synthetic test** (`tests/M5/annulus/test_point_source_annulus.py`, rewritten):
      - Setup: four MIRI-like bands of 41×41 pixels with rectangular fields (ch1 at 0.13″ per pixel, a ch4-short-like band at 0.5″); a 1 mJy Gaussian with Law et al.'s FWHM; a flat background of +3, −3 or 0 MJy/sr × λ/5.4 µm, with and without noise of 1 MJy/sr per pixel; a cone of 0.3″, `r_ann_in` 0.6″ and `ann_width` 0.2″ at 5.4 µm.
      - The four bands cover the four cases: the ring nominal (ch1-short), pulled in (96 planes of ch1-medium), pulled in or without room (159 and 122 planes of ch1-long), and under 20 pixels (all of ch4-short).
      - **Result: all checks pass.**
        - The ring's edges in every plane match the rule computed from the rectangles to 10⁻¹⁰ px.
        - `ann_width = 0` stops with the `ValueError`.
        - The NaN planes are exactly the no-room and under-20 ones, and CRETA's counts per band are as expected.
        - The background is recovered to 10⁻¹⁵ MJy/sr, and flux(B0) = flux(0) to 10⁻¹⁵. Where the ring is nominal, the flux with background on equals that with it off to 1.3×10⁻⁷.
        - With noise, where the ring is nominal: the background error has mean +0.06 ± 0.05 and rms 0.92 × 1.25σ/√N; the flux error has mean +0.09 ± 0.10 µJy.
      - **Information:** where the ring is pulled in to just outside the cone (ch1-long), the Gaussian's wings in it lower the flux by 0.7–1.5%, and with noise the background comes out 1.5σ high, because the median of steep wings plus noise is not the median of the wings plus that of the noise. A ring pulled in near the cone costs accuracy.
      - **Before** (`1c93f9a`'s CRETA): 17 checks fail. The ring ignores `ann_width` and reaches the field's edge, the minimum is 50, and `ann_width = 0` raises no error.
    - **Regression:** NGC7469's M3 single extraction (no background; extended-source background), 3×3 grid and M5 NIRSpec + MIRI extraction are byte-identical before (`1c93f9a`) and after.
    - **W2246, read only** (`W2246/ring_fit.py`; cone 0.4263″ = 1.5 FWHM, `r_ann_in` 0.8526″ = 3 FWHM, `ann_width` 1.0″, centred at 8.0 µm):

      | Band | Cone | Ring inner → outer | Pulled in | Fewest pixels |
      |---|---|---|---|---|
      | ch1-short | 0.402–0.443″ | 0.803–0.886 → 1.803–1.886″ | no | 490 |
      | ch1-medium | 0.439–0.487″ | 0.878–0.959 → 1.878–1.959″ | 197 planes (6.47–6.63 µm) | 513 |
      | ch1-long | 0.482–0.538″ | 0.965–0.974 → 1.965–1.974″ | 1,285 planes (6.62–7.65 µm) | 537 |
      | ch2-short | 0.531–0.593″ | 1.062–1.186 → 2.062–2.186″ | no | 339 |
      | ch2-medium | 0.588–0.660″ | 1.176–1.321 → 2.176–2.321″ | no | 363 |
      | ch2-long | 0.655–0.738″ | 1.309–1.413 → 2.309–2.413″ | 490 planes (11.06–11.70 µm) | 388 |
      | ch3-short | 0.731–0.826″ | 1.462–1.652 → 2.462–2.652″ | no | 306 |
      | ch3-medium | 0.819–0.930″ | 1.598 → 2.598″ | all 892 planes | 320 |
      | ch3-long | 0.922–1.049″ | 1.724 → 2.724″ | all 1,028 planes | 337 |
      | ch4-short | 1.035–1.196″ | 2.071–2.392 → 3.071–3.392″ | no | 130 |
      | ch4-medium | 1.183–1.371″ | 2.367–2.646 → 3.367–3.646″ | 162 planes (23.51–24.48 µm) | 144 |
      | ch4-long | 1.367–1.580″ | 2.596 → 3.596″ | all 717 planes | 151 |

      - The cone is 1.50 FWHM in every band.
      - Where the ring is pulled in, its inner edge stays at least 2.47 FWHM out (ch3-long and ch4-long at their red ends).
      - No plane lacks room. The only NaN planes are ch4-long's 12 empty ones (28.633–28.699 µm).
    -
  - **W2246's spectrum-only fit: the setup, no fit** (2026-11-23, my request, step 2; `tests/M5/W2246/fit_setup.py`, log `logs/fit_setup_W2246.txt`; my choices are under "Awaiting my OK").
    - **What the range can and cannot constrain** (CAFE's model at the start, and each far-IR component at its upper bounds with no extinction):
      - At the start, HOT is 96% of the model in the range (86% at the blue end, 81% at the red end); DSK 1.4% (9% at the blue end); STB 1.2% (4.5%); WRM 18% at the red end.
      - **CIR:** at most 3×10⁻³⁶ of the data, and its FLX is fixed at 0, so its free TMP has no effect.
      - **CLD:** at most 5×10⁻⁸ of the data. Not constrained.
      - **COO:** at most 1.05× the data, only at 5.05 µm and at FLX 2, 100 K; negligible at its 40 K start. Only weakly constrained, at the red end.
      - **WRM** (AGN-heated, up to 300 K): up to 197× the data at 1.03 µm at FLX 2, 300 K, so it overlaps HOT.
      - **Optical depths:** WRM_TAU also sets PAH_TAU. HOT_TAU, STB_TAU and DSK_TAU act only through the extinction curve below 5.1 µm, against the temperatures and the stellar mix.
      - **The FLX scale** of CIR, CLD, COO, WRM, DSK and PAH: their reference wavelengths (450, 70, 24, 14, 10 and 6.22 µm) lie beyond the data. CAFE's `flux0` then takes the last 20 channels (9.447 mJy at about 5.1 µm), so their [0, 2] bounds are relative to that. HOT's `flux0` at 3.5 µm is 1.760 mJy, STB's at 2 µm 0.330 mJy.
    - **Channel-to-channel scatter against CRETA's quoted errors** (rest-frame spectrum as read; scatter = 1.4826 MAD of successive differences / √2):

      | Band | Median S/N | Scatter / quoted error | With the 1% floor |
      |---|---|---|---|
      | ch1-medium | 7 | 1.96 | 1.95 |
      | ch1-long | 13 | 1.89 | 1.87 |
      | ch2-short | 39 | 1.92 | 1.77 |
      | ch2-medium | 79 | 2.31 | 1.78 |
      | ch2-long | 107 | 2.16 | 1.47 |
      | ch3-short | 287 | 3.09 | 0.98 |
      | ch3-medium | 320 | 3.58 | 1.05 |
      | ch3-long | 291 | 3.18 | 1.03 |
      | ch4-short | 206 | 3.48 | 1.51 |
      | ch4-medium | 122 | 6.03 | 3.80 |
      | ch4-long | 35 | 3.59 | 3.37 |

      - So the quoted errors are 2–6× too small. With the 1% floor (σ_fit = √(σ² + (0.01 F)²)), ch3 matches the scatter, but ch1–ch2 stay 1.5–2× low and ch4-medium and ch4-long 3.4–3.8× low.
      - If adjacent channels are correlated, the successive-difference scatter underestimates the noise, so these ratios are lower limits.
  - **W2246's first spectrum-only fits** (2026-11-23, run set `w2246`, j = 0, 1, 2; W2246's own setup, see "Decisions"; `m5_fit.py`, `w2246_summary.py`, log `logs/w2246_summary.txt`).
    - **Setup:**
      - the ring extraction without ch1-short (`data/W2246/spectra/W2246_MIRI_r0.4263as_ring_noch1s_cube.fits`), z = 4.601, DQ used, flux_scale = 1 + j × 1e-7; 9,895 channels;
      - inpars `params/inpars_jwst_miri_W2246_M5_spec.ini`, the copy of my file with 10 changes (diff in `logs/inpars_W2246_M5_spec_diff.txt`), through `W2246/cafe_dir_W2246/`;
      - the shipped `default_opt.cafe`, with CRETA's errors and its 1% floor; no photometry; `dev` @ `1bd172a`.
      - 12 free parameters: WRM_FLX, WRM_TMP, WRM_TAU, HOT_FLX, HOT_TMP, HOT_TAU, STB_FLX, STB_TAU, STB_010, DSK_FLX and DSK_TAU, plus the 3.3 µm PAH's peak; PAH_TAU = WRM_TAU.
    - **χ² (floored):**

      | j | χ² | χ²/N | Δχ² to the best | Stop |
      |---|---|---|---|---|
      | 2 | 109,441.68 | 11.060 | 0 | ftol + xtol |
      | 1 | 109,453.44 | 11.062 | 11.8 | ftol + xtol |
      | 0 | 109,734.02 | 11.090 | 292.3 | xtol |

      - Only 1 of 3 is within Δχ² < 1 of the best; the spread is 292.
      - One minimize call each, 925–1,069 evaluations, 25 s per fit.
    - **Continuum** (j = 2 / j = 1 / j = 0; value ± lmfit's error):

      | Parameter | j = 2 | j = 1 | j = 0 |
      |---|---|---|---|
      | HOT_TMP | 1303 ± 185 K | 1291 ± 161 K | 1063 ± 79 K |
      | HOT_FLX | 0.723 ± 0.035 | 0.725 ± 0.031 | 0.763 ± 0.018 |
      | HOT_TAU | 2.82 ± 0.12 | 2.81 ± 0.10 | 2.67 ± 0.05 |
      | WRM_TMP | 264 ± 174 K | 248 ± 169 K | 225 ± 170 K |
      | WRM_FLX | 0.61 ± 0.55 | 0.67 ± 0.62 | 0.78 ± 0.90 |
      | WRM_TAU (= PAH_TAU) | 7.4 ± 3.3 | 7.1 ± 3.4 | 7.1 ± 4.2 |
      | DSK_FLX | 0.0062 ± 0.0055 | 0.0059 ± 0.0039 | 0.0023 ± 0.0007 |
      | DSK_TAU | 0.19 ± 0.34 | 0.18 ± 0.62 (fixed after the fit) | 0.0017 (fixed after the fit) |

      - **STB_FLX ends at 0** (its lower bound) in all three, and is fixed after the fit. STB_TAU and STB_010 are then undetermined (errors 10⁴–10⁵).
    - **Share of the continuum** (best fit, j = 2; ∫F_ν dν):

      | Window (µm rest) | HOT | WRM | DSK | STB |
      |---|---|---|---|---|
      | 1.0–1.5 | 0.56 | 0 | 0.44 | 0 |
      | 1.5–2.0 | 0.89 | 0.001 | 0.11 | 0 |
      | 2.0–2.5 | 0.94 | 0.011 | 0.047 | 0 |
      | 2.5–3.0 | 0.92 | 0.054 | 0.031 | 0 |
      | 3.0–3.5 | 0.81 | 0.16 | 0.024 | 0 |
      | 3.5–4.0 | 0.65 | 0.34 | 0.019 | 0 |
      | 4.0–4.5 | 0.47 | 0.52 | 0.016 | 0 |
      | 4.5–5.12 | 0.32 | 0.67 | 0.012 | 0 |
      | whole range | 0.66 | 0.31 | 0.035 | 0 |

      - j = 0 and j = 1 give HOT 0.56–0.66 and DSK 0.34–0.44 at 1.0–1.5 µm.
    - **3.3 µm PAH:** its peak ends at 0 in all three fits and is fixed after the fit, so the PAH table is empty.
    - **χ²/N per band** (j = 2; j = 0 and 1 within 0.5, except ch3-short 4.31–4.84):

      | Band | χ²/N |
      |---|---|
      | ch1-medium | 15.7 |
      | ch1-long | 9.3 |
      | ch2-short | 11.4 |
      | ch2-medium | 10.6 |
      | ch2-long | 8.2 |
      | ch3-short | 4.8 |
      | ch3-medium | 3.5 |
      | ch3-long | 2.3 |
      | ch4-short | 25.7 |
      | ch4-medium | 16.7 |
      | ch4-long | 24.0 |
      | all | 11.06 |

  - **The three lines unmasked, before any fit** (2026-11-23, my request; `W2246/line_width_check.py`, log `logs/line_width_check_W2246.txt`). *(Stopped before fitting: the width bounds would stop a broad line.)*
    - **Setup:**
      - `params/inpars_jwst_miri_W2246_M5_spec_lines.ini` = the first copy with `hrecomb_input = 'lines.H_recombination_W2246_M5_3lines.txt'` and `FitGamma_LIN_N = True` (diff in `logs/inpars_W2246_M5_spec_lines_diff.txt`).
      - That table is a work-folder copy of my H table (`W2246/tables/`) with Paschen(5-3), Paschen(4-3) and Brackett(5-4) at MASK = 0; their DOUBLE is already 0. It is linked into `W2246/cafe_dir_W2246/` by `make_cafe_dir.py`.
    - **Width bounds** (FWHM), as `make_feat_pars` sets them for a single (narrow) component:
      - lower bound = the instrumental width / 1.05;
      - upper bound = max(1.05 × the instrumental width, `EPSGamma_LIN_N`). My file has `EPSGamma_LIN_N` = 400 km/s.

      | Line | Observed | Band | Width start | Bounds |
      |---|---|---|---|---|
      | Paβ | 7.181 µm | ch1-long | 89 km/s | 85–400 km/s |
      | Paα | 10.505 µm | ch2-long | 100 km/s | 95–400 km/s |
      | Brα | 22.697 µm | ch4-medium | 174 km/s | 165–400 km/s |

      - The centres are fixed at z = 4.601 (`FitWave0_LIN_N` False; `EPSWave0_LIN_N` 100 km/s if freed).
    - **Paα is dropped by `fit_spec`'s default** (`force_all_lines = False`): its starting amplitude at the instrumental width comes out ≤ 0. Only with `force_all` is it kept (16 → 18 free parameters).
    - *(Replaced 2026-11-23 by my final line choice; see "Decisions" and the next bullet.)*
  - **W2246 with the final line choice: narrow and broad Paβ, Paα and Brα** (2026-11-23, run set `w2246lines`, j = 0, 1, 2; `m5_fit.py`, `w2246_summary.py`, `W2246/line_bounds.py`; logs `logs/w2246_summary.txt` (both runs side by side) and `logs/line_bounds_W2246.txt`).
    - **Setup:** as the first run, with `params/inpars_jwst_miri_W2246_M5_spec_lines.ini` and `fit_spec(force_all_lines=True)`; `dev` @ `6b9fe9e`.
      - The inpars copy differs from my file by the first copy's 10 changes plus: `hrecomb_input = 'lines.H_recombination_W2246_M5_3lines.txt'`, `FitWave0_LIN_B`, `FitGamma_LIN_N` and `FitGamma_LIN_B` True, `EPSWave0_LIN_B` 1500, `EPSGamma_LIN_B` 3000 (diff in `logs/inpars_W2246_M5_spec_lines_diff.txt`).
      - That table copy differs from my H table only by MASK 0 and DOUBLE 1 for Paschen(5-3), Paschen(4-3) and Brackett(5-4) (`logs/H_table_W2246_M5_3lines_diff.txt`).
      - 27 free parameters: the 12 before, plus each line's narrow width and peak, and broad centre, width and peak.
    - **Bounds** (km/s; CAFE sets the narrow and broad options separately, as asked):
      - Narrow: centre fixed at 0; FWHM from 89, 100 and 174 (Paβ, Paα, Brα: the instrumental width) within 85–400, 95–400 and 165–400.
      - Broad: centre free from −200 within −1,493 to +1,500 (CAFE puts the blue limit at λ₀/(1 + 1500/c)); FWHM from 3× the instrumental width (266, 300, 521) within 85–3,000, 95–3,000 and 165–3,000.
      - Peaks in [0, ∞). Paα's starting peak is the smallest positive one (`force_all`).
    - **χ² (floored):**
      - 108,487.41 (j = 2), 109,177.30 (j = 1), 109,266.38 (j = 0); χ²/N 10.96–11.04.
      - Only 1 of 3 within Δχ² < 1 of the best; spread 779, against 292 with the lines masked.
      - The best is 954 below the best with the lines masked. Each fit took 20 s.
    - **Continuum, best fits** (lines / lines masked):
      - HOT_TMP 793 ± 296 K / 1303 ± 185 K (704–801 / 1063–1303 over the fits); HOT_FLX 0.815 / 0.723; HOT_TAU 2.45 / 2.82.
      - WRM_TMP 215 / 264 K; WRM_FLX 0.86 (fixed after the fit) / 0.61; WRM_TAU 7.7 / 7.4.
      - DSK_FLX 0 (its lower bound, fixed after the fit) / 0.006; STB_FLX 0.012 / 0; STB_010 0 / 0.28.
    - **Share of the continuum, best fits** (lines / lines masked):
      - over 1.0–5.12 µm: HOT 0.73 / 0.66, WRM 0.26 / 0.31, DSK 0 / 0.035, STB 0.007 / 0;
      - at 1.0–1.5 µm: HOT 0.74 / 0.56, STB 0.26 / 0, DSK 0 / 0.44;
      - at 4.5–5.12 µm: HOT 0.39 / 0.32, WRM 0.61 / 0.67.
    - **Lines** (best fit, j = 2; the three fits agree unless noted; "fixed" = fixed by CAFE after the fit):

      | Component | Centre | FWHM | Flux (observed) | Ends at a bound |
      |---|---|---|---|---|
      | Paβ narrow | fixed | 90 km/s (lower bound 85) | 3×10⁻²² ± 7×10⁻²¹ W/m² | no; fixed after the fit |
      | Paβ broad | +20 ± 92 km/s | 1,206 ± 234 km/s (1,174–1,206 over the fits) | 9.7×10⁻²⁰ ± 1.1×10⁻¹⁹ W/m² | no |
      | Paα narrow | fixed | 400 km/s | 6×10⁻²¹ ± 2×10⁻²⁰ W/m² | width at its upper bound, all fits |
      | Paα broad | −1,493 km/s | 3,000 km/s | 2.3×10⁻¹⁹ ± 2.5×10⁻¹⁹ W/m² | centre at its lower and width at its upper bound, all fits |
      | Brα narrow | fixed | 400 km/s | 1×10⁻²⁰ ± 1.2×10⁻¹⁹ W/m² | width at its upper bound, all fits |
      | Brα broad | +1,500 km/s | 3,000 km/s | 1.0×10⁻¹⁸ ± 1.0×10⁻¹⁸ W/m² | centre and width at their upper bounds in j = 2; in j = 0 and 1, −373 and −406 ± ~470 km/s, FWHM 1,171 and 1,245 ± ~590 km/s, flux 2.9×10⁻¹⁹ ± 3.4×10⁻¹⁹ W/m² |

      - Every line flux has S/N ≤ 1.
    - **3.3 µm PAH:** its peak ends at 0, at its lower bound, and is fixed after the fit, in all six fits.
    - **χ²/N per band, best fits** (lines / lines masked):

      | Band | Lines | Lines masked |
      |---|---|---|
      | ch1-medium | 16.28 | 15.67 |
      | ch1-long | 8.62 | 9.30 |
      | ch2-short | 11.40 | 11.41 |
      | ch2-medium | 10.61 | 10.56 |
      | ch2-long | 7.57 | 8.21 |
      | ch3-short | 3.76 | 4.84 |
      | ch3-medium | 3.60 | 3.50 |
      | ch3-long | 2.26 | 2.33 |
      | ch4-short | 26.87 | 25.69 |
      | ch4-medium | 17.30 | 16.65 |
      | ch4-long | 23.53 | 24.00 |
      | all | 10.96 | 11.06 |
- **W2246 test closed (2026-11-24, my decision).** It was a check of CAFE and CRETA, not a fit of W2246's science: no more W2246 runs. W2246's fit results above stay as they are; its band values were removed on 2026-11-27 (CLAUDE.md §7). Its general findings:
  1. **CRETA's errors are too small in every band of both sources** (W2246 and NGC7469; added 2026-11-24, my decision). This sets CAFE's weights and inflates χ².
     - The scatter is 1.4826 × the MAD of successive differences / √2, per band, on the spectrum as `fit_spec` reads it.
     - It is about 2–6× CRETA's quoted errors in W2246 (1.9–6.0; `tests/M5/logs/fit_setup_W2246.txt`).
     - It is 5–40× in NGC7469's NIRSpec + MIRI extraction (`extractions/NGC7469_NIRSpec+MIRI_dqfix/`, median S/N 600–7,000; `tests/M5/scatter_check.py`, log `tests/M5/logs/scatter_check_NGC7469.txt`).
     - The 1% floor hides it in bright spectra: in NGC7469 the errors are ≥ the scatter in 13 of 15 bands (scatter / error 0.24–0.78; 1.01 in ch4-medium, 1.58 in ch4-long).
     - It does not hide it in faint ones: W2246 is still 1.5–3.8× short outside ch3, and about 1 in ch3 (median S/N about 300).
  2. **The fits again don't converge to one solution** (M4's known behaviour). In each of the three run sets (lines masked, narrow and broad lines, 1-D residual-fringe corrected), only 1 of 3 plain fits with rounding-level inputs is within Δχ² < 1 of the best; the spreads are 292, 779 and 277.
  3. **CAFE dims the lines by the PAH extinction, tied to WRM_TAU.** So line fluxes depend on a possibly poorly constrained continuum parameter. A design question, not a bug.
     - In `get_model_fluxes`, `fLIN = extPAH ×` the Gaussians.
     - Every shipped inpars file ties `PAH_TAU` to `WRM_TAU`, with `PAH_MIX = 1` (mixed).
     - `extPAH` is computed only when `PAH_FLX > 0`; `PAH_FLX` is fixed at 1 in every shipped file.
     - In W2246's fit with lines (WRM_TAU 7.7), the lines kept 0.063 (Paβ), 0.097 (Paα) and 0.26 (Brα) of their unextincted flux.
  4. **MAST's MRS cubes skip both the residual-fringe step (`S_RESFRI`) and adaptive trace modelling (`S_TRCMOD`).** This holds for all 12 `c1003` cubes, pipeline 3.0.0.
     - The pipeline's 1-D residual-fringe fitter removes fringes where they dominate the noise:
       - It used `fit_residual_fringes_1d`, jwst 3.0.0 defaults, env `cafe-jwst`.
       - ch2-long's 2.89 cm⁻¹ ripple drops from 1.1% to 0.2% of the continuum.
       - It found the dichroic fringe (0.35–0.48 cm⁻¹) in every ch3 and ch4 band.
       - With the correction, χ²/N fell most in ch4-medium (16.65 → 9.56) and ch3-long (2.33 → 1.69).
     - It fails in faint ch1: in ch1-long it fits 1.44 cm⁻¹ and leaves the 2.78 cm⁻¹ ripple (6.5% of the continuum) untouched.
     - See M8.

- **GOALS JWST-only tests of CAFE (2026-11-26, my request; see "Decisions")**: NIRSpec + MIRI single extractions of two regions in each of five fields, to check that CAFE handles a range of spectra.
  - **Step 2, read only: the MIRI bands' alignment and centring per instrument** (2026-11-26; `tests/M5/goals/miri_bands.py`, `centring_check.py`; logs `tests/M5/logs/goals_miri_bands.txt`, `goals_centring_check.txt`).
    - **CRETA's existing per-band centring (`perband_cent`) does not fix this.**
      - It centroids each band's whole-band median in an 11-pixel box, so it follows the source's structure and its neighbours.
      - Against the 5.4 µm position, it moves 0.01–0.16″ in ch1–ch3. In VV114's ch4 it moves 0.6–1.5″, because that 3.9″ box holds VV114 E's other components.
    - **Centring each instrument on its own data recovers the NIRSpec − MIRI offsets.**
      - Setup: CRETA's method (the 5-plane sum, centroid_2dg in the 11 × 11 box). MIRI is centred at 5.4 µm. NIRSpec's box starts at the MIRI centroid, then is re-placed at the last centroid until it converges.
      - At 3.6–5.1 µm (G395H), the NIRSpec − MIRI difference matches the cross-correlation offset within 0.02″ in all five fields, VV114's 0.62″ included. Without re-placement it matches within 0.03″.
      - At 1.6 µm it fails in three fields: nuc2 0.54″ off, IIZw096 0.47″, and in VV114 it runs away. At 2.4 µm it fails in IIZw096 (0.19″). There the near-IR peak is not the mid-IR source.
    - For a Gaussian PSF (FWHM ∝ λ, equal to MIRI's at 5.4 µm), an unaligned NIRSpec point-source cone keeps this fraction of its flux:

      | Offset | 5.0 µm (0.23″ cone) | 2.0 µm (0.09″ cone) |
      |---|---|---|
      | 0.10″ | 89% | 39% |
      | 0.19″ | 61% | ~0 |
      | 0.31″ | 20% | ~0 |
      | 0.62″ | 0 | 0 |

    - The design is under "Awaiting my OK". *(Decided 2026-11-26 with my changes; see step 3.)*
  - **Step 3: per-instrument centring in CRETA, commit `8468f03` and its fixes `ee068a1`** (2026-11-26, my decisions under "Decisions"). Work folder: `tests/M5/goals/centring_waves.py`, `tests/M5/centring/`; logs `tests/M5/logs/goals_centring_waves.txt`, `test_centring_per_instrument_{before,after}.txt`, `centring_real_compare.txt`; after the fixes, `test_centring_per_instrument_{before,after}_fixes.txt` and `centring_regression_{runs,compare}_fixes.txt`.
    - **Synthetic test** (`test_centring_per_instrument.py`; setup in its docstring: G235H and G395H at 0.10″ rotated by 30°, ch1-short and ch1-medium at 0.13″; 1 mJy point source and a 0.3 mJy neighbour 1.2″ away; 1% noise; user position 0.08″ off; point source r = 0.25″ at 5.4 µm).
      - Failing case (dcaf4e4's CRETA, one centring at 5.4 µm): the NIRSpec aperture lies 0.316″ and 0.600″ from the source in NIRSpec's frame. G395H at 5.0 µm keeps 20% and ~0 of the zero-offset flux, G235H at 2.0 µm ~0. No offset is reported (3 FAIL).
      - After (5.12 µm for both):
        - (a) the reported offset is within 0.0007″ of the truth in all three cases (0.60″ included, beyond the 0.5″ half box); the csv header, metadata and `_cube.fits` agree;
        - (b) both gratings' spectra equal the zero-offset case's to ≤ 8 × 10⁻¹²;
        - (c) centring off at the reported MIRI position with `nirspec_offset` = the reported offset reproduces the centred spectra to 3.6 × 10⁻⁵ (G235H at 1.66 µm; other bands ≤ 6 × 10⁻⁶), from the outputs' 10⁻⁸ deg positions;
        - (c0) centring off with the default `nirspec_offset`: bit-identical to today's;
        - (d) MIRI only: the centre and fluxes are unchanged (the first centroid already converges);
        - (e) the four errors stop with their messages. 15 PASS, 0 FAIL.
    - **Regression, NGC7469, centring off** (dcaf4e4's CRETA against `8468f03`): 12 MIRI cubes (0.5″ cylinder, with and without background) and NIRSpec + MIRI (15 cubes, 1.5″, with the default and with an explicit `nirspec_offset = 0, 0`).
      - Data bit-identical everywhere: `.fits` tables, `_cube.fits` and csv tables.
      - Expected header changes only: the metadata loses `Centering_lambda`; the csv header loses "Centering lambda" (which printed the raw parameter string, comment included); with NIRSpec cubes, the metadata, csv header and `_cube.fits` gain NIRSpec's position and the offset (5 × 10⁻¹²″, see "Biases").
    - **Real data, the five GOALS main sources** (positions of `regions.py`; r = 0.25″ at 5.4 µm, cone except nuc1's cylinder; `real_runs.py`, `real_compare.py`).
      - G395H + ch1-short, each centred at 5.12 µm. The reported offsets match the cross-correlation within 0.009–0.017″ (the cross-correlation steps by 0.02″):

        | Field | Reported NIRSpec − MIRI (east, north) | Cross-correlation | Difference |
        |---|---|---|---|
        | NGC7469 | +0.157″, +0.114″ (0.194″) | +0.16″, +0.10″ (0.19″) | 0.015″ |
        | NGC3256 nuc1 | +0.301″, −0.071″ (0.310″) | +0.30″, −0.08″ (0.31″) | 0.009″ |
        | NGC3256 nuc2 | +0.270″, −0.106″ (0.290″) | +0.28″, −0.12″ (0.30″) | 0.017″ |
        | IIZw096 | +0.111″, −0.008″ (0.112″) | +0.10″, −0.02″ (0.10″) | 0.016″ |
        | VV114 | +0.605″, +0.006″ (0.605″) | +0.62″, 0.00″ (0.62″) | 0.016″ |

      - Against today's single centring at 5.4 µm, G395H's flux at 5.0 µm grows by ×1.58 (NGC7469), ×2.28 (nuc1), ×3.77 (nuc2), ×1.10 (IIZw096) and ×69 (VV114).
      - The G395H/ch1-short stitching ratio cannot test the alignment here.
        - NGC7469 goes from 1.22 to 0.79: G395H is now 27% above ch1-short in the overlap. CRETA's NIRSpec cone follows MIRI's FWHM at 5.4 µm, and NIRSpec's PSF is narrower.
      - MIRI only (12 bands, centring on), against today's single centring at 5.4 µm:
        - At the same 5.4 µm, re-placement alone leaves the centre unchanged in four fields. NGC3256 nuc1's centre moves 0.012″, and its fluxes change by −0.6% to 0% per band (median; planes −1.4% to +0.8%).
        - At 5.12 µm, the centres move by 0.002–0.008″, and the fluxes change by −0.4% to +0.3% per band (median; planes −0.7% to +0.6%).
      - No centring failed, and no re-placement reached the cap.
    - **Fixes, commit `ee068a1`** (my decisions of 2026-11-26 under "Decisions"): re-placement until the centre moves by < 0.1 pixel, at most 10 times; 5.12 µm in the four shipped single-extraction files; the names and words `8468f03` added spelled as the code spells them (center, centering). The synthetic and NGC7469 tests were rerun, now with the tolerances of CLAUDE.md §4 (0.1% for fluxes, 0.01″ for positions):
      - Synthetic: the failing case is unchanged (3 FAIL). After the fixes, 18 PASS, 0 FAIL.
        - (a) now checks each output against the truth, totals included: the csv header (3 decimals) within 0.0010″, the metadata and `_cube.fits` within 0.0007″. The offsets equal `8468f03`'s to 4 decimals.
        - (c) is now a position check: centring off at the MIRI centre, with `nirspec_offset` as written to `_cube.fits`, puts NIRSpec's extraction position 0, 5 × 10⁻⁵″ and 0 from its centred position in the three cases.
        - (c0): every spectrum within 0.1% of today's (largest difference 0). (b), (d) and (e) as before.
      - Regression, NGC7469, centring off (the same four comparisons): fluxes and errors agree within 0.1% (largest difference 0); wavelengths, band names, radii and DQ are equal; the header changes are those listed above.
      - The GOALS real-data runs were not repeated with the 0.1-pixel criterion.
  - **Stitching check in CRETA's single extraction, commits `712ca70` and `7c08580`** (2026-11-27, my decisions under "Decisions"). Work folder: `tests/M5/stitch_check/` (`test_stitch_check.py`, `regression.py`); logs `tests/M5/logs/test_stitch_check_{before,712ca70,after}.txt` and `stitch_check_regression.txt`. *(Rerun 2026-11-27 for `7c08580`, with the S/N from the scatter of the flux and the case with the reference in the middle; it replaces the first run's 14 checks.)*
    - Synthetic cubes on one wavelength grid (0.002 µm planes, 0.13″ pixels): MIRI ch1-short, ch1-medium, ch1-long and ch2-short, and NIRSpec G395H (4.50–5.27 µm). A 1 mJy point source, flat in wavelength, times a known factor per band; no noise. ERR 1 MJy/sr. An r = 0.5″ cylinder, no centring, no background, stitching reference ch1-short.
    - The low-S/N case multiplies each plane by 1 + 4 s, with s a sawtooth from −1 to 1 with a period of 41 channels, the same at each wavelength in both bands. Each overlap holds one full period, so its median is the channel with s = 0: the ratio stays 1.2, with S/N 1.5.
    - Before (`839f000`): CRETA runs every case to the end, with no error and no warning; 9 of 16 checks fail (the 7 that pass check what both versions do).
    - `712ca70` (S/N from the error arrays): 14 PASS, 2 FAIL. The two low-S/N checks fail: with ERR 1 MJy/sr the S/N is high and no warning is printed.
    - `7c08580`: 16 PASS, 0 FAIL.
      - A ratio of 2.5 stops CRETA with `Stitching ratio ch1_MEDIUM / ch1_SHORT of the r = 0.5" aperture: 2.5, outside 0.5-2 (stitch_check)`, and no spectrum is written.
      - With `stitch_check = False`: the same message, once, as a warning. The spectrum equals the one from before the check (largest difference 0), and ch1-long / ch1-medium (1.1) gives no warning.
      - A ratio of 1.2 with the sawtooth scatter: a warning with S/N 1.5, equal to the S/N computed from the scatter of the csv's flux (1.527).
      - No overlap (ch1-short, ch2-short), and no valid data in the overlap (ch1-medium's overlap planes with DQ = 1): a warning that the ratio is not measured and set to 1.
      - Reference in the middle (G395H 0.25, ch1-short 1, ch1-medium 2.5, ch1-long 0.75, `stitch_check = False`): one warning per join, naming ch1_SHORT / G395H with 4, ch1_MEDIUM / ch1_SHORT with 2.5, and ch1_LONG / ch1_MEDIUM with 0.3.
    - Regression, NGC7469, centring off, `stitch_check` by default: the 12 MIRI cubes at 0.5″ with and without background, and NIRSpec + MIRI at 1.5″. No stitching warning. Every flux and error is identical (largest difference 0), and the headers are identical; only the csv's PSF-path line differs, as it names the checkout.
      - Rerun 2026-11-27 on the code of `7c08580` and `a220844`: the same result.
    - The aperture-correction branch of `checkStitchRatios` is not tested (that path is a separate item; see "CRETA aperture-correction path").
  - **Reworded error messages, commit `a220844`** (2026-11-27). `tests/M5/messages/test_messages.py`; logs `tests/M5/logs/test_messages_{712ca70,after}.txt`.
    - Inputs: a parameter file with `lambda_cent` (on the synthetic cubes of the stitching check), and `getRpixPointSource` for a MIRI cube with λ_ap = 4.5 µm.
    - On `712ca70` both errors are raised with the old text (2 FAIL); after, with the new text (2 PASS).
  - **No NIRSpec FWHM law in CRETA, commit `e7689df`** (2026-11-30, my decision under "Decisions"). Work folder: `tests/M5/nirspec_fixed/` (`test_nirspec_radius.py`, `regression.py`, `params/`); logs `tests/M5/logs/test_nirspec_radius_{before,after}.txt` and `nirspec_fixed_regression.txt`.
    - Synthetic cubes: NIRSpec G140H, G235H and G395H (0.97–5.27 µm, 0.10″ pixels) and MIRI ch1-short (0.13″ pixels), 61 × 61 pixels, 0.05 µm planes, with a uniform surface brightness S = λ/µm MJy/sr and no noise. A point-source extraction with r_ap = 0.25″ at 5.4 µm at the field's centre: no centring, no background, stitching reference ch1-short. Radii are checked within 0.05% (an aperture's area goes as its radius squared, so this is the 0.1% flux criterion), fluxes within 0.1%.
    - Before (`6992fa3`): 4 of 7 checks fail. NIRSpec's R_ap runs from 0.045″ to 0.244″ instead of 0.25″, and its flux follows. The ring's inner edge (r_ann_in = 0.5″, ann_width = 0.3″) runs 0.090–0.173″ in G140H and 0.266–0.488″ in G395H. MIRI's three checks pass.
    - After: 7 PASS. NIRSpec's R_ap is 0.25″ and the ring's inner edge 0.5″ at every wavelength. The uniform field's flux is S π R_ap² within 2 × 10⁻⁶ in both instruments. MIRI's radii follow the MRS law as before.
    - Regression, NGC7469, centring off, `stitch_check` by default: the three earlier runs (12 MIRI cubes at 0.5″ with and without background; NIRSpec + MIRI at 1.5″; all cylinders) and two MIRI point-source runs (0.5″ at 5.4 µm, without and with the ring, r_ann_in = 1.0″, ann_width = 0.3″). No stitching warning. Every flux and error is identical (largest difference 0), and the headers are identical; only the csv's PSF-path line differs, as it names the checkout.
- *(The W2246 to-do "when its PSF arrives, compute the aperture correction with the same cone and annulus" is closed (2026-11-24, my decision). The PSF-based aperture correction becomes part of M8 and won't wait for PSFs here.)*

- **`phot['weight']` in the caller's dict** (2026-11-27, my request: check whether it can change a result). `cafe_grinder` writes the photometric weights into the photometry dict it receives (`fit_spec`'s `phot_dict`, kept as `self.phot_dict`), then rebinds `phot` to a normalised copy. Only `chisquare` reads `'weight'` (`cafe_lib.py:424`), from that copy, made right after the weights are computed in the same call; nothing else reads the key, and the products don't hold it. So it cannot change a result. Not fixed.

- **GOALS fits on starlight (2026-12-01 to 2026-12-02).** Plain fits of the 11 regions' NIRSpec + MIRI spectra, with the regions, spectra, redshifts (IIZw096 0.036098) and inpars per region of the GOALS tests above, the shipped `default_opt.cafe`, no photometry and the DQ used, on starlight (CLAUDE.md §12). The steps, scripts and inputs are in the work folder's test log; the outputs in `tests/M5/goals_fits_starlight/`, `goals_fits_lines/` and `goals_fits_lines2/`.
  - **Rerun at `8f18126` (2026-12-01): 3 fits per region (j = 0, 1, 2).**
    - **Results** (full tables in `logs/summary.txt`). χ² with the 1% floor; "same fit" means Δχ² < 1 from the region's best.

      | Region | Inpars | Accepted | Best χ²/(N − free) | χ² range | Same fit | Time [h] |
      |---|---|---|---|---|---|---|
      | 1 | AGN | 3 | 6.05 | 6.1 | 2 of 3 | 0.16–0.26 |
      | 2 | SB | 3 | 23.5 | 2,167 | 1 | 0.16–0.43 |
      | 3 | SB | 0: evaluation limit in all 5 attempts | 73.6 | 106,289 | 1 | 4.26–4.29 |
      | 4 | SB | 3 | 35.8 | 1,074 | 1 | 0.10–0.14 |
      | 5 | SB_and_AGN | 3 | 1238 | 7,219 | 1 | 0.05 |
      | 6 | SB | 3 | 80.9 | 132,311 | 1 | 0.20–0.32 |
      | 7 | SB | 3 | 57.5 | 390 | 1 | 0.23–0.90 |
      | 8 | SB | 3 | 23.4 | 9.7 | 2 | 0.17–0.19 |
      | 9 | SB_and_AGN | 3 | 86.8 | 0.08 | 3 | 0.02–0.03 |
      | 10 | SB | 3 | 85.2 | 16.2 | 1 | 0.13–0.15 |
      | 11 | SB | 3 | 74.2 | 92,012 | 1 | 0.19–2.47 |

      - **Region 3:** every attempt of its three fits reached the evaluation limit (139,000). CAFE reports the last attempt, with χ² 1.47–1.57 × 10⁶, although the best attempt reached 1.31 × 10⁶ (j = 2, attempt 1).
      - **Two minima, each with large χ² gaps:** in region 6, j = 2 (COO 39.5 K, WRM 76.2 K, HOT 495 K) lies 132,311 above j = 0 and 1 (45.3, 54.6, 1521 K). In region 11, j = 0 (HOT_FLX 0, WRM_TMP 146 K, WRM_TAU 2.00) lies 92,012 above j = 1 and 2 (WRM_TAU 1.39). Region 11's j = 0 also reached the evaluation limit in its first two attempts.
      - **Dust temperatures out of order:** region 5, all three fits (COO_TMP 49.6–50.0 K > WRM_TMP 42.7–42.8 K; HOT 1379–1521 K); region 10, all three (66.4 K > 44.3 K; HOT 1521.3 K).
      - **Continuum parameters at a bound:**
        - STB_COV at 1 in every SB fit except region 3's.
        - STB_010 at 1 in regions 2, 6 (j = 0, 1), 8, 10 and 11, and at 0 in region 7.
        - HOT_TMP at its upper bound, 1521.3 K, in 5 (j = 1), 6 (j = 1), 10 (all) and 11 (j = 1).
        - HOT_TAU at 0 in regions 2 and 7.
        - DSK_FLX at 0 in region 5.
        - WRM_TAU at 0 in region 9.
        - HOT_FLX at 0 in region 11, j = 0.
      - **Broad components only the SB line tables have** (27 lines). In the 7 converged SB regions, 22–26 of them per region, 513 component-fits in all:
        - 73 end at 0;
        - of the other 440, 240 end with their width, their centre or both at a bound;
        - in 245 of those 440, the broad peak exceeds the narrow one, or the narrow one is at 0.
      - **Narrow components at 0 in at least one fit, by `init_feats`' estimate / window σ (median over the 3 fits), region 3 aside:** 0–1, 28 of 80; 1–3, 70 of 207; ≥ 3, 148 of 1,054.
        - Of the per-fit cases with estimate / σ ≥ 3, 385 in all, the flux went elsewhere in 185:
          - in 65, to its broad component;
          - in 95, to a narrow line within 0.1% in wavelength, e.g. D I and He II next to H I;
          - in 25, to both.
        - The other 200 involve 36 lines, 10 of them at 2.87–3.21 µm.
      - **`WRM_TAU` and the lines** (`PAH_TAU = WRM_TAU`): intrinsic / observed line strength in the best fits ranges from 1.00 (region 9, WRM_TAU 0) to 4.17 (Pa α in region 5, WRM_TAU 3.09). Region 11's two minima (WRM_TAU 2.00 and 1.39) move the intrinsic strengths of 7 of the 8 tabulated lines by 9.5–31% and their observed ones by at most 6%. For the eighth, [O IV], the two figures are 53% and 43%.
      - **Figures, and the median data / model of each region's best fit:**
        - **3 µm ice:** at 2.95–3.10 µm, 0.57–0.88 in regions 2, 3, 4, 5, 6, 9, 10 and 11 (0.96–0.98 in 1, 7 and 8).
        - **CO₂ at 4.27 µm:** in 4.255–4.285 µm, relative to 4.18–4.22 and 4.33–4.37 µm, 0.05 (region 5) to 0.82 in the same 8 regions.
        - **CO:** at 4.55–4.75 µm, relative to its sides, 0.58 in region 5 and 0.91 in region 6.
        - **Region 5:** the model also misses the 1.6–2.9 µm rise and the 3.4–4.7 µm continuum, by factors of several.
        - **22–25 µm:** 0.94–0.95 in regions 5, 6, 7 and 10.
  - **With the prominent-line tables, at `9879a65` (2026-12-02): one fit per region (j = 0).**
    - **Results** (full tables in `logs/summary.txt`). χ² with the 1% floor.

      | Region | Inpars | Converged, accepted | Evaluations | χ²/(N − free) (rerun j = 0) | Free (start → final) | Time [min] |
      |---|---|---|---|---|---|---|
      | 1 | AGN | ftol, yes | 5,200 | 8.21 (6.05) | 129 → 113 | 2.1 |
      | 2 | SB | ftol, yes | 1,314 | 22.1 (23.5) | 100 → 89 | 0.6 |
      | 3 | SB | ftol, yes | 3,782 | 26.4 (75.2) | 101 → 90 | 1.5 |
      | 4 | SB | ftol, yes | 4,289 | 24.3 (35.8) | 101 → 93 | 1.6 |
      | 5 | SB_and_AGN | ftol, yes | 3,908 | 367 (1238) | 121 → 83 | 1.3 |
      | 6 | SB | ftol, yes | 2,244 | 49.1 (80.9) | 101 → 91 | 0.9 |
      | 7 | SB | ftol, yes | 6,923 | 68.6 (57.4) | 107 → 99 | 2.6 |
      | 8 | SB | ftol, yes | 3,678 | 22.4 (23.4) | 107 → 92 | 1.4 |
      | 9 | SB_and_AGN | ftol, yes | 4,358 | 20.3 (86.8) | 120 → 98 | 1.2 |
      | 10 | SB | ftol, yes | 2,964 | 43.8 (85.2) | 101 → 94 | 1.1 |
      | 11 | SB | ftol, yes | 4,121 | 35.2 (78.8) | 102 → 93 | 1.6 |

      - **Continuum parameters at a bound:** STB_COV at 1 in every SB region; STB_010 at 1 in 1, 2, 6, 8, 10 and 11, at 0 in 7; HOT_TAU at 0 in 2; COO_TAU at 0 in 6; HOT_TMP at its lower bound (200 K) in 6 and its upper (1521.3 K) in 11.
      - **Dust temperatures out of order:** region 5 (COO 47.2 K > WRM 36.3 K; HOT 562.5 K) and region 10 (66.5 K > 42.5 K; HOT 382.3 K).
      - **Absorption optical depths:** ICE3_TAU 0.05–0.55, ICE6_TAU 0.02–0.67, CO2_TAU 0.01–0.98, HAC_TAU 0–0.12, CORV_TAU 0–0.24, except region 5, where ICE3_TAU and CO2_TAU end at their upper bound, 2 (ICE6_TAU 1.35). HAC_TAU ends at 0 in 7 regions, CORV_TAU in 6.
      - **Band residuals, rerun j = 0 → this run:** ice closer to 1 in all 11 regions (now 0.95–1.01, region 5 0.80); CO₂ in 10 (now 0.89–1.07, region 5 0.25; region 7 0.96 → 1.07); CO in 6 (region 5 0.58 → 0.78; region 10 1.01 → 1.11, region 7 1.16 → 1.21; the others 0.95–1.01).
      - **Broad components:** 70 fitted; 1 ends at 0 ([Ne V] 24.32, region 5). Of the other 69, 11 end with their width (FWHM 2000 km/s) or centre at a bound, all in regions 1, 5, 8 and 9: width only 6 (Pa α, Pa β, Pa γ and He I 1.083 in region 1; Br β in 5; Pa β in 8), centre only 1, both 4.
      - **Lines at 0:** 23 narrow components of 440, 13 of them in region 5. In 10 of the 23, the line's broad component is not at 0 (e.g. Pa α, Pa β, Br γ, He I 1.083 in region 5; Pa γ in 6, 10 and 11).
      - **Regions 1 and 7, whose χ² grew:** region 1's largest increases are at 0.995–1.015 µm (+18,198) and 1.115–1.135 µm (+5,892), then at [Ar II] 6.99, [Ne III] 15.56, [S IV] 10.51 and [Mg V] 5.61 µm (+2,896 to +4,663). Region 7's are at 1.076–1.096 µm (+68,420), then at 1.82, 1.65, 1.75, 2.45, 1.33, 1.69, 1.95, 4.65 and 2.81 µm (+10,021 to +30,992).
  - **Second run, at `80aef1f` (2026-12-02): one fit per region (j = 0).**
    - **Results** (full tables in `logs/summary.txt`). All 11 converged (ftol) and were accepted, in one attempt except region 5 (two: 7,633 and 804 evaluations). χ²/(N − free), this run (previous run): 1, 8.10 (8.21); 2, 21.9 (22.1); 3, 25.8 (26.4); 4, 24.1 (24.3); 5, 213 (367); 6, 48.9 (49.1); 7, 65.1 (68.6); 8, 22.2 (22.4); 9, 20.26 (20.27); 10, 43.7 (43.8); 11, 34.7 (35.2).
      - **At a bound:** STB_COV at 1 in every SB region; STB_010 at 1 in 2, 6, 8, 10 and 11, at 0 in 7; HOT_TAU at 0 in 2; COO_TAU at 0 in 6; HOT_TMP at 200 K in 6 and at 1521.3 K in 4 and 5; STB_FLX at 0 in 5. HAC_TAU at 0 in 7 regions, CORV_TAU in 6; CO2_TAU at its new upper limit, 5, in region 5 (ICE3_TAU 3.01 there).
      - **Region 5's CO₂ band:** median data / model at 4.255–4.285 µm over its sides went from 0.25 to 2.02: the model is now too deep in the band's core. Its ice and CO bands are now 1.08 and 1.01.
      - **Dust temperatures out of order:** region 10 only (COO 66.5 K > WRM 42.5 K; HOT 383.4 K).
      - **Broad components:** 78 fitted. At 0: [Ne V] 24.32 in region 5. Width at its upper bound: Br β and [O IV] in 5, Pa β in 8; width at its lower bound (1/1.05 of the instrumental FWHM): Pa γ in 6 and 10; centre at its lower bound: [Ne VI] in 5 and 9; width and centre at their upper bounds: [Ne V] 14.32 and [O IV] in 9.
      - **Lines at 0:** 14 narrow components of 443 (6 in region 5, 4 in 9), each with `init_feats`' estimate / window σ in `logs/summary.txt`; in 4 of them the line's broad component is not at 0.

- **Photometric widths, `4763670` (2026-12-03, my request).** The M5 rule that `read_phot` refuses widths other than 0 misread my decision: "monochromatic" meant no filter curves, not no width.
  - **Test** (`tests/phot_width/phot_width_test.py` in the work folder; no fit). A synthetic spectrum (5–28 µm observed, 2000 log-spaced channels, z = 1) and five points with known widths (HST at 0.80, 1.15 and 1.54 µm; ALMA at 650 and 870 µm), read with the shipped `inpars_jwst_miri_SB.ini` and `photometry_opt.cafe`; `fit_spec` stops at lmfit's first `minimize` call, after the weights are set.
    - **Before the change** (`019767a`): `read_phot` refuses the file (every width other than 0).
    - **After:** the five points read, with their widths divided by 1 + z; each weight equals R₀ · width / wavelength, with R₀ = 580.53 from the synthetic grid, to 0.1%; F160W alone gets the same weight as with its neighbours; a width of 0 and a width of −10 µm each raise a `ValueError` naming the point.
- **Line threshold and upper limits, `368e29a` (2026-12-04, my request).** `init_feats` fits a line only if its estimated peak is at least 2 × its noise, and the line table gives 1σ upper limits for the lines with no flux (decisions in the brief).
  - **Synthetic test** (`tests/M5/line_limits/line_limits_test.py` in the work folder; one fit, on starlight). Rest 11.0–16.5 µm, z = 0.01: region 2's fitted continuum and PAHs (spectrum-only run of 2026-12-02), Gaussian noise of 1% of its median (σ = 0.188 mJy), [Ne II] 12.81 µm at 30σ and [Ne III] 15.56 µm at 1σ, Hu α absent, and H₂ S(2) 12.28 µm in a gap cut into the data; shipped SB inpars and `default_opt.cafe`. The test computes each line's estimate, noise and limit from their definitions.
    - [Ne III]: estimate 0.45 × its noise, left out (the > 0 rule would have fitted it); its observed and intrinsic limits equal the definition to 0.1% (1.388 and 1.554 × 10⁻²⁰ W/m², `extPAH` 0.893). Hu α (−0.03 × its noise): left out, limits as defined. [Ne II] (44.8 ×): fitted, limits blank. H₂ S(2): no noise, left out, limits blank. The code's noise equals the test's to 0.1%; the saved table has both columns in W/m², blank where there is no limit.
    - The measured noise was 0.69–0.94 of the true σ. On pure noise that definition averages 0.78σ.
    - The fit used up its refit loops without error bars; the checks do not depend on them. Not exercised: a line fitted to 0 and the broad-component rule, which the GOALS rerun checks on its line tables.
  - **GOALS rerun** (`tests/M5/goals_fits_limits/`, on starlight): the 11 fits of the spectrum-only run of 2026-12-02, once each, with its spectra, inpars and options.
    - All 11 stop on `ftol` and are accepted. χ²/(N − free) is within 0.25 of that run's in every region (largest change: region 5, 212.81 → 213.06).
    - The threshold left out 55 lines in all (1–14 per region), against 40 (0–10) with the > 0 rule; 24 of them are Br α and H₂ 1-0 Q(1) and Q(3) in NIRSpec detector gaps, with no limit.
    - 35 narrow rows have limits. No broad row and no line with flux has one: in region 5, He I 1.0833 µm, Pa γ and [Ne VI] ended with the narrow peak at 0 and the broad one above, so they have none.
    - Fit times 1.2–5.4 min (that run's 0.7–2.9), with 8 other jobs on starlight.
    - Dust temperatures out of order: region 10 (COO 66.5 K, WRM 42.5 K, HOT 383.4 K), as in that run.
- **Pooled line noise and rest wavelengths in the line table, `7314d07` (2026-12-04, my request).** A line's noise is the pooled standard deviation of `init_feats`' continuum windows (each side's mean removed; channels minus sides), in place of the MAD-based σ above; every row of the line table gives its line's rest wavelength (`line_lam_rest`), also for the lines left out, and the table is sorted by it.
  - **Synthetic test:** the one above, with the noise computed from the new definition and a check of `line_lam_rest` and the table's order; one fit, on starlight. All checks pass.
    - [Ne III]: noise 1.21 × the true σ, estimate 0.35 × its noise, left out; its limits equal the definition to 0.1% (1.790 and 2.004 × 10⁻²⁰ W/m², `extPAH` 0.893). Hu α (noise 0.96σ, estimate −0.03 ×): left out, limits as defined (1.726 and 1.982 × 10⁻²⁰ W/m²). [Ne II] (noise 1.29σ, estimate 24.2 ×): fitted, peak 34.98σ as before, limits blank. H₂ S(2): no noise, left out, limits blank.
    - Every candidate line has its row, with its rest wavelength; the saved table is sorted by it, in µm.
    - On pure noise, the pooled σ of two 5-channel windows averages 0.97σ (median 0.96σ, scatter 0.25σ; its square averages σ²). In the test's windows, the continuum's own shape (the noiseless truth) gives 0.38σ at [Ne II], 0.11σ at [Ne III] and 0.17σ at Hu α.

#### Setup decisions of the W2246 and GOALS tests (from the brief's "Decisions")

- 2026-11-23: **W2246 in M5: MIRI only.**
  - Test with W2246's MIRI cubes only. The NIRSpec mega cubes stay out of any extraction or fit. When we get to NIRSpec, `fix_wcs` is the mega cube for W2246's total SED.
  - No aperture correction until W2246's PSF arrives from a collaborator.
  - The three W2246 folders on `/Volumes/Photon` (MIRI `stage3` and `mast/202611`, NIRSpec `processed`) are read-only data folders (CLAUDE.md §5, commit `aeabec2`).
  - Extraction: CRETA's single extraction with a cone of 0.5″ at 5.4 µm (M3's `W2246_SingleExt_r0.5as.fits`), centring at 5.4 µm from M3's position, no background subtraction, `stitch_band = ch1-short`. Report W2246's centroid offset per cube.
  - The MIRI set: the 12 MAST `c1003_t001` cubes (master background subtracted), linked into a folder of their own in the work folder.
  - Stop if CRETA can't read the cubes, the centring fails or any stitching ratio is ≤ 0. *(2026-11-23: the centring failed and one ratio was negative, as with the stage3 cubes; see M5.)*
  - Then (step 3) compare the spectrum with M3's, band by band, and the 12.0 and 22.0 µm points with the spectrum interpolated there (no WISE response curves yet).
- 2026-11-23: **W2246: no local background with CRETA's annulus, for now.**
  - Asked: CRETA's own annulus on the `c1003` cubes, centred at 8.0 µm (ch2-short), with stitching reference ch2-short. Stopped before extracting, because no single annulus fits (see "Biases").
  - Rejected: an annulus that scales with wavelength like the cone, which would be a thin ring (0.50–0.64″ at 5.4 µm) in W2246's PSF wings; and per-band CRETA runs, which would need stitching outside CRETA.
  - Next, read only: the pipeline's `c1003` x1d spectra (extraction settings, background, aperture correction), and their fluxes against CRETA's.
- 2026-11-23: **W2246: the x1d route is closed**, because the pipeline treated W2246 as extended (see M5).
  - Next: a CRETA change for faint point sources, as its own commit for my review, with no extraction yet.
  - When `point_source = True` and background subtraction is on, each wavelength plane gets its own annulus. Its inner radius is a fixed multiple of the cone radius at that wavelength. Its outer radius is the largest circle around the source inside that cube's field.
  - Say what happens in a plane where the annulus has too few pixels, and propose the multiple and the minimum number of pixels.
  - Test it on synthetic data with known truth: a point source on a known, spatially flat background of either sign, in cubes with small fields. The background must be recovered and the source flux unchanged.
  - For W2246: which cone radius at 5.4 µm is about one FWHM of MIRI's PSF there, and whether the annulus then fits in all 12 bands.
- 2026-11-23: **Commit `9017022`:** CRETA's per-plane annulus for point sources, with the multiple 2 (`r_ann_in = 2 × user_r_ap`) and a minimum of 50 valid annulus pixels per plane.
  - For when W2246's PSF arrives: compute the aperture correction with the same cone and annulus as the data. MIRI's real PSF wings put some of the source's light in the annulus (see "CRETA aperture-correction path").
  - Next, its own commit on top of `9017022` for my review, with the W2246 extraction on hold: for point sources, scale the cone and the annulus's inner radius with the PSF's FWHM instead of with wavelength, r(λ) = r_ap × FWHM(λ) / FWHM(λ_ap), so the aperture stays a fixed number of FWHM.
    - One FWHM function per instrument, chosen from the cube. MIRI MRS follows Law et al. 2023: FWHM = 0.033″ (λ/µm) + 0.106″.
    - NIRSpec: FWHM ∝ λ, so its behaviour is unchanged until I choose a NIRSpec law.
    - FWHM(λ_ap) comes from the instrument that covers λ_ap. Extended sources unchanged.
  - Test it on synthetic data with known truth: Gaussian point sources whose FWHM follows Law et al. The fraction of flux in the cone must be the same at every wavelength, and is shown varying before the change. NGC7469's extractions must stay bit-identical.
  - For W2246, r_ap = 0.2842″ at 5.4 µm (one FWHM) and r_ann_in = 0.5684″ (two FWHM): say how they fit in all 12 bands.
- 2026-11-23: **Commit `2818075`**, with its three choices:
  - NIRSpec cones keep r_ap × λ/λ_ap, even when λ_ap lies in MIRI *(changed 2026-11-30: r_ap at every wavelength)*;
  - a MIRI cube with `lambda_ap` below 4.9 µm stops with a `ValueError`;
  - the boundary is MIRI MRS's shortest wavelength, 4.9 µm.
  - A NIRSpec FWHM law is still to be chosen (see "Later"). With it, any `lambda_ap` works and the cone is continuous at the NIRSpec–MIRI join.
  - Next: the synthetic cubes under `tests/M5/fwhm/` deleted. Then W2246 from the `c1003` cubes:
    - centring at 8.0 µm with CRETA's centring; `point_source = True`, r_ap = 0.2842″ at 5.4 µm (one FWHM);
    - background on with r_ann_in = 0.5684″ (two FWHM); no aperture correction; `stitch_band = ch2-short`.
  - Report:
    - the background removed per band (median), and the NaN planes per band;
    - the raw overlap ratios with their S/N;
    - whether any stitched band is negative, and ch4-long beyond 27 µm.
  - Stop before using the stitched spectrum if any overlap ratio is ≤ 0 or has S/N < 3. Otherwise do step 3:
    - the shape against M3's spectrum, normalised, since the apertures and reductions differ;
    - the 12.0 and 22.0 µm points, approximately. Without aperture correction, the spectrum should come out low by the fraction of the PSF outside a one-FWHM cone.
- 2026-11-23: **W2246 after its first extraction with a local background** (see M5):
  - **ch1-short is unreliable** and is left out of W2246's fits. It is barely detected, 24% of its channels are negative, and its overlap ratio of 1.65 sets its stitching.
  - **M3's spectrum is superseded** by this extraction (`extractions/W2246_MIRI_c1003_bkg/`). The shape differences between them are not pursued.
  - **At 22 µm,** the spectrum/photometry ratio (0.70) is likely lowered by W4's known red-source issue: an effective wavelength of about 22.8 µm, and catalogued fluxes about 8–10% too high for steeply rising spectra (Wright et al. 2010; Brown et al. 2014; checked against the Explanatory Supplement).
    - It is to be handled with M5's photometry conventions.
    - With it, both points are about 0.8, consistent with one aperture-correction factor.
    - *(2026-11-23: this rests on the inference that the 12.0 and 22.0 µm points are WISE W3 and W4; the bands and origin of W2246.txt are unknown. See the next entry.)*
- 2026-11-23: **W2246 is fitted on its spectrum alone**, with no scaling to photometry and no W4 correction.
  - W2246.txt's photometry has unknown bands and origin. Photometry enters only once its origin is known (M5's photometry conventions).
  - **The cone becomes 1.5 FWHM** (r_ap = 0.4263″ at 5.4 µm), because it captures more of the PSF.
  - Next, a CRETA change as its own commit for my review, for point sources only:
    - the background ring is a fixed 1.0″ wide (`ann_width`) at every wavelength;
    - its inner edge scales with the FWHM like the cone (`r_ann_in` at `lambda_ap`);
    - in each plane where inner edge + 1″ would leave the largest circle inside the field, the ring moves inward just enough for the full 1″ ring to fit;
    - it never moves inside the cone. If the ring can't fit outside the cone, that plane's background is NaN, and CRETA says how many such planes there are;
    - `MIN_ANNULUS_PIXELS` becomes 20.
  - Update the parameter-file comments, README and DESIGN.md; adapt the synthetic annulus test (fixed width, pull-in, 20-pixel minimum); NGC7469's extractions must stay byte-identical.
  - For W2246, with r_ap = 0.4263″ and r_ann_in = 0.8526″ (3 FWHM) at 5.4 µm: per band, the cone, the ring's inner and outer edges (and where it was pulled in), the fewest pixels and any NaN planes.
- 2026-11-23: **Commit `2383c67`**, with its three choices: `ann_width` ≤ 0 with a point source stops with a `ValueError`; "no room" means the fitted inner edge inside the largest cone radius; and the per-band messages.
  - **Next, step 1:** re-extract W2246 from the `c1003` cubes:
    - centring at 8.0 µm with CRETA's centring; `point_source = True`, r_ap = 0.4263″ at 5.4 µm (1.5 FWHM);
    - background on with r_ann_in = 0.8526″ (3 FWHM) and `ann_width` = 1.0″; no aperture correction; `stitch_band = ch2-short`.
    - Report the background removed per band (median), the raw overlap ratios with their S/N, the NaN planes per band, and whether any stitched band is negative.
    - Stop before using the stitched spectrum if any overlap ratio is ≤ 0 or has S/N < 3.
  - **Then, step 2:** prepare W2246's spectrum-only fit (no photometry) and show me the setup, with no fits yet:
    - the new spectrum without ch1-short, and z;
    - my `inpars_jwst_miri+phot_W2246.ini` and its five tables. How its continuum settings differ from the current shipped rules (T ranges, the 0.1 starts of the optical depths, HOT_TMP up to 1750 K, DSK_TAU free up to 0.5), and which components are free;
    - which components the rest-frame range (about 1.0–5.1 µm) can't constrain;
    - the opt file, and the number of free parameters.
  - Then stop for my choices.
- 2026-11-23: **W2246 step 2 goes on with the stitched spectrum without ch1-short.** The failed ch1-short → ch1-medium ratio sets only ch1-short's own factor, and ch1-short is excluded. In the setup, give per band the ratio of the channel-to-channel scatter to CRETA's quoted errors, since the fit weights by those errors.
- 2026-11-23: **W2246's spectrum-only fit setup.** This is W2246's own setup, not a general rule.
  - It lives in a copy of my `inpars_jwst_miri+phot_W2246.ini` in the work folder. My pre-sync file and the shipped inpars stay untouched.
  - **Spectrum:** the ring extraction without ch1-short (`data/W2246/spectra/W2246_MIRI_r0.4263as_ring_noch1s_cube.fits`); z = 4.601 ([CII], Díaz-Santos et al. 2016); no photometry.
  - **Lines and opacity features:** masked, as in my tables, so only the continuum and the 3.3 µm PAH are fitted.
  - **CIR, CLD and COO:** off. Their FLX is fixed at 0, so their other parameters are fixed too.
  - **WRM:** as in my file, heated by the AGN, 100–300 K; its TAU starts at 0.1.
  - **HOT:** 300–1750 K, so it doesn't overlap WRM. HOT_TAU and STB_TAU start at 0.1, and DSK_TAU = 0.1, True, 0., 0.5.
  - **FLX starts:** as in my file.
  - **Errors:** as CRETA gives them, with the shipped `default_opt.cafe` (whose 1% floor applies).
  - **First run:** 3 plain fits with the usual rounding-level inputs (j = 0, 1, 2).
  - Report, starting with the setup header: the free parameters; the χ² of each fit and whether they agree (Δχ² < 1); the fitted continuum parameters with their errors; each component's share of the continuum across the range; the 3.3 µm PAH; and χ²/N per band. Then stop.
- 2026-11-23: **Change to W2246's setup: Paα 1.875, Paβ 1.282 and Brα 4.051 µm unmasked.**
  - Each is one Gaussian with its width free, with no broad second component. Every other line and opacity feature stays masked.
  - Show the three lines' width bounds in km/s, and stop before fitting if they would stop a broad line.
  - Then rerun the 3 fits with the lines unmasked and report both runs side by side.
  - *(2026-11-23: set up in `inpars_jwst_miri_W2246_M5_spec_lines.ini`, with a work-folder copy of my H table that has those three lines at MASK = 0.)*
  - *(Stopped before fitting: `EPSGamma_LIN_N = 400` km/s caps each width at 400 km/s, which would stop a broad line. See M5.)*
- 2026-11-23: **W2246's lines, final choice** (W2246's setup; it replaces my previous line choices above).
  - Paβ, Paα and Brα each get a narrow and a broad component: their double-component flag is set in the work-folder copy of my H table. Every other line and opacity feature stays masked.
  - **Narrow components:** widths free up to 400 km/s; centres fixed at z = 4.601.
  - **Broad components:** widths free up to 3,000 km/s; centres free within ±1,500 km/s of z = 4.601.
  - **`force_all_lines = True`.** With every other line masked, it forces only these three lines.
  - Show the copy's diff against my files and every resulting bound in km/s. Stop before fitting if CAFE can't set the narrow and broad components' options separately as stated.
  - Then 3 plain fits (j = 0, 1, 2), reported next to the first run (lines masked).
  - **No fit until the PSF arrives.**
  - Commit the brief, show me what a push of `dev` to my fork would publish, and stop.
- 2026-11-26: **New M5 step: JWST-only tests of CAFE on the four GOALS sources**, to check it handles a range of spectra.
  - **Fields:** NGC7469, NGC3256 nuc1, NGC3256 nuc2, IIZw096 and VV114, from the newest cube versions on Gluon.
    - NIRSpec: the `wcsfix`/`WCScorr` cubes. VV114's G395H file is renamed by me.
    - MIRI: not the `*_old` folders.
  - **In each field, two regions:** the main source, and one extra-nuclear region of interest inside both the NIRSpec and the MIRI fields.
  - **CRETA single extractions with NIRSpec + MIRI:**
    - r = 0.25″;
    - `point_source = True` for a point source, accepting that NIRSpec's cone stays ∝ λ until M8, so it is under one pixel in G140H *(changed 2026-11-30: NIRSpec's aperture keeps r_ap at every wavelength)*;
    - `point_source = False` (a 0.25″ cylinder) for the rest;
    - no aperture correction; stitching reference ch1-short.
  - **Inpars:**
    - NGC7469's nucleus: `nirspec-miri_AGN`;
    - NGC3256 nuc1 and IIZw096: `nirspec-miri_SB`;
    - NGC3256 nuc2 and VV114 east: `nirspec-miri_SB_and_AGN`;
    - every extra-nuclear region: `nirspec-miri_SB`.
  - **3 plain fits per region** (j = 0, 1, 2), as a test diagnostic only.
  - **First step, read only, no extraction:** propose the 10 regions.
    - For each: its position, whether it is a point source (compared with the PSF at a MIRI wavelength), and whether CRETA should centre on it (at 5.4 µm) or use the position as given.
    - Use my pre-sync extraction positions as references where they exist.
    - Show each field in a figure, with a NIRSpec and a MIRI continuum image and the regions and 0.25″ apertures marked.
  - *(Step 1 done 2026-11-26; see M5 and "Awaiting my OK".)*
- 2026-11-26: **GOALS tests: my choices on step 1.**
  - Region 6 (NGC3256 nuc2's NIR-bright knot) is kept.
  - VV114 gets both extra-nuclear regions: region 10 (a point source) and the S knot at 01:07:47.473 −17:30:26.03 (extended). So 11 regions in all.
  - The point-source split (geometric-mean FWHM ≤ 1.15 × the PSF at 5.4 µm) is accepted.
  - r = 0.25″ at λ_ap = 5.4 µm.
  - **Alignment: CRETA's own centring, not a shifted WCS.** Today CRETA centres once and uses that position in every cube. First a design, no code, for a change in which:
    - with centring on, each instrument is centred on its own data (NIRSpec at a NIRSpec wavelength, MIRI at `lambda_cent`), its cubes use their own centroid, and CRETA reports the NIRSpec − MIRI offset;
    - for a region extracted without centring, a known NIRSpec − MIRI offset (measured on the field's main source) can be applied to the NIRSpec cubes;
    - the design says which NIRSpec wavelength, whether the new behaviour is the default, and how to test it.
  - Read only: do the 12 MIRI bands agree on the main sources' positions?
  - *(Design and check done 2026-11-26; see M5, GOALS step 2, and "Awaiting my OK".)*
- 2026-11-27: **The GOALS extractions on the MAST cubes have no local background** (`background_sub = False` in all 11 regions). The MIRI cubes are master-background subtracted, and an annulus this close to the nuclei would include the galaxies' own emission; NIRSpec stays without a background subtraction.
- 2026-11-27: The GOALS offsets are not rerun with the 0.1-pixel centring criterion of `ee068a1`.

#### Commands

**M5 tests** (work folder; `cafe-dev`, `dev` on `PYTHONPATH`, unless the line says otherwise)
```
cd /Users/tanio/pywork/cafe_work/tests/M5/goals && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python -W ignore astrometry.py > ../logs/goals_astrometry.txt   # M5 GOALS: NIRSpec - MIRI offset per field (G395H vs ch1-short at 4.95-5.20 um, cross-correlation)
cd /Users/tanio/pywork/cafe_work/tests/M5/goals && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python -W ignore grating_offsets.py > ../logs/goals_grating_offsets.txt   # M5 GOALS: offsets between the NIRSpec gratings
cd /Users/tanio/pywork/cafe_work/tests/M5/goals && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python -W ignore miri_bands.py > ../logs/goals_miri_bands.txt   # M5 GOALS: MIRI band-to-band offsets (cross-correlation and main-source centroids at the overlaps) and CRETA's per-band centroids
cd /Users/tanio/pywork/cafe_work/tests/M5/goals && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python -W ignore centring_check.py > ../logs/goals_centring_check.txt   # M5 GOALS: NIRSpec and MIRI centred on their own data (CRETA's method) against the cross-correlation offsets
cd /Users/tanio/pywork/cafe_work/tests/M5/goals && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python -W ignore centring_waves.py > ../logs/goals_centring_waves.txt   # M5 GOALS: feature-free centring wavelengths near 5 um in G395H and ch1-short (CAFE's lines and PAHs, CO P-branch, the spectra; figures/centring_waves.png)
cd /Users/tanio/pywork/cafe_work/tests/M5/centring && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/centring_before ~/miniforge3/envs/cafe-dev/bin/python -W ignore test_centring_per_instrument.py /Users/tanio/pywork/cafe_work/cmp/centring_before before > ../logs/test_centring_per_instrument_before.txt 2>&1   # M5: per-instrument centring on synthetic cubes; failing case and references with dcaf4e4's CRETA (git archive in cmp/centring_before); then PYTHONPATH and checkout /Users/tanio/Sync/pywork/CAFE with "after" (log ../logs/test_centring_per_instrument_after.txt). After the fixes of `ee068a1` (CLAUDE.md §4 tolerances), the same two commands write `../logs/test_centring_per_instrument_{before,after}_fixes.txt`
cd /Users/tanio/pywork/cafe_work && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python tests/M5/centring/real_runs.py > tests/M5/logs/centring_real_runs.txt 2>&1   # M5: per-instrument centring on real data: NGC7469 regression (centring off) and the five GOALS main sources, before (cmp/centring_before) and after (CRETA printouts in tests/M5/centring/logs/real/)
cd /Users/tanio/pywork/cafe_work/tests/M5/centring && ~/miniforge3/envs/cafe-dev/bin/python -W ignore real_compare.py > ../logs/centring_real_compare.txt   # M5: the report on real_runs.py's outputs
cd /Users/tanio/pywork/cafe_work && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python tests/M5/centring/real_runs.py regression > tests/M5/logs/centring_regression_runs_fixes.txt 2>&1   # M5: the NGC7469 regression only, after the fixes of ee068a1 (sections: regression, goals; default both)
cd /Users/tanio/pywork/cafe_work/tests/M5/centring && ~/miniforge3/envs/cafe-dev/bin/python -W ignore real_compare.py regression > ../logs/centring_regression_compare_fixes.txt   # M5: its report (fluxes and errors within 0.1%, the other arrays equal; sections as for real_runs.py)
cd /Users/tanio/pywork/cafe_work/tests/M5/stitch_check && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/stitch_check_before ~/miniforge3/envs/cafe-dev/bin/python -W ignore test_stitch_check.py /Users/tanio/pywork/cafe_work/cmp/stitch_check_before before > ../logs/test_stitch_check_before.txt 2>&1   # M5: stitching check on synthetic cubes, failing case (cmp/stitch_check_before: git archive of 839f000's CRETA and CAFE); then the same with PYTHONPATH and checkout /Users/tanio/Sync/pywork/CAFE and "after" (log test_stitch_check_after.txt), and with cmp/stitch_check_712ca70 (git archive of 712ca70's CRETA and CAFE) and "712ca70" (log test_stitch_check_712ca70.txt)
cd /Users/tanio/pywork/cafe_work/tests/M5/messages && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore test_messages.py /Users/tanio/Sync/pywork/CAFE > ../logs/test_messages_after.txt 2>&1   # M5: the reworded lambda_cent and lambda_ap errors; the same with cmp/stitch_check_712ca70 (log test_messages_712ca70.txt)
cd /Users/tanio/pywork/cafe_work && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python tests/M5/stitch_check/regression.py > tests/M5/logs/stitch_check_regression.txt 2>&1   # M5: NGC7469 regression for the stitching check, 839f000 against the repo
cd /Users/tanio/pywork/cafe_work/tests/M5/goals && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python -W ignore regions.py > ../logs/goals_regions.txt   # M5 GOALS: main sources, extra-nuclear candidates, sizes at 5.4 um; figures/<field>.png
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore scatter_check.py /Users/tanio/pywork/cafe_work/extractions/NGC7469_NIRSpec+MIRI_dqfix/ NGC7469_NIRSpec+MIRI_SingleExt_r1.5as_cube.fits 0.0163 > logs/scatter_check_NGC7469.txt   # M5: channel-to-channel scatter / CRETA's errors per band, read as fit_spec reads it
cd /Users/tanio/pywork/cafe_work/tests/mask_spec && ~/miniforge3/envs/cafe-dev/bin/python faint_make.py && xargs -P 3 -L 1 ./run_faint.sh < queue.txt && ~/miniforge3/envs/cafe-dev/bin/python faint_summary.py > logs/faint_summary.txt   # G15: faint CAFE fits before/after (out/<before|after>/seed<k>)
cd /Users/tanio/pywork/cafe_work/tests/init_feats && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/dev_maskfix ~/miniforge3/envs/cafe-dev/bin/python line_selection.py > logs/line_selection.txt   # init_feats line pre-selection test, 1000 draws, before/after
cd /Users/tanio/Sync/pywork/CAFE && W=/Users/tanio/pywork/cafe_work && git archive b8acb9c CAFE | tar -x -C $W/cmp/dev_b8acb9c && git archive 688a02a CAFE | tar -x -C $W/cmp/dev_flux0abs   # before/after the flux0 change (dev_flux0abs was made from b8acb9c plus the tested cafe_helper.py; identical to 688a02a's)
cd /Users/tanio/pywork/cafe_work/tests/flux0_abs && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/dev_flux0abs ~/miniforge3/envs/cafe-dev/bin/python faint_make.py /Users/tanio/pywork/cafe_work/cmp/dev_flux0abs > logs/faint_make.txt   # flux0: faint spectra with known components (inputs/)
cd /Users/tanio/pywork/cafe_work/tests/flux0_abs && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/dev_flux0abs ~/miniforge3/envs/cafe-dev/bin/python test_flux0_abs.py > logs/test_flux0_abs.txt   # flux0: bit-identity and flux0 > 0, no fit
cd /Users/tanio/pywork/cafe_work/tests/flux0_abs && xargs -P 3 -L 1 ./run_fit.sh < queue.txt && ~/miniforge3/envs/cafe-dev/bin/python faint_summary.py > logs/faint_summary.txt   # flux0: faint CAFE fits before/after (out/<before|after>/seed<k>)
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python centring_check.py > logs/centring_check.txt   # M5: nucleus position per cube with CRETA's centring (both NIRSpec WCS versions)
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python coverage_check.py > logs/coverage_check.txt && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python offset_effect.py > logs/offset_effect.txt   # M5: 1.5" aperture coverage, and the flux change for the 0.19" offset
cd /Users/tanio/pywork/cafe_work && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python tests/M5/extract.py > tests/M5/logs/extract.txt   # M5: CRETA NIRSpec+MIRI single extraction (params in tests/M5/params/; cubes symlinked in data/NGC7469/cubes_nirspec_wcsfix+miri/)
cd /Users/tanio/pywork/cafe_work/tests/M5 && ~/miniforge3/envs/cafe-dev/bin/python compare.py > logs/compare.txt   # M5: stitching ratios, new vs R1 per band, new vs reg1 shape, plot
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python resolution_check.py [ignore_DQ] > logs/resolution_check[_ignoreDQ].txt   # M5 step 2: channels the fit sees, resolving-power tables per band and line, HOT/STR/STB settings
cd /Users/tanio/pywork/cafe_work/tests/M5 && (for j in 0 1 2 3 4 5 6 7 8 9; do echo $j; done) | xargs -n 1 -P 3 ./run_fit.sh   # M5 step 2: 10 plain fits, 3 at a time (out/j<j>, logs/fit_j<j>.txt)
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python m5_summary.py > logs/m5_summary.txt   # M5 step 2: χ², HOT/STB/STR, 5–6 µm fractions vs R1 states A/B, χ² per band
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python dq_check.py > logs/dq_check.txt   # M5 fix (a): synthetic DQ planes (with PYTHONPATH at the pre-fix code: logs/dq_check_before.txt)
cd /Users/tanio/pywork/cafe_work && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python tests/M5/extract.py NGC7469_NIRSpec+MIRI_dqfix > tests/M5/logs/extract_dqfix.txt   # M5 fix (a): the extraction redone
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python dq_compare.py > logs/dq_compare.txt   # M5 fix (a): extraction before vs after
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python resolving_power_test.py /Users/tanio/Sync/pywork/CAFE > logs/resolving_power_test.txt   # M5 fix (b): synthetic, NIRSpec+MIRI, R1, R2
cd /Users/tanio/pywork/cafe_work/tests/M5/out/fixb_j0 && env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ../../m5_fit.py /Users/tanio/Sync/pywork/CAFE 0 > ../../logs/fit_fixb_j0.txt   # M5 fix (b): one plain fit, end to end
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python hot_tmp_check.py /Users/tanio/Sync/pywork/CAFE > logs/hot_tmp_check.txt   # M5: HOT_TMP, grain T_eq, sublimation, HOT's shape at the top
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python line_pedestal_check.py > logs/line_pedestal_check.txt   # M5: gauss_prof's constant tails on step 2's best fit
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE MPLBACKEND=Agg ~/miniforge3/envs/cafe-dev/bin/python resolving_power_test.py /Users/tanio/Sync/pywork/CAFE > logs/resolving_power_test_kw.txt 2>&1   # M5: fix (b)'s test with bandname as a keyword; section 4: the old arguments give the old starting object
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE MPLBACKEND=Agg ~/miniforge3/envs/cafe-dev/bin/python band_table_test.py /Users/tanio/Sync/pywork/CAFE > logs/band_table_test.txt 2>&1   # M5: SB_and_AGN's NIRSpec tables; the error for a band without a table (synthetic, shipped inpars, R1, R2)
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE MPLBACKEND=Agg ~/miniforge3/envs/cafe-dev/bin/python carbon_sublimation_test.py /Users/tanio/Sync/pywork/CAFE > logs/carbon_sublimation_test.txt 2>&1   # M5: carbon at 1750 K: silicates and opacities unchanged, carbon kept to 1750 K, HOT's shape to the grid's top
cd /Users/tanio/pywork/cafe_work/tests/M5 && (for j in 0 1 2 3 4 5 6 7 8 9; do echo "$j hot1750"; done) | xargs -n 2 -P 3 ./run_fit.sh   # M5: 10 plain fits, HOT_TMP up to 1750 K, DQ-fixed extraction with the DQ used (out/hot1750_j<j>, logs/fit_hot1750_j<j>.txt)
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE MPLBACKEND=Agg ~/miniforge3/envs/cafe-dev/bin/python hot1750_summary.py > logs/hot1750_summary.txt   # M5: hot1750 against step 2: χ², HOT/STB/STR/DSK, 5–6 µm fractions, χ² per band
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE MPLBACKEND=Agg ~/miniforge3/envs/cafe-dev/bin/python inpars_tau_test.py /Users/tanio/Sync/pywork/CAFE > logs/inpars_tau_test.txt 2>&1   # M5: the seven shipped inpars after 9ffc4b7 against 29893bb (τ starts, DSK_TAU, HOT_TMP's bound; all else identical)
cd /Users/tanio/pywork/cafe_work/tests/M5 && (for j in 0 1 2 3 4 5 6 7 8 9; do echo "$j tau01"; done) | xargs -n 2 -P 3 ./run_fit.sh   # M5: 10 plain fits with the shipped inpars after 9ffc4b7 (work-folder copy), DQ-fixed extraction with the DQ used (out/tau01_j<j>, logs/fit_tau01_j<j>.txt)
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE MPLBACKEND=Agg ~/miniforge3/envs/cafe-dev/bin/python tau01_summary.py > logs/tau01_summary.txt   # M5: tau01 against hot1750: χ², end states, every τ, HOT_TMP, 5–6 µm fractions, χ² per band
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE MPLBACKEND=Agg ~/miniforge3/envs/cafe-dev/bin/python tau01_check.py > logs/tau01_check.txt 2>&1   # M5: both best fits' χ² rebuilt from m5_run.json; hot1750's best with DSK_TAU = 0 (no fit)
cd /Users/tanio/pywork/cafe_work/tests/M5 && (for j in 0 1 2; do echo "$j dskfree"; done) | xargs -n 2 -P 3 ./run_fit.sh   # M5: 3 plain fits with the tau01 copy and DSK_TAU = 0.1, True, 0., 0.5, DQ-fixed extraction with the DQ used (out/dskfree_j<j>, logs/fit_dskfree_j<j>.txt)
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE MPLBACKEND=Agg ~/miniforge3/envs/cafe-dev/bin/python dskfree_summary.py > logs/dskfree_summary.txt   # M5: dskfree against hot1750 and tau01: χ², end states, every τ, bounds, HOT_TMP, COO_TMP, 5–6 µm fractions, χ² per band
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE MPLBACKEND=Agg ~/miniforge3/envs/cafe-dev/bin/python inpars_dsktau_test.py /Users/tanio/Sync/pywork/CAFE > logs/inpars_dsktau_test.txt 2>&1   # M5: the seven shipped inpars after 72e9edd against 669ebe2 (DSK_TAU where DSK is free; all else identical)
cd /Users/tanio/pywork/cafe_work && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python tests/M5/extract_W2246.py > tests/M5/logs/extract_W2246.txt 2>&1   # M5: W2246 MIRI single extraction, stage3 cubes (linked in data/W2246/cubes_miri_stage3/; params tests/M5/params/W2246_MIRI_r0.5as_params.txt; out extractions/W2246_MIRI/)
cd /Users/tanio/pywork/cafe_work && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python tests/M5/extract_W2246.py cubes_miri_mast_c1003 W2246_MIRI_c1003 > tests/M5/logs/extract_W2246_c1003.txt 2>&1   # M5: the same with the 12 MAST c1003 cubes (linked in data/W2246/cubes_miri_mast_c1003/)
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore centring_diag.py > ../logs/centring_diag_W2246.txt   # M5: W2246's background in CRETA's centring box and CRETA's centring per cube, stage3; with the arguments cubes_miri_mast_c1003 "jw01712-c1003_t001_miri_{band}_s3d.fits" for c1003 (log ../logs/centring_diag_W2246_c1003.txt)
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && for run in W2246_MIRI_c1003 W2246_MIRI; do env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python -W ignore stitch_diag.py /Users/tanio/pywork/cafe_work/extractions/$run/W2246_MIRI_SingleExt_r0.5as.fits; echo; done > ../logs/stitch_diag_W2246_c1003.txt 2>&1   # M5: per-band fluxes, overlap means and ratios, the last band per 0.5 µm
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python -W ignore mast_inventory.py > ../logs/mast_inventory_W2246.txt   # M5: W2246's MAST MIRI cubes: observation, target, band, pipeline, coordinates, background keywords, input exposures
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore annulus_check.py > ../logs/annulus_check_W2246_c1003.txt   # M5: CRETA's centring at 8.0 µm in c1003; whether one fixed annulus fits outside the 0.5″ cone and inside every cube's field
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python -W ignore x1d_check.py /Users/tanio/pywork/cafe_work/extractions/W2246_MIRI_c1003/W2246_MIRI_SingleExt_r0.5as.fits > ../logs/x1d_check_W2246_c1003.txt   # M5: the pipeline's c1003 x1d per band (source type, area, background column, flux) and against CRETA's c1003 extraction
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python -W ignore x1d_background_check.py > ../logs/x1d_background_check_W2246_c1003.txt   # M5: what the x1d BACKGROUND column holds; FLUX against the whole-cube sum
cd /Users/tanio/pywork/cafe_work/tests/M5/annulus && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore test_point_source_annulus.py /Users/tanio/Sync/pywork/CAFE > ../logs/test_point_source_annulus.txt 2>&1   # M5: CRETA's per-plane point-source annulus on synthetic cubes with known truth; before the change: the same from annulus/before/ with the checkout cmp/annulus_before (git archive of 96dced6's CRETA)
cd /Users/tanio/pywork/cafe_work/tests/M3 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore stitch_run.py /Users/tanio/Sync/pywork/CAFE single single_all_bkgsub.txt annulus_after_single_all_bkgsub   # M5: annulus regression; likewise single_all.txt, and annulus_before_* with /Users/tanio/pywork/cafe_work/cmp/annulus_before
cd /Users/tanio/pywork/cafe_work/tests/M3/out/d6 && ~/miniforge3/envs/cafe-dev/bin/python -W ignore ../../../M5/annulus/regression_compare.py annulus_before_single_all_bkgsub annulus_after_single_all_bkgsub   # M5: before/after identical (.fits, _cube.fits, .csv table); likewise single_all (log ../../../M5/logs/annulus_regression_compare.txt)
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore annulus_fit_fwhm.py > ../logs/annulus_fit_fwhm_W2246_c1003.txt   # M5: W2246, one-FWHM cone, multiple 2: annulus pixels per band, largest multiple with >= 50 everywhere (run on 9017022, wavelength-scaled cone, r_ap 0.28; after 2818075 the same command gives the FWHM-scaled radii, log ../logs/annulus_fit_fwhm_W2246_c1003_fwhmscaled.txt, r_ap 0.2842 by default)
cd /Users/tanio/pywork/cafe_work/tests/M5/fwhm && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore test_fwhm_cone.py /Users/tanio/Sync/pywork/CAFE > ../logs/test_fwhm_cone.txt 2>&1   # M5: FWHM-scaled cone on synthetic Gaussians (12 MRS bands + NIRSpec); before: the same from fwhm/before/ with the checkout /Users/tanio/pywork/cafe_work/cmp/fwhm_before (git archive of bebd239's CRETA), log ../logs/test_fwhm_cone_before.txt
cd /Users/tanio/pywork/cafe_work && tests/M5/fwhm/run_regressions.sh   # M5: NGC7469 M3 single (no background; extended background), 3x3 grid and M5 NIRSpec+MIRI extractions with bebd239's and the current CRETA (logs tests/M5/logs/fwhm_regression_*)
cd /Users/tanio/pywork/cafe_work && ~/miniforge3/envs/cafe-dev/bin/python -W ignore tests/M5/fwhm/compare_extractions.py extractions/NGC7469_NIRSpec+MIRI_fwhm_before extractions/NGC7469_NIRSpec+MIRI_fwhm_after   # M5: before/after identical; likewise tests/M3/out/d6/fwhm_{before,after}_{single_all,single_all_bkgsub,grid_all}; and cmp of every .fits (log tests/M5/logs/fwhm_regression_compare.txt)
cd /Users/tanio/pywork/cafe_work && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python tests/M5/extract_W2246.py cubes_miri_mast_c1003 W2246_MIRI_c1003_bkg W2246_MIRI_r0.2842as_bkg_params.txt > tests/M5/logs/extract_W2246_c1003_bkg.txt 2>&1   # M5: W2246, c1003 cubes, one-FWHM cone, two-FWHM annulus, centring at 8.0 um, stitching to ch2-short
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && ~/miniforge3/envs/cafe-dev/bin/python -W ignore bkg_extraction_check.py /Users/tanio/pywork/cafe_work/extractions/W2246_MIRI_c1003_bkg/W2246_MIRI_SingleExt_r0.2842as.csv > ../logs/bkg_extraction_check_W2246_c1003.txt   # M5: background per band, NaN planes, overlap ratios with S/N, stitched signs, ch4-long beyond 27 um
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && ~/miniforge3/envs/cafe-dev/bin/python -W ignore step3_compare.py /Users/tanio/pywork/cafe_work/extractions/W2246_MIRI_c1003_bkg/W2246_MIRI_SingleExt_r0.2842as.csv > ../logs/step3_compare_W2246_c1003.txt   # M5: step 3, shape against M3's spectrum (normalised in ch2-short), the 12.0 and 22.0 um points, and W4's red-source correction both ways
cd /Users/tanio/pywork/cafe_work/tests/M5/annulus && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore test_point_source_annulus.py /Users/tanio/Sync/pywork/CAFE > ../logs/test_point_source_annulus.txt 2>&1   # M5: the fixed-width ring (2383c67) on synthetic cubes; before: the same from annulus/before_ring/ with the checkout /Users/tanio/pywork/cafe_work/cmp/ring_before (git archive of 1c93f9a's CRETA), log ../logs/test_point_source_annulus_before_ring.txt. Replaces the 9017022 version of this test (logs of that version overwritten)
cd /Users/tanio/pywork/cafe_work && tests/M5/fwhm/run_regressions.sh /Users/tanio/pywork/cafe_work/cmp/ring_before ring   # M5: NGC7469 extractions before/after the ring change (outputs ring_{before,after}_*; logs tests/M5/logs/ring_regression_*); compare with compare_extractions.py and cmp as for fwhm (log tests/M5/logs/ring_regression_compare.txt)
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore ring_fit.py > ../logs/ring_fit_W2246_c1003.txt   # M5: W2246's ring per band as CRETA sets it (cone 0.4263", r_ann_in 0.8526", ann_width 1.0" by default)
cd /Users/tanio/pywork/cafe_work && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python tests/M5/extract_W2246.py cubes_miri_mast_c1003 W2246_MIRI_c1003_ring W2246_MIRI_r0.4263as_ring_params.txt > tests/M5/logs/extract_W2246_c1003_ring.txt 2>&1   # M5: W2246 with the 1.5-FWHM cone and the 1" ring from 3 FWHM
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && ~/miniforge3/envs/cafe-dev/bin/python -W ignore bkg_extraction_check.py /Users/tanio/pywork/cafe_work/extractions/W2246_MIRI_c1003_ring/W2246_MIRI_SingleExt_r0.4263as.csv > ../logs/bkg_extraction_check_W2246_c1003_ring.txt   # M5: its backgrounds, overlap ratios with S/N, NaN planes, stitched signs (the stitching-factor check per band: inline, log ../logs/stitch_factors_W2246_c1003_ring.txt)
cd /Users/tanio/pywork/cafe_work && ~/miniforge3/envs/cafe-dev/bin/python -W ignore tests/M5/W2246/drop_band.py extractions/W2246_MIRI_c1003_ring/W2246_MIRI_SingleExt_r0.4263as_cube.fits data/W2246/spectra/W2246_MIRI_r0.4263as_ring_noch1s_cube.fits ch1_SHORT   # M5: W2246's spectrum without ch1-short (fails if the output exists)
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && ~/miniforge3/envs/cafe-dev/bin/python make_cafe_dir.py   # M5: cafe_dir for W2246 on dev: links to dev's tables plus my five W2246 tables (pre-sync)
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore fit_setup.py > ../logs/fit_setup_W2246.txt 2>&1   # M5: W2246's spectrum-only fit setup, no fit (z = 4.601 by default; logs fit_setup_W2246_z4.593.txt and _z4.6.txt with the z as argument)
cd /Users/tanio/pywork/cafe_work/tests/M5 && (for j in 0 1 2; do echo "$j w2246"; done) | xargs -n 2 -P 3 ./run_fit.sh   # M5: W2246's first spectrum-only fits (inpars params/inpars_jwst_miri_W2246_M5_spec.ini; out/w2246_j<j>, logs/fit_w2246_j<j>.txt)
cd /Users/tanio/pywork/cafe_work/tests/M5 && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore w2246_summary.py > logs/w2246_summary.txt 2>&1   # M5: their report (setup, chi^2, continuum, shares, PAH, chi^2/N per band)
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore line_width_check.py > ../logs/line_width_check_W2246.txt   # M5: the three unmasked lines' width bounds (force_all False/True) and their widths in the first run's residual
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore line_bounds.py > ../logs/line_bounds_W2246.txt   # M5: the final line choice's narrow and broad bounds in km/s, as fit_spec builds them (force_all)
cd /Users/tanio/pywork/cafe_work/tests/M5 && (for j in 0 1 2; do echo "$j w2246lines"; done) | xargs -n 2 -P 3 ./run_fit.sh   # M5: W2246 with narrow and broad Pa beta, Pa alpha and Br alpha (params/inpars_jwst_miri_W2246_M5_spec_lines.ini, force_all_lines; out/w2246lines_j<j>); then w2246_summary.py reports both run sets side by side (logs/w2246_summary.txt)
cd /Users/tanio/pywork/cafe_work/tests/M5/W2246_megacubes && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg ~/miniforge3/envs/cafe-dev/bin/python <script>.py   # M5: W2246's NIRSpec mega cubes, read only; scripts inspect_hdus, compare_headers, explore_nucleus, plot_quick_spectrum, make_maps, wcs_offsets, check_unit_scaling, check_hdu2_and_pixel11, test_psf_sub_smoothing, full_pass (writes full_pass/, deleted 2026-11-23), analyse_full_pass (needs full_pass/), spotcheck_megacubes; outputs in <script>_output.txt
cd /Users/tanio/pywork/cafe_work/tests/init_feats && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/pywork/cafe_work/cmp/dev_maskfix ~/miniforge3/envs/cafe-dev/bin/python real_spectra.py > logs/real_spectra.txt   # lines init_feats keeps on R1 and R2, before/after (no fit)
```

#### Findings from the brief's "Biases"

- 2026-11-19: **`script/NIRSpec-MIRI_spec_script.py` (pre-sync folder, July 2023) reads `NGC7469_NIRSpec+MIRI_reg1_04arcsec.dat` with z = 0.0163, but the file is in the rest frame** (read it with z = 0; see "Later", NIRSpec + MIRI). The path is commented out in the script, so only a run that restores it is affected. Logged, not acted on (the pre-sync folder is read only).
- 2026-11-19: **(a) CRETA's single-extraction DQ is the maximum over the square around the aperture, not over the circle** (`getApertureDQList`, `cube_preproc.py`: `np.max(mask.cutout(DQ))`). Not fixed yet (proposal under "Awaiting my OK"). *(Fixed 2026-11-20, commit `a1ff60a`.)*
  - Where the square's corners reach the flagged edge of a cube's field (DQ 513), every channel is flagged, and CAFE's `mask_spec` drops every channel with DQ ≠ 0.
  - In NGC7469's 1.5″ extraction (M5 step 1) this flags all of ch1-short and ch1-long, 948 of 971 ch1-medium channels and 31 channels per NIRSpec grating. None of them has a flagged pixel in the circle: CRETA turns flagged pixels into NaN, and their fluxes are finite.
  - Not affected: R1 (`.dat`, no DQ); R2 (DQ ≠ 0 only on its NaN channels); CRETA's grid extraction, which sums the DQ over the circle.
- 2026-11-19: **(b) CAFE gives each line the resolving power of the first table, in the inpars' order, whose range contains the line, not that of the band its data come from** (`init_feats`, `cafe_helper.py`). Not fixed yet (proposal under "Awaiting my OK"). *(Fixed 2026-11-20 for spectra with band names, commit `9e8ccd5`. R1 has none and keeps today's rule, so its four lines below are unchanged.)*
  - The tables' ranges are wider than the bands' data, and narrow-line widths are fixed at that resolving power (`FitGamma_LIN_N = False`).
  - NIRSpec + MIRI (M5 step 2): G395H's table (to 6.00 µm) gives [S VII] 5.23, [Si VIII] 5.29, [Fe II] 5.34, [Fe VIII] 5.45, [Mg VII] 5.50, H₂ S(7) 5.51 and [Mg V] 5.61 µm (rest), on ch1-short data, a resolving power 10–13% too high, and [Fe II] 5.67 µm (ch1-medium) 28% too high.
  - Within MIRI, so also in R1: [P III] 17.89 and [Fe II] 17.94 µm +80% (ch3-long's table on ch4-short data), [Ne V] 24.32 µm +12%, H I 8.67 µm +11%.
- 2026-11-19: **(c) The shipped `inpars_jwst_nirspec-miri_AGN.ini` heats HOT with the ISRF** (`Source_HOT = 'ISRF'`), where `inpars_jwst_miri_AGN.ini` uses `'AGN'`. Apart from `resolutions`, this is the only difference between the two files. Not acted on. *(Changed 2026-11-27, my decision: `Source_HOT = 'AGN'`, as in `inpars_jwst_miri_AGN.ini`.)*
- 2026-11-19: **In the NIRSpec + MIRI fit, HOT_TMP ends at its upper bound (1027.2) in all 10 fits, and the AGN disc takes 46% of the 5–6 µm continuum** (M5 step 2). STR ends at 0 and STB_010 at 1 (all 10 Myr). With the 1–5 µm data the hot dust reaches the top of its range and the disc fills in. HOT's range is my decision (kept in M4). Not acted on.
- 2026-11-19: **ch4-long holds 27% of the NIRSpec + MIRI fit's χ²** (χ²/N 79; median residual −2.3%, a dip and a rise at 24–28 µm), as channel 4C held 39% of R1's at state B. Not acted on.
- 2026-11-20: **`gauss_prof` adds a constant outside each Gaussian** (`component_model.py`). It samples the profile at −5 … +4.8σ and `np.interp` holds the end values beyond, so every line adds 3.7×10⁻⁶ of its peak at all shorter wavelengths and 9.9×10⁻⁶ at all longer ones. The fit's line model (`fLIN`) and the Gaussian opacities (`tau_gopc`) use it, and so do `init_feats`' peak guesses.
  - In M5 step 2's best fit (126 line components, peaks summing to 18.6 Jy) the constant is 0.14% of the flux in G140H (median; max 0.30%), 0.08% in G235H, 0.05% in G395H and ≤ 0.04% in MIRI: below the 1% error floor. Check: `tests/M5/line_pedestal_check.py` (work folder). Not acted on.
- 2026-11-20: **Carbonaceous grains are removed at 1400 K, the silicates' sublimation temperature** (`grainSizeDF`, `dustgrainfunc.py`). The function defines `tSubSil = 1400.` and `sSubCar = 1750.` but cuts both species at `tSubSil`; `sSubCar` is never used. The same in GOALS `master`, since its first commit. Probably meant 1750 K for carbon; that would be a change in the dust model, so a physics choice (see "Awaiting my OK"). Not acted on. *(Fixed 2026-11-20, commit `076adbd`: carbon grains are removed above 1750 K, silicates above 1400 K.)*
- 2026-11-20: **Above T_bb ≈ 1450 K the HOT component is a flat F_ν.** At the 1521.3 K grid point no grain survives sublimation, so `j` is the 10⁻²⁰⁰ floor at every wavelength. Normalised at λ₀, the component then has the same F_ν everywhere. Between 1322 and 1521 K its shape comes from interpolating toward that empty grid point. This matters only if HOT's upper bound goes above about 1322 K. Not acted on. *(Moved up 2026-11-20 by `076adbd`, see the next entry.)*
- 2026-11-20: **With carbon kept to 1750 K, HOT has no emission at the grid's top (1750 K) and flattens between 1521.3 and 1750 K.** The largest carbon grains sit at about 1.02 T_bb, so at T_bb = 1750 K every grain is above its sublimation temperature. The 1521.3 K grid point keeps 36% of the carbon mass (AGN SED). Between the two, the log-j interpolation gives the 1521.3 K shape raised to a power that falls to 0 at 1750 K: F_ν(2 µm)/F_ν(5 µm) is 3.31 at 1521.3 K, 2.15 at 1600 K and 1 at 1750 K (AGN; `tests/M5/carbon_sublimation_test.py`). So the shapes HOT takes above 1521.3 K are not set by the grain model. Matters for HOT's range (see "Awaiting my OK"). In the NIRSpec + MIRI fits with the bound at 1750 K, HOT_TMP ends just below 1521.3 K (M5). Not acted on. *(2026-11-27: the shipped `HOT_TMP` limit is now 1521.3 K.)*
- 2026-11-20: **`inpars_jwst_NGC7469_NIRSpec+MIRI_reg.ini` cannot be loaded.** It is in an older format than the other inpars, unchanged since GOALS' first commit (`4e667dd`) apart from M4's temperature bounds and `9ffc4b7`. Only a commented-out line of `script/NIRSpec-MIRI_spec_script.py` names it. *(Corrected 2026-11-20: this entry first gave only the last cause below. In fact the fit stops at the first.)*
  - `MODULES & TABLES` has no `PAH_INPUT` or `GOPACITIES_INPUT`: `make_parobj` stops there with `KeyError: 'PAH_INPUT'`.
  - Its line tables, `lines.atomic_jwst.txt`, `lines.molecular.txt` and `lines.H_recombination.txt`, are not in `CAFE/tables/` and never were in the history.
  - `PAH & LINE OPTIONS` lacks `FitWave0_OPC`, `FitGamma_OPC`, `FitVgrad`, `EPSWave0_OPC`, `EPSGamma_OPC`, `EPSPeak_OPC` and `EPSVgrad`, which `make_feat_pars` reads. The continuum lacks `CORV_TAU` and has the old `ADD_TAU`.
  - `read_inst` upper-cases the inpars' table names but not the file names, so `JWST_NIRSPEC_G395H` never matches `R_JWST_NIRSpec_G395H.txt`.
  - Not acted on (see "Awaiting my OK"). On the M7 clean-up list (my decision, 2026-11-20).
- 2026-11-20: **The AGN disc (DSK) takes the near-power-law part of the continuum** (46% of 5–6 µm in M5 step 2 and `hot1750`). A limitation of CAFE's dust components: a temperature gradient, which looks like a power law, has no component of its own. Not something to fix (my decision, 2026-11-20).
- 2026-11-22: **With DSK free, HOT_TAU and COO_TAU still end at 8–9 despite the 0.1 starts** (NGC7469 NIRSpec + MIRI, `dskfree`: HOT_TAU 8.30, COO_TAU 8.93; `hot1750`: 8.24, 9.18). Like DSK's role, this is the single-temperature dust components being bent toward a power law. Part of the limitation above, not acted on (my decision, 2026-11-22).
- 2026-11-22: **The NGC7469 NIRSpec + MIRI fits have two end states 2% apart in χ²** (M5, `hot1750` and `dskfree`). One has STR at 0 and DSK_TAU 0.09 (`hot1750`'s best, 200,549.87). The other has STR on and DSK_TAU 0.39 (3,924 higher). With the 0.1 starts, all three `dskfree` fits reach the STR-on state; `hot1750`'s starts reached the lower state in 7 of 10. Not acted on (my decision, 2026-11-22).
- 2026-11-23: **CRETA's centring gives up on faint sources** (`userCentroid`, `cube_preproc.py`).
  - When the sum of its 11×11-pixel box (5 planes) is ≤ 0, NaN or inf, it returns the start position. It only prints a message, and the extraction goes on, with `Centering: True` in its metadata.
  - Not acted on.
- 2026-11-23: **CRETA's stitching takes ratios of fluxes near 0** (`stitchSpectrum`).
  - Each band's factor is a product of overlap ratios. A ratio of two near-zero mean fluxes is meaningless, and a negative one flips the sign of every band scaled through it.
  - Not acted on. *(2026-11-27: the single extraction now stops on a ratio outside 0.5–2 and warns on S/N < 3, `712ca70`.)*
- 2026-11-27: **The stitching S/N counts real spectral structure as noise** (`checkStitchRatios`, `7c08580`). A slope or a line in the overlap raises the scatter, so a bright source with strong features can get an S/N warning it does not need. It never stops CRETA. Not acted on.
- 2026-11-27: **An overlap with one valid channel has zero scatter** (`checkStitchRatios`). Its median's relative error is 0; with one such band on each side, the S/N is infinite and no S/N warning is printed. Not guarded.
- 2026-11-23: **CRETA's background annulus is fixed in arcsec** (`doBackgroundSubtraction`, `cube_handler.py`).
  - One annulus (`r_ann_in`, `ann_width`) is used at every wavelength and in every cube, even for a point source. The lines that would scale it with wavelength for point sources are commented out.
  - With a cone that grows with wavelength, the annulus must start beyond the largest cone radius and still fit inside the smallest field.
  - Not acted on. *(2026-11-23: changed for point sources by commit `9017022`.)*
- 2026-11-23: **WISE W4 overestimates red sources** (WISE All-Sky Explanatory Supplement, sec. IV.4.h, last updated 2017-08-07; read on IRSA).
  - For F_ν ∝ ν^−α with α ≥ 1, the catalogued W4 flux needs about an 8–10% correction downward; the Supplement's example decreases it by 8%. The stated cause is the uncertain calibration of W4's relative spectral response.
  - Brown et al. (2014, PASA 31, 49) explain the residuals by scaling the W4 response's wavelengths by 1.033, which puts W4's effective wavelength at 22.8 µm (nominal isophotal 22.08 µm). They caution that this may not be unique.
  - The Supplement presents the flux correction and the wavelength shift as ways of handling the same discrepancy, so apply one, not both (my reading; the page does not say so explicitly).
  - Wright et al. (2010) also found red sources too faint in W3, by 17%. The Supplement's correction is for W4 only. Not acted on.
  - To be handled with M5's photometry conventions (my decision, 2026-11-23).
- 2026-11-26: **The GOALS MIRI bands disagree on the sky by up to 0.07″ in ch1–ch3 and 0.13″ in ch4** (`tests/M5/goals/miri_bands.py`; see M5, GOALS step 2).
  - CRETA extracts all MIRI bands at one position, so a point source loses about 2–3% in those bands (a 0.25″ cylinder up to 5% in ch4). The stitching takes most of it out. Not acted on.
- 2026-11-20: **`grainEQTemp` finds each grain's T_eq by inverting a table built on the T_bb values it is given** (`T = T_bb`, `interp1d` in log, extrapolating beyond the ends). So what `grainSizeDF` keeps at one T_bb depends on the other T_bb values in the same call. Example (AGN, carbon cut at 1400 K): 0.317 of the carbon mass at 1148.3 K on the fit's 30-point grid, 0.359 with T_bb = [996.9, 1027.2, 1148.3].
  - The fit always passes its fixed grid. Adding points to it leaves the values at its points unchanged (996.9–1521.3 K, both cuts), so the fit is not affected. Only direct calls with a short T_bb list are. Not acted on.
- 2026-11-20: **The inpars comment `_HOT_TMP = 571.6 -> <HOT_TMP> = 1250K` is not reproduced** by the grain model. At T_bb = 571.6 K the mass-weighted mean T_eq of the surviving grains is 1196 K (silicates) and 926 K (carbon) for the AGN SED, and 1015 K and 988 K for the ISRF. For the clean-up list. *(Removed from the seven files 2026-11-27.)*

#### Questions settled during M5

- 2026-11-24: **The NIRSpec FWHM law for CRETA's cones** (see "Later" for the sources). The options:
  - (a) D'Eugenio et al. 2024, along and across the slices, combined (e.g. their geometric mean) or the along-slice one;
  - (b) Pascalau et al. 2026 (STPSF-based, circular);
  - (c) keep FWHM ∝ λ;
  - (d) fit our own law to calibration-star cubes (PIDs 1128, 1219, 1222, 1536, 1537 and 3399; needs downloads).
  - *(Decided 2026-11-25: keep FWHM ∝ λ for now; (d) in M8. See "Decisions".)*
- 2026-11-24: **Photometry plan: HST and ALMA, monochromatic only** (my decision of the same day; plan, no code). Proposals:
  - **Calibration floor per instrument**, added in quadrature: σ_fit² = σ² + (f × F)². It is applied in the fit like the spectrum's floor; the products keep the quoted errors. Documented values (f is my choice):
    - HST WFC3/UVIS: absolute up to 1.5%, internal 0.5% for wide, medium and narrow filters (WFC3 Data Handbook v6.0 §5.7; ISR 2021-04).
    - HST WFC3/IR: 1–2% absolute, 1% statistical; repeatability 1.5% in staring mode (Data Handbook §7.11; ISR 2020-10).
    - HST ACS/WFC: about 1% external (Bohlin 2016, AJ 152, 60); the ACS Data Handbook §5.1.2 says 1–2%.
    - ALMA: better than 5% in Bands 1–5, 10% in Bands 6–8, 20% in Bands 9–10 (Cycle 13 Proposer's Guide, Appendix A.9.2; not stated as 1σ).
  - **How CAFE knows a point's instrument:**
    - The name column starts with a key: `HST_WFC3UVIS_`, `HST_WFC3IR_`, `HST_ACSWFC_` or `ALMA_`. A small table in `CAFE/tables/` holds each key's floor and its source.
    - For ALMA, the band comes from the point's frequency, using the documented band ranges.
    - `read_phot` refuses an unknown key, with a message listing the known ones, so photometry still enters only once its origin is known.
    - Alternative: a sixth column for the instrument.
  - **Points beyond 1000 µm rest are not used.** `read_phot` raises a `ValueError` naming each such point (name, observed and rest wavelength); the user removes them from the file.
    - 1000 µm is where CAFE's source SEDs stop (they are clamped beyond) and where the grain cross-section tables end.
    - `read_phot` already needs `read_spec` first, for z.
  - **Monochromatic only:** `read_phot` refuses a point whose width is not 0. A width of 0 already makes `synphot` take the monochromatic path, whatever `DoFilter` is.
  - **The reference wavelength of a monochromatic point:**
    - HST: the filter's pivot wavelength λ_p (`PHOTPLAM`), with F_ν = ⟨F_λ⟩ λ_p²/c, the same for ST and AB magnitudes (Tokunaga & Vacca 2005, Eq. A10; WFC3 and ACS Instrument Handbooks).
      - This is exact for spectra flat in F_ν or in F_λ.
      - For F_ν ∝ λ^−2 or λ^4 the band average is about 0.3% high for a 10%-wide band, 1.3% for 20%, 3% for 30% and 9% for 50% (top-hat illustration). Wide HST filters span 20–45%.
      - An optional check: a table of pivot wavelengths per filter, against which `read_phot` compares the given wavelength.
    - ALMA: the frequency the flux density refers to, i.e. the continuum image's reference frequency (CASA tclean `reffreq`, by default the middle of the selected range; `CRVAL3` in the FITS). Not the proposal's representative frequency, which is a planning parameter. Given in the file as c/ν in µm.
  - *(Decided 2026-11-25: no calibration floor; the label identifies the filter; the reference wavelengths as proposed; `read_phot`'s three checks in `95aef4d`. See "Decisions".)*
- 2026-11-25: **Comments that break the new rule (CLAUDE.md §11), with proposed rewordings** (`tests/comment_audit/comment_audit.py`, work folder; 71 comment and docstring lines added or changed in `.py` files since `legacy-2026-11`).
  - **Break it:**
    - `CRETA/cube_preproc.py:226–227` (`getRpixPointSource`'s `@instrument`): "NIRSpec: FWHM proportional to lambda (no law chosen yet), as before." → "NIRSpec: FWHM proportional to lambda."
    - `CRETA/cube_preproc.py:553–554` (`subtractUserBackground`): "(only point sources set a minimum; an extended source's annulus is built as before)" → "(only point sources set a minimum; an extended source always gets its annulus)".
    - `CAFE/cafe_lib.py:2141–2142` (`check_fit_pars`): "Keep free a parameter that another component's expression uses (WRM_TAU in PAH_TAU = WRM_TAU)." → "Keep free a parameter that another parameter's expression uses." The example names the tie the shipped inpars files set today.
  - **Borderline:** `CAFE/cafe.py:55` (`cafe_grinder`): "(0.01 for opt files without the option)" names the floor's current fallback value, which the code line `.get('SPEC_UNC_FLOOR', 0.01)` already shows → drop the parenthesis.
  - **Kept, as compliant:**
    - The API defaults in docstrings and comments: `read_spec`'s `flux_scale` (default 1) and `ignore_DQ` (default False); `init_feats`' `bandname` (default None); `stitch_band` (default: the last band).
    - The comments of the CAFE opt files and the CRETA parameter files that describe options.
    - The old GOALS comments that our commits only moved or re-indented: `#exclude hidden files from mac`, `#stitch aperture`, `#Replace zero with NaN`, `#exclude the NaN`. Also the commented-out block at `CRETA/creta.py:1300–1312`, which belongs to M7's clean-up.
  - **Naming (CLAUDE.md §9), in my `read_phot` checks (`95aef4d`):** `widths` and `width` are names §9 lists as generic → `filter_widths` and `filter_width`.
  -
- 2026-11-19: **Fix proposal for (a): CRETA's single-extraction DQ over the circle** (see "Biases", (a)).
  - In `getApertureDQList` (`cube_preproc.py`), take the maximum over the pixels the aperture covers (photutils `ApertureMask.get_values`, the pixels with weight > 0) instead of over the cutout square.
  - A channel is then flagged only when a flagged pixel overlaps the circle. Since CRETA turns flagged pixels into NaN, that is exactly when its flux is NaN. The fluxes do not change.
  - Test: a synthetic cube with flagged pixels only in the square's corners (DQ 0 expected) and one with a flagged pixel inside the circle (DQ ≠ 0, flux NaN); then NGC7469's extraction redone: fluxes bit-identical, DQ ≠ 0 exactly on the NaN channels, and the channels reaching the fit identical to step 2's with `ignore_DQ=True`.
- 2026-11-19: **Fix proposal for (b): each line takes the resolving power of the band its data come from** (see "Biases", (b)).
  - CRETA cubes carry each channel's band; `read_spec` keeps it and `mask_spec` returns it, but the fit's `Spectrum1D` drops it before `CAFE_prof_generator`.
  - Pass the band names on to `init_feats`. Give each line the table of the band of the channel nearest its observed wavelength, through a fixed map from CRETA's band names (`G140H` … `ch4_LONG`, stored as `('G140H')`) to the tables (`G140H` … `MIRI_CH4L`). Which lines are fitted stays as now.
  - Spectra without band names (`.dat`, `.txt`, `.csv`: `UNKNOWN`) keep today's rule. Whether they need more, R1 included, is my decision.
  - Test: a synthetic spectrum with two bands whose tables overlap and lines inside and beyond the overlap (known resolving powers); on the NIRSpec + MIRI spectrum only the lines listed under (b) change; R1 unchanged.
- 2026-11-20: **(b): a band with no table of its own in the inpars keeps today's rule** (my choice in the fix, needs my OK). Example: `inpars_jwst_nirspec-miri_SB_and_AGN.ini` and `inpars_jwst_NGC7469_NIRSpec+MIRI_reg.ini` list only G395H and MIRI. On a spectrum with G235H data, the lines at 2.9–3.2 µm (observed) sit on G235H data and would still get G395H's resolving power. Alternative: stop with an error that names the band. *(Decided 2026-11-20: an error that names the band, commit `fb585da`; the NIRSpec tables added to `SB_and_AGN`, commit `173f758`. `_reg` not done: see the next entries.)*
- 2026-11-20: **HOT's temperature range** (my decision; see M5, "HOT_TMP"). The grain model caps what HOT can do: the bluest shape it reaches is at T_bb ≈ 1148 K, only 3–4% bluer in F_ν(2 µm)/F_ν(5 µm) than at 1027.2 K. Above that it gets redder, and from ≈ 1450 K it is a flat F_ν.
  - *(2026-11-20, with carbon at 1750 K (`076adbd`): the bluest shape is at the 1521.3 K grid point (F_ν(2)/F_ν(5) 3.31, AGN), and nothing emits at 1750 K. With the bound at 1750 K in a work-folder copy, HOT_TMP ends at that grid point in all 10 NIRSpec + MIRI fits (see M5). The shipped inpars keep 1027.2.)*
  - *(Decided 2026-11-20: HOT_TMP's upper bound is 1750 K, the grid's top, in all seven shipped inpars; commit `9ffc4b7`.)*
- 2026-11-20: **Carbon's sublimation temperature: 1400 K as now, or 1750 K** (`sSubCar`, defined in `grainSizeDF` but unused; see "Biases"). A dust-model change and a physics choice. With 1750 K, carbon grains could survive to higher T_bb, which would change what HOT can do at the top of its range. *(Decided 2026-11-20: 1750 K for carbon, silicates at 1400 K; commit `076adbd`.)*
- 2026-11-20: **`inpars_jwst_NGC7469_NIRSpec+MIRI_reg.ini` cannot be loaded, so its NIRSpec tables are not added yet** (see "Biases"). Adding `JWST_NIRSpec_G140H` and `JWST_NIRSpec_G235H` in the file's own spelling would leave it failing. Options: (i) `read_inst` matches the names to the file names case-insensitively (code, two lines); the file then loads as written, and the two tables are added in its spelling. (ii) The file's NIRSpec names become `G140H`, `G235H`, `G395H` (inpars only).
  - *(Chosen 2026-11-20: (i). On hold the same day: (i) alone does not make `_reg` load. It also lacks `PAH_INPUT`, `GOPACITIES_INPUT` and seven OPC/Vgrad options, and names three line tables that do not exist (see "Biases"). Loading it means bringing it to the current format, which needs my choices: which line lists, PAH and opacity tables, and OPC/Vgrad settings (e.g. those of `nirspec-miri_AGN`). Or it stays as it is, logged. (i) on its own is still a fix for mixed-case table names.)*
  - *(Decided 2026-11-20: `_reg` goes to the M7 clean-up list; nothing else on it now.)*
- 2026-11-20: **DSK_TAU in the shipped inpars where DSK is free** (`miri_AGN`, `nirspec-miri_AGN`; my decision; *corrected 2026-11-22: `SB_and_AGN` has DSK free too*). Now `0.0, False` (`9ffc4b7`, under review). The candidate is `0.1, True, 0., 0.5`. On NGC7469's NIRSpec + MIRI spectrum (M5, `tau01` and `dskfree`):
  - **Fixed at 0:** the disc drops out, and COO_TMP sits at its 50 K bound. χ² is 50,414 higher.
  - **Free:** the disc keeps 46% of the 5–6 µm continuum, and DSK_TAU ends at 0.39. With the 0.1 starts, the three fits all ended in `hot1750`'s STR-on state, 3,924 above its best.
  - *(Decided 2026-11-22: `0.1, True, 0., 0.5` in `miri_AGN`, `nirspec-miri_AGN` and `SB_and_AGN`; commit `72e9edd`.)*
- 2026-11-23: **CRETA's per-plane annulus for point sources, commit `9017022`: the change itself, the multiple and the minimum** (see M5, W2246).
  - **The multiple:** 2, so `r_ann_in = 2 × user_r_ap` (0.56″ with W2246's 0.28″ cone). Recommended.
    - The annulus starts at 2 cone radii: 2 FWHM at 5.4 µm and 2.8 FWHM at 28.7 µm, since the cone grows faster than the FWHM. That is beyond the PSF's core and first ring (about 1.2 FWHM for an Airy pattern; an inference, not MIRI's measured PSF).
    - W2246's ch4-long allows at most 2.2 (with 50 pixels), so a larger multiple would not fit.
    - MIRI's real PSF has wings beyond a Gaussian. Their light in the annulus lowers the flux, by an unknown amount until the PSF arrives (for a Gaussian, 3×10⁻⁸ of it).
  - **The minimum:** 50 valid pixels per plane (`MIN_ANNULUS_PIXELS`, `cube_handler.py`). Recommended.
    - The median of N pixels has an error of about 1.25σ/√N per plane. Cube pixels are correlated (the pipeline's covariance prefactor is 1.8, so about N/3 are independent), so 50 pixels give about 0.3σ.
    - A plane with fewer, or with no room for an annulus, gets a NaN background and so a NaN flux, and CRETA prints how many planes per band. A round number, not set from W2246.
  - **For W2246:** a cone of 0.28″ at 5.4 µm is about one FWHM there (0.284″; Law et al. 2023, Eq. 1: FWHM = 0.033 (λ/µm) + 0.106″). It grows to 1.49″ (1.41 FWHM) at 28.7 µm.
  - *(Decided 2026-11-23: `9017022`, with the multiple 2 and the 50-pixel minimum; see "Decisions".)*
- 2026-11-23: **CRETA's FWHM-scaled point-source cone, commit `2818075`: the change and three choices I made in it** (see M5, W2246).
  - **NIRSpec cubes keep r_ap × λ/λ_ap even when λ_ap lies in MIRI.** With NIRSpec's FWHM only "∝ λ", its absolute FWHM is unknown, so FWHM(λ_ap) from MIRI cannot set a NIRSpec cone. This keeps NIRSpec unchanged, as asked.
    - In a NIRSpec + MIRI point-source run the cone then steps at the join: with λ_ap = 5.4 µm, at 5.0 µm it is 0.953 r_ap in MIRI and 0.926 r_ap in NIRSpec (3%).
  - **A MIRI cube with `lambda_ap` below 4.9 µm stops with a `ValueError`**, rather than extrapolating Law et al. below MIRI. There, FWHM(λ_ap) would have to come from NIRSpec, which has no law.
    - It also stops a MIRI-only run with such a `lambda_ap`, which used to work with λ scaling. None of the shipped or work-folder parameter files has one.
  - **The boundary is MIRI MRS's shortest wavelength, 4.9 µm** (`MIRI_MRS_SHORTEST_UM`). Above MIRI's longest wavelength, Law et al. is extrapolated; no instrument covers that range.
  - *(Decided 2026-11-23: `2818075`, with the three choices; see "Decisions". A NIRSpec FWHM law is still to be chosen; see "Later".)*
- 2026-11-23: **CRETA's fixed-width ring, commit `2383c67`: the change and three choices I made in it** (see M5, W2246).
  - **`ann_width` ≤ 0 with a point source stops with a `ValueError`.** The shipped parameter files have `ann_width = 0.0`, which point sources used to ignore. With a fixed-width ring, 0 would silently make every plane NaN.
  - **"No room" means the fitted inner edge lies inside the largest cone radius in that plane.** An edge exactly on the cone is allowed. With several aperture radii, the largest one counts.
  - **Messages:** CRETA prints the planes pulled in and those without room, per band. The under-20-pixels message no longer counts the no-room planes, which have their own.
  - Seen in the synthetic test: a ring pulled in to just outside the cone holds the PSF's wings, which lower the flux (a Gaussian: 0.7–1.5%). For W2246 the pulled-in rings stay at least 2.47 FWHM out.
  - *(Decided 2026-11-23: `2383c67`, with the three choices; see "Decisions".)*
- 2026-11-23: **W2246's spectrum-only fit: choices before any fit** (see M5, "W2246's spectrum-only fit: the setup").
  - **z:** 4.601 ([CII]), 4.593 (UV and optical), or 4.6 (M3).
  - **Lines and opacity features:** every one in the range is masked (MASK = 1) in my W2246 tables, so only the continuum and the 3.3 µm PAH would be fitted. Paα, Paβ and Brα would stay in the residuals.
  - **Components the range cannot constrain:** CIR_TMP is free with CIR off (no effect); CLD is free but invisible. COO is visible only at its 100 K bound, at the red end. Fix or turn them off for a spectrum-only fit?
  - **WRM:** AGN-heated up to 300 K, it can emit far more than the data even at 1 µm, so it overlaps HOT. Keep its source and range?
  - **My W2246 settings or the shipped rules:**
    - the T ranges (COO 25–100 K, WRM 100–300 K, HOT 300–1027.2 K, against 3–50, 50–200 and 200–1750 K);
    - the optical-depth starts (1 or 4, against 0.1);
    - DSK_TAU's upper bound (2, against 0.5).
  - **Errors:** the channel-to-channel scatter is 2–6× CRETA's quoted errors. With the 1% floor it matches in ch3, but is 1.5–2× in ch1–ch2 and 3.4–3.8× in ch4-medium and ch4-long. The fit weights by these errors.
  - **Opt file:** `default_opt.cafe`.
  - *(Decided 2026-11-23: W2246's own setup, recorded under "Decisions" as "W2246's spectrum-only fit setup".)*
- 2026-11-23: **W2246's three unmasked lines: choices before the rerun** (see M5).
  - **The width cap:** `EPSGamma_LIN_N` = 400 km/s caps a single component's FWHM at 400 km/s. Raising it in the copy affects only these three lines, since every other line stays masked. The new value is my choice.
  - **Paα:** `fit_spec`'s default drops it, because its starting amplitude at the instrumental width is ≤ 0. Keep it with `force_all_lines = True` in the run?
  - **Centres:** fixed at z = 4.601 (`FitWave0_LIN_N` False). Free them, and with what range (`EPSWave0_LIN_N`, 100 km/s now)?
- 2026-11-26: **CRETA: each instrument centred on its own data (design, no code)** (see M5, GOALS step 2, and "Decisions").
  - **Today** (`singleExtraction`):
    - With `centering = True`, `lambdaBasedCentering` takes the first cube in the list that covers `lambda_cent` and sums its 5 planes nearest that wavelength.
    - It then runs `userCentroid`: centroid_2dg in an 11 × 11 pixel box at the user's position.
    - That one (RA, Dec) goes to every cube's `doCenters`, so all 15 cubes are extracted there. The outputs record that one position.
  - **Proposed** (single extraction only):
    1. **Centring per instrument.** With `centering = True`, CRETA groups the cubes by instrument (`INSTRUME`) and centres each group on its own cubes with today's method: MIRI at `lambda_cent`, NIRSpec at a new `lambda_cent_nirspec`. Each group's cubes are extracted at its own centroid.
    2. **Re-placement.** Both start from the user's position. The box is then re-placed at the last centroid until it moves by < 0.01 pixel (at most 10 times). The reason: NIRSpec's box reaches ±0.5″, and VV114's offset is 0.62″.
    3. **Reporting.** CRETA prints the NIRSpec − MIRI offset (east, north and total, in arcsec). It writes the offset, with NIRSpec's position, into the metadata, the csv header and the FITS header. `extraction_RA`/`DEC` stays MIRI's position, the frame of `user_ra`/`user_dec`; it is NIRSpec's when no MIRI cube is extracted.
    4. **Known offset without centring.** With `centering = False`, a new `nirspec_offset = east, north` (arcsec; default `0, 0`) moves NIRSpec's extraction position away from the user's position. Its value is the offset CRETA reported for the field's main source. A non-zero value with `centering = True` stops with an error, since the offset is then measured.
    5. **Parameter files.** A file with NIRSpec cubes and `centering = True` but no `lambda_cent_nirspec` stops with an error naming the key. So NIRSpec-only files that centre with `lambda_cent` today need one more line. The shipped `single_params.txt` and the README get both keys.
    6. **Not changed:** `perband_cent` (it follows each band's structure; see M5), the stitching, and the grid extraction. The grid extraction also centres once, so a NIRSpec + MIRI grid has the same problem; a separate item if wanted.
  - **NIRSpec's centring wavelength: 5.0 µm (observed).**
    - It is as close to MIRI's 5.4 µm as NIRSpec gets while staying off G395H's red edge (5.27 µm).
    - It also lies inside the range that MIRI covers (from 4.9 µm), where the offsets were measured. So both instruments see the source's structure at nearly the same wavelength, and the reported offset is the astrometric one.
    - In the check, 3.6–5.1 µm recovers the cross-correlation offsets within 0.02″ in all five fields. 1.6 and 2.4 µm fail where the near-IR peak is not the mid-IR source.
    - At the GOALS redshifts (z = 0.009–0.036; rest 4.83–4.95 µm), the nearest strong lines ([Fe II] 4.889 µm, H₂ 0-0 S(8) 5.053 µm) lie ≥ 0.013 µm (~800 km/s) from 5.0 µm; the 5 summed planes span ±0.002 µm.
  - **Default:** yes. With `centering = True` and both instruments, centring per instrument replaces today's single centring, with no switch back.
    - Today's behaviour extracts NIRSpec where MIRI's WCS puts the source, 0.10–0.62″ off in all five fields.
    - Where the two WCSs agree, both give the same position within the centroid's precision (≤ 0.02″ here).
    - `nirspec_offset` defaults to `0, 0` (today's behaviour), since its value belongs to one field.
  - **Open choice:** re-placement (point 2) also shifts MIRI-only centring slightly when the user's position is off the source. Should it apply to both instruments (my recommendation) or to NIRSpec only?
  - **Tests:**
    1. **Synthetic, known truth** (built from the M5 cone test's synthetic cubes):
       - Setup: a G395H-like NIRSpec cube (0.1″ pixels) and ch1 MIRI cubes (0.13″), with a Gaussian point source, a fainter neighbour, and noise.
       - Only the NIRSpec WCS is shifted (CRVAL1/2), by known offsets: 0, (+0.30″, −0.10″) and (+0.60″, 0″), the last beyond the 0.5″ half box. The pixel data are the same in every case.
       - Failing case first: today's CRETA on the shifted cubes, where the NIRSpec aperture misses the source by the offset.
       - Checks:
         - (a) The reported offset equals the true one. Proposed tolerance: 0.01″, a tenth of a NIRSpec pixel; your decision.
         - (b) The NIRSpec spectrum equals the zero-offset case's, so its aperture is on the source.
         - (c) `centering = False` with `nirspec_offset` set to the true offset gives (b)'s NIRSpec spectrum. With `0, 0`, the result is bit-identical to today's CRETA.
         - (d) A MIRI-only extraction matches today's CRETA: bit-identical, or, with re-placement, changed by a stated amount.
         - (e) The errors: missing `lambda_cent_nirspec`, a wavelength outside the NIRSpec cubes, and `nirspec_offset` with centring on.
    2. **Regression:** NIRSpec + MIRI and MIRI-only extractions of NGC7469 with `centering = False` are bit-identical to `dev` before the change.
    3. **Real data:** the five GOALS main sources. The reported offsets match the cross-correlation within 0.02″ (as the prototype, `centring_check.py`, already does), and the G395H/ch1-short stitching ratio moves toward 1.
  - *(Decided 2026-11-26 with my changes: `lambda_cent_miri` and `lambda_cent_nirspec` replace `lambda_cent`; re-placement in both instruments; one wavelength pair for the GOALS fields. Implemented in `8468f03`; see "Decisions" and the next entry.)*
- 2026-11-26: **CRETA per-instrument centring: commit `8468f03` and what it needs from me** (see M5, GOALS step 3).
  - **Review** of the commit, hunk by hunk. Fixes requested 2026-11-26, done in `ee068a1` (see the next entry).
  - **Centring wavelengths for the GOALS fields** (my decision): proposed 5.12 µm observed for both `lambda_cent_nirspec` and `lambda_cent_miri`; runner-up 5.07 µm. The reasons are in M5, step 3. *(Decided 2026-11-26: 5.12 µm for both.)*
  - **Values in the shipped parameter files:**
    - `single_params.txt` (G395H + MIRI, centring on) has the proposed pair, 5.12 and 5.12 µm.
    - The field files keep their old values under the new names: `IIZw096_single_params.txt` and `NGC7469_MIRI_single_params.txt` have `lambda_cent_miri = 5.4`; `NGC7469_single_params.txt` (G395H only, centring off) has `lambda_cent_nirspec = 4.0`.
    - The files with NIRSpec cubes also get `nirspec_offset = 0, 0`.
    - *(Decided 2026-11-26: 5.12 µm in all four files.)*
  - **Re-placement cap:** at most 10 re-placements, then a printed warning. The cap comes from the design; your decision text says "until it moves less than 0.01 pixel" only. Never reached in the tests. *(Decided 2026-11-26: until the centre moves by < 0.1 pixel, at most 10 times, with the warning.)*
  - **Proposed criterion for test (c)** (`nirspec_offset` reproducing the centred spectra): max |relative difference| < 10⁻⁴. Outputs record positions to 10⁻⁸ deg, which gives up to 3.6 × 10⁻⁵ in the synthetic test. *(Decided 2026-11-26: NIRSpec's extraction position within 0.01″ of its centred position; no spectrum comparison.)*
  - **What else reads `lambda_cent`** (not changed):
    - the grid extraction (`gridExtraction`, `grid_params.txt` and the two field grid files, the README's grid section). It also calls `lambdaBasedCentering` without re-placement, so it keeps one centring at one position for all cubes. Changing it would be a separate item.
    - `cube_preproc.writeParamsFiles` (its only call is commented out) and a notebook output cell (see "Biases").
    - *(Decided 2026-11-26: the grid extraction moves to per-instrument centring in M6; the other two stay on the clean-up list.)*
  - Region 11's centring (proposed: no) is still open (the regions entry above). *(Listed in error: it was decided on 2026-11-26, no centring; see the regions entry.)*
- 2026-11-27: **The stitching check (`712ca70`): readings made in it** (tests in M5, "Stitching check").
  - **The S/N estimate** is read as the W2246 runs' S/N from CRETA's errors: each median's error is 1.2533 × median(Err) / √N, the "S/N (Err)" column there. W2246's stop rule used the S/N from the channel scatter (1.2533 × std / √N), which was 2–6× lower. Switching is a one-line change. *(Decided 2026-11-27: from the scatter, `7c08580`.)*
  - **`stitch_check` is read like the other True/False keywords:** any value other than `True` (e.g. `true`) counts as False, so a misspelt value turns the stop into a warning (still printed). Not guarded.
  - **DESIGN.md** gets one line on the check, beyond the README and the parameter files named in the request.
- 2026-11-27: **Points raised with `7c08580`, `a220844`, `b5dc267`, `c624e2e` and `0404599`.**
  - **`dustgrainfunc.py:247`** ("Custom SED arrays are disabled: sourceType must be the name of a source SED …") is kept: it says what the code does. If "disabled" reads as history, the proposed text is "sourceType must be the name of a source SED (…): custom SED arrays are not accepted." *(Decided 2026-11-27: the proposed text.)*
  - **DESIGN.md still holds history without milestone names:** the introduction's dates and commit ranges, the three change-log sections at the end (commits by date), and the G numbers. The introduction and the change logs stop at `688a02a` (2026-11-19), so later changes are described in the text but not listed. Not changed.

### M6 — Cube-fit performance and parallelisation

- **M4 baseline rerun, `cca7ca1` (2026-12-04, my request).** R1 (NGC7469 tutorial spectrum, MIRI, z = 0.0163, `inpars_jwst_miri_AGN.ini`) and R2 (NGC3256 nuc1, my 0.15″ MIRI extraction, z = 0.009354, `inpars_jwst_miri_SB.ini`), each with its code's own shipped inpars and `default_opt.cafe`, no photometry; one plain fit each on starlight with the current code, and with the M4 baseline's code (`5ef8463`) as the reference there (CLAUDE.md §12). Work folder `tests/M6/baseline_rerun/`.
  - **The reference** on starlight is within the M4 baseline's spread: R1 χ² 117,555 (Mac, j = 0: 117,587; the 10 fits 117,153–118,114), R2 288,957 (Mac: 288,938); dust temperatures within 0.7%.
  - **R1, current code:** stops on `xtol` at χ² 121,511, 3,955 above the reference (χ²/(N − free) 12.65 against 12.25), with 15 of 50 candidate lines left out (8 before) and 113 parameters free at the start (129). Another continuum: HOT_TMP 1009 K and HOT_TAU 5.9 (650 K, 0), DSK_FLX 0.29 (0), STB_FLX 0 (0.055), COO_TMP 35.1 K (26.6 K); fCON within 0.3%. Of the rise, 1,171 lies within 0.2% of the seven lines left out only now (871 → 2,041; [Mg VII] 5.503 µm 352 → 1,295) and 2,703 in MIRI channel 4C.
  - **R2, current code:** χ² 288,051, 906 below the reference, with 8 of 34 lines left out (2) and 82 free at the start (88); dust temperatures and component fluxes within 0.3% of the reference's.
  - **[Mg VII] 5.503 µm in R1** is left out because two channels of its right continuum window lie on H₂ S(7) 5.5115 µm's wing, 1.2 and 1.4 FWHM from it (outside the 1 FWHM exclusion): its noise is 0.0112 Jy and its estimate 0.86 × that (brief, "Biases").
  - **Times** (`fit_spec`, the 4 fits at once with 8 other jobs on starlight's 16 cores): R1 112.8 s, R2 50.9 s; the reference 175.9 s and 194.7 s (on the Mac in M4: 472.6 s and 549.1 s).
  - No fit has its dust temperatures out of order.
- **`init_feats`' windows leave out the channels within 2 FWHM of other candidate lines (2026-12-05, my decision; before 1 FWHM), an intermediate rule run on `fa64233` with the working tree changed, not committed.**
  - **Synthetic test** (starlight, `tests/M6/window_fix/`): rest 15.0–27.5 µm at λ/Δλ = 3000 (2.0 channels per FWHM at 26 µm), z = 0.01; region 2's continuum and PAHs, [O IV] 25.890 µm at 200σ and [Fe II] 25.988 µm, 5.64 FWHM from it, at 4σ, both at the instrumental width; Gaussian noise (seed 20261205); `inpars_jwst_miri_SB.ini`, `default_opt.cafe`, no photometry, 22 free parameters. With 1 FWHM, [Fe II]'s left window holds two channels 1.27 and 1.76 FWHM from [O IV]; with 2 FWHM it passes [O IV] and takes two channels 2.2 and 2.7 FWHM beyond it. The code's noise equals the 2 FWHM definition, 1.18σ; estimate 3.87 × noise; fitted, peak 4.44σ: pass. In this realization the code before the change also fits it (noise 1.20σ, peak 4.43σ). On the noiseless truth, the windows' noise is 0.68σ with 1 FWHM ([O IV]'s wing) and 0.42σ with 2 FWHM (the continuum's slope across a window that spans [O IV]).
  - **R1** (starlight, one plain fit, the setup of the baseline rerun above): neither [Mg VII] line is fitted. [Mg VII] 5.503 µm: noise 0.0066 Jy (0.0112), estimate 1.75 × noise (0.86); its right window passes H₂ S(7) 5.5115 µm and takes channels 2.0 and 2.7 FWHM beyond it, still on its wing. [Mg VII] 9.009 µm: estimate below 0 under both rules (left out by `5ef8463` too). [Fe II] 25.988 µm, fitted before, is now left out: estimate 1.94 × noise (6.71), since its left window passes [O IV] and takes a channel 2.1 FWHM on its blue side, 3.22 Jy against about 2.88 Jy around. The fit: 16 of 50 lines left out, 112 free at the start, stops on `ftol` (2 calls), χ² 121,464 (46 below the code before the change), HOT_TMP 1173 K (1009 K) and HOT_TAU 6.16 (5.86), the other continuum parameters and component fluxes within 1%; 100.6 s.
  - **Three rules compared on R1, no fit** (Mac): estimate over noise from the definitions with 1 FWHM, 2 FWHM, and 2 FWHM with each side's window stopping at the next line (the first contiguous run of free channels, at most 5). They keep 35, 34 and 36 of 50 lines; only two lines differ: [Mg VII] 5.503 µm 0.86, 1.75, 8.98 (5 + 2 channels with the third rule) and [Fe II] 25.988 µm 6.71, 1.94, 6.94 (4 + 5).
  - No fit has its dust temperatures out of order.
- **`init_feats`' windows end before the first channel within 2 FWHM of another candidate line, and a side of fewer than 2 channels is not used (2026-12-05, my decision; `ea1f922`), run on `fa64233` with the change in the working tree.** A line with no usable side is not measured (estimate 0, noise NaN, no limit).
  - **Synthetic test, broad neighbour** (starlight, `tests/M6/window_fix/`): the test above, with [O IV]'s FWHM 1.5 and 2.0 × the instrumental one (302 and 402 km/s; instrumental 201 km/s); one fit each, 22 and 21 free parameters. The new rule's left window holds the 3 channels between [Fe II] and [O IV] (2.26–3.26 instrumental FWHM from [O IV]), where the 2 FWHM rule passes [O IV]; the code's noise equals the rule's. At 1.5 ×: noise 1.19σ (noiseless truth 0.15σ), estimate 3.64 × noise, [Fe II] fitted, peak 4.09σ: pass. At 2.0 ×: noise 2.01σ (noiseless truth 1.71σ, [O IV]'s own wing in those 3 channels), estimate 1.77 × noise, [Fe II] left out: fail; the 2 FWHM rule gives the same (1.77), the 1 FWHM rule 0.03.
  - **No usable side** (Mac, no fit, `unmeasured_check.py`): `init_feats` on a flat synthetic spectrum with a custom line list. A line of 50σ between two candidate lines 3 instrumental FWHM away has no usable side: estimate 0, noise NaN. Its two neighbours each use their outer side only; a side of 1 channel is not used; all six lines' noise equals the rule's, built channel by channel: pass.
  - **R1** (starlight, one plain fit, the setup of the baseline rerun above): 14 of 50 lines left out (15 with the 1 FWHM rule); the only change is [Mg VII] 5.503 µm, now fitted (peak 0.0033 Jy, 5.0e-19 W/m²; `5ef8463`: 0.0043 Jy, 6.2e-19 W/m²), with χ² within 0.2% of it 357 (1,295 with the 1 FWHM rule, 352 with `5ef8463`). Estimates over noise: [Mg VII] 5.503 µm 8.99 (noise 0.0013 Jy); [Mg VII] 9.009 µm −1.55 (single pass; noise 0.0046 Jy), left out; [Fe II] 25.988 µm 6.95 (noise 0.030 Jy), kept, but its fitted peak ends at 0, as with the 1 FWHM rule (`5ef8463`: 0.00076 Jy). The fit: 117 free at the start, stops on `xtol`, χ² 120,368 (1,143 below the 1 FWHM rule's), HOT_TMP 1064 K (1009 K with the 1 FWHM rule), HOT_FLX 0.187 (0.172), HOT_TAU 5.61 (5.86), STB_FLX 0.0006 (0), the other continuum parameters within 1%; fCON within 0.1%, fHOT 1.9% lower, fPAH 1.1% and fLIN 1.7% higher; 94.3 s. On R1 without a fit, all 50 lines' noise equals the rule's; the blended pair [Si VIII] 5.0019 and [S VII] 5.0027 µm each use their outer side only.
  - No fit has its dust temperatures out of order.

- **CRETA's grid extraction with the single extraction's centring and stitching options (2026-12-05, my request; `0b023a1`), run on `2aa0ddb` with the change in the working tree.** Mac, no fit.
  - **Synthetic test** (`tests/M6/grid_options/test_grid_options.py`, with the cubes of M5's centring and stitching tests; 3 × 3 spaxels of 0.3″; the centring runs with `stitch_check = False`, since the noisy outer spaxels' ratios fall outside 0.5–2). The old code (`2aa0ddb`), with NIRSpec's WCS 0.316″ off and one centring at 5.12 µm (in G395H), records no offset and extracts every cube at NIRSpec's centre: the MIRI central spaxel gets 14–17% of its flux in the zero-offset case. The new code: the offset in the metadata and the `_cube.fits` header within 0.0006″ of the truth and equal to the single extraction's; every spaxel's NIRSpec and MIRI flux as in the zero-offset case (≤ 4 × 10⁻⁶); the positions written are the MIRI grid's; `nirspec_offset` without centring, and with `user_center = False`, places the NIRSpec grid within 0.0001″; the three errors give the single extraction's messages; `stitch_check` stops at spaxel (0, 0) on a ratio of 2.5, warns once per spaxel when off, and the S/N and unmeasured-join warnings come once per spaxel; with centring off, the outputs equal the old code's (difference 0). All checks pass. With MIRI only, the re-placed box moves the centre by < 0.0001″.
  - **The single extraction is unchanged:** M5's stitching test passes; M5's centring test, run with `stitch_check = False` added (it predates the check), gives the old code's results check by check, and its 8 spectra equal the old code's.
  - **Benchmark cube** (`tests/M6/benchmark/`; NGC 7469's nucleus, 5 × 5 spaxels of 0.3″, from region 1's MIRI position, MAST cubes, 5.12 µm in both instruments, reference ch1-short). The grid measures NIRSpec − MIRI +0.269″ east, −0.021″ north (region 1's single extraction: +0.270″, −0.021″). With `stitch_check = True` it stops at spaxel (1, 0), ch1-short / G395H 2.179. Without the stop: 3 of the 25 spaxels have a ratio outside 0.5–2, (1, 0) and (2, 0) at G395H → ch1-short (2.18, 2.05) and (4, 1) at ch3-long → ch4-short (2.08); no S/N or unmeasured-join warning. The G395H → ch1-short ratio runs from 0.68 (the central spaxel) to 2.18. cubemod reads that cube: 20,701 channels after trimming (0.955–28.24 µm rest), 20,243–20,466 per spaxel kept by `mask_spec`; the brightest spaxel is the central one, where `fit_cube` starts.

- **M6 reference run and profile (2026-12-07, my request; `e13be57`, starlight).** The benchmark cube (`tests/M6/benchmark/out/`, made with `stitch_check = False`: the same 3 warnings, every extension equal to the diagnostic cube's), z = 0.0163, `inpars_jwst_nirspec-miri_AGN.ini`, `default_opt.cafe` (MAX_LOOPS 5, FIT_CHK on), no photometry; `cubemod.fit_cube` as shipped: its fitting order and neighbour initialisation, one process (`NPROC` is unused), single-threaded BLAS; 112–129 free parameters at each spaxel's first attempt. Folder `tests/M6/reference_run/`; the profile ran at the same time (load average 0.2 before).
  - **All 25 spaxels converged:** each one's last attempt stopped on `ftol` (on `xtol` in one) and was accepted by `check_fit_pars`; 5 needed 2 attempts. χ²/(N − free) 6.32–20.60 (the central spaxel 7.13), with N 20,243–20,466 channels.
  - **Time:** `fit_cube` 2,121 s (35.3 min). Per spaxel 34–162 s (median 73 s); the central spaxel, fitted first from the inpars, 162 s, the others, started from a neighbour, median 72 s. Outside the fits: 1.7 s per spaxel for the parameter object, the continuum profiles and the initialisation (43 s in all), and 1.6 s of set-up and saving. The fit time follows the number of model evaluations (median 6,352, 2,878–14,057; correlation 0.99), at about 11 ms each.
  - **Dust temperatures out of order in 8 spaxels,** every component with flux: (1, 1), (3, 3), (1, 3) and (3, 1), the four diagonal neighbours of the centre, end with HOT_TMP at its lower bound (200 K) and WRM_TMP above it (220–550 K), COO 61–69 K; the four corners (0, 0), (4, 0), (0, 4) and (4, 4) end with COO_TMP above WRM_TMP (COO 65–76 K, WRM 37–61 K; HOT 524–1521 K).
  - **Profile** (the central spaxel's `fit_cube` alone under cProfile, 171 s; 162 s without it): 98% in lmfit's minimize, which made 11,909 model evaluations for 127 free parameters, nearly all for the finite-difference Jacobian. `get_model_fluxes` takes 83%; within it `grain_totemissivity` 40% (3 calls per model), `drude_prof` 11%, `gauss_prof` 10%, `np.interp` 9%. The SVD in the optimiser takes 11%. The parameter object, the continuum profiles and the table reading take under 3% together.

- **Model cache, steps 0 and 1 (2026-12-07, my approval; step 1 is `bec0508`, run on `92d4b4a` with the change in the working tree; starlight).** Exact equality, no tolerance: every minimize call (number, nfev, χ², stop message), the reported parameters (value, stderr, vary) and every data array of the products (parameter and continuum cubes, line and PAH tables, the `.asdf`'s cafefit tree). Setups: R1 and R2 as in the baseline rerun above; PHOT, GOALS region 1 (M5's MAST extraction, z = 0.0163) with its HST/ALMA photometry with widths (`tests/M5/goals_fits_phot_widths/`), `inpars_jwst_nirspec-miri_AGN+phot.ini`, `photometry_opt.cafe`; the benchmark cube with `cubemod`. Folder `tests/M6/model_cache/`.
  - **Step 0:** two fits of each single setup with `92d4b4a` (a `git archive` copy) are identical. The cube's reference is the reference run above (`e13be57`, the same CAFE code).
  - **Step 1, the dust emissivities cached within a fit:** R1, R2, PHOT and the 25-spaxel cube are identical to the references.
  - **Times:** fit_spec R1 91 s and 107 s → 73 s, R2 50 s and 39 s → 33 s, PHOT 923 s and 874 s → 488 s (it fits four dust components); these fits ran beside eight other jobs on starlight's 8 physical cores (load about 9.5).
  - **Cube, timed in pairs (my request):** `92d4b4a` and `bec0508` fitted the benchmark cube at the same time beside the same eight jobs (load 8.3–9.5): `fit_cube` 4,303 s and 2,652 s, a ratio of 1.62 (per spaxel 1.32–2.32, median 1.68); 19–32 ms and 12–19 ms per model evaluation. Both fits are identical to the reference. The `92d4b4a` run's last 11 spaxels ran after the other had finished, with one job fewer beside them, so the ratio is if anything slightly low.

- **Model cache, step 2 (2026-12-07, my approval with two requirements; run on `90b2254` with the G19 fix and step 2 in the working tree; starlight and the Mac). Not merged:** by my decision after these tests, the code was discarded and `cafe_lib.py` stays at step 1 (`bec0508`). The same identity test as for step 1, plus R2D (R2 with `Draine_Or_OHMc = 'Draine'`) against `bec0508` with the G19 fix. Folder `tests/M6/model_cache/`.
  - **Check without a fit (Mac):** a fixed sequence of model evaluations on R1, R2, R2D, PHOT and R2 with `ExtOrAbs = 'ABS'`: the start, a relative step of 10⁻⁴ in each parameter without an expression, each `_TAU` and `_FLX` set to 0, then two Gaussian opacity features added (none of the shipped setups has one) with each of their parameters and VGRAD stepped; with and without the cache, and `comps=True`. Every array is bit-identical to `bec0508`'s (R2D: `bec0508` with the fix).
  - **Fits:** R1, R2 and PHOT are identical to the references and to step 1, R2D to `bec0508` with the fix, and the 25-spaxel cube to the reference run.
  - **Fixed arguments checked by identity** (added after the fits, my request; the fits were not rerun): the check without a fit is still bit-identical. In it, the fixed arguments were the same objects in all 29,957 calls that found an entry, and 92% of those calls reused it. A unit check of `fit_cached` confirms that it recomputes for a fixed argument that is another object with equal values, and for a changed variable value.
  - **Times:** fit_spec against step 1, R1 72.5 → 39.6 s, R2 32.6 → 20.2 s, PHOT 487.8 → 251.6 s, R2D 27.3 → 20.1 s; these fits ran beside eight other jobs (load about 8.3–10).
  - **Cube, timed in pairs (my request):** `bec0508` and step 2 fitted the benchmark cube at the same time beside the same eight jobs (load 9.2–10.5): `fit_cube` 2,491 s and 1,342 s, a ratio of 1.86 (per spaxel 1.34–2.70, median 1.84); 10.9–17.2 ms and 5.6–9.6 ms per model evaluation (medians 12.6 and 6.6). Over the 13 spaxels `bec0508` fitted while step 2 still ran, the ratio is 1.96. With step 1's 1.62, step 2 is about 3.0× faster than the code before step 1 (a product of two paired ratios).
  - **Dust temperatures:** in order in the four single fits (R1 35.1 < 73.2 < 1064 K, R2 30.5 < 59.4 < 650 K, R2D 37.4 < 60.2 < 562 K, PHOT 59.2 < 140 < 729 K). The cube is identical to the reference run, so the same 8 spaxels are out of order (above).

- **Fitting by levels in parallel (2026-12-07 to 2026-12-08, my requests; `229cbb7`, tested on `8918a60` with the change in the working tree; fits on starlight, checks without a fit on the Mac).** The benchmark cube as in the reference run above, z = 0.0163, `inpars_jwst_nirspec-miri_AGN.ini`, `default_opt.cafe`, no photometry, 127 free parameters at the central spaxel's first attempt, the 'snr' order: levels of 1, 8 and 16 spaxels. Fits compared by exact equality, as for the model cache, with `timing_bec0508` (the same CAFE code, one process). The checks without a fit replace `cafe_grinder` by a stub that returns the starting parameters. Folders `tests/M6/parallel/` and `tests/M6/reference_run/`.
  - **Levels (Mac, no fit):** `fitting_levels` on the benchmark cube's image and on synthetic images with the brightest spaxel off-centre (5 × 5, 4 × 7, and 5 × 5 with only a 3 × 3 block unmasked), with each of the four orders, and on a hand-made sequence with two starting spaxels: every spaxel in exactly one level, level 1 holding exactly the starting spaxels, every other spaxel's parent in an earlier level. All 17 cases pass.
  - **First version, with `NPROC` and `multiprocessing.Pool` (2026-12-07):** without a fit, 1 and 3 processes give identical parameter cubes, also with `init_parcube` read from a file. On starlight, 5 processes and 1, run together beside eight other jobs (load 8.6–9.1): both identical to the reference; `fit_cube` 1,131.7 s and 2,700.7 s.
  - **`ncores`, test 1 (Mac, no fit):** from a script without a `__main__` guard (ncores 1 and 3) and from a notebook (ncores 3; a python3 Jupyter kernel run through `jupyter_client`). With 3, the 25 spaxels ran in 3 other processes with one BLAS thread each (8 in the plain loop), none still running at the end; `__main__` was restored, the script's top level ran once, and the parameter cubes were identical to ncores 1.
  - **`ncores`, test 2 (starlight, from a notebook, ncores 5):** identical to `timing_bec0508`. `fit_cube` 1,096.5 s, beside eight other jobs (the reference, another day: 2,651.8 s); the levels ran 0–198, 198–581 and 582–1,077 s. No BLAS thread variable was set, so threadpoolctl did the limiting. The same 8 spaxels as in the reference run have their dust temperatures out of order (above). This ran with the pool before `ProcessPoolExecutor`, line-buffered output and the stop on errors; those don't change what a process computes, and the fit was not rerun (my request).
  - **Replaced process (the first review):** `multiprocessing.Pool` replaced a killed process, and the replacement imported the calling script until `__main__` stayed replaced for the pool's whole life. `ProcessPoolExecutor` replaces no process.
  - **Messages and stops (Mac, no fit), before and after the change to `ProcessPoolExecutor`, the line-buffered output and the stop on errors:**
    - Messages in a notebook: before, all 25 of the processes' "VGRAD" messages arrived together at 27.1 s, when the processes ended. After, each arrived 0.0–0.2 s after the stub call before it (median 0.1 s), spread over the run.
    - A pool process killed with SIGKILL: before, `fit_cube` had not stopped 90 s later (it waits forever). After, it stops 0.1 s later from a script and 0.4 s later from a notebook, with `BrokenProcessPool`; no process is left and `__main__` is restored.
    - An interrupt, SIGINT to the process group (as Jupyter's interrupt and Ctrl-C) or to the calling process alone: `fit_cube` stops 0.0–0.1 s later, before and after, with no process left. Without terminating the processes, `ProcessPoolExecutor`'s `with` block waits for every submitted task: 30–35 s in a generic check with 8 tasks of 10 s on 2 processes.
    - An error raised in a spaxel's fit, 25 s into the run with 2 processes: `fit_cube` stops 0.1 s after it, with no process left. Reading the results in submission order delays such an error until every spaxel submitted before it has finished (the second review's generic check: 8.1 s against 1.1 s).
    - `ncores = 0`: `ValueError`. Before the second review's fix `__main__` stayed replaced; after it, it is restored.
    - The calling process ended abruptly 25 s into the run (`e8dd25c`): a script killed with SIGKILL, a Jupyter kernel killed alone, and a kernel restarted through `jupyter_client`. Before, the pool processes still ran 10 s later in the first two cases (a restart kills the kernel's whole process group, so none were left). After, none was left 1 s later in all three. Every other check above was rerun after this change, with the same results.
    - Test 1 rerun after every change: passes.

- **Dust temperatures' order, `PAH_TAU` untied (2026-12-08, my requests; `da3bfe9`; fits on starlight with `8bc6aec`, the order checks on the Mac without a fit).** The benchmark cube as in the reference run above (z = 0.0163, `inpars_jwst_nirspec-miri_AGN.ini`, `default_opt.cafe`, no photometry, the 'snr' order; 127 free parameters at the central spaxel's first attempt), compared with `timing_bec0508`, and R2 as in the baseline rerun (NGC3256 nuc1, z = 0.009354, `inpars_jwst_miri_SB.ini`, `default_opt.cafe`, no photometry; 82 free parameters). Each with copies of its inpars file where `PAH_TAU = 0.1, True, 0., 'np.inf'`, with the shipped `PAH_MIX = 1` (mixed) or `PAH_MIX = 0` (screen): 128 and 83 free parameters. The cube fits ran with ncores = 5. Folder `tests/M6/temperature_order/`.
  - **The reference:** 8 spaxels out of order (above): the four corners with COO above WRM, the four diagonal neighbours of the centre with WRM above HOT. Their `WRM_TAU` (= `PAH_TAU`) is 3.95–16.9; in the 17 in order, 0–0.51.
  - **Mixed:** all 25 spaxels in order, `WRM_TAU` 0–0.52.
    - `PAH_TAU` ends at 12–1,819 (median 412), with uncertainties up to 450 times its value; `check_fit_pars` fixed it as unconstrained in 22 of 25.
    - The corners end with the reference's two temperatures, labelled in order, and χ² 0.02–0.10% higher. The diagonal spaxels end with HOT at 750–1,521 K, χ² 5–26% lower.
    - The cube's χ² is 2.6% lower (12 spaxels lower, 13 higher; the largest rise +10.4%, at (0, 3)); 176,863 model evaluations against 184,195.
  - **Screen:** all 25 spaxels in order.
    - `PAH_TAU` ends at 0–4.2 (median 2.3), free in 23. `check_fit_pars` fixed it at (2, 2), 0.56 ± 1.2 (unconstrained), and at (4, 2), 0 (its lower bound).
    - The cube's χ² is 6,586,082: 3.9% below the reference and 1.4% below the mixed fit (12 spaxels lower and 13 higher than each). The diagonal spaxels are 14–25% below the reference. The largest rises from the reference, (0, 2) +4.4% and (1, 0) +4.1%, are about as large with the mixed geometry.
    - 174,989 model evaluations. HOT ends at or near its 200 K floor in (2, 4) (200.0 K) and (1, 4) (250 K), both in order.
  - **R2:** in order in all three fits (COO 30.5 K, WRM 59.3–59.4 K, HOT 649.5 K). Untied, `PAH_TAU` ends at 0, fixed at its lower bound, with either geometry: χ² 285,780.5 (mixed) and 285,781.1 (screen), against 288,050.8 (−0.79%); 4,502 and 6,181 model evaluations, against 2,145.
  - **Relabelling (Mac, no fit, with the change):**
    - Spaxels (2, 2) and (0, 0) of the screen run, rebuilt from its parameter cube (their χ² equal to the run's), with COO and WRM swapped by hand, each `_FLX` set from the ratio of the component spectra: the same model within 4.4 × 10⁻¹⁶.
    - `cafe_grinder` on them, with lmfit's minimize returning its start and `check_fit_pars` accepting it, returns COO as the colder component with the original parameters (`_FLX` within 6 × 10⁻¹⁶), model (within 4.4 × 10⁻¹⁶) and χ² (identical), and prints the relabelling warning naming the spaxel.
    - `check_dust_order` leaves a fit unchanged and silent when it is in order, when WRM is switched off, and when WRM is above HOT with HOT switched off.
    - It leaves a fit with COO above WRM unchanged, with a warning that gives the reason, in six cases: `PAH_TAU` tied to `WRM_TAU`; COO heated by the AGN; inpars that fix `COO_TMP` and leave `WRM_TMP` free, or fix `COO_MIX` and `WRM_MIX` at different values, or fix `COO_FLX` (conditions added after the reviews); an `_FLX`'s upper bound below its converted value.
    - WRM above HOT gives the WRM and HOT warning, with the fit unchanged. When the relabelling moves WRM above HOT, that warning follows the relabelling one. COO above HOT, with WRM switched off, gives the COO and HOT warning.
    - `fit_spec` on the spectrum `read_spec` reads from the cube's spaxel (x, y) = (0, 1), starting with COO warmer than WRM, names `spaxel [0 1]` in its warning; a warning for a spectrum from no spaxel names its file.
    - All 29 checks pass. A cube run with lmfit's minimize returning its start and `check_fit_pars` accepting it (ncores 2) runs `cafe_grinder` and the order check in the pool's processes.
    - The 9 loadable shipped inpars files build their parameters with `PAH_TAU` free at 0.1 and `PAH_MIX` fixed at 0, and a finite starting model; a dry cube run (ncores 2) goes through `fit_spaxel`'s new call.
- **Function arguments, CLAUDE.md §13 (2026-12-08, my request; on `10c7ac8` with the change in the working tree; the Mac and starlight).** The 7 places: `init_feats`' PAH names, `make_map`'s Wave parameter name and `synphot`'s filter file in CAFE; `read_inipars`, `readStitchParams` and the two strings `writeResultsFile` writes in `userAPI.py`. The tests ran with 17 more changes, to printed and raised messages, which §13's final text leaves free; they were restored to their lines at `10c7ac8` before the commit. A review put each new variable back into its call and found the syntax trees of `10c7ac8`; `userAPI.py` keeps its Windows line endings. Folder `tests/M6/arguments_rule/`.
  - **CRETA (Mac):** region 1's single extraction (r = 0.25″, point source, per-instrument centring at 5.12 µm, stitching reference ch1-short) and the benchmark's grid extraction, from the MAST cubes, with `10c7ac8` and with the change. The grid's 19 files are identical. The single extraction's 20 files are identical, except for the `.csv` header line that names the PSF folder, which holds each run's own code path.
  - **CAFE (starlight, beside eight other jobs):** R2 with the shipped SB file (83 free parameters) is identical to `screen_R2`, and the benchmark cube with the shipped AGN file (ncores 5; 128 free parameters at the central spaxel's first attempt) is identical to `screen_n5`: every minimize call, the reported parameters and every product array. The screen runs used `8bc6aec` with copies of the inpars files that the shipped ones now equal, so this also shows that `da3bfe9`'s order check changes nothing in fits that end in order (all 25 spaxels and R2). `fit_cube` 999.6 s against 1,002.0 s.
- **Fitting order by brightness (2026-12-09, my request; on `f04240b` with the change in the working tree; the Mac, no fit).** On the benchmark cube's image, as `fit_cube` computes it, and on a synthetic 5 × 5 image with only its 3 × 3 block of rows and columns 0–2 unmasked, each mode's fitting order and parents are identical to those of `f04240b` (`'snr'` against `'brightness'`, and the three patterns). `'snr'` now stops `get_fit_sequence` and `fit_cube` with "Unknown sorting_seq 'snr'; use 'brightness', 'squared_spiral', 'distance' or 'round_spiral'", and `fit_cube`'s default pattern is `'brightness'`. A review found the syntax trees of `f04240b` once the old names are put back, apart from the three changed messages. Folder `tests/M6/fit_order_names/`.

#### Commands

**M6 tests** (work folder; the commands on starlight run from `~/cafe_work/`, those on the Mac from `/Users/tanio/pywork/cafe_work/`)
```
cd tests/M6/baseline_rerun && mkdir -p checkout_5ef8463 && (cd /Users/tanio/Sync/pywork/CAFE && git archive 5ef8463 CAFE) | tar -x -C checkout_5ef8463   # Mac: the M4 baseline's code
cd ~/cafe_work/tests/M6/baseline_rerun && nohup setsid ./run_all.sh cca7ca1 > /dev/null 2>&1 < /dev/null &   # starlight: R1 and R2 with the current code and with 5ef8463, all at once (run_fit.sh <label> <checkout> <commit> <setup>)
cd tests/M6/baseline_rerun && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python summary.py > logs/summary.txt   # Mac: the four fits next to the M4 baseline
cd tests/M6/baseline_rerun && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python chi2_split.py > logs/chi2_split_R1.txt   # Mac: R1's chi^2 change near the lines left out only now and per MIRI sub-band
cd tests/M6/baseline_rerun && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python check_left_out.py /Users/tanio/Sync/pywork/CAFE   # Mac, no fit: each R1 line's estimate over its noise, and [Mg VII]'s windows (logs/check_left_out_R1.txt)
cd tests/M6/window_fix && mkdir -p checkout_fa64233 && (cd /Users/tanio/Sync/pywork/CAFE && git archive fa64233 CAFE) | tar -x -C checkout_fa64233   # Mac: the code before the window change
cd ~/cafe_work/tests/M6/window_fix && nohup setsid ./run_test.sh new $HOME/Sync/pywork/CAFE > /dev/null 2>&1 < /dev/null &   # starlight: the window test with the change (and ./run_test.sh old $PWD/checkout_fa64233 without it); logs/<label>.txt
cd ~/cafe_work/tests/M6/baseline_rerun && nohup setsid ./run_fit.sh window2 $HOME/Sync/pywork/CAFE fa64233+window2fwhm R1 > /dev/null 2>&1 < /dev/null &   # starlight: R1 with the change
cd tests/M6/baseline_rerun && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python window2_R1.py > logs/window2_R1_summary.txt   # Mac: R1 with the change next to the two R1 fits above
cd tests/M6/baseline_rerun && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python check_windows_R1.py /Users/tanio/Sync/pywork/CAFE > logs/check_windows_R1.txt   # Mac, no fit: the windows of [Mg VII] 5.503 and 9.009 um and [Fe II] 25.988 um under both rules
cd tests/M6/baseline_rerun && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python window_options_R1.py /Users/tanio/Sync/pywork/CAFE > logs/window_options_R1.txt   # Mac, no fit: the lines kept under three window rules (output filtered of CAFE's messages)
cd ~/cafe_work/tests/M6/window_fix && nohup setsid ./run_test.sh w2.0 $HOME/Sync/pywork/CAFE 2.0 > /dev/null 2>&1 < /dev/null &   # starlight: the window test with [O IV] at 2.0 x the instrumental FWHM (and w1.5 ... 1.5); logs/<label>.txt
cd tests/M6/window_fix && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python unmeasured_check.py /Users/tanio/Sync/pywork/CAFE > logs/unmeasured_check.txt   # Mac, no fit: a line with no usable side, and a side of 1 channel
cd ~/cafe_work/tests/M6/baseline_rerun && nohup setsid ./run_fit.sh stopnext $HOME/Sync/pywork/CAFE fa64233+stopnext R1 > /dev/null 2>&1 < /dev/null &   # starlight: R1 with the rule
cd tests/M6/baseline_rerun && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python window2_R1.py > logs/window2_R1_summary.txt   # Mac: the four R1 fits side by side (rerun after the rule's fit)
cd tests/M6/baseline_rerun && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python check_rule_R1.py /Users/tanio/Sync/pywork/CAFE > logs/check_rule_R1.txt   # Mac, no fit: every R1 line's noise against the rule, and the three lines' estimates (output filtered of CAFE's messages)
cd tests/M6/grid_options && mkdir -p checkout_2aa0ddb && (cd /Users/tanio/Sync/pywork/CAFE && git archive 2aa0ddb CRETA) | tar -x -C checkout_2aa0ddb   # Mac: the code before the grid options
cd tests/M6/grid_options && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=$PWD/checkout_2aa0ddb ~/miniforge3/envs/cafe-dev/bin/python -W ignore test_grid_options.py $PWD/checkout_2aa0ddb old > ../grid_options_old.txt   # Mac: the failing case and the regression references
cd tests/M6/grid_options && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore test_grid_options.py /Users/tanio/Sync/pywork/CAFE new > ../grid_options_new.txt   # Mac: the grid checks
cd tests/M6/grid_options/single_regression/<centring|stitch_check> && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore <test_centring_per_instrument.py|test_stitch_check.py> <checkout> after   # Mac: M5's single-extraction tests on copies (centring_old/ with checkout_2aa0ddb)
cd /Users/tanio/pywork/cafe_work && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore tests/M6/benchmark/make_cube.py /Users/tanio/Sync/pywork/CAFE <NGC7469_nucleus_grid_params.txt out/ | NGC7469_nucleus_grid_params_nocheck.txt diagnostic_nocheck/>   # Mac: the benchmark cube (output folder made first)
cd tests/M6/benchmark && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python stitch_ratios.py diagnostic_nocheck > logs/stitch_ratios_diagnostic_nocheck.txt   # Mac: every join's ratio per spaxel
cd tests/M6/benchmark && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore read_check.py /Users/tanio/Sync/pywork/CAFE diagnostic_nocheck > logs/read_check_diagnostic_nocheck.txt   # Mac, no fit: cubemod reads the cube
cd ~/cafe_work/tests/M6/reference_run && nohup setsid ./run.sh reference e13be57 > /dev/null 2>&1 < /dev/null &   # starlight: the reference run (and ./run.sh profile e13be57, the central spaxel under cProfile); m6_cube_fit.py <checkout> <commit> <mode>
cd tests/M6/reference_run && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python summarise.py reference > logs/summary_reference.txt   # Mac: per spaxel and in total
cd tests/M6/reference_run && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python profile_shares.py > logs/profile_shares.txt   # Mac: the profile's shares
cd tests/M6/model_cache && mkdir -p checkout_92d4b4a && (cd /Users/tanio/Sync/pywork/CAFE && git archive 92d4b4a CAFE) | tar -x -C checkout_92d4b4a   # Mac: the reference code
cd ~/cafe_work/tests/M6/model_cache && nohup setsid ./run.sh ref1 $PWD/checkout_92d4b4a 92d4b4a R1 > /dev/null 2>&1 < /dev/null &   # starlight: one fit (labels ref1, ref2 with the reference code; step1 with $HOME/Sync/pywork/CAFE; setups R1, R2, PHOT)
cd ~/cafe_work/tests/M6/reference_run && nohup setsid ./run.sh step1 92d4b4a+step1 > /dev/null 2>&1 < /dev/null &   # starlight: the benchmark cube with step 1
cd ~/cafe_work/tests/M6/reference_run && nohup setsid ./run_checkout.sh timing_92d4b4a $HOME/cafe_work/tests/M6/model_cache/checkout_92d4b4a 92d4b4a > /dev/null 2>&1 < /dev/null &   # starlight: the paired timing, started together with ./run_checkout.sh timing_bec0508 $HOME/Sync/pywork/CAFE bec0508
cd tests/M6/model_cache && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python compare.py <folder A> <folder B>   # Mac: exact equality of two runs (single fits or cubes)
cd tests/M6/draine_fix && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore load_check.py <checkout>   # Mac, no fit: R2's starting model with Draine_Or_OHMc = 'Draine' (G19's failing case and check)
cd ~/cafe_work/tests/M6/model_cache && nohup setsid ./run.sh fix1 $HOME/Sync/pywork/CAFE bec0508+draine_fix R2D > /dev/null 2>&1 < /dev/null &   # starlight: R2 with Draine, with the G19 fix
cd tests/M6/model_cache/sequence && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore ../step2_sequence.py <checkout> <R1|R2|R2D|R2A|PHOT> <label>_<setup>.npz   # Mac, no fit: the model evaluation sequence (checkouts: checkout_bec0508, checkout_bec0508_fix, the repository)
cd tests/M6/model_cache/sequence && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python ../compare_sequence.py <reference .npz> <new .npz>   # Mac: exact equality of two sequences, and the new one's cached against uncached evaluations
cd tests/M6/model_cache && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python fit_cached_check.py   # Mac, no fit: fit_cached's reuse and recompute rules
cd ~/cafe_work/tests/M6/model_cache && nohup setsid ./run.sh step2 $PWD/checkout_step2 90b2254+fix+step2 R1 > /dev/null 2>&1 < /dev/null &   # starlight: one fit with step 2 (frozen copy of the Mac's working tree; setups R1, R2, PHOT, R2D)
cd ~/cafe_work/tests/M6/reference_run && (nohup setsid ./run_checkout.sh timing2_bec0508 $HOME/cafe_work/tests/M6/model_cache/checkout_bec0508 bec0508 > /dev/null 2>&1 < /dev/null &); (nohup setsid ./run_checkout.sh timing2_step2 $HOME/cafe_work/tests/M6/model_cache/checkout_step2 90b2254+fix+step2 > /dev/null 2>&1 < /dev/null &)   # starlight: the paired cube timing of step 2
cd tests/M6/parallel && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python check_levels.py /Users/tanio/Sync/pywork/CAFE > check_levels.txt   # Mac, no fit: the levels of every order
cd ~/cafe_work/tests/M6/reference_run && (nohup setsid ./run_checkout.sh parallel_n5 <checkout> 8918a60+levels 5 > /dev/null 2>&1 < /dev/null &); (nohup setsid ./run_checkout.sh parallel_n1 <checkout> 8918a60+levels > /dev/null 2>&1 < /dev/null &)   # starlight: the first version with NPROC 5 and 1
cd ~/cafe_work/tests/M6/reference_run && (nohup setsid bash -c "date > logs/ncores_n5.start; env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg PYTHONPATH=$HOME/Sync/pywork/CAFE:$HOME/cafe_work/tests/M6/hooks CAFE_TEST_HOOK=cube_fit_recording ~/miniconda3/envs/cafe-dev/bin/python ../parallel/run_notebook.py ncores_cube_fit.ipynb ncores_n5 > logs/ncores_n5.txt 2>&1; echo \$? > logs/ncores_n5.done" > /dev/null 2>&1 &)   # starlight: test 2, the notebook with ncores 5
cd tests/M6/parallel && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE:$PWD/../hooks CAFE_TEST_HOOK=dry_stub ~/miniforge3/envs/cafe-dev/bin/python ncores_script.py   # Mac, no fit: test 1 from a script (and run_notebook.py ncores_notebook.ipynb . from a notebook)
cd tests/M6/parallel && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE:$PWD/../hooks CAFE_TEST_HOOK=dry_stub ~/miniforge3/envs/cafe-dev/bin/python stop_check.py <kill|interrupt_group|interrupt_main|error> 2 <folder> [<seconds>]   # Mac, no fit: how fit_cube stops (and ncores_zero_check.py <folder>)
cd tests/M6/parallel && ./run_before.sh; ./run_after.sh   # Mac, no fit: every check of the messages and stops, before and after the change (logs before_* and after_*)
cd tests/M6/parallel && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE:$PWD/../hooks CAFE_TEST_HOOK=dry_stub ~/miniforge3/envs/cafe-dev/bin/python caller_kill_check.py <script|notebook_kill|notebook_restart> <folder>   # Mac, no fit: the pool processes after the calling process ends abruptly
~/miniforge3/envs/cafe-dev/bin/python tests/M6/parallel/executor_interrupt_demo.py <with_block|terminate> <interrupt_group|interrupt_main>   # Mac: ProcessPoolExecutor's stop after an interrupt (no CAFE)
cd ~/cafe_work/tests/M6/reference_run && (nohup setsid ./run_checkout.sh <untied_n5|screen_n5> $HOME/Sync/pywork/CAFE 8bc6aec 5 $HOME/cafe_work/tests/M6/temperature_order/inpars_jwst_nirspec-miri_AGN_<untied|screen>.ini > /dev/null 2>&1 < /dev/null &)   # starlight: the benchmark cube with PAH_TAU untied, mixed or screen
cd ~/cafe_work/tests/M6/baseline_rerun && (nohup setsid ./run_fit.sh <shipped|untied|screen> $HOME/Sync/pywork/CAFE 8bc6aec R2 [$HOME/cafe_work/tests/M6/temperature_order/inpars_jwst_miri_SB_<untied|screen>.ini] > /dev/null 2>&1 < /dev/null &)   # starlight: R2 with the shipped SB file and its two untied copies
cd tests/M6/temperature_order && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python compare_untied.py > compare_untied.txt   # Mac: the mixed run against the reference (and compare_screen.py > compare_screen.txt, the screen run against both)
cd tests/M6/temperature_order && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore relabel_check.py /Users/tanio/Sync/pywork/CAFE > relabel_check.txt   # Mac, no fit: the order checks and the relabelling (and load_check.py, the shipped inpars files)
cd tests/M6/temperature_order && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE:$PWD/../hooks CAFE_TEST_HOOK=nofit_stub ~/miniforge3/envs/cafe-dev/bin/python -W ignore nofit_cube.py /Users/tanio/Sync/pywork/CAFE 2 nofit_ncores2 > nofit_ncores2.log   # Mac, no fit: cafe_grinder and the order check in the pool's processes
cd tests/M6/arguments_rule && ./run_extractions.sh <before|after> <checkout_10c7ac8 or the repository>   # Mac: region 1's single and the benchmark's grid extraction (then compare_extractions.py <single|grid>_before <single|grid>_after)
cd ~/cafe_work/tests/M6/reference_run && (nohup setsid ./run_checkout.sh args_n5 $HOME/Sync/pywork/CAFE 10c7ac8+section13 5 > /dev/null 2>&1 < /dev/null &)   # starlight: the benchmark cube with the change (and ../baseline_rerun/run_fit.sh args ... R2)
cd tests/M6/model_cache && env PYTHONDONTWRITEBYTECODE=1 ~/miniforge3/envs/cafe-dev/bin/python compare.py ../reference_run/screen_n5 ../reference_run/args_n5   # Mac: exact equality (and ../baseline_rerun/out/screen_R2 ../baseline_rerun/out/args_R2)
cd tests/M6/fit_order_names && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore check_brightness.py /Users/tanio/Sync/pywork/CAFE > check_brightness.txt   # Mac, no fit: each mode's order and parents against f04240b's get_fit_sequence (copied as get_fit_sequence_f04240b.py), and 'snr'
```

### M7 part 1 — The user-facing clean-up

- **`fit_cube`'s `fit_pattern` removed (2026-12-09, `5413542`).** Mac, no fit: `fit_cube`'s parameters no longer include `fit_pattern`, and its code never names it, so the function runs as before; a call with `fit_pattern=` stops with a `TypeError`.
- **`Spectrum` in place of `Spectrum1D` (#16; 2026-12-09, `21359d6`), run on `5d74574` with the change in the working tree.** Mac, no fit; the code before the change is a `git archive` copy of `5d74574`. Work folder `tests/M7/spectrum_class/`.
  - **CRETA:** GOALS region 1's single extraction and the M6 benchmark's grid extraction, from the MAST cubes. The grid's 19 files are identical before and after; the single extraction's 20 files too, except one line of the `.csv` header, the PSF folder's path, which names the checkout.
  - **CAFE** (`spectrum_check.py`, with the no-fit hook and `PYTHONHASHSEED=0`): every function that builds a spectrum runs once: `read_spec` of region 1's CRETA table (`customFITSReader`) and of the same spectrum as plain text, `plot_spec_ini`, `fit_spec` (its products, `make_profcube` included), `plot_spec_fit` and `plot_spec`; on the benchmark cube, `plot_cube_ini`, `fit_cube` with one process, `plot_cube_fit` and `plot_spec` at the central spaxel. All 20 outputs are identical before and after; warnings naming `Spectrum1D`: 36 before, 0 after.
  - Not run: CRETA's standalone `write_single_fitscube.py` and `write_grid_fitscube.py`, which `creta.py` imports but never calls; on today's extraction tables they stop with `KeyError: 'Flux_ap'`, before and after alike.
  - Found on the way: `plot_cube_fit(..., savefig=...)` stops with an `AttributeError` (G21, Bugs).
- **`Orion_H2O` removed (2026-12-09, `1d140a5`), run on `0f135d2` with the change in the working tree.** Mac, no fit; work folder `tests/M7/orion_switch/` (`kice3_check.py`). For each of the three shipped opt files, the continuum profiles and the starting model of the M6 benchmark cube's central spaxel with `inpars_jwst_nirspec-miri_AGN.ini` (`ICE3_TAU` free): 39 arrays, `kIce3` among them. The code after the change gives every array exactly equal to the code before, with the new opt files and with the old ones, which still set `Orion_H2O = False`. `kIce3` peaks at 3.929 at 2.986 µm in every run.
- **[S IX], [S VIII] and [Si X] in the atomic tables (2026-12-09, `1d712d6`), run on `b9c22b2` with the change in the working tree.** Mac, no fit; work folder `tests/M7/coronal_lines/`.
  - **NIST Atomic Spectra Database** (ver. 5.12): ionisation energies of S VII 280.954, S VIII 328.794 and Si IX 351.28 eV; vacuum Ritz wavelengths of [S VIII] 0.9916, [S IX] 1.2523 and [Si X] 1.43049 µm, from levels of 10085, 7985 and 6990.6 cm⁻¹ given without uncertainty.
  - **The shipped files** (`lines_check.py`): every loadable shipped inpars file on the M6 benchmark cube's central spaxel, parameter by parameter against the tables before the change. The three MIRI files and `nirspec-miri_SB(+phot)` are identical. `nirspec-miri_AGN(+phot)` and `_SB_and_AGN(+phot)` gain [S VIII] and [S IX] (Peak, Wave and Gamma), whose estimates are 5.4 and 6.3 × their noise (`estimate_check.py`); nothing is removed, and the other parameters differ by round-off only (≤ 2.5 × 10⁻¹⁴, relative). [Si X] has no channels in this cube (NIRSpec's detector gap, 1.4189–1.4374 µm rest), so it is left out. No table repeats a line name.
  - **[Si VI] at NIST's 1.9646 µm** (an intermediate step, not committed): [Si VI] left the four files' parameter objects in that spaxel (at 1.9634 µm its estimated peak is 0.0036 Jy). A Gaussian fit to the spaxel (`centroid_check.py`) puts [Si VI] at 1.96265 and [Si VII] at 2.48276 µm: −115 and −70 km/s from the tables' (MPE's) wavelengths, −298 and +213 km/s from NIST's. [Si VI] went back to 1.9634 µm (my decision).
- **Wavelengths of the four prominent tables against their references (2026-12-09).** Mac, work folder `tests/M7/line_wavelengths/` (the downloads are in the work folder's `TEST_LOG.md`). Offsets are (table / reference − 1) c.
  - **NIST, vacuum** (`nist_query.py`, `compile_report.py`; for H I, NIST's whole-multiplet Ritz values): every hydrogen line is within 0.7 km/s except Pf α (−82.0) and Hu α (−94.7); [S III] 0.9071, 0.9533 and 18.71, He I 2.0587, He II 1.0126, O I 1.1290, the [Fe II] lines, [Ar II], [Ar III], [S IV], [Ne II], [Ne III] and both [Ne V] lines are within 1.7 km/s, and He I 1.0833 is −8.5 km/s from its strongest component.
  - **MPE ISO fine-structure list**, the atomic tables' source (vacuum, measured, with uncertainties): every line it lists equals its value within 1.5 km/s. NIST's values, derived from levels, differ from the tables by: [Si VI] −183, [Si VII] +283, [Mg VIII] −5, [Si IX] +488, [Mg IV] −88, [Ar VI] +21, [Mg VII] −44, [Mg V] +88, [Ne VI] +8, [Fe VII] +15 and [O IV] −263 km/s.
  - **H₂** (`h2_check.py`): the table's values are Gemini's near-IR list (Black & van Dishoeck 1987), within ±12 km/s of its frequencies (λ = 10⁴/ν). Against the MPE ISO list by the same authors: 0-0 S(0) +23.1, S(1) +2.8, S(2) +9.5, S(3) −0.6, S(4) +28.0, S(5) −18.2, S(6) +11.3, S(7) +17.4 and 1-0 O(3) −1.1 km/s.
- **`read_inst`'s case-insensitive matching (2026-12-09, `8903181`), run on `1af4edd` with the change in the working tree.** Mac, no fit; work folder `tests/M7/read_inst/` (`read_inst_check.py`): `read_inst`'s table (each band's wavelength range and resolving-power slope and bias) for the `RESOLUTIONS` of the nine shipped inpars files, and for three names in mixed case.
  - **Before:** `JWST_NIRSpec_G395H`, `jwst_miri_ch1s` and `NIRSpec_G140H` stop with "One or more resolving-power files not in directory".
  - **After:** they give exactly the table of `G395H`, `MIRI_CH1S` and `G140H`; the nine shipped files' tables are identical to before.
- **`setup.py`'s dependencies and version (2026-12-09, `2c491e1`), run on `debf85a` with the change in the working tree.** Mac, no fit; work folder `tests/M7/setup_py/`.
  - **The imports:** the CAFE and CRETA modules import 11 packages besides the standard library: numpy, scipy, astropy, lmfit, matplotlib, pandas, photutils, specutils, asdf, scikit-learn and threadpoolctl.
  - **The minimums** (release notes and PyPI's metadata, `downloads/`): numpy 2.0.0 (`np.trapezoid`); specutils 2.0.0 (`Spectrum`); photutils 3.1.0, the first with exact overlaps for rectangles (before, a 32× subpixel approximation) and errors weighted by the squared overlap, as 3.1.1, whose notes change neither; scipy 1.13.0 (its notes: support for NumPy 2.0.0); astropy 6.1.0 (the first compiled against NumPy 2.0; 6.0.1 pinned numpy < 2); matplotlib 3.8.4 (the first without numpy < 2); pandas 2.2.2 (its notes: compatible with numpy 2.0); scikit-learn 1.4.2 (its notes: support for numpy 2; 1.4.1 pinned numpy < 2); lmfit 1.3.0 (its notes: compatibility with numpy 2.0; 1.3.2 fixed `Parameters.dumps` under NumPy 2, which CAFE does not call); asdf 3.2.0 (it fixed saving masked arrays with NumPy 2); threadpoolctl 3.0.0, unchanged, since it does not depend on numpy. photutils 3.1.0 itself requires Python ≥ 3.12, astropy ≥ 7.0, numpy ≥ 2.0 and scipy ≥ 1.15, and specutils 2.0.0 asdf ≥ 3.3.0.
  - **The install:** a clean clone of the repository with the new `setup.py`, installed with `pip install ./clone` into a new venv from Python 3.12 with nothing else in it, as pip installs from GitHub. pip resolved every dependency from PyPI (numpy 2.5.5, scipy 1.18.1, astropy 8.0.3, photutils 3.1.1, specutils 2.5.0, pandas 3.1.2, scikit-learn 1.9.1, lmfit 1.3.4, asdf 6.0.0, threadpoolctl 3.8.0), and `pip check` finds no broken requirements. The installed files are those `MANIFEST.in` lists; CRETA's example parameter files, README and notebook, and the example outputs in `CAFE/output/`, are not shipped, as before.
  - **Loading as the tutorial does** (`install_check.py`, `cafe_dir = site.getsitepackages()[0] + '/CAFE/'`): every CAFE and CRETA module imports; all nine shipped inpars files build parameter objects and starting models for the M6 benchmark cube's central spaxel bit-identical to the repository's in `cafe-dev`; the tutorial's `read_spec` and `plot_spec_ini` on its spectrum give a byte-identical figure.

#### Commands

**M7 part 1 tests** (work folder; `cafe-dev` on the Mac)

```
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore -c "import inspect; from CAFE.cafe import cubemod; f = cubemod.fit_cube; print(list(inspect.signature(f).parameters), 'fit_pattern' in f.__code__.co_names + f.__code__.co_varnames)"   # Mac, no fit: fit_cube's parameters, and whether its code names fit_pattern
cd tests/M6/arguments_rule && ./run_extractions.sh <before_spectrum|after_spectrum> <checkout>   # Mac: region 1's single and the benchmark's grid extraction (checkouts: tests/M7/spectrum_class/checkout_5d74574, the repository); then compare_extractions.py <single|grid>_before_spectrum <single|grid>_after_spectrum
cd tests/M7/spectrum_class && env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout>:$PWD/../../M6/hooks CAFE_TEST_HOOK=nofit_stub ~/miniforge3/envs/cafe-dev/bin/python spectrum_check.py <checkout> out_<before|after> ../../M6/arguments_rule/single_before_spectrum/region01_SingleExt_r0.25as.fits > logs/<before|after>.txt   # Mac, no fit: every CAFE function that builds a spectrum; then ../../M6/arguments_rule/compare_extractions.py out_before out_after
cd tests/M7/plot_cube_fit && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore savefig_check.py /Users/tanio/Sync/pywork/CAFE <before|after> > <before|after>.txt   # Mac, no fit: G21's failing case and test
cd tests/M7/orion_switch && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore kice3_check.py /Users/tanio/Sync/pywork/CAFE <opt folder: the repository's CAFE/opt_parfiles, or opt_with_switch, a copy of the old ones> <before|after|after_old_opt>.npz   # Mac, no fit: the profiles and starting models with each opt file; the .npz files compared with np.array_equal
cd tests/M7/coronal_lines && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore lines_check.py /Users/tanio/Sync/pywork/CAFE <before|after>.json [before.json]   # Mac, no fit: the shipped files' parameter objects and the atomic tables' rows (and estimate_check.py <checkout>, the new lines' estimates over noise; centroid_check.py <checkout> <guess um> <half width um> <reference um> ..., a line's centre in the spaxel)
cd tests/M7/line_wavelengths && ~/miniforge3/envs/cafe-dev/bin/python -I nist_query.py /Users/tanio/Sync/pywork/CAFE/CAFE/tables > nist_candidates.txt   # Mac: NIST's lines near each atomic and H I line of the prominent tables (then compile_report.py, the offsets from NIST and MPE; h2_check.py <tables folder>, the H2 lines)
cd tests/M7/read_inst && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore read_inst_check.py /Users/tanio/Sync/pywork/CAFE <before|after>.json   # Mac, no fit: read_inst's tables for the shipped inpars and for names in mixed case; the two .json files compared
cd tests/M7/setup_py && git clone -q /Users/tanio/Sync/pywork/CAFE clone && cp /Users/tanio/Sync/pywork/CAFE/setup.py clone/ && ~/miniforge3/envs/cafe-dev/bin/python3.12 -m venv venv && venv/bin/pip install ./clone && venv/bin/pip check   # Mac: the install, as from GitHub, into a fresh venv
cd tests/M7/setup_py && env PYTHONDONTWRITEBYTECODE=1 venv/bin/python -W ignore install_check.py site installed.json   # Mac, no fit: from the installed package (and with cafe-dev, PYTHONPATH=<repository>: install_check.py <repository>/CAFE repository.json); the two .json files and figures compared
```

### The Onion option (separate item, from 2026-12-09)

- **`Onion = True` with the shipped settings (2026-12-09, my request), run on `7009922`.** starlight (CLAUDE.md §12; `CAFE/` and `CRETA/` checksums identical to the Mac's). R2 (NGC3256 nuc1, my 0.15″ MIRI extraction, z = 0.009354, `inpars_jwst_miri_SB.ini`) and the M6 benchmark cube (NGC 7469, 5×5 spaxels of 0.3″, z = 0.0163, `inpars_jwst_nirspec-miri_AGN.ini`, `ncores = 5`), with `default_opt.cafe` and `Onion = True` (work-folder copy `tests/M7/onion/default_opt_onion.cafe`), no photometry. References: `screen_R2` and `screen_n5` (M6), the shipped settings with `Onion = False`. With the shipped starts of 0.1, both ratios start at 1, their lower bound.
  - **R2:** the first attempt converges (5,382 evaluations, 43 s); `check_fit_pars` then stops the fit with G22's `RuntimeError` (`HOT_WRM` at 1), after 52 s. `screen_R2`: χ² 285,781, fit 47 s.
  - **Cube:** the first spaxel, (2, 2): attempt 1 reaches the evaluation limit (62,600 evaluations, 12.7 min), attempt 2 converges (15,463 evaluations, 223 s), and `check_fit_pars` stops it with G23's `KeyError`; `fit_cube` stops after 16 min 40 s, with no parameter cube. `screen_n5`: 25 spaxels, `fit_cube` 1,002 s, 252 s for that spaxel.
  - No fit finishes: no χ², no dust-order check, no optical depths to compare.
  - In the references the optical depths run the other way: R2's COO_TAU 1.54, WRM_TAU 0.56, HOT_TAU 0; COO_TAU > WRM_TAU in all 25 spaxels of `screen_n5`, and HOT_TAU ≥ WRM_TAU ≥ COO_TAU in none.
- **Rerun with G22 and G23 fixed (2026-12-09 to 2026-12-10), on `7eb74e9` with the fix in the working tree (`2104bd8`'s content).** The same setup and references; `CAFE/` and `CRETA/` checksums identical to the Mac's. Both ratios start at 5.
  - **R2:** the first attempt converges (5,552 evaluations, 44 s) with both ratios at 1, which are fixed there with the warnings; the second converges (390 evaluations, 3 s) and is accepted. `COO_TAU` = `WRM_TAU` = `HOT_TAU` = 0.634. Temperatures 26.7 < 58.5 < 650 K: no dust-order warning. χ² 296,806 against `screen_R2`'s 285,781 (+3.9%; `tests/M7/onion/r2_chi2.py`). Fit 47 s (47 s). The run then stops in `save_products` with G24, after writing the parcube.
  - **Cube:** all 25 spaxels converge (24 on `ftol`, 1 on `xtol`) and are accepted. `HOT_TAU` ≥ `WRM_TAU` ≥ `COO_TAU` in all 25. `WRM_COO` ends at 1 in all 25 spaxels and `HOT_WRM` in 3 (28 warnings); `HOT_WRM` ends within 0.0005 of 1 in 2 more. One dust-order warning: spaxel (x = 0, y = 2), WRM_TMP 347.2 K above HOT_TMP 200.0 K (COO_TMP 55.5 K), fit kept. No fit ends with COO warmer than WRM, so the relabelling is not reached and the tie is not tested. χ² 7,533,102 against `screen_n5`'s 6,586,082 (+14.4%; `screen_n5` predates [S VIII] and [S IX] in the AGN table, which can only lower χ²). `fit_cube` 25.5 min against 16.7 min. The run then stops at the init file with G24, after writing the parcube.
  - Dust temperatures out of order (CLAUDE.md §10): the cube's spaxel (0, 2) only.
- **Products with G24 fixed (2026-12-10), on `e400a25` with G24's, G25's and G26's fixes in the working tree.** starlight; `CAFE/` and `CRETA/` checksums identical to the Mac's (two later lines of the fixes, a comment and a whitespace-only line, are not in the tested copy). The same setup, run with `tests/M7/onion/onion_products.py`: `fit_spec` and `plot_spec_fit` for R2, `fit_cube` (`ncores = 5`) and `plot_cube_fit` for each spaxel for the cube, single-threaded BLAS in the calling process as in M6.
  - **R2:** the parcube, continuum cube, init file, asdf file, figure, PAH and line tables, and `plot_spec_fit`'s figure are written. The fit is identical to the rerun's (5,552 and 390 evaluations; every parcube value equal).
  - **Cube:** the parcube, the init file and `plot_cube_fit`'s figure for each of the 25 spaxels are written. The fits are identical to the rerun's (every parcube value equal; the same 28 nested-order warnings and the same dust-order warning).
  - The tested copy had a first form of G25's reference rule, which differed from the final one only when a spectrum ends within 0.05 µm of a reference wavelength; R2 and the benchmark cube's spaxels get the same starting parameters as at `e400a25` with both (`tests/M7/pah_gaps/pah_check.py`).
- **Anchored at `HOT_TAU`, with the optical depths' limit of 20 (2026-12-14, my decision), commit `b5e288b`.** starlight; R2 (`inpars_jwst_miri_SB.ini`) and the benchmark cube (`inpars_jwst_nirspec-miri_AGN.ini` as at `213cb7e`, 5 processes), `default_opt_onion.cafe`; `tests/M7/fixes/onion_tau/onion_compare.py`.
  - The anchoring before (`WRM_TAU` free), code `dbab175`, without the limit: R2 χ² 296,806, the three optical depths 0.634, both ratios at 1; the cube 12.4 min, 23 of 25 accepted, summed χ² 7.53×10⁶, `HOT_TAU` ≥ `WRM_TAU` ≥ `COO_TAU` in all 25, `HOT_TAU` up to 2.5×10⁵.
  - The same with the limit: R2 unchanged (χ² 296,807); the cube 38.6 min, 19 accepted, summed χ² 1.40×10⁷ (within 3% in most spaxels, 1.7–13.8 times higher in five), the order in all 25; where `HOT_TAU` reaches 20, `HOT_WRM` no longer affects the model and runs away to 10⁴–10⁷, and those fits use all 5 attempts.
  - Anchored at `HOT_TAU`, with the limit: R2 the same result in one attempt (3,368 evaluations); the cube 8.4 min, 22 accepted, summed χ² 1.31×10⁷, the order in all 25. In six spaxels `HOT_TAU` ends at 0, and `WRM_TAU` and `COO_TAU` with it; in two of these, (4, 3) and (0, 1), the ratios have no effect and reach 10³–10⁵. A rerun of this version gives every spaxel's χ², optical depths and ratios again.

#### Commands

**Onion tests** (the starlight work folder, `~/cafe_work/`; the scripts take the opt file as their last argument)

```
cd ~/cafe_work/tests/M6/baseline_rerun && (nohup setsid ./run_fit.sh <label> $HOME/Sync/pywork/CAFE <commit> R2 $HOME/Sync/pywork/CAFE/CAFE/inp_parfiles/inpars_jwst_miri_SB.ini $HOME/cafe_work/tests/M7/onion/default_opt_onion.cafe > /dev/null 2>&1 < /dev/null &)   # starlight: R2 with Onion = True
cd ~/cafe_work/tests/M6/reference_run && (nohup setsid ./run_checkout.sh <label>_n5 $HOME/Sync/pywork/CAFE <commit> 5 $HOME/Sync/pywork/CAFE/CAFE/inp_parfiles/inpars_jwst_nirspec-miri_AGN.ini $HOME/cafe_work/tests/M7/onion/default_opt_onion.cafe > /dev/null 2>&1 < /dev/null &)   # starlight: the benchmark cube with Onion = True
cd ~/cafe_work/tests/M7/onion/products_<R2|n5> && (nohup setsid env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=$HOME/Sync/pywork/CAFE $HOME/miniconda3/envs/cafe-dev/bin/python ../onion_products.py $HOME/Sync/pywork/CAFE <R2|cube> <the rerun's parcube> > ../products_<R2|n5>.log 2>&1 < /dev/null &)   # starlight: G24's test, products and plots with Onion = True
cd ~/cafe_work/tests/M6/baseline_rerun && (nohup setsid ./run_fit.sh <onion_previous|onion_limit|onion_hot> <checkout> <commit> R2 $HOME/Sync/pywork/CAFE/CAFE/inp_parfiles/inpars_jwst_miri_SB.ini $HOME/cafe_work/tests/M7/onion/default_opt_onion.cafe > /dev/null 2>&1 < /dev/null &)   # 2026-12-14: R2 with Onion, the anchoring before (checkout_dbab175) without and with the limit, and at HOT_TAU
cd ~/cafe_work/tests/M6/reference_run && (nohup setsid ./run_checkout.sh <onion_previous|onion_limit|onion_hot>_n5 <checkout> <commit> 5 $HOME/Sync/pywork/CAFE/CAFE/inp_parfiles/inpars_jwst_nirspec-miri_AGN.ini $HOME/cafe_work/tests/M7/onion/default_opt_onion.cafe > /dev/null 2>&1 < /dev/null &)   # 2026-12-14: the benchmark cube, the same three versions
```

**Mac, no fit** (from the test's folder in `/Users/tanio/pywork/cafe_work/tests/M7/`)

```
cd onion && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python onion_check.py /Users/tanio/Sync/pywork/CAFE   # the ratios' starts and check_fit_pars at 1 (G22, G23)
cd onion && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python r2_chi2.py /Users/tanio/Sync/pywork/CAFE <parcube> <inpars> <opt>   # R2's chi^2 from a parcube
cd parobj && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE:. ~/miniforge3/envs/cafe-dev/bin/python parobj_check.py   # G24, on the saved parcubes
cd fixes/onion_tau && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore params_check.py /Users/tanio/Sync/pywork/CAFE ../../../M6/reference_run/inputs/NGC7469_nucleus_GridExt_5x5_s0.3as_cube.fits ../../../M6/baseline_rerun/inputs/ NGC3256_nuc1_SingleExt_r0.15as_cube.fits ../../onion/default_opt_onion.cafe   # the optical depths' limits and Onion's ties as made
cd fixes/onion_tau && ~/miniforge3/envs/cafe-dev/bin/python -I onion_compare.py <R2 run folder> ... -- <cube run folder> ...   # R2 and the cube with Onion: chi^2, the order, the ratios
```

### Composite cubes (separate item, from 2026-12-09)

- **Checks before the grid's extraction, no fit (2026-12-09 to 2026-12-10, my request), on `7eb74e9`, Mac.** NGC 7469 from the MAST cubes (three NIRSpec gratings, twelve MIRI bands), `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, `default_opt.cafe`, z = 0.0163, no photometry. Whether CRETA and `fit_cube` handle spaxels with data in only some bands, or none, as planned: such spaxels fitted with the data they have, those without data skipped.
  - **CRETA, the strip:** a grid extraction of one row of 25 spaxels of 0.3″ along RA through the nucleus, to ±3.6″, with the benchmark's settings and `stitch_check = False` (`tests/M7/composite_plan/`; `TEST_LOG.md`).
    - A band whose field misses a spaxel wholly or partly gives NaN there, with DQ flags (e.g. ch1-short 70% covered at x = 4; NIRSpec partly covered at x = 5–6). A ratio to a band without data is set to 1, with a warning.
    - Not as planned: at x = 20 (2.4″ west), the ch1-short cube has finite but empty pixels at 4.90–5.10 µm (spaxel median −0.17 times CRETA's error, 52% of channels negative) and little signal up to 5.27 µm, with DQ = 0 and normal weights, while G395H has 1.0×10⁻⁴ Jy there at S/N 9. The ratio ch1-short / G395H is 0.081, applied with a warning (`stitch_check = False`), so the three NIRSpec bands are scaled by 0.08.
  - **`fit_cube` on the strip** (the no-fit hook, `tests/M6/hooks/nofit_stub.py`; spaxel 24 set to NaN): each spaxel is fitted with the channels it has (e.g. 11.5–28.2 µm rest); the spaxel without data is left out of the fitting order and skipped; `fit_cube` finishes. Not as planned: G25.
  - **The grid's plan** (`grid_plan.py`; a band counts for a spaxel only when its field covers the whole spaxel): 39 × 37 spaxels of 0.3″ centred on the nucleus (11.7″ × 11.1″), the smallest grid that holds every spaxel some band covers. Of its 1,443 spaxels, 146 have all 15 bands, 525 some bands with no gap between them, 117 a gap, and 655 none (skipped). 290 have ch4 alone (G27). 613 have no ch1-short: 45 of them with bands both before and after it, 568 only after it.
- **The sequencer: a spaxel with no fitted neighbour as its own parent (2026-12-10), commit `e400a25`.** No fit (`tests/M7/sequencer/sequence_check.py`, against the code at `7eb74e9`):
  - the benchmark cube: the order and the parents are identical for `'brightness'`, `'squared_spiral'`, `'distance'` and `'round_spiral'`;
  - a synthetic 5 × 5 image with a second, isolated peak at (0, 4): with `'brightness'`, that spaxel's parent becomes itself instead of (2, 2), and it joins level 1 with (2, 2); the other patterns are unchanged.
- **Field edges: negative flux beyond the errors as no data, evaluated without changing code (2026-12-10, my request).** `tests/M7/edge_rule/negative_flux_rule.py`, Mac, on each band's unstitched flux of the strip and of the M6 benchmark cube. The rule: a channel with flux < −k σ counts as no data, with k = 3 or 5 and σ either CRETA's error or the band's channel-to-channel scatter (1.4826 × the MAD of successive differences / √2, per band and spaxel, as in M5). The stitching recomputed with CRETA's own `calculateStitchRatios` and `stitchSpectrum` (checked: on the original flux they give the cube's factors).
  - **Benchmark cube** (25 spaxels): no channel removed by any of the four rules.
  - **Strip, x = 20, ch1-short:** k = 3 with CRETA's error removes 31 of its 1,050 channels (scattered over 4.90–5.19 µm), k = 5 removes 3, k = 3 with the scatter 8, k = 5 with the scatter none. The ratio ch1-short / G395H becomes 0.126, 0.097, 0.101 and 0.081 (0.081 without the rule): the empty channels are consistent with zero, so the rule keeps most of them.
  - **Strip, elsewhere:**
    - single channels: G235H at 2.813 µm (x = 7, the first spaxel with NIRSpec on the east; k = 3 with the error, both k with the scatter) and G395H at 4.518, 4.988 and 5.038 µm (x = 20);
    - ch4-long's last 0.7 µm (27.96–28.62 µm) in the outermost spaxels, x = 0–3 and 23–24. There the flux drops from ~1×10⁻³ Jy at 24–27 µm to ~1×10⁻⁴ Jy at x = 0 and 24 (~45% of channels negative), and CRETA's error is ~17 times that at 24–27 µm. Removed per spaxel: 1–10 channels with the error at k = 3, 0–2 at k = 5; 1–49 with the scatter at k = 3, 0–44 at k = 5. The scatter, one value per band, is far below the noise at the band's end.
  - Not decided: how to handle edge data (my decision).
- **The composite grid's extraction on the Mac, stopped (2026-12-11), and its costs.** `run_grid.py` (CRETA's grid extraction, `ch3_grid_params.txt`, code `cce7b1f`, under `caffeinate`): after 1 h 51 min, with 46 min of CPU, it held 10 GB on the Mac's 8.6 GB and swapped (23 s of CPU in its last 26 min); stopped (my decision) and rerun on quasar. Timings on 20 planes per band (`tests/M7/composite/timing/`, no code change; the Mac partly busy, so the absolute times may be up to 3 times too long):
  - the photometry of one plane takes 2–4 ms for 25 apertures and 5–10 ms for the grid's 1,023; for all bands and the whole grid, about 3 min (72 s for the strip's 25 points, timed the same way), and about 100 s with only the points whose aperture holds a finite pixel of the band;
  - the per-spaxel step reads each plane's photometry-table row: about 1 s per spaxel;
  - the DQ step converts, in each spaxel's step, every band's DQ photometry for the whole grid: 0.5 s per spaxel at 1,023 points, 0.1 s at 25;
  - from the strip's logs: stitching 0.02–0.35 s and writing 0.2–1.3 s per spaxel; the photometry is 59–81% of the strip's time;
  - so for this grid the per-spaxel work, about 2–3 s per spaxel, dominates, and every spaxel's table, spectrum and overview-figure line is kept to the end (brief, CRETA's grid extraction).
- **The composite grid's extraction on quasar (2026-12-11), code `d8b66be` (CRETA as at `b53f50b`).** `run_grid.py` (`ch3_grid_params.txt`: 31 × 33 spaxels of 0.3″, the strip's settings), with unbuffered output, one BLAS thread and `PYTHONNOUSERSITE=1`: 56.6 min, peak 18.6 GB (`/usr/bin/time -v`); the table (1.55 GB), the cube (0.94 GB) and the figures, copied to the Mac's work folder. Nothing written into quasar's repository copy.
  - 770 spaxels have data (the plan's 753 counts only bands that cover a spaxel wholly), 256 of them only ch4.
  - The joins (`joins_report.py`, from CRETA's warnings; the joins set to 1 recomputed from the cube agree): 41 set to 1, in 39 spaxels, all at field edges: ch4-long / ch4-medium 27 (4.4–5.8″ from the nucleus), ch1-medium / ch1-short 5, G395H / G235H 4, ch1-short / G395H 2 (one of them the strip's x = 20, ratio 0.081), ch2-long / ch2-medium, G235H / G140H and ch4-medium / ch4-short 1 each. 63 ratios outside 0.5–2, in 63 spaxels, applied with a warning (`stitch_check = False`): ch4-long / ch4-medium 37 (0.22–0.49, 4.0–5.7″), ch1-short / G395H 17 (0.6–2.5″; 2.05–2.43 at 0.6–0.9″ from the nucleus, as in the benchmark cube), ch3-medium / ch3-short 4, G395H / G235H 2, ch4-short / ch3-long, ch1-medium / ch1-short and ch4-medium / ch4-short 1 each. 9,727 joins not measured, in 877 spaxels; 588 spaxels without the reference band (ch1-short) take the first band with data.
  - Not as expected: at spaxel (21, 10), 2.5″ from the nucleus at NIRSpec's field edge, ch1-short's overlap median is −2.8×10⁻⁵ Jy, 5.7 errors below 0, and G395H's 13.9 errors above, so the rule (a median within 3 errors of 0) does not act, and the ratio −0.52 is applied: the three NIRSpec bands get the factors −0.73, −0.87 and −0.52, so their stitched flux is negative. The rule now covers it (my decision, 2026-12-11; test record below).
- **Stitching: a join set to 1 when either band's overlap median is no more than 3 errors above 0, negative medians included (2026-12-11, my decision), commit `c0893ac`.** Mac, no fit.
  - Synthetic bands (`tests/M7/stitch/stitch_unit.py`): 14 of 14 pass; a band at −60.6 errors sets its join to 1, where the rule before applied −1.21.
  - The composite grid's unstitched flux: the change sets one more join to 1, spaxel (21, 10)'s ch1-short / G395H (ch1-short at −5.7 errors), the grid's one negative ratio that was applied.
  - The strip and the benchmark cube, extracted with a copy of the code at `19398b7` and with the change (`tests/M7/stitch_sn/negative_rule_runs.sh`): identical in every extension.
- **`screen_n5` rerun on quasar (2026-12-11), code `d8b66be`,** the reference for the composite test's central 5 × 5 (`tests/M6/reference_run/screen_n5_quasar/`; `run_checkout.sh` with `CAFE_PYTHON` and `PYTHONNOUSERSITE=1`, ncores 5): 25 of 25 converged; the dust temperatures in order in every spaxel; `fit_cube` 39.6 min (starlight at `8bc6aec`: 16.7 min; quasar's cores, AMD Opteron 6376 at 2.3 GHz, take about 2.2 times as long per spaxel). Against starlight's `screen_n5` (`8bc6aec`): χ² within 0.1% in 10 of 25 spaxels, median difference 0.13%, largest 11%; the code and the machine both differ.
- **The composite test: `fit_cube` on the ch3-field grid, on quasar (2026-12-11 to 2026-12-12), code `267704c`.** The quasar extraction's cube (made before the negative-median rule, so spaxel (21, 10)'s NIRSpec flux is negative) with its 256 ch4-only spaxels emptied (`composite_fit.py`), `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, `default_opt.cafe` (`MAX_LOOPS` 5, `FIT_CHK` True), z = 0.0163, no photometry; 20–131 free parameters at the first attempt (median 60); `ncores` 31; the recording hooks, with each component's fraction of the model at 6 and 15 µm rest (`composite_recording.py`; its fractions integrated over the spectrum are over CAFE's model grid, which extends beyond the channels, so they are not used). Report on the Mac (`composite_report.py`, output kept in `tests/M7/composite/report/`), with regions by distance from the grid's centre: nucleus ≤ 0.45″ (9 spaxels fitted), inner 0.45–1.0″ (28), ring 1.0–1.8″ (76), outer > 1.8″ (386).
  - The central 5 × 5's spectra equal the benchmark cube's (largest relative difference 3×10⁻⁹).
  - Of the 514 spaxels with data, 499 were fitted and 14 failed (G32). One, (0, 9), 4.9″ out with ch3–ch4 only, was skipped without a message: its summed flux is negative, and `get_fit_sequence` masks every spaxel whose summed flux is ≤ 0.
  - Convergence: the last attempt was accepted in 8 of 9 spaxels in the nucleus, 27 of 28 inner, 75 of 76 in the ring and 193 of 386 outer (95 of 188 with data at 5–11 µm rest, 98 of 198 without); the others reached `MAX_LOOPS`. The outer region's last attempts stopped on `ftol` 349 times, at the evaluation limit 23 times, and on `xtol` or `gtol` 14 times. 13 fits, all outer, were accepted with every parameter fixed by `check_fit_pars`. The brightest spaxel, (15, 16), stopped at the evaluation limit (62,200) in all 5 attempts, in 3.0 h. χ²/(N − free) with the error floor: median 15 in the nucleus, 20 inner and in the ring, 15 outer.
  - Lines kept (peak > 0 at the end), among the spaxels whose model has them (`init_feats` leaves out a line below 2 times its noise) and those whose channels cover them: [Si VI], [Si VII], [Mg VIII] and [Si IX] in 6–9 of the nucleus's 9 spaxels and 0–4 of the ring's 75 (in 0–8 of the ring's models); [S VIII] and [S IX] in 4–5 of the nucleus's; [Ne V], [Ne VI] and [O IV] in most spaxels of every region ([O IV] in 268 of the 278 outer models, of 344 covering it). The second (`B`) components are kept in every region. In the nucleus, those of He I 1.083 µm, Pa α, Pa β, Pa γ and Br γ have FWHM 1,870–2,000 km/s (median), 2–7 of 9 at the upper bound of 2,000 km/s that this file's `EPSGamma_LIN_B` sets (5,000 km/s in `inpars_jwst_nirspec-miri_AGN.ini`); Br β's has 377 km/s. In the ring and outer region most have 270–600 km/s, Pa β's and Br β's at their lower bounds (median), but Br γ's is at the upper bound in 72 of 75 ring spaxels, and [Ne VI]'s, and outer [Ne V] 14.3 µm's, have 1,000–1,400 km/s. The H₂ lines are kept in most spaxels of every region.
  - Components, the median fraction of the model at 6 µm rest in the nucleus, inner region, ring and outer region (the 62 outer spaxels with a channel there): HOT 9.7, 7.1, 7.2 and 2.2%; DSK 9.4% in the nucleus, 0 elsewhere; WRM 58, 30, 13 and 16%; STB 1.5, 22, 16 and 4.4%; PAH 5.3, 30, 60 and 68%. At 15 µm: COO 66% in the nucleus and 18–25% elsewhere, WRM 26% in the nucleus and 50–71% elsewhere, PAH 2.5, 2.5, 3.3 and 7.2%, HOT and DSK at most 1.4%. At 15 µm, a spaxel's fractions differ from the median of its fitted neighbours' by 0.1–1% (median) within 1.8″; outer, HOT's by 0.9% (median) and up to 16% (84th percentile).
  - Dust order: `check_dust_order` warned 52 times: COO above WRM 21 times (20 relabelled, 1 not, since a moved value would fall outside `COO_FLX`'s bounds), WRM above HOT 31 times (kept). Among the components with flux, as `check_dust_order` compares them (CLAUDE.md §10), COO_TMP < WRM_TMP < HOT_TMP does not hold in 30 spaxels, all outer (2.4–5.1″) and none with data below 11.4 µm rest: WRM above HOT in 29, with WRM_TMP, which had no upper bound in the inpars, at 221–3,889 K; COO above WRM in (10, 5), the warning not relabelled. The report lists all 30.
  - Parameters at a bound (within 0.1% of the bounds' range), besides the 23 fixed in the inpars: median 14 per spaxel in the nucleus, 16 inner, 17 in the ring and 8 outer; mostly line widths (the `B` components', [Ne V]'s) and PAH peaks at 0 (the 14.0 µm PAH).
  - The central 5 × 5 against `screen_n5_quasar` (`inpars_jwst_nirspec-miri_AGN.ini`, `d8b66be`): χ²/(N − free) is higher in all 25 spaxels, by 1.4 times (median; 1.01–3.1), and at the brightest spaxel 18.6 against 7.1. COO_TMP is within 5 K in 17 spaxels (17 K at most); WRM_TMP and HOT_TMP differ by 1.1 and 1.15 times (median; up to 3.1 and 7.6). The inpars files differ (starting values, `EPSGamma_LIN_B`, `FitGamma_OPC`, `EPSVgrad`, `STB_010` fixed at 0), and so do the parents, so this does not separate the causes.
  - Spaxel (21, 10), fitted with its negative NIRSpec flux: accepted at the second attempt, χ²/(N − free) 95.
  - G33: 5 outer spaxels had an attempt whose model was NaN in every channel; spaxel (12, 4) is stored with such a model.
  - Times: `fit_cube` 12.5 h, against the 4–6 h estimated before the run; the spaxel fits sum to 53.6 h. On average 4.3 spaxels were being fitted at once, and for 53% of the time at most one, since each level waits for its slowest spaxel: the brightest one alone took 3.0 h of level 1.
- **The composite test's follow-ups (2026-12-14, my decisions).** G32 and G33 fixed (Bugs; commits `fe9e0d6` and `96d8681`).
  - **`fit_cube` lists the spaxels with data whose flux sums to no more than 0, commit `2d88c27`.** starlight, `fit_cube` with one process on a cube of two spaxels cut from the composite cube (`tests/M7/fixes/skipped/skipped_fit.py`): (1, 9) is fitted, and (0, 9) is listed at the end, with its summed flux, −0.2415 Jy.
  - **A broad component's FWHM up to 5000 km/s in the SB_and_AGN files and `inpars_jwst_miri_AGN.ini`, commit `c5eb5cd`.** Mac, no fit (`tests/M7/fixes/broad_cap/broad_cap_check.py`, the central spaxel): the cap of the 11 broad components of `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, and of the 14 of `inpars_jwst_miri_AGN.ini` (MIRI channels), goes from 2000 to 5000 km/s.
  - **The dust temperatures' lower limits at least the CMB temperature at the galaxy's redshift, and an infinite upper limit HOT_TMP's, commit `1bac10a`.** Mac, no fit (`tests/M7/fixes/tmp_limits/tmp_limits_check.py`):
    - at z = 0.0163, every shipped file gives CIR_TMP, CLD_TMP, COO_TMP and WRM_TMP [2.77, 1521.3] K; the +phot files' CLD_TMP keeps [5, 25] K, and HOT_TMP its limits;
    - W2246 at z = 4.601: [15.27, 1521.3] K, and [15.27, 25] K for the +phot files' CLD_TMP; the fixed CIR_TMP (3.74 K) and CLD_TMP (6.89 K) are used at 15.27 K;
    - the model has no NaN with CIR, CLD, COO or WRM at its new lower limit, or all four, nor with COO or WRM at 1521.3 K (composite spaxels (15, 16), (12, 4), (17, 23) and (21, 0), and W2246);
    - 2.77 K is below the emissivity grid's lowest temperature (3 K), where the emissivity is extrapolated from the two lowest grid temperatures.
- **The brightest spaxel, (15, 16), fitted alone on starlight (2026-12-14, my request), code `1bac10a`.** `tests/M7/fixes/brightest/brightest_fit.py`: as `fit_cube` fits a starting spaxel, z = 0.0163, `default_opt.cafe`, 310 parameters, so the evaluation limit is 62,200.
  - `inpars_jwst_nirspec-miri_SB_and_AGN.ini` (broad cap 5000 km/s): 20.7 min. Attempts 1 and 2 stop at the evaluation limit (6.5 min each, 6.2–6.3 ms per evaluation, 129 free, none at a bound); attempt 3 on `ftol` after 61,494 evaluations (6.6 min), not accepted, with `DSK_FLX` and `CORV_TAU` at 0; attempt 4 on `ftol` after 8,546 (1.1 min, 7.4 ms per evaluation, 116 free), accepted, none at a bound. χ²/(N − free) 16.5, 16.1, 7.44 and 7.42; COO, WRM and HOT at 73.8, 190.0 and 799.1 K.
  - `inpars_jwst_nirspec-miri_AGN.ini`: 2.2 min, accepted at the first attempt, on `ftol` after 19,263 evaluations (6.8 ms per evaluation, 130 free), `CORV_TAU` at 0; χ²/(N − free) 7.11; 75.0, 172.1 and 836.4 K.
  - In the composite, on quasar with the code at `267704c`, the same spectrum's five attempts all stopped at the evaluation limit (3.0 h, 35 ms per evaluation).
- **Fits that stay at their parent's values (2026-12-14, my request), no code change.**
  - Counts (`tests/M7/fixes/first_step/first_step_counts.py`; parents from `get_fit_sequence` with the log's reassignments): in the composite, of 489 fits started from a parent, 3 ended their first attempt at its first step ((24, 13), (25, 12) and (26, 11), all on `xtol`, after one Jacobian), and 5 kept their parent's three temperatures exactly (those 3, (2, 9) and (1, 9)); in `screen_n5_quasar`, of 24, none of either.
  - (25, 12) refitted from (24, 13) on starlight (`tests/M7/fixes/xscale/xscale_refit.py`, copies of the code at `1bac10a` without and with `x_scale='jac'` in `cafe_grinder`'s `minimize`): the same with both, 47 evaluations, `xtol`, every parameter at the parent's value, χ² unchanged at 3.0×10²⁴⁸.
  - The cause (`start_model.py`, Mac, no fit): the chain's parent (23, 14) ended with HOT_TAU = 725 and HOT_FLX at its bound of 2, which fits its own spectrum (χ² 2.2×10⁵) but gives its children, whose data start at 11.5 µm, a HOT component of 10¹²⁴ Jy against data of about 10⁻³ Jy. (2, 9) and (1, 9) start from parents with optical depths in the hundreds to thousands (HOT_TAU 3,134, COO_TAU 4,686, PAH_TAU 1,479), with models 10⁵–10⁸ times the data; their temperatures don't move in 370–400 evaluations. The optical depths have no upper limit in the shipped files.
- **`fit_cube` submits each spaxel as soon as its parent has been fitted, commit `326f449` (2026-12-14, my decision).** starlight, a 5 × 5 region of the composite cube (x 12–16, y 1–5; `tests/M7/scheduling/make_subcube.py`), 14 spaxels in 5 levels, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, real fits; with 1 and 3 processes, without failures and with a test hook (`fail_hook.py`) that makes the level-2 spaxel (y, x) = (4, 3) and the level-3 spaxel (2, 4) fail:
  - with 1 and with 3 processes, the parcube is identical in all 7 extensions, without and with failures, and with failures every spaxel gets the same parent: (4, 2) and (3, 2) wait and start from (3, 3), (1, 4) from (2, 3);
  - the first version of the change, the reviewed one and the final one (`fitted_spaxels` a set) give identical parcubes;
  - times: 125 s with 1 process and 76 s with 3, without failures; 103 s and 73 s with them.
  - A fresh reviewer's simulation (6,000 runs of both loops with random grids, failures and orders of ending, 2–64 processes) found the parents, values and failed spaxels always equal to the one-process run's, and every spaxel submitted once.
  - From the composite's fit times, the same fits would take 6.65 h on quasar with 31 processes instead of 12.5 h; the longest chain of parents sets that time.
- **Time per model evaluation on quasar and starlight, and estimates for the composite (2026-12-14, my request), no fit** (`tests/M7/fixes/timing/eval_times.py` and `estimate_times.py`, from the recording hooks' records):
  - the same 25 spectra with 5 fits on each machine (`screen_n5`, `screen_n5_quasar`): quasar 1.95 times slower (median; 1.7–2.8); the brightest spaxel, quasar's composite fit (alone, 34.6 ms per evaluation) against starlight's (6.2–7.4 ms): 5.4 times;
  - quasar slows by 1.4–1.6 times from 10 fits or fewer to 20–32 (57 ms per evaluation for the composite's spectra of 19,000 channels or more, against 35–45 ms);
  - on starlight, `screen_n5` (2026-12-08, 5 fits) took 13–20 ms per evaluation for spectra that took 6.2–7.4 ms in the brightest spaxel's fits, with no change of the model code between them; the records don't show why;
  - with each spaxel started when its parent is fitted, from the composite's fit times rescaled to each load: quasar with 31 processes 6.7–9.3 h, starlight with 6 processes 1.5–4.1 h; the longest chain of parents sets both.
- **The SB_and_AGN files' starting values (2026-12-14, my decision), commit `213cb7e`.** The brightest spaxel on starlight (`tests/M7/fixes/brightest/brightest_fit.py`):
  - with the SB_and_AGN file and the AGN file's eight continuum starting values (STB_010 fixed at 0, as in the file; `tests/M7/fixes/starts/`): 5.3 min, 2 attempts (36,928 and 13,341 evaluations), accepted, χ²/(N − free) 7.43, the same solution as with its own starting values (20.7 min, 7.42);
  - with the committed file (those starting values, STB_010 free from 0.8, EPSVgrad 100) and the optical depths' limit of 20 (then in the code): 0.9 min, accepted at the first attempt after 6,948 evaluations, χ²/(N − free) 7.10, the AGN file's solution (COO, WRM and HOT at 75.0, 172.1 and 836.0 K);
  - `FitGamma_OPC` changes no fit with the shipped `gauss_opacity.ecsv`, whose five Gaussian opacity features are all masked.
- **The optical depths' upper limit of 20 (2026-12-14, my decision), commit `d8a55d5`.**
  - Basis (proposal, no fit, `tests/M7/fixes/tau_limit/tau_counts.py`): the deepest apparent silicate depths observed in galaxies are 4.0 (IRAS 08572+3915; Levenson et al. 2007, ApJ 654, L45) and 4.2 (IRAS 01298−0744; Sirocky et al. 2008, ApJ 678, 729), and the true depths inferred for the deepest absorbers reach 12–17. In the composite, 104 fits ended with an optical depth above 20 (COO 57, WRM 34, HOT 21, STB 3, PAH 33; one within 1.8″), 145 above 10 and 276 above 5, up to HOT_TAU 455,000.
  - The limit is in the nine inpars files (it was first written in `make_parobj`, then left to the inpars, my decision): the infinite upper limits of `COO_TAU`, `WRM_TAU`, `HOT_TAU`, `STR_TAU`, `STB_TAU` and `PAH_TAU` are 20. A parent's value above 20 becomes 20 as a child's parameters are made, since lmfit's value setter keeps a value within the limits the inpars give; with the limit set in `make_parobj` after the values, such a start stopped the fit (below).
  - `screen_R2`, `screen_n5` and `screen_n5_quasar` have no optical depth above 20 (largest `COO_TAU` 16.5), so they are unchanged without refitting.
  - The chain (23, 14) → (24, 13) → (25, 12) refitted on starlight with the limit (`tests/M7/fixes/onion_tau/chain_refit.py`, each from the refit before, the SB_and_AGN file as at `dbab175`): the children move away from their parents, χ² from 2.0×10⁶ to 6.4×10⁴ and from 8.4×10⁵ to 5.3×10⁴ (10²⁴⁸, unchanged, in the composite); (23, 14) ends with `HOT_TAU` 0 instead of 725.
- **A dust temperature's starting value outside its new limits is moved inside them, commit `628c7e6`.** Failing case (starlight, `g33_start.py`): (12, 4) started at its stored `COO_TMP` of 0.0053 K, below the CMB's 2.77 K, stops with `ValueError: Initial guess is outside of provided bounds` with the limits of `1bac10a`; with the fix, its fit is accepted. The same error came from (25, 12) refitted from (24, 13) (`HOT_TAU` 725) with the optical depths' limit set in `make_parobj`.
- **The composite test rerun with the current code (2026-12-14, my request), code `766e3cd`.** The ch3-field grid re-extracted on quasar with the current stitching rule (`run_grid.py`, 54.4 min, peak 18.4 GB), then fitted on starlight with `ncores` 8, otherwise as the first run: the 256 ch4-only spaxels emptied, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, `default_opt.cafe`, z = 0.0163, no photometry; 21–132 free parameters at the first attempt (median 61). Report as for the first run (`composite_report.py`, output kept in `tests/M7/composite/report/composite_rerun_report.txt`); 513 spaxels fitted: nucleus 9, inner 28, ring 76, outer 400.
  - Joins (`joins_report.py`, whose recomputation from the cube now uses the current rule, and agrees): 42 set to 1 in 40 spaxels, the first run's 41 and (21, 10)'s ch1-short / G395H; 62 ratios outside 0.5–2. The central 5 × 5's spectra equal the benchmark cube's (largest relative difference 3×10⁻⁹).
  - No fit failed; (0, 9) is listed as skipped (summed flux −0.24 Jy).
  - Convergence: the last attempt was accepted in 9 of 9 spaxels in the nucleus, 28 of 28 inner, 75 of 76 in the ring and 137 of 400 outer (96 of 201 with data at 5–11 µm rest, 41 of 199 without; first run 95 of 188 and 98 of 198). Of the 264 that reached `MAX_LOOPS`, the last attempt stopped at the evaluation limit in 64 and converged without error bars in 200. χ²/(N − free) with the error floor: median 10.7 in the nucleus, 13.5 inner, 15.2 in the ring and 13.9 outer (first run 15, 20, 20 and 15). The brightest spaxel was accepted at its first attempt, in 0.02 h.
  - Fits that end at their parent's values (`first_step_counts.py`): of 505 fits started from a parent, none ended its first attempt at its first step, and none kept its parent's three temperatures exactly (first run: 3 and 5).
  - Lines: as in the first run, the coronal lines are kept mostly in the nucleus and the inner region, [Ne V], [Ne VI] and [O IV] in most spaxels of every region, and the H₂ lines in most spaxels that cover them. The broad components of Br α and Pa β are at the cap of 5000 km/s in 27 and 22 of the 28 inner spaxels.
  - Components, the median fraction of the model at 6 µm rest in the nucleus, inner region, ring and outer region: HOT 21, 21, 12 and 4.1% (first run 9.7, 7.1, 7.2 and 2.2%); DSK 9.9% in the nucleus, about 0 elsewhere; STB 4.5, 13, 7.4 and 5.0%; PAH 5.2, 34, 63 and 70%. At 15 µm: COO 56% in the nucleus and 16–23% elsewhere, WRM 42% in the nucleus and 56–77% elsewhere. At 15 µm, a spaxel's fractions differ from the median of its fitted neighbours' by 0.15–0.46% (median) within 1.8″; outer, HOT's by 1.4% and PAH's by 1.9%.
  - Dust order: `check_dust_order` warned 32 times: COO above WRM 19 times (14 relabelled, 5 not, since a moved value would fall outside `COO_FLX`'s bounds), WRM above HOT 13 times (kept). Among the components with flux (CLAUDE.md §10), COO_TMP < WRM_TMP < HOT_TMP does not hold in 18 spaxels, all outer (2.8–5.0″), 2 of them with data at 5–11 µm rest, (8, 24) and (7, 25): WRM above HOT in 13, COO above WRM in 5. The report lists all 18 (first run: 30, none with data at 5–11 µm).
  - Parameters at a bound, besides those fixed in the inpars: median 13 per spaxel in the nucleus, 15.5 inner, 17 in the ring and 9 outer; outer, mostly `DSK_FLX` (255 spaxels) and `STB_010` (238).
  - The central 5 × 5 against `screen_n5_current` (the benchmark cube on starlight with `766e3cd`, `inpars_jwst_nirspec-miri_AGN.ini`, 5 processes: 6.4 min, 25 of 25 accepted): χ²/(N − free) within 4.1% in all 25 spaxels; COO_TMP within 7 K and WRM_TMP within 4 K; HOT_TMP differs by up to 2 times ((4, 1): 201 against 412 K).
  - Times: `fit_cube` 4.27 h, against the 1.5–4.1 h estimated for 6 processes; the spaxel fits sum to 32.7 h (first run 53.6 h), 17.9 h of it in the 387 attempts that stopped at the evaluation limit (14.5 h in the 63 fits whose five attempts all did). On average 7.8 spaxels were being fitted at once.
  - Attempts without error bars (2026-12-15, my request; `tests/M7/fixes/retries/retry_counts.py`, no fit). A retry starts from the previous attempt's end, with the free scaling parameters raised by 1%. Of the fits with such an attempt before their last, a later attempt was accepted in 11 of 11 inner, 33 of 34 in the ring and 97 of 295 outer. Outer, the attempt after one without error bars was accepted 58 times in 251 after the first attempt, 22 in 226 after the second, 14 in 209 after the third and 3 in 200 after the fourth. The attempts after each fit's first one without error bars took 3.2 h of the 32.7 h.
- **A continuum component beyond 2.5 times the data's range fixed with no flux (2026-12-15, my decision), commit `248e65a`.**
  - Mac, no fit (`tests/M7/fixes/ref_rule/param_check.py`, a copy of the code at `766e3cd` against the change). R2 (`inpars_jwst_miri_SB.ini`; CIR, CLD and STR lie outside its 4.86–27.6 µm rest, and the file fixes all three at 0) and the benchmark cube's 25 spectra (the AGN and SB_and_AGN files, and with the AGN file each one remade from `screen_n5_current`'s values, as a child; only CIR outside): the 77 parameter objects are identical, and no message is printed.
  - The benchmark's central spectrum cut to rest ranges that leave out HOT and STB (9.0–28.2 µm), COO (0.95–9.0 µm), WRM and COO (0.95–5.5 µm), and HOT, WRM, COO and DSK (0.95–1.3 µm): those components are fixed; with Onion, the free optical-depth parameters are HOT_TAU and WRM_COO, HOT_TAU and HOT_WRM, HOT_TAU alone, and none, and a fixed ratio is 1, with the tied optical depths following it.
  - GOALS region 1's spectrum cut above 9 µm rest, with `inpars_jwst_nirspec-miri_AGN+phot.ini`: HOT, STR and STB are fixed without its photometry, and nothing with its 8 points at 0.59–857 µm rest.
  - starlight: 10 outer spaxels of the composite rerun whose last attempt ended without error bars, and where the rule fixes STB (3) or HOT and STB (7), each refitted from its parent's values in the rerun's parcube (`refit_spaxel.py`; the change before a fixed ratio was set to 1, which acts only with Onion). They had 3 or 6 fewer free parameters. 9 still ended all five attempts without error bars, (22, 7) now with all five at the evaluation limit (χ²/(N − free) 14.1 against 11.5); (22, 1) was accepted at its third attempt. χ²/(N − free) is otherwise within 0.2 of the rerun's, except (10, 6), 17.7 against 16.3; the evaluations are fewer in 6 fits and more in 4. The dust order holds in all 10. So the rule does not explain the missing error bars, and the retries after them cost 3.2 h of the rerun's 32.7 h.
  - A fresh review found no error. With Onion, a ratio fixed at its starting value of 5 would cap WRM_TAU at 4 when HOT is fixed, so a fixed ratio is set to 1 (my decision).
- **The composite rerun's 63 fits whose five attempts all stopped at the evaluation limit (2026-12-15, my request; `tests/M7/fixes/eval_limit/eval_limit.py`, no fit), from the rerun's records.** They took 14.5 h of the 32.7 h.
  - χ² from one attempt's end to the next one's: median change +0.12%, +0.02%, +0.20% and +0.32%, and it rose in 34–41 of the 63 at each step; from the first attempt to the fifth, +0.56% (median; −7.6% to +7.6%). A retry after an attempt at the evaluation limit starts from that attempt's start, not its end, with the free scaling parameters raised by 1%: lmfit fits a copy of the parameters, and `cafe_grinder` takes the fit's values only when it converges. So all five attempts start from about the parent's values.
  - All 63 are outer (2.1–4.4″; 63 of the 400 outer fits). Against the other 337 outer fits: 52% start at ch3 (49%), 11% at NIRSpec (25%), and 41% have a gap between bands (28%); median 52 free parameters in both. Their evaluation limit is 10,000–38,800, 390–500 per free parameter.
  - Parameters at a limit (fitted, not fixed in the inpars): 5 per fit against 10, since `check_fit_pars`, which moves a parameter near a limit onto it and fixes it there, runs only after a converged attempt. None is at a limit much more often than in the other outer fits: STB_010 at its upper limit in 68% against 54%; DSK_FLX at 0 in 19% against 72%.
- **A fit without an accepted attempt keeps its attempt with the lowest χ² (2026-12-15, my decision), commit `05defe3`.** The 1% raise before a retry now acts on a copy of the parameters, so that a kept converged attempt has the values it ended with; where each retry starts is unchanged.
  - From the composite rerun's records (`tests/M7/fixes/retry_rules/`, no fit): 142 of the 264 fits without an accepted attempt have an earlier attempt with a lower χ² than the last, by 0.21% (median), at least 1% in 43, and up to 41.5%.
  - Tested on starlight together with a stop rule that I held: after an attempt at the evaluation limit, a next attempt that lowers χ² by less than 1% ends the retries.
    - R2 (`inpars_jwst_miri_SB.ini`), against the same fit with `248e65a`, and the benchmark's central 5 × 5 (`inpars_jwst_nirspec-miri_AGN.ini`, 5 processes), against `screen_n5_current`: identical attempt records and parcubes. Neither has an attempt at the evaluation limit or a fit without an accepted attempt.
    - 10 of the 63 stuck fits, each refitted from its parent's values in the rerun's parcube (`refit_spaxel.py`). In the 5 whose attempts the reference-wavelength rule leaves unchanged, the attempts shared with the rerun are identical, the fits stop after 2 attempts, and the kept χ²/(N − free) is 0.07–1.8% below the rerun's last; they took 2,740 s against 8,003 s. In the other 5, whose masked spectra start at 5.19 µm rest so that STB is fixed, χ²/(N − free) is 2–31% lower than the rerun's last; (7, 13)'s second attempt reached χ² 158,798, and its third, restarted from its start, 226,092, so the second was kept. None of the 10 had an accepted attempt.
    - From the rerun's records, the stop rule would have ended 80 fits early and saved 9.1 h of the 32.7 h; but in 17 of them a later attempt reached a χ² at least 1% lower (up to 34%, (6, 23)), and (7, 24) was accepted at its fourth attempt.
  - A fresh review found the change correct. An attempt that ended with a NaN χ² would be kept over later ones; none of the rerun's 1,770 attempts did.
  - The commit alone, from a copy of `05defe3` on starlight: R2 and the central 5 × 5 are identical to the same references (attempt records apart from times, labels and file paths; saved arrays; every extension of the parcubes).
- **A retry after an attempt stopped at the evaluation limit continues from where it stopped, and the retries end when such a continued attempt also stops at the limit and lowers χ² by less than 1% (2026-12-15, my decision), commit `212d90a`.** Before, it restarted from the stopped attempt's start. Where an attempt stops, lmfit's parameters are at the point the fitter last requested, usually a finite-difference point next to its position; the 1% raise still applies, on a copy. A continued attempt that converges, with or without error bars, goes through the usual retries.
  - starlight, 12 composite fits (the previous test's 10 stuck fits, (6, 23) and (7, 24)), each refitted from its parent's values in the rerun's parcube (`tests/M7/fixes/retry_rules/continue/`), with a first version whose stop rule also ended the retries after a continued attempt that converged. Of the 10, χ²/(N − free) of the kept attempt is lower than the rerun's last in 9 and equal in (17, 23), and 6–20% lower than the previous test's in 5; (14, 23) was accepted at its fourth attempt (16.75 against 21.22 in the rerun). They took 115 min, against 104 min in the previous test and 272 min in the rerun.
  - (6, 23) and (7, 24) had no attempt at the limit, so the change did not act on them. With the reference-wavelength rule, which fixes HOT and STB in (6, 23) and STB in (7, 24), (7, 24), accepted at its fourth attempt in the rerun, ended without error bars at the same χ², and (6, 23)'s χ² is 9% higher.
  - That first version stopped (17, 23), (19, 8) and (23, 11) after a continued attempt that converged without error bars. With the committed rule (`narrow/`): (17, 23) was accepted at its third attempt (χ²/(N − free) 9.41; 349 s against 2,395 s in the rerun); (19, 8) and (23, 11) ended without error bars after five attempts, at 14.63 and 12.55 (rerun 18.86 and 14.17; first version 14.79 and 13.20), in 517 and 651 s (rerun 1,977 and 1,946 s).
  - So with the committed version, 2 of the 10 stuck fits end with error bars (none in the rerun), and the other 8 with a lower χ² than the rerun's last, in 108 min against 272 min.
  - R2 and the central 5 × 5 (first version): identical to their references; neither has an attempt at the evaluation limit.
  - A fresh review found the draft correct. If the point where an attempt stops has a NaN model, the continued attempt stops with an error, and in a cube the spaxel is listed as failed. It has not happened (none of the rerun's 1,770 attempts ended with a NaN χ²), and it is left unguarded (my decision).
- **The composite fit with the final code (2026-12-15, my request), code `dafa247`.** The rerun's grid and settings (the 256 ch4-only spaxels emptied, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, `default_opt.cafe`, z = 0.0163, no photometry, starlight, `ncores` 8); 15–132 free parameters at the first attempt (median 58); 513 spaxels fitted, none failed, (0, 9) skipped as before. Reports: `composite_report.py` and, spaxel by spaxel against the rerun, `compare_runs.py` (`tests/M7/composite/report/composite_final_report.txt` and `composite_final_vs_rerun.txt`).
  - Times: `fit_cube` 2.93 h (rerun 4.27 h); the spaxel fits sum to 22.3 h (32.7 h), with 8.9 million evaluations (16.0 million). 107 attempts stopped at the evaluation limit, for 6.5 h (387, 17.9 h). starlight was slower than in the rerun: the 188 spaxels with identical attempts took 1.23 times longer.
  - Convergence: accepted in 9 of 9 spaxels in the nucleus, 28 of 28 inner, 75 of 76 in the ring and 176 of 400 outer (rerun 9, 28, 75 and 137); outer, 70 gained an accepted fit and 31 lost theirs. 225 fits ended without an accepted attempt (264): 222 converged without error bars (200) and 3 stopped at the evaluation limit (64). The new stop rule ended one fit.
  - χ²/(N − free), median: 10.7 in the nucleus, 13.3 inner, 15.2 in the ring and 13.6 outer (rerun 10.7, 13.5, 15.2 and 13.9). Outer, χ² is more than 1% lower than in the rerun in 95 spaxels and more than 1% higher in 69, all of which start with 3–6 fewer free parameters (the reference-wavelength rule); the two largest rises, (8, 20) and (8, 14), are G40.
  - Dust order: COO_TMP < WRM_TMP < HOT_TMP holds among the components with flux in all 513 spaxels (rerun: not in 18). `check_dust_order` relabelled COO and WRM in 14.
- **The map test (2026-12-15, my request), code `dafa247`, no fit.** Mac, `tests/M7/maps/maps_test.py` on that fit's parameter cube: maps with `cubemod.make_map`, each compared with the values computed from the parameter cube independently, and component cubes with `make_profcube`.
  - 13 maps are right: the fluxes of [Ne II] 12.81, [Ne V] 14.32, [O IV] 25.89, H₂ S(1) 17.03 and Br α 4.05 µm (narrow, and broad where fitted) and of the 6.2123 and 11.242 µm PAH components, the FWHM of [Ne II] (narrow, fixed at the instrumental resolution) and [O IV] (broad), and VGRAD. Values within 2×10⁻⁸; units W/m², µm (rest frame) and km/s; NaN in every spaxel without a fit; sky coordinates equal to the cube's.
  - `COO_TMP`, `WRM_TMP`, `HOT_TMP`, `HOT_FLX`, `PAH_TAU` and `make_profcube` fail: G34–G39.
  - The mapped fluxes are corrected for the PAH component's extinction, since they come from the fitted peaks. Observed over mapped: 0.46 (PAH 11.2) to 0.77 ([O IV]) in the central spaxel. Where `PAH_TAU` is high, the correction dominates the map: in (3, 17), with `PAH_TAU` at its upper limit of 20, the mapped H₂ S(1) flux is 6,700 times the observed one.
- **A broad line component starts 300 km/s to the blue of the narrow one (2026-12-16, my change), commit `1dafc01`.** Until then it started 200 km/s to the blue, while its comment said 100 km/s to the red. It acts where a broad component starts fresh: in a starting spaxel, a spectrum, or a line that the parent spaxel was fitted without.
  - New references on starlight (default_opt.cafe, no photometry; 83 free parameters at R2's first attempt, 130 at the first of the benchmark's brightest spaxel): `blue300_R2` (R2, `inpars_jwst_miri_SB.ini`, z = 0.009354) and `blue300_n5` (the benchmark's central 5 × 5, `inpars_jwst_nirspec-miri_AGN.ini`, z = 0.0163).
  - R2: 2 attempts, accepted, χ² 285,781 (285,797 before), the temperatures within 0.1 K; only Humphreys α's broad component changes, with 2.1 times its flux.
  - The benchmark: 25 of 25 accepted in 31 attempts (30 before). χ² within 1% of before in 18 spaxels; the largest changes are +9.8% in (0, 1) and −9.4% in (4, 2). HOT_TMP changes by more than 5 K in 11 spaxels. The dust temperatures are in order in all.
- **An absorption feature that the data do not cover has its optical depth fixed at 0 (2026-12-16, my decision), commit `3a6bad5`.** It acts on `ICE3_TAU`, `ICE6_TAU`, `HAC_TAU`, `CORV_TAU` and `CO2_TAU` when the feature's opacity stays below 1% of its peak at every channel.
  - Where the opacities are above 1% of their peak: ICE3 2.72–3.61 µm, ICE6 5.62–8.00 µm (its table has no 12 µm band), HAC 3.23–3.73 and 6.69–7.49 µm, CORV 4.41–5.01 µm, and CO₂ 4.23–4.31 µm.
  - Failing case: the composite's (25, 12) has no channel in any of these ranges, and ended with `ICE3_TAU` at 4.98 and `HAC_TAU` at 4.32, without error bars after 5 attempts.
  - Test (starlight; the composite's cube, z = 0.0163, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, `default_opt.cafe`, no photometry; `tests/M7/fixes/item3/`): the 10 outer spaxels of the reference-wavelength rule's test, refitted from their parents' stored values with the code before and after the change. All 10 end with error bars (3 before, and in the composite), in 15 attempts instead of 43 and 196 s of fitting instead of 890 s, with 4–5 fewer free parameters; χ² changes by −1.9% to +0.3%. The dust temperatures are in order in all.
  - No fit (Mac, `features_check.py`): the rule fixes at least one feature in 332 of the composite's 513 spaxels, all five in 220, and none in the benchmark's central 5 × 5. R2's inpars file fixes all five at 0 already. Both are identical to `blue300_R2` and `blue300_n5`.
- **[Cl II] 14.3678 µm in the two prominent atomic tables (2026-12-16, my request), commit `c32c593`.** The composite's north-west spectra have an emission line at about +1,050 km/s from [Ne V] 14.32 µm that no component fitted.
  - Test (starlight, code `c32c593`; the composite's cube, z = 0.0163, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, `default_opt.cafe`, no photometry; `tests/M7/fixes/nw_cl2/`): (17, 18), (16, 19) and (18, 19) refitted from their parents' stored values, with planes for the line, not fitted, added to the composite's parameter cube (106–127 free parameters at the first attempt). They are compared with G42's refits: without the line, the committed code starts these fits identically, checked without a fit.
  - The line, at VGRAD and with the instrumental width (134 km/s), in the three spaxels in that order: observed flux 1.06 ± 0.27, 1.17 ± 0.19 and 1.30 ± 0.21 × 10⁻¹⁹ W/m² (corrected for extinction, 2.74, 1.25 and 1.30 × 10⁻¹⁹).
  - χ²: 296,949 → 296,307 (−0.22%), 243,745 → 242,541 (−0.49%) and 445,921 → 444,987 (−0.21%); within 500 km/s of the line, 264 → 31, 549 → 41 and 1,006 → 92.
  - The broad [Ne V] 14.32 µm hardly changes: its centre stays at −109, −104 and −499 km/s, and its FWHM goes from 400 to 402, 357 to 358 and 3,523 to 3,241 km/s. In (18, 19) it still fits the continuum. Its observed flux changes by less than 1% in the first two.
  - In (16, 19) `PAH_TAU` falls from 2.2 to 0.25, so the fluxes corrected for extinction fall (the broad [Ne V]'s by 41%) while the observed ones stay.
  - All three have error bars, and the dust temperatures are in order.
  - R2's inpars file (`inpars_jwst_miri_SB.ini`) names `lines.atomic_SB.txt`, which already had the line; the benchmark's (`inpars_jwst_nirspec-miri_AGN.ini`) names `lines.atomic_prominent_AGN.txt`, so its next run fits [Cl II] and differs from `g42_n5`. Not run (my decision).
- **The continuum components' maps: the flux density at the reference wavelength and the integrated flux (2026-12-17, my request; the limits, my decision), commits `a1e6d85` (`make_map` renamed `make_parmap`), `ab4d8af` and `4130061`, no fit.** Mac, `tests/M7/fixes/part3/`, on the composite fit's parameter cube (code `dafa247`; z = 0.0163, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, `default_opt.cafe`, no photometry).
  - COO, WRM, HOT, STB and DSK have flux somewhere; CIR, CLD and STR are 0 everywhere. Their 15 maps (flux density; integrated, observed and corrected) take about 1 s each for a flux density and 15 s for an integrated flux. The other maps are unchanged, and each commit's state gives the same maps as the final code.
  - The flux densities against `make_profcube`'s component cubes at the reference wavelengths: no spaxel differs by more than 1% (at most 1.5×10⁻⁵).
  - The composite's `_FLX` from before G41, in the 65 spaxels where a component with flux has its reference wavelength in a gap (more than 0.1% from any channel): the flux density is off by more than 1% in 39 (WRM in 26, DSK in 6, HOT in 5, COO in 3, STB in 3) and by more than 10% in 17. The worst: HOT about 1,250 times too high in (22, 20) and 74 times in (15, 23), and 9.5 times too low in (19, 24), where DSK is 2.2 times too low.
  - The integrated fluxes against the component cubes over 1–29.9 µm, in every spaxel: above 1% only for HOT in (22, 20) (1.4%). A grid 8 times finer changes the nucleus's integrals by at most 0.07%.
  - The nucleus (15, 16), whose model's wavelength list spans 0.955–30 µm; observed, then corrected, in 10⁻¹⁴ W/m², over the list and over 0.0091–1000 µm (the list's share): COO 2.60 and 3.56 (73%), 5.86 and 7.12 (82%); WRM 3.59 and 3.70 (97%), 4.43 and 4.55 (97%); HOT 2.71 and 2.72 (99.8%), 13.3 and 13.9 (96%); STB 0.60 and 0.79 (76%), 1.40 and 15.5 (9%); DSK 0.93 and 3.55 (26%), 0.96 and 5.27 (18%).
  - The integrated maps are often set by wavelengths without data. COO observed: 41 spaxels are brighter than the nucleus, the brightest, (11, 4), 590,000 times, with `COO_TMP` at 3 K (brief, M9). STB corrected: 34 spaxels, up to 229 times. Over 1.5–30 µm, no COO, WRM or DSK spaxel is brighter than the nucleus.
  - The stops: `extinction_corrected=True` on `WRM_FLX` without `integrated_cont=True`, and `integrated_cont=True` on `WRM_TMP`, a line, a PAH complex and `PAH_FLX`, stop with their messages. A missing opt file or data cube stops with Python's own error (`TypeError`, `AttributeError`; left as it is, my decision).
  - A fresh review found the integral, its units and its normalisation correct.
- **The composite refitted with the committed code (2026-12-17, my request), code `26c2ba4`.** The last fit's grid and settings (the ch4-only spaxels emptied, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, `default_opt.cafe`, z = 0.0163, no photometry, MAX_LOOPS 5, FIT_CHK True; starlight, `ncores` 8); 10–132 free parameters at the first attempt (median 55); 513 spaxels fitted, none failed. Reports: `composite_report.py` and, spaxel by spaxel against the last fit (`dafa247`), `compare_runs.py`. In brackets, the last fit's values.
  - Time: `fit_cube` took 1 h 13 min, alongside 8 cloudy.exe jobs on starlight's 16 cores, so it is not compared with the last fit. 1.66 million evaluations (8.92 million) in 705 attempts (1,696); one attempt stopped at the evaluation limit (107).
  - Convergence: the last attempt is accepted, with error bars, in all 513 spaxels (288): 9 of 9 in the nucleus, 28 of 28 inner, 76 of 76 in the ring (75) and 400 of 400 outer (176); no fit lost its accepted attempt. χ²/(N − free), median: 10.6 in the nucleus, 13.4 inner, 15.1 in the ring and 13.4 outer.
  - χ² against the last fit: more than 1% lower in 208 spaxels (more than 10% in 26), more than 1% higher in 40 (more than 10% in 10, the largest +31.7% at (20, 3); brief, "Later"). 37 of the 40 are outer and start with 4 or 5 fewer free parameters (the absorption rule); the others are (19, 17) in the ring (+4.9%), (14, 18) inner (+4.5%) and (16, 20) in the ring (+2.5%).
  - Dust order: out of order among the components with flux in 4 outer spaxels (none in the last fit): (5, 13) COO 34.1, WRM 951.9 and HOT 309.2 K, which `check_dust_order` keeps; (13, 4) COO 25.0 and WRM 12.2 K, (16, 3) COO 22.5 and WRM 4.2 K, and (19, 2) COO 5.9 and WRM 3.7 K, not relabelled, since a new value would fall outside the bounds of `COO_FLX`. `check_dust_order` relabelled COO and WRM in 18 others.
  - The stored parameters' χ² differs from the fit's by more than 0.1% in 3 spaxels (45): (1, 11) by +4.3%, (20, 1) and (9, 27) by +0.2% (brief, "Later").
  - G41's check, no fit (Mac, `item3/g41_check.py`): the component cubes differ from each spaxel's own model by more than 1% in 5 spaxels and by more than 10% in none (with the last fit's parameters, 6 and 2): (12, 7) 6.2%, (16, 23) 5.6%, (15, 23) 4.4%, (24, 10) 3.5% and (20, 24) 1.6%. (22, 20), at 49% before, is below 1%. What remains is G41's (VGRAD's shift of the opacities).
  - `COO_TMP` below 5 K with COO flux in 16 spaxels (17), 8 of them the same; their integrated COO fluxes hold 99.96% of the map's total, at most 290,000 times the nucleus's, in (9, 26). `WRM_TMP` below 5 K with flux in 3, whose integrated WRM fluxes reach 13 billion times the nucleus's, in (16, 3) (brief, M9).
  - The figures, no fit (Mac, `tests/M7/maps/final/figures/round4/`): the parameters, the dust components at 6 and 15 µm, the line and PAH maps, the continuum components' maps and the north-west lines, as in rounds 2 and 3, and spaxel (20, 3) in both fits. In the north-west, the narrow [Ne V] stays at 0 in (17, 18), (16, 19) and (18, 19), and in (18, 19) the broad [Ne V] still fits the continuum (FWHM 3,243 km/s, at −499 km/s; M10 in the brief).
- **The maps' ERROR and SNR images (2026-12-17, my request; the rules, my decisions), commit `80c2677`, no fit.** Mac, `tests/M7/maps/round5/`, on the composite refit's parameter cube (code `26c2ba4`; z = 0.0163, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, `default_opt.cafe`, no photometry).
  - Where the errors come from: `STDERR`. With a covariance, lmfit 1.3.4 first sets every parameter's error to 0 and then gives each varied one √covar; without one, every error is NaN; a parameter tied by an expression gets its propagated error (the Onion benchmark run `onion_hot_n5`: `WRM_TAU` and `COO_TAU` have `VARY` = 0 and finite errors). `VARY` is not used: `check_fit_pars` fixes parameters after the final fit and keeps their errors, 5,304 parameter–spaxel entries in the refit (found by the fresh review of the first draft).
  - 49 maps: the 8 lines, d3, d9 and the 5 complexes, observed and corrected; the dust temperatures, the optical and absorption depths, the continuum flux densities, and the integrated WRM map, whose ERROR and SNR are NaN everywhere. ERROR has IMAGE's `BUNIT` and `EXTCORR`; SNR = IMAGE/ERROR; the parameter cube is unchanged after them. The parameter maps' IMAGE equals round 4's; a flux, now the flux per Jy of peak times the peak, differs by at most 7×10⁻¹⁶.
  - A flux's error from its peak, written as the peak's error times the flux per Jy of peak instead of the flux times the peak's relative error (my decision): ERROR is the same within 7×10⁻¹⁶ wherever every peak is not 0, and a peak set to 0 after the fit keeps a finite error, with S/N 0: [Ne V] narrow in 73 spaxels, [O IV] narrow in 53, PAH170_C in 243 and PAH77_C in 27.
  - Hand checks in the nucleus (15, 16), the ring (18, 11) and the outer region (20, 8): the corrected [Ne II] narrow error is its peak's error converted to flux (wavelength and width fixed), 1.0546×10⁻¹⁷, 1.2095×10⁻¹⁸ and 5.879×10⁻²⁰ W/m²; PAH77_C's, from its three PAHs, 5.786×10⁻¹⁷ (PAH74's peak set to 0 after the fit, with its error), 5.918×10⁻¹⁸ and 7.515×10⁻¹⁹. All equal to the maps; the observed errors are the corrected ones times the extinction.
  - Median S/N in the nucleus, the inner region, the ring and the outer region: [Ne II] narrow 3.7, 19, 23 and 7.8; [Ne V] narrow 2.7, 1.6, 0.33 and 1.0, broad 4.1, 8.1, 2.8 and 2.4; [O IV] narrow 3.8, 2.1, 0.44 and 0.60, broad 4.7, 6.8, 3.1 and 1.6; PAH77_C 5.7, 43, 52 and 31. Observed and corrected S/N are equal for a line or a PAH; for a complex they differ by up to 9% (PAH170_C), since its PAHs' extinctions differ.
  - NaN in ERROR among the fitted spaxels: none fitted without error bars. The lines and PAHs, where the feature was not fitted and where every parameter was fixed in the fit ([Ne V] broad 60, narrow 24; [O IV] narrow 12, broad 5; Br α broad 1). The complexes, only where they were not fitted or fitted with part of their PAHs. The parameters, where fixed in the fit (e.g. `HOT_TMP` 259, the absorption depths 251–383). No map has a finite ERROR where IMAGE is NaN.
  - The figures (`tests/M7/maps/final/figures/round5/`): each map's IMAGE, ERROR and SNR side by side, the observed and corrected fluxes of each line, PAH and complex, and the parameters in four groups.
- **Observed fluxes, PAH complexes and the parameter cube's header (2026-12-16, my request), commits `e0bff0e`, `32777e9` and `1440cf0`, no fit.** Mac, `tests/M7/fixes/item2/`, on the composite's parameter cube, against a version that rebuilds each spaxel's model on its own channels (not adopted, my decision: more code for differences of about 1%).
  - Fluxes corrected for extinction: identical. Observed lines: within 0.3%. Single PAHs: within 1%, except in one spaxel each (1.7% for 6.21 µm, 2.0% for 11.24 µm).
  - Complexes: the 3.3, 6.2, 11.3, 12.6 and 17 µm ones within 0.7%; the 7.7 µm one differs by more than 1% in 20 of 219 spaxels, up to 25% in (22, 20), where 7.42 µm lies in a gap of the spectrum. There the other version, like the PAH table, interpolates the extinction across the gap, up to 62% too high in the four worst spaxels, where the map is within 0.3% of a fine grid.
  - A complex is NaN where only part of its PAHs were fitted: 59 of 278 spaxels at 7.7 µm, 24 of 475 at 17 µm, 5 of 178 at 6.2 µm, 1 of 274 at 11.3 µm and 1 of 455 at 12.6 µm.
  - From the parameter cube alone (`cases.py`), every map runs, and a missing inparfile or optfile and an unknown name stop with clear errors; the map of a line that no spaxel was fitted with is NaN everywhere.
  - Time: one observed map of the composite, [Ne II], 56–67 s (44–47 s of CPU).
  - The parameter cube's header: every array of the benchmark's and R2's products is identical, and only the header's third-axis keywords go (no-fit hook).
- **The narrow [Ne V] 14.32 and [O IV] 25.89 µm at 0 in the composite's north-west (2026-12-16, my request), no fit.** Mac, `tests/M7/maps/nw_lines/nw_lines.py`, on the composite fit (z = 0.0163, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`), in spaxels (17, 18), (16, 19) and (18, 19), where VGRAD is +115, +104 and +135 km/s.
  - The observed lines, fitted with one Gaussian, lie at −91, −95 and −90 km/s ([Ne V]) and −70, −76 and −54 km/s ([O IV]), with errors of 8–20 km/s: 180–225 km/s bluer than VGRAD. [Ne II] 12.81 µm and H₂ S(1) lie within 9 km/s of VGRAD.
  - Their FWHM is 260–340 km/s. The narrow component is fixed at VGRAD with the instrumental width (135 and 202 km/s) and ends at 0; the broad one takes the line, at its smallest width (385 and 578 km/s) in all but two cases: 399 km/s for [Ne V] in (17, 18), and in (18, 19) a [Ne V] that ends 3,510 km/s wide at its blue limit and fits the continuum.
  - In (17, 18) and (16, 19) both lines also have a blue wing, to about −1,500 ([Ne V]) and −1,200 km/s ([O IV]), which no component fits.
  - Where VGRAD is above 90 km/s, the narrow [Ne V] is 0 in 55 of 75 fitted spaxels and [O IV] in 23 of 77; where it is below −50 km/s, in 1 of 124 and 0 of 127.
- **`PAH_TAU` at its upper limit (2026-12-15, my request), code `dafa247`.** The composite fit's 513 spaxels (z = 0.0163, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, `default_opt.cafe`, no photometry), counted on the Mac (`tests/M7/fixes/pah_tau/pah_tau_counts.py`), and 5 of them refitted on starlight from the same parents with the limit at 20 and at 5 (about 22–40 free parameters).
  - `PAH_TAU` ends above 5 in 113 spaxels (112 outer, one at 0.6″), 99 of them with only ch3 and ch4, of the 198 such spaxels; above 10 in 31, all with only ch3 and ch4, 3.0–4.9″ from the nucleus; at 20 in 2, (2, 16) and (3, 17).
  - Refits of (2, 16), (3, 17), (3, 18), (28, 17) and (28, 16), which had ended at 14.0–20. The limit of 20 reproduces the composite fit. With the limit at 5, `PAH_TAU` ends at 4.96–5.00 in all five; χ² changes by −1.2%, +6.3%, +8.4%, −0.2% and 0.0%, and (28, 17) and (28, 16) are no longer accepted. (2, 16)'s parent, (3, 17), had itself ended at 20; from it, the limit-5 fit of (2, 16) did not converge, so its result here starts from (3, 17)'s limit-5 fit.
  - The corrected fluxes fall by 5 to 1,000 times for nearly all lines (H₂ S(1) in (3, 17): 1.1×10⁻¹⁵ to 1.5×10⁻¹⁸ W/m²) and by 7 to 2,200 times for the PAHs. The observed fluxes of [Ne II], [Ne III], H₂ S(1) and [S III] change by at most 4%; those of weak lines and single PAHs by up to a few times.
  - The dust temperatures are in order in all the refits.
- **Channel correlation and the stitching S/N (2026-12-10, my request).** Mac, no code change (`tests/M7/stitch_sn/correlation.py`), on the strip's and the benchmark cube's unstitched spectra. Per band and spaxel, windows of 128 channels with a cubic removed as the continuum; the lines of `inpars_jwst_nirspec-miri_SB_and_AGN.ini` masked within ±0.002 λ (its H recombination lines ±0.01 λ, for the AGN's broad lines), every other line of the SB_and_AGN tables within ±0.0007 λ. f(k) = the scatter of means of k neighbouring channels / (the channel scatter / √k), divided by the f(k) the same steps give on white noise, since removing the cubic takes out scatter on large scales (0.98, 0.95, 0.89 and 0.77 at k = 2, 4, 8 and 16).
  - Known truth: noise smoothed by a [¼, ½, ¼] kernel gives 1.31, 1.50, 1.59 and 1.60 at k = 2, 4, 8 and 16, for 1.29, 1.47, 1.56 and 1.59 expected.
  - The scatter about the continuum is 2–8 times CRETA's error (median per band), so structure (residual fringes, weak features) adds to the noise in most spectra.
  - f does not level off by k = 16 in most bands. Median over spaxels at k = 16: 1.2–3.4 by band over all spectra; 1.3–3.7 by band in the spectra dominated by noise (S/N per channel below 15, 56 band spectra), 1.87 for NIRSpec and 2.07 for MIRI. The bands of one instrument differ by up to about 3 times (MIRI; NIRSpec 2 times), so one factor per instrument does not describe them; no factor describes every number of channels.
  - Each join's S/N divided by f (`join_sn_corrected.py`; 273 joins in the strip, 350 in the benchmark): with one factor of 2, with each band's f(16), or with one factor of 3.7, the only join below 3 is the strip's x = 20 ch1-short / G395H (S/N 3.14 before; 1.57, 2.16 and 0.85). The next lowest is 14.1 (the strip's x = 5 ch1-medium / ch1-short; 3.8 with 3.7); the benchmark's lowest is 36.1.
  - My decision (2026-12-11): one fixed factor of 2, applied to each band's median error (brief, CRETA decisions).
- **Stitching: a join set to 1 when either band's overlap median is within 3 errors of 0, with the errors doubled for the channel correlation, and the first band with data as the reference of a spaxel without the reference band (2026-12-10 and 2026-12-11, my decisions), commit `b53f50b`.** Mac, no fit.
  - Synthetic bands with known truth (`tests/M7/stitch/stitch_unit.py`; the expected outcome computed from the generated data, independently of CRETA), the same bands in the grid's and the single extraction's layouts: 12 of 12 pass. A band at 0.5 errors from 0 sets its join to 1; two bands at 250–330 errors are applied (1.2); two bands at 3.5 and 3.7 errors are applied, although their combined S/N (2.5) is below 3; a band at exactly 0 with no scatter (error 0) sets its join to 1. With the reference band empty, the first band becomes the reference, and the stitched levels are 1, 1, 2/1.1 and 4/2.2, as expected; with the reference band present, it stays the reference.
  - The strip and the benchmark cube's joins (`tests/M7/stitch_sn/join_medians.py`): only the strip's x = 20 ch1-short / G395H is set to 1, with G395H's median at 28.1 errors and ch1-short's at 1.57 (8.4×10⁻⁶ Jy, error 5.3×10⁻⁶ Jy). Every other join has both bands at least 9.3 errors from 0 (the strip's x = 5 ch1-medium / ch1-short); in the benchmark, at least 21.6.
  - The strip, re-extracted: the unstitched flux, errors, wavelengths and DQ are identical, and only spaxel x = 20 changes: NIRSpec is no longer scaled by 0.081 (G140H, G235H and G395H by 0.994, 0.990 and 1). 9 spaxels without ch1-short take the first band with data as their reference (ch1-long, ch2 or ch3), with the same result, since they have no band before ch1-short.
  - The benchmark cube, extracted with a copy of the code at `5279e2d` and with the change: every extension identical (`FLUX`, `ERR`, `FLUX_ST`, `ERR_ST`, `DQ`, `WAVE`, `BAND_NAME`); no rule acts on it.
- **`fit_cube` with failing spaxels (2026-12-10, my decision), commit `732e806`.** Mac, no fit (the no-fit stub), the M6 benchmark cube with `inpars_jwst_nirspec-miri_AGN.ini`. A test hook (`tests/M7/failures/fail_stub.py`) makes the brightest spaxel, (x = 2, y = 2), and the level-2 spaxel (2, 1) fail, and records the parent each spaxel is given. With `ncores` 1 and 3 (`fail_check.py`):
  - both runs finish, list the two failed spaxels with their errors, fit the 23 others and leave the two unfitted; no init file is written, since the brightest spaxel failed;
  - every spaxel gets the parent expected, computed independently: the 7 other level-2 spaxels, whose parent failed and which have no neighbour fitted before, start from the inpars; (2, 1)'s children (2, 0), (1, 0) and (3, 0) start from (1, 1), (1, 1) and (3, 1), the brightest of their neighbours fitted in level 2;
  - the two runs' parcubes are identical.
  - Without failures, with one process (now level by level), against a copy of the code at `5279e2d`: the same parent for all 25 spaxels, identical parcube values, and the init file written.
- **The composite-cube grid, ch3's field (2026-12-10, my decision).** `grid_plan.py` with the extent set by ch3's three bands: 31 × 33 spaxels of 0.3″ (9.3″ × 9.9″) centred on the nucleus, 1,023 spaxels. 146 have all 15 bands, 240 some bands (not only ch4) with no gap between them, 112 a gap, 255 only ch4, and 270 none.

#### Commands

**Mac** (from `/Users/tanio/pywork/cafe_work/`; CRETA writes into the current folder)

```
env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python tests/M7/composite_plan/run_strip.py /Users/tanio/Sync/pywork/CAFE strip   # the strip's extraction
cd tests/M7/composite_plan && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE:../../M6/hooks CAFE_TEST_HOOK=nofit_stub ~/miniforge3/envs/cafe-dev/bin/python strip_nofit.py /Users/tanio/Sync/pywork/CAFE strip/NGC7469_strip_GridExt_25x1_s0.3as_cube.fits strip_nofit > logs/strip_nofit.txt   # fit_cube on the strip, no fit
cd tests/M7/composite_plan && ~/miniforge3/envs/cafe-dev/bin/python -I grid_plan.py /Users/tanio/pywork/cafe_work/data/mast/202611/cubes_nirspec+miri/NGC7469/   # the grid's plan
cd tests/M7/sequencer && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python sequence_check.py /Users/tanio/Sync/pywork/CAFE   # the sequencer
cd tests/M7/pah_gaps && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE:../parobj ~/miniforge3/envs/cafe-dev/bin/python pah_check.py /Users/tanio/Sync/pywork/CAFE > pah_check.log   # G25, G27
cd tests/M7/ctype2 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python ctype_check.py /Users/tanio/Sync/pywork/CAFE > ctype_check.log   # G26
cd tests/M7/edge_rule && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore negative_flux_rule.py <cube> [<x> ...] > <log>   # the negative-flux rule (strip: x = 19 20 21; benchmark: none)
cd tests/M7/stitch && ~/miniforge3/envs/cafe-dev/bin/python -I join_sn.py <cube> <S/N listed below> [<x> ...]   # each join's ratio and S/N, as CRETA computes them
cd tests/M7/stitch && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore stitch_unit.py > logs/stitch_unit.txt   # the stitching rules on synthetic bands
mkdir -p tests/M7/stitch/benchmark_<before|after> && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python tests/M6/benchmark/make_cube.py <checkout> NGC7469_nucleus_grid_params.txt ../../M7/stitch/benchmark_<before|after>/   # the benchmark cube with the code before (a copy at 5279e2d) and after
cd tests/M7/stitch && ~/miniforge3/envs/cafe-dev/bin/python -I stitch_compare.py <cube before> <cube after>   # stitching factors before and after
cd tests/M7/stitch_sn && ~/miniforge3/envs/cafe-dev/bin/python -I correlation.py /Users/tanio/Sync/pywork/CAFE/CAFE/tables <cube> [<cube> ...] > logs/correlation.txt   # the channel correlation f(k) per band
cd tests/M7/stitch_sn && ~/miniforge3/envs/cafe-dev/bin/python -I join_sn_corrected.py <cube> [<cube> ...] > logs/join_sn_corrected.txt   # each join's S/N with the correlation factors compared
cd tests/M7/stitch_sn && ~/miniforge3/envs/cafe-dev/bin/python -I join_medians.py <cube> [<x> ...]   # each join's band medians in errors (the stitching rule)
tests/M7/stitch_sn/negative_rule_runs.sh   # the strip and the benchmark cube with a copy of the committed CRETA (checkout_HEAD) and with the working tree
env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python tests/M7/composite_plan/run_strip.py /Users/tanio/Sync/pywork/CAFE ../stitch_sn/strip_<factor|band_rule>   # the strip with the combined S/N rule and with the band rule
mkdir -p tests/M7/stitch_sn/benchmark_<factor|band_rule> && cd tests/M6/benchmark && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python make_cube.py /Users/tanio/Sync/pywork/CAFE NGC7469_nucleus_grid_params.txt ../../M7/stitch_sn/benchmark_<factor|band_rule>/   # the benchmark cube with each rule
cd tests/M7/g29 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore g29_check.py <checkout> ../stitch/strip_after/NGC7469_strip_GridExt_25x1_s0.3as_cube.fits ../g27/inputs/strip_x0_ch4only_cube.fits <before|after> > logs/g29_<before|after>.txt   # G29, before (a copy at 91349d7) and after
cd tests/M7/parcube && ~/miniforge3/envs/cafe-dev/bin/python -I make_input.py ../../M6/reference_run/inputs/NGC7469_nucleus_GridExt_5x5_s0.3as_cube.fits inputs/<isolated|children|empty_band>_cube.fits [isolated|empty_band]   # G30's failing cases
cd tests/M7/parcube/<run> && env PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=<checkout>:/Users/tanio/pywork/cafe_work/tests/M6/hooks CAFE_TEST_HOOK=nofit_stub ~/miniforge3/envs/cafe-dev/bin/python -W ignore ../parcube_run.py <checkout> <cube> <inpars file name> > run.log   # G30, no fit
cd tests/M7/parcube && ~/miniforge3/envs/cafe-dev/bin/python -I parcube_check.py <failing-case run>=<its cube> [...] <run before>,<run after> [...]   # G30's checks
cd tests/M7/parcube/<r2_before|r2_after> && env PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=<checkout>:/Users/tanio/pywork/cafe_work/tests/M6/hooks CAFE_TEST_HOOK=nofit_stub ~/miniforge3/envs/cafe-dev/bin/python -W ignore ../spec_run.py <checkout> > run.log   # G30: R2's parameter cube, no fit
cd tests/M7/parcube && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE:. ~/miniforge3/envs/cafe-dev/bin/python -W ignore parobj_check.py /Users/tanio/Sync/pywork/CAFE <strip cube> > logs/parobj_check.txt   # G30: the parameter objects against cafe_helper.py at 91349d7
cd tests/M7/parcube/<benchmark|r2>_eps_<before|after> && env PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE:/Users/tanio/pywork/cafe_work/tests/M6/hooks CAFE_TEST_HOOK=nofit_stub ~/miniforge3/envs/cafe-dev/bin/python -W ignore ../<parcube_run.py /Users/tanio/Sync/pywork/CAFE <benchmark cube>|spec_run.py /Users/tanio/Sync/pywork/CAFE> $PWD/../inpars_eps/<inpars>_eps05.ini > run.log   # G30: the parameter cube with EPSPEAK_LIN and EPSPEAK_PAH at 0.5
cd tests/M7/g27 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE:. ~/miniforge3/envs/cafe-dev/bin/python -W ignore g27_check.py /Users/tanio/Sync/pywork/CAFE > logs/g27_check.txt   # G27, no fit
cd tests/M7/g27 && ~/miniforge3/envs/cafe-dev/bin/python -I make_input.py ../composite_plan/strip/NGC7469_strip_GridExt_25x1_s0.3as_cube.fits inputs/strip_x0_ch4only_cube.fits   # G27's fit input
cd tests/M7/failures/<run> && env PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg PYTHONPATH=<checkout>:/Users/tanio/pywork/cafe_work/tests/M6/hooks:/Users/tanio/pywork/cafe_work/tests/M7/failures CAFE_TEST_HOOK=fail_stub CAFE_TEST_FAIL="2,2;1,2" ~/miniforge3/envs/cafe-dev/bin/python -W ignore ../fail_run.py <checkout> <ncores> > run.log   # fit_cube with failing spaxels, no fit (CAFE_TEST_FAIL="" for none)
cd tests/M7/failures && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore fail_check.py /Users/tanio/Sync/pywork/CAFE "2,2;1,2" run_n1 run_n3   # the failure runs' checks
cd tests/M7/composite_plan && ~/miniforge3/envs/cafe-dev/bin/python -I grid_plan.py /Users/tanio/pywork/cafe_work/data/mast/202611/cubes_nirspec+miri/NGC7469/ ch3-short ch3-medium ch3-long   # the ch3-field grid's plan
cd tests/M7/composite && ~/miniforge3/envs/cafe-dev/bin/python -I joins_report.py logs/grid_extraction.txt grid/NGC7469_ch3field_GridExt_31x33_s0.3as_cube.fits > logs/joins_report.txt   # the grid's joins
cd tests/M7/composite && ~/miniforge3/envs/cafe-dev/bin/python -I composite_report.py run logs/composite_fit.txt ../../M6/reference_run/inputs/NGC7469_nucleus_GridExt_5x5_s0.3as_cube.fits ../../M6/reference_run/screen_n5_quasar /Users/tanio/Sync/pywork/CAFE/CAFE/inp_parfiles/inpars_jwst_nirspec-miri_SB_and_AGN.ini > report/composite_report.txt   # the composite test's report
cd tests/M7/composite/nan_check && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore nan_model.py /Users/tanio/Sync/pywork/CAFE ../run/ch3field_no_ch4only_cube.fits ../run/ch3field_no_ch4only_cube/ch3field_no_ch4only_cube_parcube.fits <x> <y>   # G33: a spaxel's model at its stored parameters and with COO_TMP at 40 K, no fit
cd tests/M7/fixes/g32 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python g32_model.py <checkout> ../../composite/run/ch3field_no_ch4only_cube.fits ../../composite/run/ch3field_no_ch4only_cube/ch3field_no_ch4only_cube_parcube.fits models_<old|new>.npz <x,y,parameter x,parameter y> ...   # G32, no fit (old: the copy of 8e143c2's CAFE, ../head_8e143c2)
cd tests/M7/fixes/g32 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python partial_window.py /Users/tanio/Sync/pywork/CAFE ../../composite/run/ch3field_no_ch4only_cube.fits   # G32: the spectra with part of 8.5-11 um
cd tests/M7/fixes/tmp_limits && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore tmp_limits_check.py /Users/tanio/Sync/pywork/CAFE ../../composite/run/ch3field_no_ch4only_cube.fits ../../composite/run/ch3field_no_ch4only_cube/ch3field_no_ch4only_cube_parcube.fits 15,16,15,16 12,4,12,4 17,23,17,22 21,0,21,0 > tmp_limits_check.txt   # the dust-temperature limits
cd tests/M7/fixes/broad_cap && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore broad_cap_check.py <checkout> ../../composite/run/ch3field_no_ch4only_cube.fits <inpars file name>   # the broad components' FWHM cap
cd tests/M7/fixes/brightest && ~/miniforge3/envs/cafe-dev/bin/python -I brightest_summary.py brightest_SB_and_AGN.json brightest_AGN.json   # the brightest spaxel's attempts
cd tests/M7/fixes/first_step && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python first_step_counts.py <cube> 0.0163 <run folder> <parcube> <log> >> first_step_counts.txt   # first-step stops and kept temperatures (the composite; screen_n5_quasar)
cd tests/M7/fixes/xscale && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore start_model.py /Users/tanio/Sync/pywork/CAFE ../../composite/run/ch3field_no_ch4only_cube.fits ../../composite/run/ch3field_no_ch4only_cube/ch3field_no_ch4only_cube_parcube.fits <x> <y> <parent x> <parent y>   # a child's model at its parent's values
cd tests/M7/scheduling && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python make_subcube.py ../composite/run/ch3field_no_ch4only_cube.fits subcube.fits   # the scheduling test's cube, its levels and parents
cd tests/M7/scheduling && ~/miniforge3/envs/cafe-dev/bin/python -I compare_runs.py <run> <run>   # the scheduling test's parcubes and parents
cd tests/M7/fixes/timing && ~/miniforge3/envs/cafe-dev/bin/python -I eval_times.py ../../../M6/reference_run/screen_n5 ../../../M6/reference_run/screen_n5_quasar ../../composite/run ../brightest/brightest_SB_and_AGN.json   # time per evaluation on both machines
cd tests/M7/fixes/timing && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python estimate_times.py ../../composite/run/ch3field_no_ch4only_cube.fits ../../composite/logs/composite_fit.txt   # the composite's time with each spaxel started when its parent is fitted
cd tests/M7/fixes/tau_limit && ~/miniforge3/envs/cafe-dev/bin/python -I tau_counts.py ../../composite/run/ch3field_no_ch4only_cube/ch3field_no_ch4only_cube_parcube.fits 15 16 4.2 5 10 20 100   # the composite's optical depths above each limit
cd tests/M7/composite && ~/miniforge3/envs/cafe-dev/bin/python -I joins_report.py logs/grid_rerun_extraction.txt grid_rerun/NGC7469_ch3field_GridExt_31x33_s0.3as_cube.fits > logs/joins_report_rerun.txt   # the rerun grid's joins
cd tests/M7/composite && ~/miniforge3/envs/cafe-dev/bin/python -I composite_report.py rerun_fit logs/composite_rerun_fit.txt ../../M6/reference_run/inputs/NGC7469_nucleus_GridExt_5x5_s0.3as_cube.fits ../../M6/reference_run/screen_n5_current /Users/tanio/Sync/pywork/CAFE/CAFE/inp_parfiles/inpars_jwst_nirspec-miri_SB_and_AGN.ini > report/composite_rerun_report.txt   # the rerun's report
cd tests/M7/fixes/retries && ~/miniforge3/envs/cafe-dev/bin/python -I retry_counts.py ../../composite/rerun_fit ../../composite/rerun_fit/ch3field_no_ch4only_cube.fits 0.0163 CIR=450,CLD=70,COO=24,WRM=14,HOT=3.5,STR=1.6,STB=2,DSK=10   # attempts without error bars in the composite rerun
cd tests/M7/fixes/retries && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python pick_spaxels.py ../../composite/rerun_fit ../../composite/rerun_fit/ch3field_no_ch4only_cube.fits 0.0163 selection.json   # the reference-wavelength rule's test spaxels
cd tests/M7/fixes/ref_rule && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore param_check.py <checkout> params_<label>.json [rule]   # the rule, no fit (checkout_766e3cd, and the working tree with rule)
cd tests/M7/fixes/ref_rule && python3 refit_compare.py rerun_cube_run.json refits/refit_<x>_<y>.json ...   # the rule's refits against the composite rerun
cd tests/M7/fixes/eval_limit && ~/miniforge3/envs/cafe-dev/bin/python -I eval_limit.py rerun_cube_run.json ch3field_no_ch4only_cube.fits ch3field_no_ch4only_cube_parcube.fits /Users/tanio/Sync/pywork/CAFE/CAFE/inp_parfiles/inpars_jwst_nirspec-miri_SB_and_AGN.ini > eval_limit.txt   # the composite rerun's fits stuck at the evaluation limit (copies of the rerun's files from starlight)
cd tests/M7/fixes/retry_rules && env PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python pick_stuck.py ../eval_limit/stuck_fits.json ../eval_limit/ch3field_no_ch4only_cube.fits 0.0163   # the retry test's spaxels (spaxels.txt)
cd tests/M7/fixes/retry_rules && python3 compare_stuck.py ../eval_limit/rerun_cube_run.json refits/refit_<x>_<y>.json ...   # the retry test's refits against the composite rerun
cd tests/M7/fixes/retry_rules && ~/miniforge3/envs/cafe-dev/bin/python -I compare_identical.py <single|cube> <reference run> <new run>   # R2 and the central 5 x 5 against their references, apart from times and labels
cd tests/M7/fixes/retry_rules/<continue|narrow> && python3 ../continue/compare_continue.py ../../eval_limit/rerun_cube_run.json <previous refits folder> <x,y> ...   # the continued retries against the rerun and the previous test
cd tests/M7/composite && ~/miniforge3/envs/cafe-dev/bin/python -I composite_report.py final_fit logs/composite_final_fit.txt ../../M6/reference_run/inputs/NGC7469_nucleus_GridExt_5x5_s0.3as_cube.fits ../../M6/reference_run/screen_n5_current /Users/tanio/Sync/pywork/CAFE/CAFE/inp_parfiles/inpars_jwst_nirspec-miri_SB_and_AGN.ini > report/composite_final_report.txt   # the final composite fit's report
cd tests/M7/composite && ~/miniforge3/envs/cafe-dev/bin/python -I compare_runs.py <the rerun's cube_run.json> final_fit > report/composite_final_vs_rerun.txt   # spaxel by spaxel against the rerun (its cube_run.json is kept on starlight)
cd tests/M7/maps/<output folder> && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE ~/miniforge3/envs/cafe-dev/bin/python -W ignore ../maps_test.py /Users/tanio/Sync/pywork/CAFE <fitted cube> <parcube> 0.0163 /Users/tanio/Sync/pywork/CAFE/CAFE/inp_parfiles/inpars_jwst_nirspec-miri_SB_and_AGN.ini > maps_test.log   # the map test
cd tests/M7/fixes/g40 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore tau_zero.py <checkout> ../../composite/final_fit > tau_zero.txt   # G40's failing case
cd tests/M7/fixes/g40 && python3 compare_refits.py refits ../../composite/final_fit/cube_run.json refits ../../composite/final_fit/ch3field_no_ch4only_cube/ch3field_no_ch4only_cube_parcube.fits > compare_refits.txt   # G40: the 33 refits against the composite's fits (with `cube` and two cube_run.json: two fits of a cube)
cd tests/M7/fixes/g34_g39 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore g37_check.py <checkout> <fitted cube> <parcube> <inpars file>   # G37 and G35: a component cube and its header
cd tests/M7/fixes/g34_g39 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore spectrum_test.py <checkout> <label>   # R2's continuum cube; `compare <label> <label>` compares two
cd tests/M7/fixes/item3 && ~/miniforge3/envs/cafe-dev/bin/python -I compare_references.py <cube|single> <reference run> <new run>   # the benchmark's central 5 x 5 or R2 in two runs, spaxel by spaxel
cd tests/M7/fixes/item2 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore make_maps.py <checkout> <parcube> <inpars file> <output folder> > make_maps.txt   # the flux maps of the composite and their times (compare_maps.py: against the other version's)
cd tests/M7/fixes/item2 && <the same environment> make_profcube.py <checkout> <fitted cube> <parcube> <inpars file> <output file>   # G38 and G39: the component cubes (compare_profcubes.py, gap_reference.py: against each spaxel's own model)
cd tests/M7/fixes/item2 && <the same environment> name_check.py <checkout> <fitted cube> <parcube> <z> <inpars file> > name_check.txt   # a feature's name in make_profcube; cases.py: the maps from a parameter cube alone
cd tests/M7/maps/nw_lines && <the same environment> nw_lines.py <checkout> <fitted cube> <parcube> <inpars file> nw_lines.png 17,18 16,19 18,19   # [Ne V] and [O IV] in the north-west
cd tests/M7/fixes/item3 && ./g41_check.sh   # G41: the component cubes against each spaxel's own model, with the composite's stored parameters and with the refits (g41_residual.py: what remains)
cd tests/M7/fixes/item3 && <the same environment> features_check.py <checkout> <composite cube> <benchmark cube> <R2 spectrum> > features_check.txt   # the absorption rule's reach, no fit
cd tests/M7/fixes/item3 && ~/miniforge3/envs/cafe-dev/bin/python -I compare_refits.py <g42|features> <composite cube_run.json> <parcube> <composite cube>   # the refits of G42 and of the absorption rule against the code before them (g42_lines.py: the broad components' widths and the north-west)
cd tests/M7/fixes/nw_cl2 && ~/miniforge3/envs/cafe-dev/bin/python -I add_planes.py <parcube> parcube_cl2.fits g_ClII_143678N g_NeV_143217B_Peak   # [Cl II]: its planes in the composite's parameter cube (start_check.py: two checkouts' fit setups; compare.py and observed.py: the refits)
cd tests/M7/fixes/part3/test && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore make_parmaps.py <checkout> <fitted cube> <parcube> <inpars file> <output folder/> COO WRM HOT STB DSK > <log>   # the continuum components' maps (cases.py <checkout> <fitted cube> <parcube's folder/> <parcube's file>: other maps and the stops)
cd tests/M7/fixes/part3/test && <the same environment> component_cubes.py <checkout> <fitted cube> <parcube> <inpars file> component_cubes.fits   # their component cubes
cd tests/M7/fixes/part3/test && <the same environment> checks.py <checkout> <fitted cube> <parcube> <inpars file> maps/ <cubes component_cubes.fits|gaps 0 1|nucleus>   # the flux densities against the cubes, the old normalisation in gap spaxels, the nucleus's integrals
cd tests/M7/fixes/part3/test && <the same environment> all_spaxels.py <checkout> <fitted cube> <parcube> <inpars file> maps/ component_cubes.fits > all_spaxels.txt   # the integrated maps in every spaxel (outliers.py <parcube>: the spaxels brighter than the nucleus)
cd tests/M7/fixes/part3/stages && <the same environment> stage_check.py <stage's checkout> <fitted cube> <parcube> <draft's maps/> <output folder/> <1|2>   # each commit's state against the final code's maps
cd tests/M7/maps/round3 && <the same environment> component_figures.py <checkout> <fitted cube> <maps folder/> ../final/figures/round3   # their figures
cd tests/M7/fixes/pah_tau && ~/miniforge3/envs/cafe-dev/bin/python -I pah_tau_counts.py ../../composite/final_fit 5 10 > pah_tau_counts.txt   # PAH_TAU's counts in the composite fit
cd tests/M7/fixes/pah_tau && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore compare_refits.py <checkout> ../../composite/final_fit > compare_refits.txt   # its refits
cd tests/M7/composite && ~/miniforge3/envs/cafe-dev/bin/python -I composite_report.py final_refit logs/composite_final_refit.txt ../../M6/reference_run/inputs/NGC7469_nucleus_GridExt_5x5_s0.3as_cube.fits ../../M6/reference_run/screen_n5_current /Users/tanio/Sync/pywork/CAFE/CAFE/inp_parfiles/inpars_jwst_nirspec-miri_SB_and_AGN.ini > report/composite_refit_report.txt   # the composite refit's report
cd tests/M7/composite && ~/miniforge3/envs/cafe-dev/bin/python -I compare_runs.py final_fit/cube_run.json final_refit > report/composite_refit_vs_final.txt   # the refit spaxel by spaxel against the last fit
cd tests/M7/composite/refit_checks && ./g41_refit.sh > g41_check.txt   # G41's check on the refit (../../fixes/item3/g41_check.py with the repository's code; make_parmaps.py and outliers.py as for the continuum components' maps)
cd tests/M7/maps/round4 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore make_maps.py <checkout> <parcube> <inpars file> maps   # the refit's line and PAH maps (dust_planes_own.py <checkout> <fitted cube> <parcube> <inpars file>: the dust components at 6 and 15 um)
cd tests/M7/maps/round4 && <the same environment> parameter_figures.py <checkout> <fitted cube> <parcube's folder/> <parcube's file> ../final/figures/round4 <parameters|dust>   # the parameter and dust figures (../../fixes/item2/round2_figures.py maps <parcube> ../final/figures/round4: the line and PAH figures; ../round3/component_figures.py: the continuum components' figures)
cd tests/M7/maps/round4 && <the same environment> spaxel_figure.py plot <checkout> <fit folder> <png>   # spaxel (20, 3) drawn by each fit's own code (dafa247's CAFE exported with git archive); `spaxel_figure.py combine` puts the two side by side and lists the parameters that changed
cd tests/M7/maps/round5 && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=<checkout> ~/miniforge3/envs/cafe-dev/bin/python -W ignore error_maps.py <maps|checks> <checkout> <fitted cube> <parcube> <inpars file> maps/ [fluxes [<feature> ...]]   # the ERROR and SNR images: the maps, then their checks (compare_draft.py <parcube> maps/ <earlier maps/>: against an earlier draft)
cd tests/M7/maps/round5 && ~/miniforge3/envs/cafe-dev/bin/python -W ignore error_figures.py maps/ ../final/figures/round5   # their figures
```

**quasar** (the runs started from the work folder, then `~/cafe_work/`, now `/data/tanio/cafe_work/`; each one with `nohup setsid env PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1`, `/usr/bin/time -v` and `~/.conda/envs/cafe-dev/bin/python`, as in the brief's quasar commands)

```
cd /data/tanio/cafe_work && PYTHONPATH=/home/tanio/Sync/pywork/CAFE python tests/M7/composite/run_grid.py /home/tanio/Sync/pywork/CAFE grid > tests/M7/composite/logs/grid_extraction.txt   # the grid's extraction
cd /data/tanio/cafe_work/tests/M6/reference_run && CAFE_PYTHON=~/.conda/envs/cafe-dev/bin/python ./run_checkout.sh screen_n5 /home/tanio/Sync/pywork/CAFE d8b66be 5   # the benchmark cube, renamed screen_n5_quasar
cd /data/tanio/cafe_work/tests/M7/composite/run && PYTHONHASHSEED=0 PYTHONPATH=/home/tanio/Sync/pywork/CAFE:/data/tanio/cafe_work/tests/M6/hooks:/data/tanio/cafe_work/tests/M7/composite CAFE_TEST_HOOK=composite_recording python ../composite_fit.py /home/tanio/Sync/pywork/CAFE 267704c ../grid/NGC7469_ch3field_GridExt_31x33_s0.3as_cube.fits 31 > ../logs/composite_fit.txt   # the composite test
cd /data/tanio/cafe_work && PYTHONPATH=/home/tanio/Sync/pywork/CAFE python tests/M7/composite/run_grid.py /home/tanio/Sync/pywork/CAFE grid_rerun > tests/M7/composite/logs/grid_rerun_extraction.txt   # the rerun's extraction
```

**starlight** (the work folder, `~/cafe_work/`)

```
cd ~/cafe_work/tests/M7/g27/fit && env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=$HOME/Sync/pywork/CAFE $HOME/miniconda3/envs/cafe-dev/bin/python ../g27_fit.py $HOME/Sync/pywork/CAFE > ../g27_fit.log   # G27 and G28: the ch4-only fit with its products and plot
cd ~/cafe_work/tests/M7/fixes && ./run_tests.sh   # G33 (the copies of 8e143c2's CAFE without and with the change: g33_refit.py from the composite parents, g33_start.py at (12, 4)'s values), G32's fit of (17, 23) and the skipped-spaxel test, at most 6 at a time
cd ~/cafe_work/tests/M7/fixes/brightest && env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=$HOME/Sync/pywork/CAFE /usr/bin/time -v ~/miniconda3/envs/cafe-dev/bin/python brightest_fit.py $HOME/Sync/pywork/CAFE 1bac10a ../../composite/run/ch3field_no_ch4only_cube.fits $HOME/Sync/pywork/CAFE/CAFE/inp_parfiles/inpars_jwst_nirspec-miri_<SB_and_AGN|AGN>.ini brightest_<SB_and_AGN|AGN>.json > brightest_<SB_and_AGN|AGN>.log 2>&1   # the brightest spaxel alone
cd ~/cafe_work/tests/M7/fixes/xscale && env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=<copy> ~/miniconda3/envs/cafe-dev/bin/python xscale_refit.py <copy> 1bac10a_<default|jac> ../../composite/run/ch3field_no_ch4only_cube.fits ../../composite/run/ch3field_no_ch4only_cube/ch3field_no_ch4only_cube_parcube.fits 25 12 24 13 refit_25_12_<default|jac>.json > refit_25_12_<default|jac>.log 2>&1   # (25, 12) without and with x_scale='jac' (copies checkout_1bac10a and checkout_1bac10a_xscale)
cd ~/cafe_work/tests/M7/scheduling && ./run_sched.sh <prefix>   # the scheduling test: 1 and 3 processes, without and with failing parents, two runs at a time
cd ~/cafe_work/tests/M7/fixes/brightest && env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=$HOME/Sync/pywork/CAFE ~/miniconda3/envs/cafe-dev/bin/python brightest_fit.py $HOME/Sync/pywork/CAFE <commit> ../../composite/run/ch3field_no_ch4only_cube.fits <inpars file> <record json> > <log> 2>&1   # the brightest spaxel with the SB_and_AGN file and the AGN starting values (../starts/inpars_SB_and_AGN_with_AGN_starts.ini), and with the committed file
cd ~/cafe_work/tests/M7/fixes/onion_tau && ./run_items.sh <label>   # the chain refit with the optical depths' limit (and that round's other runs)
cd ~/cafe_work/tests/M7/fixes/g33 && env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=<checkout> ~/miniconda3/envs/cafe-dev/bin/python <g33_start.py|g33_refit.py> <checkout> <label> ../../composite/run/ch3field_no_ch4only_cube.fits ../../composite/run/ch3field_no_ch4only_cube/ch3field_no_ch4only_cube_parcube.fits <12 4|25 12 24 13> clip/<record json> > clip/<log> 2>&1   # starting values outside the new limits, without and with moving them inside (checkout_noclip, the working tree)
cd ~/cafe_work/tests/M6/reference_run && ./run_checkout.sh screen_n5_current $HOME/Sync/pywork/CAFE 766e3cd 5 $HOME/Sync/pywork/CAFE/CAFE/inp_parfiles/inpars_jwst_nirspec-miri_AGN.ini   # the benchmark cube with the current code
cd ~/cafe_work/tests/M7/composite/rerun_fit && env PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=$HOME/Sync/pywork/CAFE:$HOME/cafe_work/tests/M6/hooks:$HOME/cafe_work/tests/M7/composite CAFE_TEST_HOOK=composite_recording /usr/bin/time -v ~/miniconda3/envs/cafe-dev/bin/python ../composite_fit.py $HOME/Sync/pywork/CAFE 766e3cd ../grid_rerun/NGC7469_ch3field_GridExt_31x33_s0.3as_cube.fits 8 > ../logs/composite_rerun_fit.txt 2>&1   # the composite rerun
cd ~/cafe_work/tests/M7/composite/final_fit && <the rerun's environment> ../composite_fit.py $HOME/Sync/pywork/CAFE dafa247 ../grid_rerun/NGC7469_ch3field_GridExt_31x33_s0.3as_cube.fits 8 > ../logs/composite_final_fit.txt 2>&1   # the final composite fit
cd ~/cafe_work/tests/M7/fixes/ref_rule && ./run_refits.sh $HOME/Sync/pywork/CAFE   # the rule's refits of 10 composite spaxels (spaxels.txt), at most 8 at a time
cd ~/cafe_work/tests/M7/fixes/retry_rules && ./run_refits.sh $HOME/Sync/pywork/CAFE   # the retry test's refits of stuck composite fits (spaxels.txt), at most 8 at a time
cd ~/cafe_work/tests/M7/fixes/retry_rules/<continue|narrow> && ./run_refits.sh $HOME/Sync/pywork/CAFE   # the continued retries' refits (spaxels.txt), at most 8 at a time
cd ~/cafe_work/tests/M6/baseline_rerun && ./run_fit.sh <label> <checkout> <commit> R2   # R2 with a given checkout (head248e65a, retry, keep05defe3, blue300: the reference since 1dafc01)
cd ~/cafe_work/tests/M6/reference_run && ./run_checkout.sh <label> <checkout> <commit> 5 <checkout>/CAFE/inp_parfiles/inpars_jwst_nirspec-miri_AGN.ini   # the central 5 x 5 with a given checkout (retry_n5, keep05defe3_n5, blue300_n5: the reference since 1dafc01)
cd ~/cafe_work/tests/M7/fixes/g40 && ./run_all.sh <checkout>   # G40: the 33 refits (spaxels.txt), the central 5 x 5 and R2
cd ~/cafe_work/tests/M7/fixes/item3 && ./run_all.sh   # G41, the absorption rule and G42: the composite refits (spaxels_g41.txt, spaxels_features.txt, spaxels_g42.txt), R2 and the central 5 x 5
cd ~/cafe_work/tests/M7/fixes/nw_cl2 && ./run_refits.sh $HOME/Sync/pywork/CAFE   # [Cl II]: the three north-west spaxels (spaxels.txt)
cd ~/cafe_work/tests/M7/fixes/pah_tau && ./run_refits.sh <checkout>   # 5 composite spaxels with PAH_TAU's upper limit at 20 and at 5
cd ~/cafe_work/tests/M7/composite/final_refit && <the rerun's environment> ../composite_fit.py $HOME/Sync/pywork/CAFE 26c2ba4 ../grid_rerun/NGC7469_ch3field_GridExt_31x33_s0.3as_cube.fits 8 > ../logs/composite_final_refit.txt 2>&1   # the composite refit
```
