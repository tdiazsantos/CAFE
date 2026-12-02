# CAFE and CRETA — history

The history of CAFE and CRETA on my fork's `dev` branch: the change log by milestone, the bugs, and the records of the tests. `PROJECT_BRIEF.md` holds the goal, the plan, the decisions and the open items; `DESIGN.md` describes the code as it is. The steps taken only to make the tests possible are in the work folder's `tests/TEST_LOG.md`.

Pointers to "Decisions", "Biases", "Commands" and "Awaiting my OK" lead to the brief; pointers to "GOALS bugs found after M2" lead to "Bugs" below.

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

### M1 — Code comparison (no code changes)

1. **Snapshot** *(done 2026-11-04)*. In the pre-sync repo, branch `local-wip-2026-11` (commit `135aa70`, parent `f50bd6e`) holds my 25 modified tracked files exactly as they were, including the 7 tracked `.pyc` files. No untracked files; not pushed.
2. **Comparison setup** *(done 2026-11-04)*. In the work folder: a clone of the fork at `cmp/fork-master` (fork master), with remotes `upstream` and `presync` (push disabled for both), and worktrees `cmp/goals-master` (GOALS master) and `cmp/local-wip` (`local-wip-2026-11`). Nothing was written into the pre-sync repo. The `presync` remote was called `legacy` and pointed to `/Users/tanio/Sync/pywork/CAFE` until the freeze (2026-11-06).
3. **Compare the `.py` files** of GOALS master, my fork and my local version: the diffs, read line by line. This includes the check that the `d60a4be` reformat changes no behaviour, by comparing ASTs after normalising the `trapz`/`simps` renames *(done 2026-11-04: identical)*.
4. **Report the differences, then STOP.** For each difference: what changed, and the findings on it (severity, file:line, evidence).

**Exit:** wait for my decision on what happens next. *(Decided 2026-11-05; the next steps are under "Decisions".)*

### Freeze (end of M1) *(complete 2026-11-06)*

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

## Change log

Until 2026-11-27, DESIGN.md's introduction listed the changes on `dev`:

> This describes my fork's **`dev`** branch: GOALS-survey/CAFE `master` plus the changes of 2026-11-14 to 2026-11-15 (up to `1fc4f5a`), 2026-11-16 to 2026-11-18 (up to `c071ab1`) and 2026-11-19 (up to `688a02a`), all listed at the end. The parts outside the first of these come from a first read of GOALS `master` @ `39e298b`, not a full review. Keep it current as the code changes.

### M2 — Bugs in the synced version (GOALS), 2026-11-06

Fixed on GOALS `master` through my PRs (bug numbers of the M2 bug list), and merged into `dev` with `c2915e9` (2026-11-14).
- PR #100 (merge `3147e2a`):
  - `151ea38` (#1): CRETA uses `np.nan` instead of `np.NaN`.
  - `360d6e3` (#2): `'snr'` is `fit_cube`'s default fitting pattern.
  - `a0c8cf5` (#3): a fit that reaches `max_nfev` gives a warning instead of stopping.
  - `c6d6245` (#4): `read_spec` applies `wave_min` and `wave_max`.
  - `7221d60` (#5): `plot_cafefit` reads the `'gamma'` key.
  - `40cac7c` (#9): CRETA's paths get their missing trailing slash.
- PR #101 (merge `788be50`):
  - `a2d2ba1` (#8): `cafe_grinder` lets lmfit's own error through.
  - `ae383a7` (#12): CRETA filters hidden files without editing the list it loops over.
  - `357303c` (#14): `grainEQTemp` raises a clear error instead of calling ipdb.
  - `f76a4c0` (#17): raw strings for the temperature labels in `cafeplot`.
- PR #102 (merge `ca10c84`):
  - `02fae32` (#13): the PAH peak's lower bound when `EPSPEAK_PAH` is set.
  - `74385d6` (#6): the fitting-sequence image sums all wavelength channels.
  - `f3d81f2` (#7): a line's strength is saved as an integrated flux in W m⁻².

### M3 — My local changes, 2026-11-14 to 2026-11-15

#### Changes on `dev`, 2026-11-14 to 2026-11-15

My local changes brought in, and the GOALS bugs fixed on `dev` along the way (G numbers as in "Bugs"). DESIGN.md describes each where it applies.
- `6d62e73`, `b51b5b9`: `read_spec(flux_scale=…, ignore_DQ=…)`.
- `b95e58f`: `fitParsErr` in the `.asdf`.
- `2263c17`: extinguished and intrinsic profiles in the continuum cube; `fCon` → `fCON`.
- `2063569`: the continuum cube is built on the fit's model grid with the photometry.
- `44f0d34`: `fFTS0` in `CompFluxes_0`.
- `ee33a5d`: the fit figure's y-range includes the photometry.
- `d7f07bb`: photometric weights R₀·Δλ/λ in the fit.
- `88d648b` (G3): `synphot` converts the model to f_λ on a copy, not in place once per filter.
- `39c930a` (G1): `read_phot` sorts the photometry by wavelength.
- `1f6bca0`: the spectral error floor, `SPEC_UNC_FLOOR`.
- `476c6ef`: the normalisation in `cafe_grinder` (replaces my local `norm_factor`).
- `be4201c`: CRETA's `stitch_band`, the reference band for stitching.
- `5c7085a`, `56b4c75` (G4): CRETA's grid and PSF-grid photometry pass the celestial WCS.
- `d41e6b1` (G7): `pyplot.get_cmap` for the grid plot colours.
- `1e66caf` (G8): the grid aperture centres come from the aperture.
- `82539c1` (G6): the grid keeps the PSF cubes out of its data file list and loads them in the order of `cubes`.
- `744dc2a` (G9): the grid measures the PSF cubes with the data's aperture, `r_ap`.
- `8177bb6` (G5): `parameter_file=False` raises a `ValueError`; the keyword-only path is removed.
- `1fc4f5a` (G12): the single extraction's metadata records the background annulus from the parameter file.
- `2297264`: `singleExtraction` names the background annulus `bkg_ann_r_in`, `bkg_ann_width`.
- `5b0b051`: CRETA's stitching reference and grid centres are named by what they hold.
- `2ae9cb4`: the fit driver's normalisation, floor and weight variables are named by what they hold.
- `7f2988c`: the `.asdf` parameter-error loop variable is `par`.

### M4 — Fitting a JWST spectrum alone, 2026-11-16 to 2026-11-19

#### Changes on `dev`, 2026-11-16 to 2026-11-18

DESIGN.md describes each where it applies.
- `672749d` (replaces `d6bd782`): `check_fit_pars` fixes the parameters that no longer affect the model.
- `93a90dc` (G14): `grain_totemissivity` interpolates between the grid temperatures that bracket T.
- `4ab23ea`: non-overlapping dust temperature ranges in the shipped inpars files except IIZw096; COO starts at 40 K in the two AGN files.
- `c071ab1`: `flux0` is the median of the 20 channels around the reference wavelength.

#### Changes on `dev`, 2026-11-19

DESIGN.md describes each where it applies.
- `3fd7e7e` (G15): `mask_spec` keeps channels with flux < 0.
- `5e70c62`: `init_feats` estimates a line's peak from its Gaussian profile over the channels within 1 FWHM, above a continuum that avoids the other candidate lines.
- `688a02a`: `flux0` is the median |flux| of its 20 channels, so channels < 0 cannot make it ≤ 0.

### M5 — Fits with real photometry, since 2026-11-19

#### Changes on `dev` since `688a02a`

- `a1ff60a`: CRETA takes an aperture's DQ over the pixels the aperture covers, not its whole bounding box.
- `9e8ccd5`: each line gets the resolving power of the band its data come from.
- `5f3a533`: `bandname` is an optional last keyword of `CAFE_param_generator`.
- `173f758`: the SB_and_AGN inpars file lists the G140H and G235H resolving-power tables.
- `fb585da`: a band in the data without a resolving-power table stops the fit with an error.
- `076adbd`: carbon grains sublimate at 1750 K instead of the silicates' 1400 K.
- `9ffc4b7`: in the shipped inpars files, free optical depths start at 0.1, `DSK_TAU` is fixed at 0 and `HOT_TMP`'s upper bound goes from 1027.2 K to 1750 K.
- `72e9edd`: `DSK_TAU` is free from 0.1, with an upper bound of 0.5, wherever DSK is free.
- `9017022`: CRETA: a per-plane background annulus for point sources, out to the field's edge.
- `2818075`: CRETA: point-source cones scale with the PSF's FWHM, per instrument.
- `2383c67`: CRETA: a fixed-width background ring for point sources that fits the field.
- `6e7aee1` (G16): `get_model_fluxes` no longer stops with a `NameError` when `PAH_FLX = 0` with lines.
- `95aef4d`: `read_phot` refuses repeated labels, widths other than 0 and points beyond 1000 µm rest.
- `52ac944`: `read_phot`'s messages say what the checks are for.
- `71ae6e1` (G17): `read_phot` reads a photometry file with a single point.
- `fd0ebbf`: comments describe intent, not current choices; `read_phot`'s `filter_widths`.
- `8468f03`: CRETA centres each instrument's cubes on their own data.
- `ee068a1`: fixes to the per-instrument centring of `8468f03`.
- `712ca70`: CRETA's single extraction checks its stitching ratios (`stitch_check`).
- `7c08580`: the stitching ratio's S/N comes from the scatter of the flux.
- `a220844`: CRETA's printed messages say what the code expects.
- `0fa77e5`: `dustgrainfunc`'s custom-SED error says what `sourceType` must be.
- `657f29d` ((c)): `inpars_jwst_nirspec-miri_AGN.ini` heats HOT with the AGN, as `inpars_jwst_miri_AGN.ini` does.
- `ed12ff2`: `inpars_jwst_nirspec-miri_SB_and_AGN.ini` heats HOT with the AGN, as the two AGN files do.
- `c2c4e64`: `HOT_TMP`'s upper limit is 1521.3 K in the seven shipped inpars files, and their comment `_HOT_TMP = 571.6 -> <HOT_TMP> = 1250K` is removed.
- `e7689df`: CRETA: in NIRSpec cubes, point-source apertures keep `user_r_ap` and `r_ann_in` at every wavelength; MIRI keeps the MRS FWHM law.
- `527e70a`: the shipped single-extraction parameter files describe `point_source` and `lambda_ap` with the README's wording.
- `ac4724d`: in the six shipped inpars files that `4ab23ea` changed, `COO_TMP` and `WRM_TMP` are back to GOALS master's lines (0 to ∞, with master's starting values); `HOT_TMP` keeps its 200 K lower bound.
- `efb5fdb`: in the three NIRSpec + MIRI inpars files, `ICE3_TAU`, `ICE6_TAU`, `HAC_TAU` and `CORV_TAU` are free from 0.1, between 0 and 2.
- `8c4a471`: in the same three files, `CO2_TAU` is free from 0.1, between 0 and 2.
- `29b082e`: the same three files fit only the prominent lines, from four new tables (`lines.H_recombination_prominent.txt`, `lines.molecular_prominent.txt`, `lines.atomic_prominent_SB.txt`, `lines.atomic_prominent_AGN.txt`).
- `4052193`: in the same three files, He I 1.0833 has a broad component in the SB line table and O I 1.1290 is back in the AGN one; the five absorption optical depths can reach 5; in `inpars_jwst_nirspec-miri_AGN.ini`, broad components can reach a FWHM of 5000 km/s.

## Bugs

- **G numbers:** the GOALS bugs found after M2, in GOALS `master` (`ca10c84`) as well as in `dev`. Their fixes went only into `dev`.
- **#1–#18:** the M2 bug list (`reports/M2_bug_list_2026-11-06.md` in the work folder, items a1–a18). The fixes went to GOALS `master` through my PRs #100–#102 and reached `dev` with the merge `c2915e9` (2026-11-14).
- **(a)–(c):** the findings of the NIRSpec + MIRI fits of 2026-11-19 (M5 test records).
- **b1–b11:** the bugs only in my local changes (the same report, part b).

### G bugs

| Bug | What | Status | Fixing commit(s) | Where the fix is planned |
|---|---|---|---|---|
| G1 | `read_phot` keeps the file order; unsorted photometry truncates the model grid | fixed 2026-11-14 | `39c930a` | — |
| G2 | `make_profcube`'s `'Feat'` branch cannot run | open; deferred 2026-11-14 (dead code, not in the normal workflow) | — | M7 (dead code) |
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

### M2 bug list

| Bug | What | Status | Fixing commit (GOALS PR) | Where the fix is planned |
|---|---|---|---|---|
| #1 | CRETA uses `np.NaN`, removed in NumPy 2 | fixed 2026-11-06 | `151ea38` (#100) | — |
| #2 | `fit_cube`'s default `pattern=None` fails | fixed 2026-11-06 | `360d6e3` (#100) | — |
| #3 | One spaxel at `max_nfev` stops the whole cube fit | fixed 2026-11-06 (a warning; the refit loop handles it) | `a0c8cf5` (#100) | — |
| #4 | `read_spec` ignores `wave_min` and `wave_max` | fixed 2026-11-06 | `c6d6245` (#100) | — |
| #5 | `plot_cafefit` reads `'width'`; `save_asdf` writes `'gamma'` | fixed 2026-11-06 | `7221d60` (#100) | — |
| #6 | The cube's fitting-order "SNR image" is a flux sum over 10 channels | partly fixed 2026-11-06 (a sum over all channels) | `74385d6` (#102) | the SNR image itself: M6 |
| #7 | The line `'strength'` in the `.asdf`: wrong width factor, mixed units | fixed 2026-11-06 (W m⁻²) | `f3d81f2` (#102) | — |
| #8 | `cafe_grinder`'s bare `except` hides or misreports lmfit's errors | fixed 2026-11-06 | `a2d2ba1` (#101) | — |
| #9 | CRETA's trailing-slash lines discard their result | fixed 2026-11-06 | `40cac7c` (#100) | — |
| #10 | `setup.py` allows NumPy 1.x; CAFE needs NumPy ≥ 2 | open; deferred 2026-11-06 | — | M7 (packaging) |
| #11 | `check_fit_pars` uses an absolute 10⁻⁵ tolerance at lower bounds | fixed 2026-11-15 by the normalisation: the tolerance is now relative to the median \|flux\| | `476c6ef` | — |
| #12 | CRETA's hidden-file loops remove items from the list they loop over | fixed 2026-11-06 | `ae383a7` (#101) | — |
| #13 | The PAH peak's lower bound uses `1.*` instead of `1.+` | fixed 2026-11-06 | `02fae32` (#102) | — |
| #14 | A live `ipdb.set_trace()` in `dustgrainfunc.py` | fixed 2026-11-06 (a clear error instead) | `357303c` (#101) | — |
| #15 | `NPROC` is read but never used | open; deferred 2026-11-06 | — | M6 |
| #16 | `Spectrum1D` is deprecated in specutils 2 | open; deferred 2026-11-06 | — | not planned |
| #17 | Invalid `'\,'` escapes in `cafe_lib.py` | fixed 2026-11-06 | `f76a4c0` (#101) | — |
| #18 | Packaging: `setup.py` lacks `asdf` and `scikit-learn`, and lists `ipykernel` | open; deferred 2026-11-06 | — | M7 (packaging) |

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
  - Stays for the dead-code clean-up (my decision, 2026-11-14).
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
  - Approved 2026-11-15.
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
- **G14: the dust emissivity jumps in temperature** (logged 2026-11-17; found in M4 stage 2). `grain_totemissivity` (`dustgrainfunc.py`, non-FASTTEMP branch) interpolates log j linearly in log T between the two grid temperatures nearest to T (`np.argsort(tdiff)[:2]`), not the two that bracket T. The grid (`cafe_helper.py`: `geomspace(33, 1780, 30) − 30`) is not uniform in log T, so in part of each interval the code extrapolates from the pair on one side, and j jumps where the pair changes, at T = √(T₍ᵢ₋₁₎T₍ᵢ₊₁₎): 28 temperatures. Median jump over R1's observed range: a factor 17 at 6.35 K, 46% at 12.5 K, 13% at 19.1 K, 5% at 26.6 K, 1% at 56 K, 0.2% at 649.5 K. Fits stop on the jumps (M4 stage 2: R2's HOT_TMP at 649.49 K; R1's lowest χ² with COO_TMP at 6.35 K). Same code and grid in GOALS `master` (`ca10c84`). Failing case: `tests/M4/emissivity_jumps.py` (work folder). *(Fixed on `dev` 2026-11-18, commit `93a90dc`, approved 2026-11-18; test `tests/M4/test_G14_emissivity.py`. No PR to GOALS.)*
- **G15: `mask_spec` drops every channel with flux < 0** (logged 2026-11-19; first noted 2026-11-18, see "Biases"). Both branches (cube, `cafe_lib.py:91`; 1-D, `:104`, at `84dc4c1`) add `(data.fluxes < 0)` to the mask, which was never intended. In a faint spectrum or spaxel whose noise reaches below 0, the fit sees only the channels where the noise is positive and fits data biased high, more so the fainter the source. Same code in GOALS `master` (`ca10c84`, `cafe_lib.py:90`, `:103`). Failing case and test in `tests/mask_spec/` (work folder): at S/N 1 per channel `mask_spec` dropped 16% of the channels and the level fitted to the rest was 1.29× the truth (2.02× at S/N 0.5, 1.03× at S/N 2, 1.00 from S/N 5 up); three CAFE fits of a faint synthetic spectrum (S/N 1) gave a continuum 1.23–1.28× the truth before the fix and 0.95–0.99× after. *(Fixed on `dev` 2026-11-19, commit `3fd7e7e`, approved 2026-11-19. No PR to GOALS.)*
- **G16: `get_model_fluxes` stops with a `NameError` when `PAH_FLX = 0` and lines are in the fit** (logged 2026-11-24; found by reading, from the W2246 test's finding 3).
  - With the PAH component off, `extPAH` was set only when `comps` was True (`cafe_lib.py:872` at `c946aab`).
  - But `fLIN = extPAH ×` the Gaussians (`:1013`) needs it in both paths, so the fit's objective (`comps=False`) raised `UnboundLocalError`.
  - Same code in GOALS `master` (`ca10c84`, `cafe_lib.py:873`). No shipped file sets `PAH_FLX = 0`.
  - Fix: `extPAH = 1` in that branch for both paths, as the `comps=True` path already set it. So with PAH_FLX = 0 the lines are not dimmed, in both paths.
  - Failing case and test in `tests/pah_flx_zero/` (work folder), on a noiseless synthetic continuum with one line, PAH_FLX = 0:
    - before the fix: the `NameError`;
    - after it: the `comps=False` model equals the sum of the `comps=True` components exactly; fPAH = 0; extPAH = 1; fLIN equals the line's unextincted Gaussian exactly;
    - with `PAH_FLX = 1`, the model is bit-identical before and after.
  - *(Fixed on `dev` 2026-11-24, commit `6e7aee1`; approved 2026-11-25. No PR to GOALS.)*
- **G17: `read_phot` stops on a photometry file with a single point** (logged 2026-11-25; found by reading).
  - `np.genfromtxt` returns a 1-D array for one row, so `tab[:,1]` raised an `IndexError` (`cafe.py:676` at `52ac944`).
  - Same code in GOALS `master` (`ca10c84`, `cafe.py:643–644`).
  - Fix: `np.atleast_2d`, which makes it one row of five columns.
  - Failing case and test in `tests/read_phot_checks/` (work folder):
    - before: an `IndexError` for a single valid point, and for a single point whose width the checks should refuse;
    - after: the single point reads with its exact values (0.75 µm, 2.5e-5 Jy, 1e-6 Jy at z = 1), the single bad point raises the width `ValueError`, and the five-point file reads exactly as before.
  - *(Fixed on `dev` 2026-11-25, commit `71ae6e1`; approved 2026-11-25. No PR to GOALS.)*
- **G18: the single extraction's "contains all NaNs" warning tests one plane per band** (logged 2026-11-27; found in the stitching-check test).
  - `final_apers` (`creta.py:422–437` at `712ca70`) collects plane j of each band, j being the aperture's index, since `apers` is planes × apertures. The check then reads `final_apers[i]` as band i's spectrum.
  - So it reports band i as all NaN when that one plane is NaN, and says nothing when other planes are NaN. In the test, ch1-medium with 42 of 486 planes flagged was reported as all NaN.
  - Same code in GOALS `master` (`ca10c84`, `creta.py:411–422`). Not acted on.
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

### M2 — Bugs in the synced version (GOALS) *(first round done 2026-11-06: PR #100 merged, fork `master` synced; physics decisions #6, #7, #11, #13 deferred. Second round done 2026-11-06: PR #101 merged. Last round: PR #102 merged 2026-11-06. **M2 done.**)*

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

### M3 — My local changes *(approved 2026-11-14; plan in `reports/M3_plan_2026-11-14.md`. **M3 complete 2026-11-15.**)*

- **Group 1 (I/O and products) done 2026-11-14** on `dev`, 4 commits `6d62e73`..`2263c17` (with the co-author trailer):
  - 1a `read_spec(flux_scale=…)`;
  - 1b `read_spec(ignore_DQ=…)`, fixed to `np.zeros_like(masks)`;
  - 1c `fitParsErr` in the `.asdf`;
  - 1d extinguished and intrinsic contcube profiles, with distinct keys and `'fCON'`.
  - 1e (`read_cretacube` `nz`, no effect) skipped as planned.
  - Tests in `tests/M3/` (work folder) all pass; failing cases first, including the local version for 1b and 1d.
  - Shown to me hunk by hunk under the review rule (CLAUDE.md §2). Approved 2026-11-14 and pushed with my OK (`8e0291b`→`f45a02b`).
- **Group 2 (photometry) done 2026-11-14** on `dev`, after my decision on D2 (option C). 4 commits `2063569`..`d7f07bb` (with the co-author trailer):
  - 2a: the contcube is built on the fit's model grid with photometry (`make_profcube` passes the fit's `phot_dict`);
  - 2b: `fFTS0` in `CompFluxes_0`;
  - 2c: the `cafeplot` y-range includes the photometry;
  - 2d + 2e (one commit, so that no step leaves the weights computed but unused): the weights R₀·Δλ/λ (option C), computed once per fit in `cafe_grinder` in five lines with `np.gradient`, applied in `chisquare`.
  - Tests in `tests/M3/` (work folder) all pass. The failing cases were run first, including the local un-sort on NumPy 1.26.
  - Commits 1–3 approved 2026-11-14. Commit 4 redone the same day under CLAUDE.md §8: it was `57a8bf7`, with the 47-line `calc_phot_weights`. The weights are the same bit for bit in 2,001 cases, on NumPy 2.5.4 and 1.26.2.
  - Simplification check of groups 1–2 (2026-11-14): nothing else in the ported lines has a simpler form worth a change. Left as they are: `ignore_DQ == True` (1b; the file's own idiom, as `trim == True`) and the named `fFTS_0` (2b; like its neighbours `fDST_0`, `fSRC_0`).
  - Real fits with photometry (2026-11-14): the tutorial spectrum with `inpars_jwst_miri_AGN.ini` and 5 points (the 3 test points plus the 2 FAKE points of my notebook; `inputs/phot5_obs.txt`).
    - With the shipped `photometry_opt.cafe` (`DoFilter = True`): broken by GOALS bug G3. The fit drove the model to about 0 (spectral χ²/N = 1.6×10⁷; model photometry 0).
    - Also run with `DoFilter = False` (`inputs/opt_fitphot.cafe`), so that group 2 is tested end to end. Spectral χ²/N = 20,690, as in the fixture fit without photometry (≈ 21,000). Weights 870–2,300.
    - In that fit, the photometry adds 8.4×10⁵ to χ², against 2.0×10⁸ from the spectrum (0.4%), so the spectrum still decides the fit. The model is 18× and 109× below PACS70 and PACS160 (cold and cirrus dust are fixed to 0 in this inpars file), and 2.5–2.9× above the two near-IR points. This is the error-floor question under "Awaiting my OK".
  - New commit 4 approved 2026-11-14. Not pushed. The G3 and G1 fixes are on `dev` (see "GOALS bugs found after M2"). Group 3 waits for my go-ahead.
- **Spectral error floor** (my decision 2026-11-15, see "Decisions") on `dev`, commit `1f6bca0` (with the co-author trailer):
  - `cafe_grinder` hands `chisquare` the spectral uncertainties sqrt(unc² + (f·F)²), with F the observed flux and f = `SPEC_UNC_FLOOR` from `[FIT OPTIONS]`: 0.01 in the three shipped opt files, and 0.01 for opt files without the option. `check_fit_pars` and the products keep the quoted uncertainties.
  - Test `tests/M3/test_spec_unc_floor.py` (synthetic, no fit): failing case first, 6 of 23 checks fail on `31d84a7` (the fit got the quoted errors whatever the floor, and the opt files had no such option); after the change, 23/23 pass.
  - The M3 suite (1a–1d, 2a–2c, 2de, G1, G3) passes, and the smoke test imports 18/18.
  - Synthetic known-truth fit with `photometry_opt.cafe` (floor 0.01 from the opt file): the parameters, parcube, contcube, `.asdf`, `_fitpars.ini`, figure and PAH table are identical to the work-folder variant at 1% run on the code before the change. The line table has the same rows; two empty rows (lines not fitted) come out in a different order, as they already did between the earlier runs.
  - Recovery at 1% (true mismatch 1.5%): COO_TMP +0.9%, WRM_TMP +1.4%, COO_TAU −8.5%, WRM_TAU +3.4%, STB_TAU −4.2%; far-IR bands (70–250 µm) / truth 0.982–0.995. Photometry's share of χ² 10.5%; spectral χ²/N 1.53 with the floored errors.
  - Approved 2026-11-15, with the fallback kept (opt files without the option get 0.01).
- **Group 3 (`norm_factor` and #11, D3a–e) started 2026-11-15:** D3 shown to me (options, current behaviour, recommendation). `dev` pushed with my OK (`f45a02b`→`1523059`). Decided 2026-11-15 (see "Decisions"); two commits, `fit_spec` then `fit_cube`, each shown and approved before the next.
  - Done as **one commit, `476c6ef`** (with the co-author trailer): `fit_spec` and `fit_cube` both fit through `cafe_grinder`, so the simplest form (CLAUDE.md §8) is one change there, which covers both, `init_parcube` and the neighbour initialisation. `cafe_grinder` divides the spectrum and photometry by the spectrum's median |flux|, scales the line/PAH peaks (value, min, max) and `cont_profs['flux0']` to match, and scales the peaks (with stderr) and `flux0` back after the fit, with a 7-line helper `scale_peaks`. Everything outside the fit stays physical.
  - Test `tests/M3/test_normalisation.py` (synthetic, no fit): failing case first, 17 of 33 checks fail on `6e81bfe`; after the change, 33/33 pass. Tests 2de and `test_spec_unc_floor.py` adapted to the normalised fit (their stubs now give `cont_profs` and a `Parameters` object, and expect the data divided by n). The M3 suite and the smoke test (18/18) pass.
  - Inputs (`scale_inputs.py`): for the tutorial spectrum at k = 10⁻⁴, 10⁴ and 1.0000001, what the fit sees equals k = 1 to 2×10⁻¹⁶ (spectrum, errors, `flux0`) and 10⁻¹³ (initial values); the bounds are identical.
  - 1D fits at k = 10⁻⁴, 1, 10⁴: χ²/N 21,723, 21,880, 21,687 (before: 77,611, 21,659, 23,950); line/PAH peaks at 0: 6, 7, 6 (before: 57, 8, 8). The products agree exactly with profiles rebuilt from the physical spectrum (contcube vs compdict fCON, ratio 1.0).
  - Cube (`cube_scale.py`, the 3×3 M1 grid cube) at k = 10⁻⁴, 1, 10⁴: all 9 spaxels fit in each. The first spaxel's MIN/MAX are identical across k (parcube fully physical); the other spaxels' bounds differ by ~10⁻³, because they are set around their neighbours' results, which differ.
  - The fits at different k are not identical, although their inputs agree to rounding: the fit amplifies rounding-level differences (see "Biases", 2026-11-15). A repeat at k = 1 is bit-identical; k = 1.0000001 gives STB_FLX 3.7×, COO_TMP +13%, peaks 5.4% (median), χ²/N −1.4%. So the fit is independent of the source's flux level in its inputs, not in its fitted values.
  - Approved 2026-11-15 with a wording change: the comment says the fit does not depend on the source's flux level (it said "flux units"), and the helper's docstring says the peaks are in Jy. Amended as `476c6ef` (it was `91475a3`, not pushed); the amended hunk is shown to me before the push.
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
  - Approved 2026-11-15. Next: fix G4 on `dev`; G5 and G6 stay logged for later (my decision, 2026-11-15).
- **G4 fixed on `dev`** (my request, 2026-11-15): commit `5c7085a`; tests and the two further grid failures it uncovered (G7, G8) under "GOALS bugs found after M2". Approved 2026-11-15. Not pushed.
- **`dev` pushed** 2026-11-15 with my OK (`7880a8d`→`beb8cf6`, the 5 commits shown to me).
- **The M3 list is done, apart from the `DESIGN.md` update** (checked 2026-11-15 against `reports/M3_plan_2026-11-14.md`): groups 1–5 done (1e skipped as planned), D1–D8 decided, and the spectral error floor added.
- **The grid extraction runs in `cafe-dev`** (my request, 2026-11-15): G7, G8 and the PSF-path half of G4 fixed on `dev`, 3 commits `56b4c75`, `d41e6b1`, `1e66caf` (with the co-author trailer); details and tests under "GOALS bugs found after M2". Approved 2026-11-15. Not pushed.
- **`DESIGN.md` updated for all M3 changes** (2026-11-15, the last M3 step): the opt-file option, `read_spec`/`read_phot`, the normalisation, error floor and photometric weights in `cafe_grinder`, the products, a new section on CRETA's extraction and stitching (with the photutils dependence), and a list of the M3 commits. Updated again 2026-11-15 with G6, G9 and G5 and the cube flow's "M4 target" (my request). Waiting for my review. Not pushed.
- **Before M3 is marked complete: G5 and G6** (my request, 2026-11-15).
  - G6 fixed on `dev`, commit `82539c1`, approved 2026-11-15. G9 fixed, commit `744dc2a` (a typo fix: `r` was meant to be `r_ap`). G5 option (a), commit `8177bb6` (my decision). Details under "GOALS bugs found after M2". G9 and G5 wait for my approval. Not pushed.
  - The "CRETA aperture-correction path" item (G10, G11 and G11's two related problems) stays open, to be fixed and tested end to end together once CRETA's PSF cubes are found (my decision, 2026-11-15).
  - `dev` pushed 2026-11-15 with my OK (`beb8cf6`→`1926c7b`, 12 commits).
  - G12 fixed on `dev`, commit `1fc4f5a` (my request, 2026-11-15); details under "GOALS bugs found after M2". `DESIGN.md`'s M3 list gets it. Approved 2026-11-15.
  - Naming rule (CLAUDE.md §9, my decision 2026-11-15) applied: `r_in` and `width` in `singleExtraction` renamed `bkg_ann_r_in` and `bkg_ann_width`, commit `2297264` (8 lines; no change in behaviour), approved 2026-11-15. The generic names that M3's commits introduced were listed with proposed names ("Awaiting my OK"); decided 2026-11-15 (see "Decisions") and applied, one commit per file area:
    - CRETA, commit `5b0b051`: `ref_band` and `stitchSpectrum`'s `ref` → `stitch_ref_idx`; `ratio` → `band_to_ref_multiplier`; `xx, yy` → `x_center_pix, y_center_pix`. Tests: the five real extractions (`single_all`, `single_all_ch1s`, `single_gap`, `grid_all`, `grid_all_ch1s`) give the same files as on `45a06f8` (FITS data and metadata, `.csv`, parameter-file copy), and `test_stitch_band.py` passes 26/26.
    - `5b0b051` (CRETA) approved 2026-11-15, with `1fc4f5a` (G12).
    - First CAFE commits (`dd2c22e`, `b4d547a`, both bit-identical on the seeded real fit) replaced the same day under the naming rule's addition (my decision): `par` stays `par`; `scale_peaks` takes `spec_norm_factor` and divides by it; `wave` and `R_0` stay, with the original comment. History rewritten from `5b0b051` (local commits only).
    - `a763bd4` (`scale_peaks` dividing by `spec_norm_factor`) replaced the same day (my decision): `scale_peaks(params, scaling_factor)` multiplies the peaks (value, bounds, stderr) by `scaling_factor`; the calls are `scale_peaks(params, 1 / spec_norm_factor)` going in and `scale_peaks(result.params, spec_norm_factor)` coming back; `par` stays. History rewritten again from `5b0b051` (local commits only). Its seeded run had moved the fit's end point; that run used the fake-photometry setup, so it showed only that the fit moved, not which end point is better (CLAUDE.md §10).
    - CAFE fit driver, commit `2ae9cb4` (`cafe.py`): `factor` → `scaling_factor` (`scale_peaks`); `norm` → `spec_norm_factor`, `k, v` → `comp_name, comp_flux0`, `floor` → `spec_unc_floor`, `spec_fit` → `spec_with_unc_floor`, `s` → `spec_phot_sort_idx`, `dl` → `spec_phot_delta_wave` (`cafe_grinder`); `par`, `wave` and `R_0` stay. The arithmetic is as before the renames.
    - CAFE output, commit `7f2988c` (`cafe_io.py`, was `b113094`, approved 2026-11-15): `p` → `par` in the `fitParsErr` comprehension.
    - Static check (`static_names.py`; stdlib `ast`, `symtable`, `tokenize`, as no linter is installed) of `scale_peaks`, `cafe_grinder`, `save_asdf`, `stitchSpectrum`, `singleExtraction` and `gridExtraction`: no undefined names, no leftover old names, no shadowing by an M3 name, and every M3 name bound once. In `cafe_grinder`, `spec` and `phot` are rebound on purpose to their normalised copies (the caller's dicts are not changed, except that `phot['weight']` is written into the caller's photometry dict before the rebinding; nothing in the products uses it), and `params` as before M3. The other hits are older code: G13 (below); `gridExtraction` reads `PSF_all` before it is set (G10, in the aperture-correction item); keyword arguments overwritten from the parameter file (API clean-up); local `time`, `user`, `preprocess` and a local import of `drude_int_fluxes` shadowing module names; generator-expression variables reusing loop-variable names.
    - Functional check against `45a06f8` (setup: `NGC7469_SingleExt_r1.5as_MIRI.dat`, z = 0.0163; shipped `inpars_jwst_miri_AGN.ini` and `photometry_opt.cafe`; the 5 fake points of `inputs/phot5_obs.txt`: IRAC1 3.55 µm 0.08 ± 0.008 Jy, PACS70 30 ± 3 Jy and PACS160 15 ± 1.5 Jy (synthetic M3 test points), FAKE1 2.5 µm 0.08 ± 0.01 Jy and FAKE2 32 µm 3.0 ± 0.2 Jy (from my notebook's `NGC7469_phot.dat`); 92 parameters free at the end; `PYTHONHASHSEED=0`): all 7 products bit-identical (`rename_compare.py`, 7/7). The synthetic M3 suite passes, 0 FAIL lines. Smoke test: 0 failed.
    - `2ae9cb4` approved 2026-11-15.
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
  - Both hunks approved 2026-11-14. Not sent to GOALS (no more GOALS PRs; CLAUDE.md §2). Cherry-picked onto `dev` as `88d648b` (G3) and `39c930a` (G1), with the same changed lines.
  - The local branch is deleted; it was never pushed. Its worktree folder `cmp/GOALS-photometry-fixes` is detached at `c0bd2c6` and kept until I OK its removal. *(Removed 2026-11-27 with my OK: it held nothing that is not on `dev`, where its two commits are `88d648b` and `39c930a`.)* The draft PR text in `reports/` is obsolete.
  - On `dev` (`39c930a`): all M3 tests plus G1 and G3 pass (69 checks, with 2de and G3 also in `cafe-legacy`). Smoke test: 18/18, unchanged.
  - Real fit on `dev` with `photometry_opt.cafe` and the 5 points: it converges in 4,296 steps. Spectral χ²/N = 21,060; model photometry 0.27, 0.24, 3.41, 1.32 and 0.11 Jy.
  - With the D2 weights, the photometry adds 1.08×10⁶ to a χ² of 2.04×10⁸ (0.5%). Compared with the same fit without weights (on the GOALS branch), the photometry's unweighted χ² falls from 1,130 to 948, and the spectral χ² rises by 1.7%. The far-IR points are still 22× and 131× above the model: the error-floor question, and cold and cirrus dust are fixed to 0 in this inpars file.

#### Results recorded with the commands

**M3 shared fixture and tests** (work folder; code on `PYTHONPATH`, `cafe-dev`)
- **Result 2026-11-14:** all four tests pass. Smoke test: 18/18 (`logs/smoke_dev_M3g1.txt`).
- **Group 2 tests:**
  - Result 2026-11-14 on `d7f07bb`, after the redo of commit 4: all 8 M3 tests pass (54 checks), and test 2de also in `cafe-legacy`. Smoke test: 18/18, the same output as group 1 (`logs/smoke_dev_M3g2b.txt`).

#### Settled entries of "Awaiting my OK"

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

### M4 — Fitting a JWST spectrum alone *(approved 2026-11-16; **closed 2026-11-19**)*

- **Important finding (logged 2026-11-15): the fit does not converge to a unique minimum.** In the tutorial fit (`476c6ef`), inputs that differ only by rounding (2×10⁻¹⁶) move STB_FLX by 3.7×, COO_TMP by 13% and the line/PAH peaks by ~5% (median), while a repeat is bit-identical (see "Biases", 2026-11-15).
  - Fit settings (`FTOL`, `MAX_LOOPS`, `FIT_CHK`, `max_nfev`, method) stay my decision (CLAUDE.md §4).
- **Stage 1 plan** (approved 2026-11-16; see "Decisions"). `dev` @ `fa348d8` in `cafe-dev`, no code change. Tests in `tests/M4/` (work folder); they only record what lmfit returns. `PYTHONHASHSEED=0`. Every setup uses the shipped `default_opt.cafe` (FTOL 10⁻⁵, `SPEC_UNC_FLOOR` 0.01, `FIT_CHK` True, `MAX_LOOPS` 5, `FitPhot` False) and no photometry.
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
     - *(Done 2026-11-17, approved 2026-11-17: commit `d6bd782`, `check_fit_pars` fixes every other parameter of a component whose `_FLX` is at 0, by name prefix.)*
     - Synthetic test (`test_zero_flux_freeze.py`; all 7 shipped inpars, every component, with and without error bars): 98/126 cases before (`STB_100`, `STB_010`, `PAH_MIX`, `PAH_COV` left free), 126/126 after.
     - R2 rerun (10 fits): refits 30 → 10; fits ending without error bars 3 → 0; none uses all 5 loops. The χ² spread is unchanged (Δχ² up to 3,110): the freeze does not touch the convergence problem. R1 and S1 can't change: no `_FLX` reached its lower bound there.
     - Opacity features (`o_`) need nothing new: when their peak reaches 0, `check_fit_pars` already fixes their Wave and Gamma (the branch shared with lines and PAHs). Two related questions were decided 2026-11-17 (see "Decisions").
     - *(Follow-up done 2026-11-17, approved 2026-11-17: commit `672749d`. One rule after the other checks replaces `d6bd782`'s block: every free parameter that no longer affects the model is fixed (all other parameters of a component whose `_FLX` is 0; the MIX and COV of a component whose `_TAU` is 0, also when the TAU is set by an expression), except one that another component's expression uses.)*
     - Synthetic test, extended (`test_zero_flux_freeze.py`; cases FLX, TAU reaching 0, TAU fixed at 0, a synthetic tie `HOT_COV = COO_COV`, and none at 0; 7 inpars, with and without error bars): 294/490 cases before (on `d6bd782`: `WRM_TAU` fixed when `WRM_FLX` is 0; MIX and COV left free when a TAU is 0; the tie not respected), 490/490 after. Import smoke test: 0 failed.
     - R1, R2 and S1 can't change, so no rerun: in their logs the only TAU at 0 is `HOT_TAU` (R1 j = 1, 2, 9 and every R2 fit), and `HOT_MIX` and `HOT_COV` are fixed in all 7 inpars; `WRM_FLX` never reached 0; and the components fixed at 0 in their inpars have all their other parameters fixed there too.
  2. From the stage 1 fits (no new runs): which `_FLX` ended at their 0 or 2 bounds, and how far each component's reference wavelength is from the observed range, so that I can decide whether the `flux0` fix comes before the stage 2 diagnostics.
     - *(Done 2026-11-17, waiting for my decision on the order: `step2_flx_bounds.py`, from the saved stage 1 fits on `fa348d8`, no new fits.)*
     - No `_FLX` ended at 2 in any of the 30 fits. The highest values: `HOT_FLX` 0.84 (R2), `WRM_FLX` 0.90 (R1), `STB_FLX` 0.68 (R1).
     - At 0: `STB_FLX` in all 10 R2 fits (fixed there by `check_fit_pars`). `DSK_FLX` in R1 ends at 1.1–4.6 × 10⁻⁵, just above the 10⁻⁵ tolerance, and is fixed as unconstrained in all 10 fits. The rest are fixed in the inpars (CIR, CLD, STR at 0, DSK at 0 in SB, PAH at 1).
     - Reference wavelengths against the observed range (rest frame; R1 and S1 4.88–28.14 µm, R2 4.85–27.64 µm): COO 24, WRM 14, DSK 10 and PAH 6.22 µm inside. Outside, with `flux0` = the edge channel: HOT 3.5 µm (1.39× below the first channel), STB 2 µm (2.4×), STR 1.6 µm (3.0×); CLD 70 µm (2.5× above the last channel), CIR 450 µm (16×).
     - The model uses `_FLX` only through `_FLX × flux0`, so `flux0` sets the scale of `_FLX` and where its upper limit 2 lies, not the lower bound 0. In stage 1 the limit 2 never bound, and STB's zero in R2 does not depend on `flux0`.
  3. Stage 2 (convergence diagnostics on R1 and R2) and the S1 rebuild.
     - *(Done 2026-11-17, approved 2026-11-19. Report: `reports/M4_stage2_2026-11-17.md` (work folder). `dev` @ `3fd0498`; diagnostic option copies in `tests/M4/inputs/`, no default changed; 10 fits per set, as in stage 1.)*
     - Sets: R1 restart (each `minimize` restarted from its end point until a restart lowers χ² by < 1), R1 FTOL 10⁻⁸ (SciPy's default `ftol`), R2 the same with `FIT_CHK` off, S1b plain and restart. `x_scale='jac'` (with restarts) on R2 and R1, as both were inconclusive: R2's end points stayed in separate groups, R1's chains were still falling when they stopped.
     - R1: the default fit stops on `ftol` partway along a long, shallow valley (HOT_FLX up, STB_FLX down, COO_TMP and COO_TAU down, STB_TAU up). Restarts take every fit 534–1,837 below stage 1 (COO_TMP 23.4 K in all 10) and were still falling ~2 per restart when they stopped; FTOL 10⁻⁸ stops on `xtol` 82–262 above them.
     - R2: two separate minima, with the cool and warm dust temperatures swapped (30.5/59.4 K and 59.4/29.5 K, Δχ² ≈ 3,000); restarts and FTOL 10⁻⁸ leave each fit where it is. `x_scale='jac'` reaches the better one in all 10 fits; 8 of them end lower than any fit without it (best 288,938, 123 below the best without it).
     - G14 (see "GOALS bugs found after M2"): the dust emissivity jumps in temperature, and fits stop on the jumps: R2's HOT_TMP at 649.49 K in 21 of 40 fits; every R1 fit below χ² ≈ 117,000 (all with `x_scale='jac'`, down to 105,009 with COO_TMP at 6.35 K) has a dust temperature on a jump.
     - S1b (S1 rebuilt so the truth has only lines the fit keeps; χ²(truth)/N 0.986): the shipped settings reach the minimum to within the noise (χ²(fit) − χ²(truth) = −139 to −135, expected ≈ −128 ± 16); every key parameter within 1 stderr of the truth; component fluxes within 1% except fHOT 0.96–0.97 and fSTB 1.06; line and PAH peaks median 0.999.
     - HOT_FLX against STB_FLX at equal χ²: R1, 3 fits within Δχ² < 1: rank correlation −1.0, fHOT + fSTB 6–10× steadier than either, but HOT_FLX spans only 0.788–0.790. Across all R1 fits (−0.99) the trade-off runs along the valley, with χ² changing. R2: STB_FLX at 0 in 29 of 40 fits. S1b: −0.83 (6 fits), with the sum as variable as the parts (~1%).
  4. The G14 fix (decided 2026-11-18; see "Decisions"), and a proposal of non-overlapping dust T ranges for each shipped inpars file. No inpars file changes until I choose them.
     - *(Done 2026-11-18, approved 2026-11-18: commit `93a90dc`, `grain_totemissivity` takes the two grid temperatures that bracket T (`np.searchsorted`; the end pair outside the grid). No PR to GOALS.)*
     - Failing case `emissivity_jumps.py` on `5ddb29d` (real E_COO, E_WRM, E_HOT on R1's wavelengths): 28 jumps, median a factor 17 at 6.35 K, 46% at 12.5 K, 5% at 26.6 K. After: 10⁻⁸–10⁻⁷ across each former jump (the slope over 2×10⁻⁹ in T); j at every grid temperature and at 1, 2.5, 1800 and 3000 K bit-identical to before.
     - Synthetic test `test_G14_emissivity.py` (known answer: the grid values, the log–log line between the bracketing grid temperatures, the end-pair line outside the grid; two sets of grain fractions): 526/586 cases before (the 28 points just above each former jump and 2 inside the extrapolated bands fail, by up to 54%), 586/586 after. Import smoke test: 0 failed.
     - T ranges proposed (see "Awaiting my OK").
     - *(Done 2026-11-18, approved 2026-11-18: commit `4ab23ea`, COO 3–50 K, WRM 50–200 K, HOT 200–1027.2 K in the six shipped inpars files other than IIZw096; COO starts at 40 K in the two AGN files. Checked: all parse with these bounds and every start lies inside its range.)*
  5. Stage 3: rerun R1, R2 and S1 regenerated (S1c), with the fixed model and the new ranges, before the `flux0` fix (plan approved 2026-11-18; see "Decisions").
     - *(Done 2026-11-18, reviewed 2026-11-18. Report: `reports/M4_stage3_2026-11-18.md` (work folder). `dev` @ `ffb257a`, shipped `default_opt.cafe`; 90 fits: R1, R2 and S1c × plain, restart (stop when 5 successive restarts together lower χ² by < 1), `x_scale='jac'` + restart, 10 each.)*
     - S1c: truth = R1's stage 3 plain fit (j = 0) with [Al VI] 9.12, [Ar V] 13.10 and broad Na VIII 5.18 µm at 0 (`init_feats` drops them on S1c's data); after that, every true line (74 peaks > 0) is in the fit's set.
     - G14 and the ranges: no end temperature on a former jump (90 fits). R2 no longer swaps (all at COO 30.5, WRM 59.4 K); its plain fits now agree (9 of 10 within Δχ² < 1 of each other; spread 3,103 in stage 1).
     - R1 has two end states. A (restart, all 10): HOT 665 K, STB_FLX ≈ 0.001. B (`x_scale` + restart, 9 of 10), 773 lower: **HOT_TMP at its 200 K lower bound**, HOT_FLX 0.11, STB_FLX 0.58, COO 16 K, WRM 71 K; B gains 5,215 in channel 4C (24.4–28.8 µm observed) and loses ~4,400 elsewhere. The plain fits stop on `ftol` between them, 1,246–2,549 above B, as in stage 1: R1's plain-fit problem is not G14.
     - `x_scale='jac'` + restart: best on R1, worse than plain on R2 (8 of 10 end 26–353 above the best, plain 19.5–21.3), as good as restart alone on S1c.
     - S1c: plain fits 9 of 10 at −143 to −127 below χ²(truth) (expected ≈ −127 ± 16), one at −85; restart and `x_scale` sets −147 to −136. The converged fits agree with each other but sit 2–3 stderr from the truth in COO_TMP, COO_TAU and WRM (one noise realisation). HOT_FLX and STB_FLX anticorrelated within equal-χ² groups (ρ −0.96 to −1.0): fHOT 0.75–0.96, fSTB 0.70–1.23 of the truth.
     - Cost (information): 3 h 05 min at 4 at a time, 12.0 h of fit time.
  6. The `flux0` fix (decided 2026-11-18): each component's `flux0` is the median flux of the 20 channels around its reference wavelength, one-sided at the data edges. Diff hunk by hunk with its reason paragraph and its test; then stop. No more diagnostics in M4.
     - *(Done 2026-11-18, approved 2026-11-18: commit `c071ab1`, `make_cont_profs` (`cafe_helper.py`) takes each `flux0` as the median of the 20 channels around λ₀ (10 below, 10 at or above; the first or last 20 near or beyond an edge); DESIGN.md updated. No PR to GOALS.)*
     - Test `tests/M4/test_flux0.py` (work folder; `make_cont_profs` on synthetic spectra F ∝ λ², shipped AGN inpars and options): on `880551b` it fails 3 of 4 checks, on `c071ab1` it passes 4/4. flux0 equals the median of the expected 20 channels (inside, below, above, and 1–2 channels from an edge); noise-free within 10⁻⁴ of F(λ₀); at 10% noise its scatter falls from 0.062–0.078 (one channel) to 0.025–0.028; zeros at λ₀ or at the first channel no longer set `flux0` to 0. Import smoke test: 0 failed.
     - On R1 and R2 (information, no fit): new / old `flux0` is 0.99–1.02 for every component except CLD and CIR, which use the last channels (1.077 in R1, 0.963 in R2; both fixed at 0 in the shipped inpars).
  7. The baseline, the last M4 step (decided 2026-11-18): plain fits only with the shipped settings, R1 and R2, 10 each with `read_spec(flux_scale = 1 + j × 10⁻⁷)`, j = 0…9, as the reference for M6. Report the χ² spread and the key parameters; then bring DESIGN.md up to date with all M4 changes, show what a push of `dev` to my fork would publish, and stop.
     - *(Done 2026-11-18, reviewed 2026-11-19. Report: `reports/M4_baseline_2026-11-18.md` (work folder). `dev` @ `5ef8463` (code as `c071ab1`), shipped `default_opt.cafe`, no photometry; 20 fits, 3 at a time.)*
     - R1: Δχ² to the best (117,152.80) 0, 237, 290, 396, 408, 422, 423, 434, 772, 961; 1 of 10 the same fit; all stop on `ftol`, no refit. The fits lie along stage 1's valley (lower χ², higher HOT_FLX 0.50 → 0.88, lower STB_FLX 0.23 → 0.003 and COO_TMP 27.7 → 24.5 K); the best is 246 above stage 3's state A. Spread / median stderr: COO_TMP 2.0, STB_FLX 1.7, HOT_TMP 1.2; fHOT 34%, fSTB 38%, fCON 0.19%; model 0.18 of the floored error per channel (median).
     - R2: 8 of 10 within Δχ² 26 of the best (288,938.07; 3 within 2.1), every key dust parameter within 0.2%, model 0.006 of the floored error per channel (median); 146–174 below stage 3's plain fits. **2 of 10 (j = 1, 8) end 450,295 higher, with WRM_TMP at its 50 K lower bound and COO_TMP 48.3 K** (WRM_TAU 26.9, HOT 217 K); see "Biases", 2026-11-18.
     - Times (information; the machine also ran 8 Cloudy jobs, so not a timing baseline): R1 5.5–18.2 min, R2 6.6–9.2 min per fit.

#### Settled entries of "Awaiting my OK"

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
- 2026-11-19: **Commits `3fd7e7e` (`mask_spec`, G15) and `5e70c62` (`init_feats` peak estimate)**, with their diffs, reasons and tests. Not pushed. *(Approved 2026-11-19; see "Decisions".)*
- 2026-11-19: **Commit `688a02a` (`flux0` = the median |flux| of its 20 channels)**, with its diff, reason and test (`tests/flux0_abs/`, work folder). Not pushed. DESIGN.md: `f4af609`.
  - Bit-identical: 108 windows with all 20 channels > 0 (10 noisy synthetic spectra, R1, R2) give the same `flux0` bit for bit.
  - Faint truth: CAFE's own continuum at the AGN inpars' starting values, with no lines and no PAHs. The S/N per channel falls log-linearly from 10 to 0.1, so it is 0.16 at 24 µm. Seeds 4, 7 and 19 are the first three whose COO window median is ≤ 0.
  - Before the change: COO's `flux0` was −3.3 to −5.7 mJy and COO was lost (0 Jy) in all three fits. WRM (1.20–1.29×) and STB (4.7–10.2×) took its place, and the continuum ∫F_ν dν was 0.65–0.69× the truth.
  - After it: `flux0` > 0 everywhere. COO came out at 0.79–1.11× the truth (∫F_ν dν) and the continuum at 0.905–1.003×. Every component's flux at λ₀ was within 0.3 stderr of the truth. At this S/N only COO's stderr is below its true flux (46–85% of it); WRM, HOT, STB and DSK are unconstrained. *(Approved 2026-11-19. My rule for "recovered": within 2 stderr of the truth, for components whose stderr is smaller than their flux. COO passes, within 0.3 stderr in all three fits.)*
- 2026-11-19: **`init_feats`: which lines the continuum windows avoid.** I read "any other line in the line tables" as the other candidate lines: the table lines with mask 0 inside the data and the instrument ranges, the ones `init_feats` estimates. The tables also hold masked lines (mask 1) in the MIRI range: 43 of 81 atomic and 15 of 18 H recombination lines in the AGN tables, 61 of 81 and 26 of 31 in the SB tables. Avoiding them too would need their FWHM from the resolving-power tables (more code) and would push the continuum windows further out. *(Decided 2026-11-19: kept as implemented.)*
- 2026-11-19: **`init_feats`: the least-squares amplitude.** Implemented as Σ g (F − C) / Σ g², with g the line's Gaussian profile (peak 1) and equal weights per channel. Another reading of "weighted by the profile" is a fit with weights g, Σ g² (F − C) / Σ g³, which gives the line's centre more weight. The quoted uncertainties are not used (about constant over ±1 FWHM). *(Decided 2026-11-19: kept as implemented.)*
- 2026-11-19: **Other code that assumes positive flux** (listed with the `mask_spec` fix; not changed): *(Decided 2026-11-19: `flux0` becomes the median |flux|, commit `688a02a`; the rest stays as logged.)*
  - `flux0` (`make_cont_profs`): the median of 20 channels around λ₀ can now be ≤ 0 in a faint spectrum or spaxel. A component is `_FLX` (≥ 0) × `flux0`, and the model clips it to 0 (e.g. `fCOO[fCOO < 0] = 0.0`), so that component is lost from the fit.
  - `init_feats`' PAH scale: the reference PAH's peak is F(λ₀) minus the mean of F at λ₀(1 ± 0.033), one interpolated point each. If it is ≤ 0, every PAH starts at ≤ 0, which lmfit moves to the lower bound 0; if it is exactly 0, `init_feats` raises "Input spectrum does not contain any PAH band…".
  - `read_spec(..., read_columns=…, flux_unc=<fraction>)`: the uncertainty is the flux × the fraction, so a channel < 0 gets a negative uncertainty, and a channel near 0 an uncertainty near 0, which then dominates χ².
  - Plots with a log flux axis cannot show channels ≤ 0: `plot_spec` (`cafe.py`, both copies), `sedplot` and `cafeplot` (`cafe_lib.py`). The last two also set the lower y limit from the minimum flux (0.8 × the minimum; 0.1 × the minimum of the 5 channels at each end), which is ≤ 0 when a channel is.
  - Not affected: the normalisation (median |flux|), the error floor ((0.01 F)²), the line-peak rule (it works on F minus the continuum) and the cube's fitting order (the `nansum` of the raw cube, which `mask_spec` does not touch). No code takes the log of the data's flux.
  - Outside the fit, CRETA: `cube_preproc.py:387`, `:412` skip a centroid image whose sum is ≤ 0.

### M5 — Fits with real photometry *(approved 2026-11-19)*

- **Step 1 (approved 2026-11-19): NGC7469 NIRSpec + MIRI with CRETA's single extraction** (see "Decisions"). *(Done 2026-11-19, approved 2026-11-19; no fits. Work folder: `tests/M5/`, `extractions/NGC7469_NIRSpec+MIRI/`.)*
  - **Result:** 20,714 channels, 0.966–28.603 µm (observed).
    - CRETA's warning that the three NIRSpec bands "contain all NaNs" is false: it looks only at each band's first plane (see "Biases").
- **Step 2 (approved 2026-11-19): 10 plain fits of the NIRSpec + MIRI spectrum** (see "Decisions"). *(Done 2026-11-19, approved 2026-11-20. Work folder: `tests/M5/` (`resolution_check.py`, `m5_fit.py`, `run_fit.sh`, `m5_summary.py`), fits in `out/j<j>/`, logs in `logs/`.)*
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
- **Fixes (a) and (b), and the HOT_TMP check (approved 2026-11-20)** (see "Decisions"). *(Done 2026-11-20, approved 2026-11-20. Work folder: `tests/M5/` (`dq_check.py`, `extract.py` with an output-folder argument, `dq_compare.py`, `resolving_power_test.py`, `hot_tmp_check.py`, `line_pedestal_check.py`); the redone extraction in `extractions/NGC7469_NIRSpec+MIRI_dqfix/`; logs in `logs/`.)*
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
- **Review of (a) and (b); carbon at 1750 K; HOT_TMP up to 1750 K in a work-folder copy (approved 2026-11-20)** (see "Decisions"). *(Done 2026-11-20, approved 2026-11-20. Work folder: `tests/M5/` (`resolving_power_test.py` section 4, `band_table_test.py`, `carbon_sublimation_test.py`, `hot1750_summary.py`; `m5_fit.py` and `run_fit.sh` take a run set); fits in `out/hot1750_j<j>/`; logs in `logs/`.)*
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
- **Second review round: shipped optical depths and HOT_TMP's bound (approved 2026-11-20)** (see "Decisions"). *(Done 2026-11-20. Reviewed the same day: the 0.1 starts and HOT_TMP's bound are kept; DSK_TAU's fix is under review (see the next bullet). Work folder: `tests/M5/` (`inpars_tau_test.py`, `tau01_summary.py`, `tau01_check.py`; `m5_fit.py` run set `tau01`); fits in `out/tau01_j<j>/`; logs in `logs/`.)*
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
- **DSK_TAU free again: the candidate `0.1, True, 0., 0.5` (approved 2026-11-20; run set `dskfree`)** (see "Decisions"). *(Done 2026-11-20. Reviewed 2026-11-22: DSK_TAU's shipped default becomes this candidate, see the next bullet. Work folder: `tests/M5/` (`dskfree_summary.py`; `m5_fit.py` run set `dskfree`); fits in `out/dskfree_j<j>/`; log `logs/dskfree_summary.txt`.)*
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
  - **CRETA's per-plane annulus for point sources, commit `9017022`** (2026-11-23, my request; approved 2026-11-23; see "Decisions").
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
    - *(Approved 2026-11-23; see "Decisions".)*
  - **CRETA scales point-source cones with the PSF's FWHM, commit `2818075`** (2026-11-23, my request; approved 2026-11-23; see "Decisions").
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
    - *(Approved 2026-11-23 with its three choices; the synthetic cubes under `tests/M5/fwhm/` deleted, my request.)*
  - **CRETA's fixed-width background ring for point sources, commit `2383c67`** (2026-11-23, my request; approved 2026-11-23; see "Decisions").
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
    - *(Approved 2026-11-23; see "Decisions".)*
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
  - **Step 3: per-instrument centring in CRETA, commit `8468f03` and its fixes `ee068a1`** (2026-11-26, my decisions under "Decisions"; approved 2026-11-27). Work folder: `tests/M5/goals/centring_waves.py`, `tests/M5/centring/`; logs `tests/M5/logs/goals_centring_waves.txt`, `test_centring_per_instrument_{before,after}.txt`, `centring_real_compare.txt`; after the fixes, `test_centring_per_instrument_{before,after}_fixes.txt` and `centring_regression_{runs,compare}_fixes.txt`.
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
  - **Stitching check in CRETA's single extraction, commits `712ca70` and `7c08580`** (2026-11-27, my decisions under "Decisions"; approved 2026-11-27). Work folder: `tests/M5/stitch_check/` (`test_stitch_check.py`, `regression.py`); logs `tests/M5/logs/test_stitch_check_{before,712ca70,after}.txt` and `stitch_check_regression.txt`. *(Rerun 2026-11-27 for `7c08580`, with the S/N from the scatter of the flux and the case with the reference in the middle; it replaces the first run's 14 checks.)*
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
  - **Reworded error messages, commit `a220844`** (2026-11-27, approved 2026-11-27). `tests/M5/messages/test_messages.py`; logs `tests/M5/logs/test_messages_{712ca70,after}.txt`.
    - Inputs: a parameter file with `lambda_cent` (on the synthetic cubes of the stitching check), and `getRpixPointSource` for a MIRI cube with λ_ap = 4.5 µm.
    - On `712ca70` both errors are raised with the old text (2 FAIL); after, with the new text (2 PASS).
  - **No NIRSpec FWHM law in CRETA, commit `e7689df`** (2026-11-30, my decision under "Decisions"). Work folder: `tests/M5/nirspec_fixed/` (`test_nirspec_radius.py`, `regression.py`, `params/`); logs `tests/M5/logs/test_nirspec_radius_{before,after}.txt` and `nirspec_fixed_regression.txt`.
    - Synthetic cubes: NIRSpec G140H, G235H and G395H (0.97–5.27 µm, 0.10″ pixels) and MIRI ch1-short (0.13″ pixels), 61 × 61 pixels, 0.05 µm planes, with a uniform surface brightness S = λ/µm MJy/sr and no noise. A point-source extraction with r_ap = 0.25″ at 5.4 µm at the field's centre: no centring, no background, stitching reference ch1-short. Radii are checked within 0.05% (an aperture's area goes as its radius squared, so this is the 0.1% flux criterion), fluxes within 0.1%.
    - Before (`6992fa3`): 4 of 7 checks fail. NIRSpec's R_ap runs from 0.045″ to 0.244″ instead of 0.25″, and its flux follows. The ring's inner edge (r_ann_in = 0.5″, ann_width = 0.3″) runs 0.090–0.173″ in G140H and 0.266–0.488″ in G395H. MIRI's three checks pass.
    - After: 7 PASS. NIRSpec's R_ap is 0.25″ and the ring's inner edge 0.5″ at every wavelength. The uniform field's flux is S π R_ap² within 2 × 10⁻⁶ in both instruments. MIRI's radii follow the MRS law as before.
    - Regression, NGC7469, centring off, `stitch_check` by default: the three earlier runs (12 MIRI cubes at 0.5″ with and without background; NIRSpec + MIRI at 1.5″; all cylinders) and two MIRI point-source runs (0.5″ at 5.4 µm, without and with the ring, r_ann_in = 1.0″, ann_width = 0.3″). No stitching warning. Every flux and error is identical (largest difference 0), and the headers are identical; only the csv's PSF-path line differs, as it names the checkout.
- *(The W2246 to-do "when its PSF arrives, compute the aperture correction with the same cone and annulus" is closed (2026-11-24, my decision). The PSF-based aperture correction becomes part of M8 and won't wait for PSFs here.)*

- **`phot['weight']` in the caller's dict** (2026-11-27, my request: check whether it can change a result). `cafe_grinder` writes the photometric weights into the photometry dict it receives (`fit_spec`'s `phot_dict`, kept as `self.phot_dict`), then rebinds `phot` to a normalised copy. Only `chisquare` reads `'weight'` (`cafe_lib.py:424`), from that copy, made right after the weights are computed in the same call; nothing else reads the key, and the products don't hold it. So it cannot change a result. Not fixed.

#### Settled entries of "Awaiting my OK"

- 2026-11-24: **Commit `6e7aee1` (G16, `get_model_fluxes` with `PAH_FLX = 0`)**, with its diff, reason and test. Not pushed. *(Approved 2026-11-25; see "Decisions".)*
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
- 2026-11-25: **Commit `95aef4d` (`read_phot`: repeated labels, widths other than 0, points beyond 1000 µm rest; DESIGN.md and FAQ 4)**, with its diff, reasons and test (`tests/read_phot_checks/`, work folder). Not pushed. *(Approved 2026-11-25, with its comment reworded; see "Decisions".)*
- 2026-11-25: **Commits `52ac944` (`read_phot`'s comment reworded), `71ae6e1` (G17, `read_phot` with a single point) and `f39333c` (DESIGN.md: G16, G17)**, with their diffs, reasons and test. Not pushed. *(Approved 2026-11-25; see "Decisions".)*
- 2026-11-25: **Comments that break the new rule (CLAUDE.md §11), with proposed rewordings** (`tests/comment_audit/comment_audit.py`, work folder; 71 comment and docstring lines added or changed in `.py` files since `legacy-2026-11`). *(Approved 2026-11-25 as proposed; done in `fd0ebbf`.)*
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
  - *(Approved 2026-11-25 as proposed; done in `fd0ebbf`.)*
- 2026-11-19: **Fix proposal for (a): CRETA's single-extraction DQ over the circle** (see "Biases", (a)). *(Approved 2026-11-20; done, commit `a1ff60a`, see M5.)*
  - In `getApertureDQList` (`cube_preproc.py`), take the maximum over the pixels the aperture covers (photutils `ApertureMask.get_values`, the pixels with weight > 0) instead of over the cutout square.
  - A channel is then flagged only when a flagged pixel overlaps the circle. Since CRETA turns flagged pixels into NaN, that is exactly when its flux is NaN. The fluxes do not change.
  - Test: a synthetic cube with flagged pixels only in the square's corners (DQ 0 expected) and one with a flagged pixel inside the circle (DQ ≠ 0, flux NaN); then NGC7469's extraction redone: fluxes bit-identical, DQ ≠ 0 exactly on the NaN channels, and the channels reaching the fit identical to step 2's with `ignore_DQ=True`.
- 2026-11-19: **Fix proposal for (b): each line takes the resolving power of the band its data come from** (see "Biases", (b)). *(Approved 2026-11-20; done, commit `9e8ccd5`, see M5.)*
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
  - *(Decided 2026-11-23: `9017022` approved, with the multiple 2 and the 50-pixel minimum; see "Decisions".)*
- 2026-11-23: **CRETA's FWHM-scaled point-source cone, commit `2818075`: the change and three choices I made in it** (see M5, W2246).
  - **NIRSpec cubes keep r_ap × λ/λ_ap even when λ_ap lies in MIRI.** With NIRSpec's FWHM only "∝ λ", its absolute FWHM is unknown, so FWHM(λ_ap) from MIRI cannot set a NIRSpec cone. This keeps NIRSpec unchanged, as asked.
    - In a NIRSpec + MIRI point-source run the cone then steps at the join: with λ_ap = 5.4 µm, at 5.0 µm it is 0.953 r_ap in MIRI and 0.926 r_ap in NIRSpec (3%).
  - **A MIRI cube with `lambda_ap` below 4.9 µm stops with a `ValueError`**, rather than extrapolating Law et al. below MIRI. There, FWHM(λ_ap) would have to come from NIRSpec, which has no law.
    - It also stops a MIRI-only run with such a `lambda_ap`, which used to work with λ scaling. None of the shipped or work-folder parameter files has one.
  - **The boundary is MIRI MRS's shortest wavelength, 4.9 µm** (`MIRI_MRS_SHORTEST_UM`). Above MIRI's longest wavelength, Law et al. is extrapolated; no instrument covers that range.
  - *(Decided 2026-11-23: `2818075` approved with the three choices; see "Decisions". A NIRSpec FWHM law is still to be chosen; see "Later".)*
- 2026-11-23: **CRETA's fixed-width ring, commit `2383c67`: the change and three choices I made in it** (see M5, W2246).
  - **`ann_width` ≤ 0 with a point source stops with a `ValueError`.** The shipped parameter files have `ann_width = 0.0`, which point sources used to ignore. With a fixed-width ring, 0 would silently make every plane NaN.
  - **"No room" means the fitted inner edge lies inside the largest cone radius in that plane.** An edge exactly on the cone is allowed. With several aperture radii, the largest one counts.
  - **Messages:** CRETA prints the planes pulled in and those without room, per band. The under-20-pixels message no longer counts the no-room planes, which have their own.
  - Seen in the synthetic test: a ring pulled in to just outside the cone holds the PSF's wings, which lower the flux (a Gaussian: 0.7–1.5%). For W2246 the pulled-in rings stay at least 2.47 FWHM out.
  - *(Decided 2026-11-23: `2383c67` approved with the three choices; see "Decisions".)*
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
  - **Review** of the commit, hunk by hunk. *(Fixes requested 2026-11-26, done in `ee068a1`; see the next entry. Approved 2026-11-27.)*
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
- 2026-11-26: **Commit `ee068a1` (fixes to `8468f03`)**, with its diff, reasons and the rerun tests (see M5, GOALS step 3). Not pushed.
  - Review of `8468f03` with `ee068a1`. *(Approved 2026-11-27, with `bef6a67` and `7304835`; no rerun of the GOALS offsets.)*
- 2026-11-27: **Commit `712ca70` (the stitching check)**, with its diff, reasons and tests (see M5, "Stitching check"). Not pushed.
  - Review, hunk by hunk, together with `7c08580`. *(Approved 2026-11-27.)*
  - **The S/N estimate** is read as the W2246 runs' S/N from CRETA's errors: each median's error is 1.2533 × median(Err) / √N, the "S/N (Err)" column there. W2246's stop rule used the S/N from the channel scatter (1.2533 × std / √N), which was 2–6× lower. Switching is a one-line change. *(Decided 2026-11-27: from the scatter, `7c08580`.)*
  - **`stitch_check` is read like the other True/False keywords:** any value other than `True` (e.g. `true`) counts as False, so a misspelt value turns the stop into a warning (still printed). Not guarded.
  - **DESIGN.md** gets one line on the check, beyond the README and the parameter files named in the request.
- 2026-11-27: **Commits `7c08580`, `a220844`, `b5dc267`, `c624e2e` and `0404599`**, with their diffs and reasons. Not pushed.
  - Review, hunk by hunk. *(Approved 2026-11-27, with the brief's commit `3390781`.)*
  - **`dustgrainfunc.py:247`** ("Custom SED arrays are disabled: sourceType must be the name of a source SED …") is kept: it says what the code does. If "disabled" reads as history, the proposed text is "sourceType must be the name of a source SED (…): custom SED arrays are not accepted." *(Decided 2026-11-27: the proposed text.)*
  - **DESIGN.md still holds history without milestone names:** the introduction's dates and commit ranges, the three change-log sections at the end (commits by date), and the G numbers. The introduction and the change logs stop at `688a02a` (2026-11-19), so later changes are described in the text but not listed. Not changed.
