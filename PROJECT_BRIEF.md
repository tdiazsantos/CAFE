# CAFE development — project brief

Owner: Tanio Díaz-Santos. Started 2026-11-04.

## Goal

1. Bring my three CAFE versions (GOALS upstream, my fork, my local folder) into one checked, synchronised state, with **minimal** code changes and nothing reaching GOALS that I haven't approved line by line.
2. Freeze the old setup as legacy and continue in a clean workspace.
3. Develop CAFE further: spectrum fits first, then fits with photometry, then the speed of cube fitting, then clean-up and packaging (M4–M7).

## Repositories and folders

- **GOALS upstream:** https://github.com/GOALS-survey/CAFE. `master` @ `39e298b` (2026-06-08) at the start; `7299306` since 2026-11-06 (PR #99); `3147e2a` since 2026-11-06 (PR #100); `788be50` since 2026-11-06 (PR #101); `ca10c84` since 2026-11-06 (PR #102). Remote name `upstream`.
- **My fork:** https://github.com/tdiazsantos/CAFE. `master` @ `377cfef` (2025-02-10) at the start; `7299306` since 2026-11-06, then `3147e2a` (after PR #100), then `788be50` (after PR #101), then `ca10c84` (after PR #102), equal to GOALS `master`. Remote name `origin`.
- **Project folder (since the freeze, 2026-11-06):** `/Users/tanio/Sync/pywork/CAFE`, a fresh clone of my fork, with remotes `origin` and `upstream` (push to `upstream` disabled). Branch `dev` (from `master` @ `7299306`, also on my fork) holds the project and environment files.
- **Pre-sync folder (my old working copy):** `/Users/tanio/Sync/pywork/CAFE_presync_2026-11`, read only (CLAUDE.md §5). It was `/Users/tanio/Sync/pywork/CAFE` until the freeze.
  - At the start: branch `make_contparcube` @ `f50bd6e` (2024-04-05), with uncommitted edits. Both remotes are already configured.
  - Since 2026-11-04 my work in progress is committed on branch `local-wip-2026-11` (`135aa70`).
- **Tag `legacy-2026-11`** → `7299306`: the stable synced version (my fork's `master` = GOALS `master` after PR #99). It's on my fork.
- **Work folder:** `/Users/tanio/pywork/cafe_work`. Conda envs live in `~/miniforge3/envs`.
- **Data folders (read only):** `/Volumes/Gluon/lowz/goals/jwst/miri/mrs/data` and `/Volumes/Gluon/lowz/goals/jwst/nirspec/ifu/data`, one subfolder per galaxy (IIZw096, NGC3256, NGC7469, VV114). They hold pipeline `s3d` cubes, e.g. NGC7469 MIRI/MRS: the 12 sub-band GOALS HLSP v2.0 cubes. `cubemod` needs a CRETA cube made from them. The NGC7469 tutorial 1D spectrum is not in them (checked by name and content 2026-11-04), so it comes from the tutorial link (see "Commands").

## Milestones

The records of finished work and its tests, the bugs and the change log are in `HISTORY.md`; the steps taken only to make the tests possible are in the work folder's `tests/TEST_LOG.md`. Pointers in this brief to a milestone's records, to "GOALS bugs found after M2" or to settled entries of "Awaiting my OK" lead there.

### M0 — Setup (no code changes)

### M1 — Code comparison (no code changes)

M1 changes nothing in any code: no fixes, no porting, no edits, no tests, no fit runs (see "Decisions").

### Freeze (end of M1) *(complete 2026-11-06)*

**Legacy** means the stable synced version, not my work in progress.

### M2 — Bugs in the synced version (GOALS) *(first round done 2026-11-06: PR #100 merged, fork `master` synced; physics decisions #6, #7, #11, #13 deferred. Second round done 2026-11-06: PR #101 merged. Last round: PR #102 merged 2026-11-06. **M2 done.**)*

- Start only after my approval (CLAUDE.md §1).
- Fix only bugs in the synced version. Each fix is minimal and tested: failing case, then fix, then test; synthetic data with known truth for physics and numerics (CLAUDE.md §3, personal rules).
- Then a PR to GOALS after my line-by-line review (CLAUDE.md §2). The PR description is a brief human summary of 2 or 3 sentences.
- No Claude co-authorship anywhere in M2: commits, PR title and PR description (CLAUDE.md §2).
- After I merge, sync my fork's `master` with GOALS again, and ask before pushing.

### M3 — My local changes *(approved 2026-11-14; plan in `reports/M3_plan_2026-11-14.md`. **M3 complete 2026-11-15.**)*

- Start only after my approval (CLAUDE.md §1).
- Covers the bugs that exist only in my local changes.
- Bring my local changes from `local-wip-2026-11` (`135aa70`, in the pre-sync folder) into `dev`, one at a time, each tested.
- The changes and the findings on each are in the M1 report. The 8 items merged in GOALS PR #99 are already in.
- Claude co-authorship applies from here, only on commits that stay on my fork. `.claude/settings.local.json`: commit attribution on and PR attribution off since 2026-11-14 (CLAUDE.md §2).

Milestone split decided 2026-11-15 (my decision): M4 to M7 below. **Each milestone starts only after my approval** (CLAUDE.md §1). The CRETA aperture-correction path stays a separate item until the PSF cubes are found.

### M4 — Fitting a JWST spectrum alone *(approved 2026-11-16; **closed 2026-11-19**)*

- Check that fitting a JWST spectrum alone works well, including the non-unique convergence.

### M5 — Fits with real photometry *(approved 2026-11-19)*

- Fits of a JWST spectrum together with real photometry. The fake-photometry setup is for functional checks only (CLAUDE.md §10).
- **Open: photometry conventions** (logged 2026-11-23).
  - Among them, WISE W4 for red sources (α ≥ 1): the catalogued flux is about 8–10% too high, and Brown et al. 2014 put the effective wavelength at 22.8 µm. Both describe the same discrepancy, so apply one, not both (WISE Explanatory Supplement, sec. IV.4.h).
  - See W2246 in `HISTORY.md` and "Biases".
  - **For now: HST and ALMA, monochromatic only, no calibration floor; labels identify the filter** (my decision, 2026-11-25; see "Decisions"). `read_phot` refuses repeated labels, widths other than 0 and points beyond 1000 µm rest (`95aef4d`).
  - **Photometry enters a fit only once its origin is known: the bands, the instrument and the aperture** (my decision, 2026-11-23).
- Refit, with the G14 fix (`93a90dc`), my pre-sync fits that have a temperature on a G14 jump: 51 of 121 distinct fits, CLD_TMP at 6.351 K in 42 of the 91 with CLD free, mostly the CYGNUS fits (logged 2026-11-18; see "Biases", G14).
- **The HOT–STB degeneracy** (decided 2026-11-19): goes here, with near-IR photometry, and to a NIRSpec + MIRI spectrum of NGC7469 (see "Later"). *(NIRSpec + MIRI part closed 2026-11-22: NIRSpec removes M4's MIRI-only valley; see the end of the NIRSpec + MIRI steps in `HISTORY.md`.)*
- **GOALS JWST-only tests of CAFE (2026-11-26, my request; see "Decisions")**: NIRSpec + MIRI single extractions of two regions in each of five fields, to check that CAFE handles a range of spectra.
- **Physics questions for me, decided with the GOALS fits in hand** (2026-11-27; the fits don't wait for them):
  - The line strengths are tied to `WRM_TAU` through the PAH extinction: `extPAH` dims the lines, and the shipped inpars files tie `PAH_TAU` to `WRM_TAU` (W2246 test, finding 3).
  - The SB and SB_and_AGN inpars name different line tables, whose MASK and DOUBLE flags differ (2026-11-30). SB fits 63 H₂ and 51 H recombination lines against 21 and 16, and gives broad components to 24 more lines, among them faint high-order H I and H₂ O-branch lines (work-folder test log, GOALS fits).
  - `init_feats` lets a candidate line into the fit whenever its starting peak is positive (its estimate ≥ 10⁻¹⁰ Jy; `cafe_helper.py`), so faint undetected lines enter (2026-11-30; see "Biases", 2026-11-16, for the lines it leaves out).

### M6 — Cube-fit performance and parallelisation

- **First item (logged 2026-11-19, reworded 2026-12-01): R2's fits can end in either of two minima, with COO_TMP and WRM_TMP swapped.** Since `ac4724d` there is no 50 K wall: `COO_TMP` and `WRM_TMP` run from 0 to ∞ in every shipped inpars file, as in M4 stage 2. There, R2's fits ended either at COO 30.5 K and WRM 59.4 K or at COO 59.4 K and WRM 29.5 K, about 3,000 apart in χ², and 7 of its 10 stage 1 fits ended in the worse one (see "Biases", 2026-11-17). M6's cube fits will show how often this happens. The candidate remedy is the ratio constraint on the dust temperatures under "Later".
- **The M4 fit times are not a timing baseline** (logged 2026-11-19): the M4 fits ran while other jobs loaded the machine (during the baseline, load average 24–67 on 8 cores). M6 measures its own timing baseline.
- **Stage 3 cost** (logged 2026-11-19, read-only; `tests/M4/logs/stage3_cost.txt`; in model evaluations, since the machine was loaded): on R1, restarts cost 5.5–19.3× the plain fit's nfev (median 11.6), and after 20 restarts the chains were still 610 (median) above their end point; `x_scale='jac'` + restart cost 1.0–14.7× (median 2.6) and was within 0.05 of its end point after 20 restarts in 9 of 10. On R2 and S1c both cost 0.5–1.5× the plain fit. *(Decided 2026-11-19: no restarts and no `x_scale` by default; their cost is revisited here, where spaxels start from their neighbours' fits.)*
- **At the start of M6, rerun the M4 baseline with the current code** (decided 2026-11-19): `init_feats` (`5e70c62`) now changes R1's line set and starting values.
- **CRETA's grid extraction moves to per-instrument centring** (decided 2026-11-26). It still reads `lambda_cent`, centres once in the first cube that covers it, without re-placement, and extracts every cube at that position. It gets the single extraction's per-instrument centring (`8468f03`, `ee068a1`), with `grid_params.txt`, the two field grid files and the README's grid section.
- **How CRETA's grid extraction handles stitching** (decided 2026-11-27). The single extraction checks every stitching ratio (`stitch_check`, `712ca70`); the grid extraction has no check.
- Includes the fitting order (#6): the image for the fitting sequence is, for now, the `nansum` over all channels (M2, temporary); a proper SNR image is still to come (see also "Biases", 2026-11-04). Includes `NPROC` (#15).
- **Baseline:** time `cubemod.fit_cube` on a real cube (I choose which) and on a synthetic cube with known truth. Profile where the time goes:
  - per-spaxel parameter and profile regeneration;
  - table reading;
  - the number of lmfit function evaluations × the cost of `get_model_fluxes`;
  - refit loops;
  - I/O.
- **Then propose options with trade-offs. Plan first, no code.** Starting points from DESIGN.md:
  - cache the work that doesn't depend on the spaxel (tables, grain emissivities and opacities, `waveMod`) and recompute only the flux-dependent parts (`flux0`);
  - use `NPROC` to parallelise spaxels while keeping the neighbour-initialisation order from `get_fit_sequence`;
  - make `get_model_fluxes` cheaper.
- **Acceptance:** results identical to the baseline within approved tolerances, plus a measured speed-up. A speed-up that changes results is a physics decision for me (CLAUDE.md §4).
- The non-unique convergence (M4) sets the spread: any speed-up that changes the floating-point order (caching, parallel spaxels, a cheaper `get_model_fluxes`) will move results by this much. The baseline comparison and its tolerances must allow for this spread.

### M7 — Clean-up and packaging

- Packaging: pyproject-only, correct dependencies (#10, #18).
- Logging instead of `print`.
- Generic variable names elsewhere in CAFE and CRETA (naming rule, CLAUDE.md §9, 2026-11-15): rename them to names that identify what they hold. Includes the older names on lines M3 rewrote: `tab` in `read_phot`, `cmap` in `gridExtraction`, `aper` in `doPSFGridPhotometry`, `stitchSpectrum`'s `idx`, `ratio_list` and `spectrum`, and the parameters `r_in`, `width` of `getSubCubes` and `doBackgroundSubtraction`.
- Removing dead and commented-out code. Includes G2 (`make_profcube`'s `'Feat'` branch) and `sliceGridExtractionPhotometry` in `CRETA/cube_handler.py` (not called; it still passes the cube's 3-D WCS to `aperture_photometry`, G4).
- `Spectrum1D`, which specutils 2 deprecates (#16).
- The names that M3's static check found shadowing others (`HISTORY.md`, M3): local `time`, `user` and `preprocess` and a local import of `drude_int_fluxes`, which shadow module names, and generator-expression variables that reuse loop-variable names.
- `inpars_jwst_NGC7469_NIRSpec+MIRI_reg.ini` (logged 2026-11-20): it cannot be loaded (see "Biases"). Bringing it to the current format needs my choices then (line lists, PAH and opacity tables, OPC/Vgrad settings). `read_inst`'s case-insensitive matching (option (i), chosen 2026-11-20 for this file) waits with it.
- The `Orion_H2O` switch (opt files, `[SWITCHES]`; logged 2026-12-01): set to True, it loads `opacity/ice_opacity_idl_orion.txt`, which does not exist, and the fit stops (see DESIGN.md). It is False in the three shipped opt files.
- Line tables that no shipped inpars file names (logged 2026-12-02): `lines.{atomic,molecular,H_recombination}_SB_and_AGN.txt` and `lines.{atomic,molecular,H_recombination}_SB_narrow_only.txt`.
- The masked row `SiIX 1.2520E+00` in `lines.atomic_AGN.txt`, `_SB.txt`, `_SB_and_AGN.txt` and `_SB_narrow_only.txt` (logged 2026-12-02) is probably [S IX] 1.2520 µm under the wrong ion.
- The other items logged for the clean-up in this brief and in `HISTORY.md` (e.g. keywords the parameter file overrides, the README's keyword tables, the line table's row order, G13, G18).

### M8 — Point-source cubes prepared before CRETA *(added 2026-11-24; starts only after my approval)*

- Rebuild point-source cubes from the stage-2 cal files with `adaptive_trace_model`, apply the 1-D residual-fringe correction (Law & Clarke 2026, arXiv:2603.26916), and test it.
- **A NIRSpec IFU FWHM law, our own** (2026-11-25, my decision): fit it to the calibration-star cubes (PIDs 1128, 1219, 1222, 1536, 1537 and 3399) with the rest of the PSF work. Until then, CRETA's NIRSpec point-source apertures don't scale with wavelength (see "Decisions", 2026-11-30). The published laws are under "Later".
- **The PSF-based aperture correction is part of M8** (2026-11-24, my decision). Compute it with the same cone and the same background annulus as the data: MIRI's real PSF wings put some of the source's light in the annulus, so the PSF must lose the same annulus background (decided for W2246, 2026-11-23).
- Why (W2246 test, M5, finding 4):
  - MAST's MRS cubes skip both steps.
  - The 1-D fitter with its defaults fails in faint ch1.
- Needs:
  - the cal files, which my MAST downloads don't include (checked for W2246, 2026-11-24);
  - jwst ≥ 3.0.0 (env `cafe-jwst`). There, `adaptive_trace_model` is off by default and runs in calwebb_spec3 before cube_build; its oversampling factor is `oversample`.

### CRETA aperture-correction path (separate item, not a milestone)

- G10, G11 and G11's two related problems (see "GOALS bugs found after M2"): fixed and tested end to end together once CRETA's PSF cubes are found, not with stand-in PSFs.
- With them, the aperture-correction branch of `checkStitchRatios` (`712ca70`), untested so far.

### CRETA's errors (separate item, not a milestone)
- CRETA's errors are 2–6× smaller than the channel-to-channel scatter of its spectra (W2246 test, finding 1; see "Decisions", 2026-11-24), taken up together with how photutils weights the errors in the aperture sum (σ²·w in 1.10, σ²·w² in 3.1.1), a physics choice that is mine (see "Biases", 2026-11-15).

### Later (do not start)

- Tests and CI.
- **A NIRSpec FWHM law for CRETA's point-source cones** (logged 2026-11-23; my choice to make).
  - Until then, a NIRSpec point-source aperture keeps `user_r_ap` at every wavelength (2026-11-30), and a MIRI cube needs `lambda_ap` ≥ 4.9 µm (`2818075`).
  - With a NIRSpec law, any `lambda_ap` works, and the cone is continuous at the NIRSpec–MIRI join. Today, with λ_ap = 5.4 µm, it steps by 5% at 5.0 µm.
  - **Published laws** (read-only search, 2026-11-24, my request; λ in µm, FWHM in arcsec). No measured law like Law et al. 2023's for MIRI exists from STScI or the NIRSpec team: JDox, the pipeline docs, Jakobsen et al. 2022, and Böker et al. 2022 and 2023 give none.
    - **D'Eugenio et al. 2024** (Nature Astronomy 8, 1443; arXiv:2308.06317, Methods, Eqs. 2–4, Fig. 7; equations checked on the arXiv text):
      - Empirical: matching NIRCam images of two galaxies (GS-10578, GS-3073) to synthetic images from drizzled PRISM cubes (0.03″ spaxels).
      - Along the slices (PSF major axis): FWHM = 0.12 + 1.9 λ exp(−24.4/λ).
      - Across the slices: FWHM = 0.09 + 0.2 λ exp(−12.5/λ).
      - Eq. 2 is a star near the field's edge: 0.13 + 1.6 λ exp(−21.4/λ).
      - No uncertainties and no validity range. They note an unexplained drop between F210M and F277W, not modelled.
    - **Pascalau et al. 2026** (arXiv:2603.00232, §3.1, Eq. 1; checked on the arXiv text):
      - σ = 0.076 + 0.013 λ exp(−7.6/λ), the same form fitted to STPSF's PSF sizes. It is circular: the geometric mean of the along- and across-slice FWHM, which differ by < 10% at 4–5.3 µm. FWHM 0.22″ at 5.43 µm.
      - STPSF's NIRSpec IFU broadening is a fixed 0.05″ Gaussian σ that its own code calls approximate. So this curve is a model, not a measurement. Jones et al. 2026 (arXiv:2509.20455) found STPSF agrees with calibration stars, qualitatively.
    - **Measurements without a formula:** Jones et al. 2026 (calibration stars of PIDs 1219, 1222 and 1537); Marshall et al. 2025 (0.14″ at 3.35 µm, 0.18″ at 4.52 µm); Goold et al. 2026; Law et al. 2026 (arXiv:2603.26916, an unpublished low-order fit).
    - The pipeline has no NIRSpec formula. Its point-source radius against λ is a table in the CRDS `extract1d` reference file (not downloaded).
    - **What they imply:**
      - Both laws are flat below about 3 µm and rise towards 5 µm; neither is ∝ λ.
      - FWHM at 2 / 3 / 4 / 5 µm: D'Eugenio along the slices 0.120 / 0.122 / 0.137 / 0.192″, across 0.091 / 0.099 / 0.125 / 0.172″; Pascalau 0.180 / 0.182 / 0.197 / 0.212″.
      - So the two differ by about 1.8× at 2 µm.
      - FWHM ∝ λ (CRETA's NIRSpec law until 2026-11-30), anchored at 5 µm, would give about 2–3× smaller cones than either at 1–2 µm.
    - *(Decided 2026-11-25: keep FWHM ∝ λ for now; fit our own law from the calibration-star cubes in M8, with the rest of the PSF work. Changed 2026-11-30: no NIRSpec scaling until then; see "Decisions".)*
- R1's two end states (M4 stage 3, logged 2026-11-18): A (HOT 665 K, STB ≈ 0) and B, 773 lower (HOT at its 200 K lower bound, STB_FLX 0.58, COO 16 K), whose net gain comes from MIRI channel 4C (24.4–28.8 µm observed; 39% of R1's χ²). Look at channel 4C's data and what drives B. R1 fitted without channel 4C stays here too (decided 2026-11-19).
- S1c with several noise seeds (M4 stage 3, logged 2026-11-18), to tell a bias in COO_TMP, COO_TAU and WRM from the noise of one realisation.
- A NIRSpec + MIRI spectrum (from M4, logged 2026-11-18), for NGC7469 also for the HOT–STB degeneracy (decided 2026-11-19). What the pre-sync folder holds (checked 2026-11-19, read-only):
- A ratio constraint on the dust temperatures, like Onion's (`HOT_WRM`, `WRM_COO`), to keep the components in order (logged 2026-11-18). Nothing keeps the order now: `COO_TMP` and `WRM_TMP` run from 0 to ∞ in every shipped inpars file, as on GOALS master (2026-12-01). It is the candidate remedy for R2's fits that end in either of two minima, with COO_TMP and WRM_TMP swapped (M6, first item; logged 2026-11-19).
- Spitzer IRS and MIRI LRS support.
- Docs.
- Idea, logged 2026-11-15 (not tested, by my decision): one free spectrum-to-photometry scale factor, with a prior of the instrument's calibration uncertainty (MRS 5.6%). It would remove the calibration offset that a spectral error floor leaves in everything the spectrum pins down. It goes together with a floor: on its own, in the synthetic test, it stayed at its prior (s = 1.007 ± 0.044, truth 1.05).

## Commands

All verified 2026-11-04 (M0). `conda`, `mamba` and `gh` are in `~/miniforge3/bin`, which is not on the default PATH. The `env VAR=… cmd` form works in both tcsh and zsh.

**GitHub, read-only checks**
```
~/miniforge3/bin/gh auth status
git -C /Users/tanio/Sync/pywork/CAFE ls-remote origin
git -C /Users/tanio/Sync/pywork/CAFE ls-remote upstream
~/miniforge3/bin/gh api repos/tdiazsantos/CAFE --jq .permissions
~/miniforge3/bin/gh api repos/GOALS-survey/CAFE --jq .permissions
```

**Environments** (run from the work folder; the environment files are on branch `dev`)
```
cd /Users/tanio/pywork/cafe_work
~/miniforge3/bin/mamba env create -f /Users/tanio/Sync/pywork/CAFE/environment-dev.yml -y
~/miniforge3/bin/mamba env create -f /Users/tanio/Sync/pywork/CAFE/environment-legacy.yml -y
```
`cafe-jwst` (2026-11-24, my request; for the JWST pipeline's own steps, e.g. the 1-D residual-fringe fitter; no environment file): jwst 3.0.0 from PyPI, with numpy 2.5.5, scipy 1.18.1, astropy 8.0.3.
```
~/miniforge3/bin/mamba create -y -q -n cafe-jwst -c conda-forge python=3.12 pip
~/miniforge3/envs/cafe-jwst/bin/python -m pip install jwst
```
scikit-learn (2026-11-04). It is now in both env files, so a fresh `env create` includes it. In the existing envs:
```
~/miniforge3/bin/mamba install -y -n cafe-dev --override-channels -c conda-forge scikit-learn
```
`cafe-legacy` already had scikit-learn 1.9.1, as a dependency of conda-forge's photutils 1.10.0 build. The env file now pins it. A dry-run `env create` from each file resolves to exactly the installed versions of every package listed below.

Resolved versions:
- `cafe-dev`: python 3.12.16, numpy 2.5.4, scipy 1.18.1, astropy 8.0.2, specutils 2.4.0, photutils 3.1.1, lmfit 1.3.4, matplotlib 3.11.2, pandas 3.1.1, asdf 6.0.0, scikit-learn 1.9.1.
- `cafe-legacy`: python 3.11.18, numpy 1.26.2, scipy 1.11.4, astropy 6.0.0, specutils 1.12.0 (pip), photutils 1.10.0, lmfit 1.2.2, matplotlib 3.8.2, pandas 2.1.3, asdf 3.0.1, gwcs 0.20.0, asdf-astropy 0.5.0, ndcube 2.2.0, scikit-learn 1.9.1, ipdb 0.13.13.

Check that scikit-learn works in an env (the call CRETA makes; known truth: slope 3, intercept 2). Replace `<env>` by `cafe-dev` or `cafe-legacy`:
```
~/miniforge3/envs/<env>/bin/python -c "import numpy as np; from sklearn.linear_model import LinearRegression as L; x=np.arange(10.)[:,None]; m=L().fit(x,3*x[:,0]+2); print(m.coef_[0], m.intercept_)"
```
Result 2026-11-04: slope 3 and intercept 2 to within 1e-14 in both envs (rounding error only). `pip check`: clean in `cafe-dev`; in `cafe-legacy` only the `imagecodecs` note (see "Biases").

**starlight** (2026-12-01; rules in CLAUDE.md §12). The ssh access check, run from the Mac (fails rather than asking for a password):
```
ssh -o BatchMode=yes starlight.physics.uoc.gr 'hostname; whoami'
```
`cafe-dev` on starlight, from the repository copy's `environment-dev.yml` (conda 24.1.2 of `~/miniconda3`; all 346 packages from conda-forge). Resolved versions: python 3.12.16, numpy 2.5.5, scipy 1.18.1, astropy 8.0.3, specutils 2.5.0, photutils 3.1.1, lmfit 1.3.4, matplotlib 3.11.2, pandas 3.1.2, asdf 6.0.0, scikit-learn 1.9.1.
```
ssh -o BatchMode=yes starlight.physics.uoc.gr 'mkdir -p ~/cafe_work && cd ~/cafe_work && ~/miniconda3/bin/conda env create -y -f ~/Sync/pywork/CAFE/environment-dev.yml > env_create.log 2>&1'
```
The repository copy against the Mac's, by checksum (from the Mac; no output from `diff` means identical; Syncthing's ignored cache names are left out):
```
cd /Users/tanio/Sync/pywork/CAFE && find CAFE CRETA -type f ! -name .DS_Store ! -path "*__pycache__*" ! -path "*.pytest_cache*" -print0 | xargs -0 shasum -a 256 | LC_ALL=C sort -k2 > /Users/tanio/pywork/cafe_work/tests/starlight/mac_sums.txt
ssh -o BatchMode=yes starlight.physics.uoc.gr 'cd ~/Sync/pywork/CAFE && find CAFE CRETA -type f ! -name .DS_Store ! -path "*__pycache__*" ! -path "*.pytest_cache*" -print0 | xargs -0 sha256sum' | LC_ALL=C sort -k2 > /Users/tanio/pywork/cafe_work/tests/starlight/starlight_sums.txt
diff /Users/tanio/pywork/cafe_work/tests/starlight/mac_sums.txt /Users/tanio/pywork/cafe_work/tests/starlight/starlight_sums.txt
```
Inputs to the starlight work folder, keeping their paths (the Mac's rsync 2.6.9 takes one remote source per call when copying back):
```
cd /Users/tanio/pywork/cafe_work && rsync -aR tests/M5/goals_mast/out_nirspec_fixed/region01/region01_SingleExt_r0.25as_cube.fits tests/starlight/plot_spec_ini_check.py starlight.physics.uoc.gr:cafe_work/
cd /Users/tanio/Sync/pywork/CAFE/CAFE && rsync -aR inp_parfiles/inpars_jwst_nirspec-miri_AGN.ini opt_parfiles/default_opt.cafe starlight.physics.uoc.gr:cafe_work/
```
The setup check: CAFE imports from the repository copy and `plot_spec_ini` runs on region 1 (no fit):
```
ssh -o BatchMode=yes starlight.physics.uoc.gr 'cd ~/cafe_work/tests/starlight && env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=$HOME/Sync/pywork/CAFE ~/miniconda3/envs/cafe-dev/bin/python plot_spec_ini_check.py $HOME/Sync/pywork/CAFE $HOME/cafe_work > plot_spec_ini_check.log 2>&1'
```

**M0 smoke-test snapshots** (read-only export from the pre-sync repo; M1.2 replaces them with worktrees)
```
mkdir -p /Users/tanio/pywork/cafe_work/smoke/goals-master-39e298b /Users/tanio/pywork/cafe_work/smoke/fork-master-377cfef
git -C /Users/tanio/Sync/pywork/CAFE_presync_2026-11 archive 39e298b | tar -x -C /Users/tanio/pywork/cafe_work/smoke/goals-master-39e298b
git -C /Users/tanio/Sync/pywork/CAFE_presync_2026-11 archive 377cfef | tar -x -C /Users/tanio/pywork/cafe_work/smoke/fork-master-377cfef
```

**Smoke test: import every CAFE and CRETA module** (`scripts/smoke_import.py` in the work folder; exit status = number of failed imports)
```
cd /Users/tanio/pywork/cafe_work
env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/pywork/cafe_work/smoke/goals-master-39e298b ~/miniforge3/envs/cafe-dev/bin/python scripts/smoke_import.py /Users/tanio/pywork/cafe_work/smoke/goals-master-39e298b
env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/pywork/cafe_work/smoke/fork-master-377cfef ~/miniforge3/envs/cafe-legacy/bin/python scripts/smoke_import.py /Users/tanio/pywork/cafe_work/smoke/fork-master-377cfef
env PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg PYTHONPATH=/Users/tanio/Sync/pywork/CAFE_presync_2026-11 ~/miniforge3/envs/cafe-legacy/bin/python scripts/smoke_import.py /Users/tanio/Sync/pywork/CAFE_presync_2026-11
```
**NGC7469 tutorial spectrum** (link from `notebooks/CAFE_tutorial_NGC7469_1D.ipynb`; tutorial uses z = 0.0163)
```
mkdir -p /Users/tanio/pywork/cafe_work/data/NGC7469
curl -fsSL -o /Users/tanio/pywork/cafe_work/data/NGC7469/NGC7469_SingleExt_r1.5as_MIRI.dat 'https://caltech.box.com/shared/static/u12th7dvkvu2iiv73r77c45lnn58sgvh.dat'
shasum -a 256 /Users/tanio/pywork/cafe_work/data/NGC7469/NGC7469_SingleExt_r1.5as_MIRI.dat
```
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

## Decisions & biases

All entries are dated. Record a decision only after I approve it. Log biases as soon as you notice them. List defaults that still need my OK under "Awaiting my OK".

### Decisions (approved)

- 2026-11-04: The milestones are M0 setup, M1 check + sync + freeze, M2 cube-fit performance, and the rest later. *(Superseded 2026-11-06; see below.)*
- 2026-11-04: M1 code changes are minimal. Nothing goes to GOALS without my line-by-line approval and an explicit OK. Changes go upstream only as a PR from my fork.
- 2026-11-04: Until M1 is complete, everything pushed to my fork or to GOALS is authored by me alone, with no Claude attribution. Co-authorship starts with M2 in the new folder. *(Superseded 2026-11-06; see "Claude co-authorship" below.)*
- 2026-11-04: There are two envs: `cafe-dev` (Python 3.12, current stack) and `cafe-legacy` (numpy<2, scipy<1.14).
- 2026-11-04: `cafe-legacy` uses Python 3.11 and the package versions of the old `/usr/local/anaconda3/envs/cafe_env` (the local version's last env). specutils 1.12.0 comes from pip, because conda-forge doesn't have it.
- 2026-11-04: scikit-learn goes into an env only if a version needs it at import time. None does (CRETA imports it inside functions), so neither env has it. (Superseded the same day; see below.)
- 2026-11-04: `ipdb` is installed in `cafe-legacy` only, so the local version imports unchanged. It is not in `cafe-dev` and not a code dependency.
- 2026-11-04: scikit-learn is installed in both envs, because the M1 CRETA extraction calls it at run time. In `cafe-legacy`, use the version from the old `cafe_env` if it had one; otherwise use one compatible with its pins. This is an env change only, not a code dependency. It replaces the sklearn entry above.
- 2026-11-04: The M1.1 snapshot includes the 7 tracked `CRETA/__pycache__/*.pyc` files, so the legacy snapshot is exact.
- 2026-11-04: Tools may write to the system temp folder and to their own caches (CLAUDE.md §5).
- 2026-11-04: M1 scope is the `.py` files only: compare, review and port only those. My local changes to tables, inpars/opt files and CRETA param files stay personal and are not upstream candidates unless I say otherwise. Regression runs use GOALS master's tables and input files for every version: `cafe_dir`, the inpars file and the opt file all come from the GOALS master checkout, whatever code is on `PYTHONPATH`. So the differences reflect code only. If a local `.py` edit needs my modified tables or input files to work, flag it instead of switching. (The regression part of this entry no longer applies; see the next entry.)
- 2026-11-04: M1 is a code comparison only: diffs and line-by-line reading of the `.py` files, plus the AST check that the GOALS reformat changes no behaviour (it compares code without running it). No tests and no fit runs: step 6 (regression runs) and the re-run in step 8 are dropped. Every bug fix needs a test (personal rule), so M1 makes no bug fixes; bugs are reported as findings for a later milestone. The only edits allowed in M1 are ports of my approved local `.py` changes, without the debugging leftovers. (Superseded the same day; see the next entry.)
- 2026-11-04: M1 changes nothing in any code: no fixes, no porting, no edits, no tests, no fit runs. M1 now means: show me the differences in the `.py` files between GOALS master, my fork and my local version, with findings on each difference, then stop. I decide what happens next. This replaces M1 steps 3 and 5–11 and the earlier M1 entries above; the snapshot (step 1), the comparison setup (step 2) and the AST check of the GOALS reformat (step 4) are done.
- 2026-11-05: After the M1 differences report (`reports/M1_py_differences_2026-11-05.md` in the work folder), in this order:
  1. **Now:** fast-forward my fork's `master` to GOALS `master`. Show me what will be pushed and ask before pushing. Then stop. *(Done 2026-11-05: fork `master` `377cfef`→`39e298b`, fast-forward, pushed with my OK.)*
  2. **Next, after my OK:**
     - Make a separate branch from GOALS `master` (e.g. `sync-local-2026-11`), not from my fork's `master`.
     - Put on it my local small real fixes plus three no-effect changes, and nothing else:
       - fixes: `waveOpt` sorting, `float32` contcube wavelengths, the hidden-file filter in `read_inst`, and the two `sourceSED` fixes;
       - no-effect changes: `phot_dict` passed to `get_model_fluxes`, `w.celestial` in CRETA, and the `save_result` removal.
     - Write edits to reformatted files in GOALS's layout. Remove the debugging leftovers rather than commenting them out.
     - Show me the full diff for line-by-line review.
     - With my OK, push the branch to my fork.
     - With my OK, open the PR from that branch to GOALS. I approve and merge it myself on GitHub; never merge on GOALS.
     - After I merge, bring my fork's `master` up to GOALS again (ask before pushing).
  3. **Later:** the not-ready items (`norm_factor`, `calc_phot_weights`), the GOALS bugs, and tests of my code.
- 2026-11-06: I approved all 11 hunks of `sync-local-2026-11` line by line: 8 commits `fd50066`..`c086c34` on top of GOALS `master` `39e298b`, in 5 files (`cafe.py`, `cafe_helper.py`, `cafe_io.py`, `sourceSED.py`, `CRETA/cube_preproc.py`). Any later change to the branch must be shown to me again.
- 2026-11-06: `sync-local-2026-11` pushed to my fork with my OK (tip `c086c34`). Before the PR is opened, show me its exact title and description for review.
- 2026-11-06: PR opened with my OK and my own title and text: https://github.com/GOALS-survey/CAFE/pull/99, "Small (inconsequential) fixes", `tdiazsantos:sync-local-2026-11` @ `c086c34` → GOALS `master` (`39e298b`). 8 commits, 5 files, +11/−57. GitHub reports it mergeable and shows no CI checks. Its text is in `reports/PR_sync-local-2026-11_body.md` in the work folder. Later the same day, with my OK, I changed one phrase in the description: "is handled in the helper" → "is written elsewhere". I merge it myself on GitHub; never merge, approve or close anything on GOALS. Next: after my merge, bring my fork's `master` up to GOALS again, and ask before pushing.
- 2026-11-06: I merged PR #99 on GitHub (09:52 UTC, merge commit `7299306`, parents `39e298b` + `c086c34`) and deleted the fork branch `sync-local-2026-11`. GOALS `master` is now `7299306`, and its file tree is identical to the approved `c086c34`. Next: fast-forward my fork's `master` to `7299306`, asking before pushing.
- 2026-11-06: Step 2 is complete:
  - My fork's `master` went `39e298b`→`7299306` (fast-forward, pushed with my OK), so fork `master` = GOALS `master` = `7299306`.
  - With my OK, the work-folder clone was cleaned up: the worktree `cmp/sync-local`, the local branch `sync-local-2026-11` (deleted with `git branch -d` after setting its upstream to `origin/master`, which contains it; no force) and the stale `origin/sync-local-2026-11` ref.
  - The comparison worktrees `cmp/fork-master` (local `master` @ `377cfef`), `cmp/goals-master` (`39e298b`) and `cmp/local-wip` (`135aa70`) stay as they were. They show the pre-sync state.
  - Next: the freeze. I start it.
- 2026-11-06: The live `ipdb.set_trace()` at `dustgrainfunc.py:247` (GOALS master) stays out of this PR. It goes on the later bug list.
- 2026-11-05: The authorship rule (CLAUDE.md §2) applies to commits made in this project. Commits by GOALS contributors that arrive unchanged (e.g. through a fast-forward) are not covered by it.
- 2026-11-05: **Exception to the testing rule, for step 2 only.** Port the listed fixes to `sync-local-2026-11` without tests now; the tests come after the sync, as decided above. Before showing the diff, re-run the existing M0 import smoke test on the branch, only to catch typos from the rewrite.
- 2026-11-05: Keep the old run outputs in the work folder (`runs/m1_1d`, `runs/m1_1d_gi`, `runs/creta_grid`, `data/NGC7469/creta_grid3x3`, `scratch/`).
- 2026-11-04: The work folder is `/Users/tanio/pywork/cafe_work`.
- 2026-11-04: The freeze happens at the end of M1. Tag `legacy-2026-11`, old folder → `CAFE_legacy`, new clone at `/Users/tanio/Sync/pywork/CAFE`, branch `dev`. *(Details superseded 2026-11-06; see below.)*
- 2026-11-06: **Freeze plan** (steps in "Milestones → Freeze"): *(The tag target and folder name were corrected the same day; see "Freeze corrections" below.)*
  - One tag, `legacy-2026-11`, on `135aa70` (the local snapshot). The earlier plan for a tag on `377cfef` is dropped; that state is already in the history.
  - I rename the folder to `CAFE_legacy` and clone my fork to `/Users/tanio/Sync/pywork/CAFE`.
  - In a new session there: add `upstream`, create `dev` from `master`, and copy the project files, both environment files and `.claude/settings.local.json` from `CAFE_legacy`.
  - The project and environment files are committed on `dev`; `.claude/` is not. Ask before pushing `dev` to my fork.
- 2026-11-06: Tag `legacy-2026-11` (on `135aa70`) pushed to my fork with my OK. Only `135aa70` was newly published; I am its author, and there are no trailers. *(That tag was deleted the same day; see below.)*
- 2026-11-06: **Milestones after the freeze:** *(Superseded the same day; see below.)*
  - M2 brings my remaining local changes from `legacy-2026-11` into `dev` one at a time, each with tests.
  - M3 is cube-fit performance (previously M2).
  - Later items unchanged.
- 2026-11-06: **Freeze corrections** (replace the tag and folder parts above):
  - **Tag.** "Legacy" means the stable synced version, not my work in progress.
    - `legacy-2026-11` on `135aa70` was deleted locally and on my fork, with my OK.
    - `legacy-2026-11` was recreated on `7299306` (my fork's `master` = GOALS `master`) and pushed to my fork, with my OK. Tag object `81315ba`, tagger me, no trailers; the push published no new commits.
  - **Work in progress** stays on branch `local-wip-2026-11` (`135aa70`) in the old folder. It's the source for M3.
  - **Folder.** The old folder is renamed `CAFE_presync_2026-11`, not `CAFE_legacy`. The folder line in CLAUDE.md §5 was updated with my permission.
- 2026-11-06: **Milestones after the freeze** (replace the entry above):
  - M2: bugs in the synced version (GOALS) only. Each fix minimal and tested, then a PR to GOALS after my line-by-line review. After I merge, sync my fork's `master` with GOALS again.
  - M3: the bugs that exist only in my local changes, and bringing my local changes from `local-wip-2026-11` into `dev` one at a time, each tested.
  - M4: cube-fit performance.
  - When I approve M2, start by listing which bugs from the M1 report and the candidate list are in the synced version, and which exist only in my local changes.
- 2026-11-06: **Claude attribution stays off** until I decide whether commits going to GOALS may show Claude as co-author. This overrides "co-authorship starts with M2" (the 2026-11-04 entry above and CLAUDE.md §2) until then. *(Decided 2026-11-06; see "Claude co-authorship" below.)*
- 2026-11-06: Branch `local-wip-2026-11` (`135aa70`) pushed to my fork as a backup, with my OK. Only `135aa70` was newly published; I am its author, and there are no trailers.
- 2026-11-06: **CLAUDE.md edits**, with my permission:
  - §2: the co-authorship sentence now says attribution stays off after the freeze until I decide about GOALS commits.
  - §2 and §5: "legacy folder" / "legacy working copy" → "pre-sync folder".
  - §5: the old folder line now reads `CAFE_presync_2026-11`.
  - The `cafe-legacy` env and `environment-legacy.yml` keep their names; they refer to the old library versions.
- 2026-11-06: **Freeze complete.**
  - The new clone has branch `dev` with 3 commits on `7299306`: the project files, the environment files, and this brief updated for the new layout (tip `5812048`). Pushed to my fork with my OK. Only those 3 commits were newly published; I am their author, and there are no trailers.
  - With my OK, push to `upstream` is disabled in the project clone, as in the work-folder clone: `git remote set-url --push upstream DISABLED-no-push-to-GOALS`. PRs from my fork are the only route to GOALS. Fetch from `upstream` still works.
  - Next: M2, which waits for my approval.
- 2026-11-06: **Claude co-authorship** (replaces "Claude attribution stays off" and the co-authorship part of the 2026-11-04 entry above):
  - No Claude co-authorship on anything that goes to GOALS, ever: commits, PR titles and PR descriptions. This includes M2.
  - Claude co-authorship may start in M3, and only on commits that stay on my fork.
  - If a change made with co-authorship later goes to GOALS, the commits for the GOALS PR are made fresh from `upstream/master` without any Claude trailer, and every commit is checked before pushing.
  - Attribution stays off in `.claude/settings.local.json` until I approve M3.
  - CLAUDE.md §2 updated to match, with my permission: the settings sentence and the pre-push check, plus a new "Claude co-authorship after M1" rule.
- 2026-11-06: **M2 approved.**
  - First step only: list the bugs from the M1 report and the candidate list, sorted into (a) bugs in the synced version (GOALS) and (b) bugs only in my local changes. For each (a) bug: file:line, what goes wrong, and when it happens in normal use. Then stop for my review. No fixes yet.
  - Any later PR to GOALS: the description is a brief human summary of 2 or 3 sentences, and there is no Claude co-authorship anywhere.
- 2026-11-06: **M2 scope** (numbers as in `reports/M2_bug_list_2026-11-06.md`):
  - Fix now, each minimal and tested, one commit each:
    - #1 `np.NaN` in CRETA;
    - #2 `fit_cube`'s default `pattern`, set to `'snr'`, the default `get_fit_sequence` already uses;
    - #4 `read_spec`'s `wave_min` / `wave_max`;
    - #9 CRETA's trailing-slash handling.
  - Also fix:
    - #3 a spaxel hitting `max_nfev` must not stop the cube: warn clearly, keep lmfit's result for that spaxel, and continue;
    - #5 `plot_cafefit` reads `'gamma'`, the key `save_asdf` writes.
  - Physics decisions for later, not in this PR: #6, #7, #11, #13.
  - Later: #8, #10, #12, #14, #16, #17, #18. #15 (`NPROC`) goes to M4.
  - Work on a branch from `upstream/master`, then show me the full diff for line-by-line review. Tests stay in the work folder; the PR contains only the fixes. Don't push.
- 2026-11-06: **M2 diff review.**
  - I approved hunks 1–4 and 6–10 (#1, #2, #4, #5, #9) line by line.
  - For #3 (hunk 5), I asked for a smaller change: delete only the `raise` line and keep `acceptFit = False`. The existing refit loop then retries and, after `MAX_LOOPS`, prints its own "fitting was unsuccessful" message and continues.
  - The branch was rebuilt to keep one commit per fix: `8776826` is the new #3, and #4, #5 and #9 were re-applied unchanged (same patch IDs) as `e78de07`, `268e816` and `c76dcb2`. The old tip was `ae27e19`.
  - Then, for #3: replace the `raise` line with a print of the same message, starting with "WARNING: ", and keep `acceptFit = False` so the retry loop runs as before. The branch was rebuilt again: `a0c8cf5` is the new #3, and #4, #5 and #9 are `c6d6245`, `7221d60` and `40cac7c` (same patch IDs). The previous tip was `c76dcb2`.
  - I approved the new hunk 5. **All 10 hunks of `m2-fixes-2026-11` are now approved line by line:** 6 commits `151ea38`..`40cac7c` on GOALS `master` `7299306`, in 4 files (`cafe.py`, `creta.py`, `cube_handler.py`, `userAPI.py`). Any later change to the branch must be shown to me again.
- 2026-11-06: `m2-fixes-2026-11` pushed to my fork with my OK (tip `40cac7c`). Only its 6 approved commits were newly published; I am their author, and there are no trailers. PR text, mine:
  - Title: "Additional small fixes to CAFE and CRETA".
  - Description: in `reports/PR_m2-fixes-2026-11_body.md` in the work folder.
  - Before opening the PR to GOALS, ask "Open PR m2-fixes-2026-11 → GOALS-survey/CAFE?" and wait for a clear yes. I merge it myself on GitHub.
- 2026-11-06: **PR opened** with my OK: https://github.com/GOALS-survey/CAFE/pull/100, "Additional small fixes to CAFE and CRETA", `tdiazsantos:m2-fixes-2026-11` @ `40cac7c` → GOALS `master` (`7299306`).
  - 6 commits, 4 files, +17/−17. Its description is identical to my text. There is no Claude attribution anywhere.
  - GitHub reports it mergeable and shows no CI checks.
  - I merge it myself on GitHub; never merge, approve or close anything on GOALS.
  - Next: after my merge, bring my fork's `master` up to GOALS again, asking before pushing.
- 2026-11-06: `dev` pushed to my fork with my OK (`52ba88a`→`819b503`, 8 commits, `PROJECT_BRIEF.md` only, no trailers).
- 2026-11-06: **Branch names** describe their content, not our milestones (e.g. `GOALS-fixes-2026-11`, not `m2-fixes-2026-11`). This applies from now on. `m2-fixes-2026-11` keeps its name, because renaming it would close PR #100.
- 2026-11-06: **PR #100 merged.**
  - I merged it on GitHub at 13:52 UTC: merge commit `3147e2a`, parents `7299306` + `40cac7c`.
  - GOALS `master` is now `3147e2a`, and its file tree is identical to the approved `40cac7c`.
  - The merge commit's message says "from tdiazsantos/GOALS-fixes-2026-11". The PR's head branch was `m2-fixes-2026-11`, and it is no longer on my fork.
  - The local `master` in the project clone was fast-forwarded to `3147e2a`; that is local only.
  - Next:
    - fast-forward my fork's `master` `7299306`→`3147e2a`, asking before pushing; only the merge commit is new to the fork;
    - after that, M2's scope is done, and M3 waits for my approval.
  - Still in place:
    - the local branch `m2-fixes-2026-11`, which tracks the deleted `origin/m2-fixes-2026-11`;
    - its worktree `cmp/m2-fixes` in the work folder.
    Removing them needs my OK.
  - *(All done the same day; see the next entry.)*
- 2026-11-06: **M2 sync and clean-up**, each step with my OK:
  - My fork's `master` went `7299306`→`3147e2a` (fast-forward), so fork `master` = GOALS `master` = `3147e2a`. Only the merge commit was new to the fork.
  - `dev` went `819b503`→`f398f51`: `dd55cc1` (branch naming) and `f398f51` (merge record).
  - The worktree `cmp/m2-fixes` was removed (it was clean). The local branch `m2-fixes-2026-11` was deleted with `git branch -d` (no force); it is contained in `master`.
  - The stale remote-tracking ref `origin/m2-fixes-2026-11` was removed with `git branch -d -r`. No other stale refs are left.
  - M2's scope is done. M3 waits for my approval.
- 2026-11-06: **M2 continues with a second GOALS round** (numbers as in `reports/M2_bug_list_2026-11-06.md`):
  - Branch from `upstream/master` (`3147e2a`), named after its content: `GOALS-small-fixes-2026-11`. One commit per fix, each minimal:
    - #8: remove the try/except around `fitter.minimize` in `cafe_grinder`, so lmfit's own error is raised;
    - #12: replace the remove-while-looping hidden-file loops in `creta.py` with list comprehensions, as in PR #99;
    - #14: replace `ipdb.set_trace()` in `dustgrainfunc.py` with a clear error saying custom SED arrays are disabled and a source name must be used;
    - #17: make the `'\,'` strings in `cafe_lib.py` raw strings, without changing the labels.
  - These are evident fixes: check them by reading, a static check and the import smoke test, with no data runs.
  - Then show me the full diff for line-by-line review. Don't push.
- 2026-11-06: **Second GOALS round reviewed.**
  - I approved all 6 hunks of `GOALS-small-fixes-2026-11` line by line: 4 commits `a2d2ba1`..`f76a4c0` on GOALS `master` `3147e2a`, in 4 files (`cafe.py`, `cafe_lib.py`, `dustgrainfunc.py`, `creta.py`). Any later change to the branch must be shown to me again.
  - PR text, mine:
    - Title: "More small fixes to CAFE and CRETA".
    - Description: in `reports/PR_GOALS-small-fixes-2026-11_body.md` in the work folder.
  - Next: ask before pushing the branch to my fork, then ask "Open PR GOALS-small-fixes-2026-11 → GOALS-survey/CAFE?".
- 2026-11-06: `GOALS-small-fixes-2026-11` pushed to my fork with my OK (tip `f76a4c0`). Only its 4 approved commits were newly published; I am their author, and there are no trailers. Next: ask "Open PR GOALS-small-fixes-2026-11 → GOALS-survey/CAFE?".
- 2026-11-06: **PR opened** with my OK: https://github.com/GOALS-survey/CAFE/pull/101, "More small fixes to CAFE and CRETA", `tdiazsantos:GOALS-small-fixes-2026-11` @ `f76a4c0` → GOALS `master` (`3147e2a`).
  - 4 commits, 4 files, +16/−24. Its description is identical to my text. There is no Claude attribution anywhere.
  - GitHub reports it mergeable and shows no CI checks.
  - I merge it myself on GitHub; never merge, approve or close anything on GOALS.
  - Next: after my merge, bring my fork's `master` up to GOALS again, asking before pushing.
- 2026-11-06: **PR #101 merged.**
  - I merged it on GitHub at 16:57 UTC: merge commit `788be50`, parents `3147e2a` + `f76a4c0`. I deleted the branch on GitHub.
  - GOALS `master` is now `788be50`, and its file tree is identical to the approved `f76a4c0`.
  - With my OK:
    - the worktree `cmp/GOALS-small-fixes` was removed (it was clean);
    - the local branch `GOALS-small-fixes-2026-11` was deleted with `git branch -d` (no force); it is contained in `master`;
    - the stale ref `origin/GOALS-small-fixes-2026-11` was removed. No other stale refs are left.
  - The local `master` was fast-forwarded to `788be50`.
  - Next: fast-forward my fork's `master` `3147e2a`→`788be50` and push `dev`, showing me first what each push publishes. With that, M2's second round is done, and M3 waits for my approval.
  - *(Done the same day, with my OK: my fork's `master` `3147e2a`→`788be50` (fast-forward; equal to GOALS `master`), and `dev` `f398f51`→`72c3481` (7 commits, `PROJECT_BRIEF.md` only, no trailers). M2's second round is done; M3 waits for my approval.)*
- 2026-11-06: **Last GOALS round of M2: physics decisions #13, #6 and #7** (numbers as in `reports/M2_bug_list_2026-11-06.md`). Branch from `upstream/master`, named after its content: `GOALS-physics-fixes-2026-11`. One commit each, minimal:
  - #13: in `cafe_helper.py`, the PAH peak lower bound becomes `drude[2][i]/(1.+inpars['EPSPEAK_PAH'])`, as in the Gauss branch.
  - #6 (temporary): in `fit_cube`, the image for the fitting sequence is the `nansum` over all wavelength channels instead of channels 10–19. A proper SNR image is still to come.
  - #7: in `save_asdf`, the line `'strength'` is computed like the PAH strength, as an integrated flux in W m⁻²: √(2π) × (c/λ0) × (gamma/2.35482) × peak × 1e-26. This is algebraically the formula `line_table` already uses for line fluxes (`cafe_io.py:926–931`).
  - #11 (`check_fit_pars`' absolute tolerance) waits for M3, together with `norm_factor`.
  - Check by reading, a static check and the import smoke test, with no data runs. Then show me the full diff for line-by-line review. Don't push.
- 2026-11-06: **Last GOALS round reviewed.**
  - At my request, the #7 expression is on one line.
  - I approved all 3 hunks of `GOALS-physics-fixes-2026-11` line by line: 3 commits `02fae32`..`32ba98f` on GOALS `master` `788be50`, in 3 files (`cafe_helper.py`, `cafe.py`, `cafe_io.py`). Any later change to the branch must be shown to me again.
  - Next: my PR title and description, then ask before pushing the branch to my fork, then ask "Open PR GOALS-physics-fixes-2026-11 → GOALS-survey/CAFE?".
  - Then I asked to drop the outdated `#  Should add integrated gauss` comment from hunk 3 and keep the closing brace. The #7 commit is now `11b8c65`, and hunk 3 needs my review again.
  - Then I asked to restore the multi-line layout of the strength formula, still without the comment. The #7 commit is now `f3d81f2`; its formula lines are identical to `70002f2`. Hunk 3 needs my review again.
  - I approved the new hunk 3. **All 3 hunks of `GOALS-physics-fixes-2026-11` are approved line by line:** 3 commits `02fae32`..`f3d81f2` on GOALS `master` `788be50`. Any later change to the branch must be shown to me again.
  - PR text, mine:
    - Title: "Last small fixes to CAFE".
    - Description: in `reports/PR_GOALS-physics-fixes-2026-11_body.md` in the work folder.
  - Next: ask before pushing the branch to my fork, then ask "Open PR GOALS-physics-fixes-2026-11 → GOALS-survey/CAFE?".
- 2026-11-06: `GOALS-physics-fixes-2026-11` pushed to my fork with my OK (tip `f3d81f2`). Only its 3 approved commits were newly published; I am their author, and there are no trailers. Next: ask "Open PR GOALS-physics-fixes-2026-11 → GOALS-survey/CAFE?".
- 2026-11-06: **PR opened** with my OK: https://github.com/GOALS-survey/CAFE/pull/102, "Last small fixes to CAFE", `tdiazsantos:GOALS-physics-fixes-2026-11` @ `f3d81f2` → GOALS `master` (`788be50`).
  - 3 commits, 3 files, +10/−4. Its description is identical to my text. There is no Claude attribution anywhere.
  - GitHub reports it mergeable and shows no CI checks.
  - I merge it myself on GitHub; never merge, approve or close anything on GOALS.
  - Next: after my merge, bring my fork's `master` up to GOALS again, asking before pushing, then clean up the worktree, the local branch and the stale ref with my OK.
- 2026-11-06: **PR #102 merged.**
  - I merged it on GitHub at 17:41 UTC: merge commit `ca10c84`, parents `788be50` + `f3d81f2`. I deleted the branch on GitHub.
  - GOALS `master` is now `ca10c84`, and its file tree is identical to the approved `f3d81f2`.
  - The merge commit's message says "from tdiazsantos/GOALS-last-small-fixes-2026-11". The PR's head branch was `GOALS-physics-fixes-2026-11`.
  - The local `master` was fast-forwarded to `ca10c84`.
  - Next, each with my OK:
    - fast-forward my fork's `master` `788be50`→`ca10c84` and push `dev`, showing me first what each push publishes;
    - remove the worktree `cmp/GOALS-physics-fixes`, the local branch `GOALS-physics-fixes-2026-11` and the stale ref `origin/GOALS-physics-fixes-2026-11`.
  - With that, M2 (all three GOALS rounds) is done, and M3 waits for my approval.
  - *(Done the same day, with my OK:*
    - *my fork's `master` `788be50`→`ca10c84` (fast-forward; equal to GOALS `master`);*
    - *`dev` `72c3481`→`1252ecb` (12 commits, `PROJECT_BRIEF.md` only, no trailers);*
    - *the clean worktree `cmp/GOALS-physics-fixes` removed, the local branch deleted with `git branch -d`, and the stale ref removed. No other stale refs are left.*
    - ***M2 is done.** #11 waits for M3, and M3 waits for my approval.)*
- 2026-11-14: **M3 approved.**
  - First step: merge `master` (= GOALS `master` `ca10c84`) into `dev`, with no rebase and no force push, so M3 starts from the fixed version. Done: merge commit `c2915e9` (parents `35f0cd8` + `ca10c84`). The code on `dev` now equals GOALS `master`; only the project files differ.
  - **Co-authorship:** commit attribution on, PR attribution off, in `.claude/settings.local.json` (`commit` on, `pr` empty). It applies to commits that stay on my fork. Anything for GOALS follows the GOALS rule: no Claude trailer and no attribution, with fresh commits from `upstream/master`. Attribution was turned on after the commit that records this.
  - Then a plan only: my local changes from `local-wip-2026-11`, the local-only bugs and #11 (together with `norm_factor`), grouped, in the order I'd bring them into `dev`, each with what it does and a simple test. Done: `reports/M3_plan_2026-11-14.md`. Its open decisions are under "Awaiting my OK". Waiting for my review.
- 2026-11-14: `dev` pushed to my fork with my OK (`1252ecb`→`8e0291b`: `35f0cd8`, the merge `c2915e9`, `8e0291b`; no trailers).
- 2026-11-14: **M3 decisions:**
  - **D1:** yes, one NGC7469 tutorial 1D fit as a shared fixture for the product tests.
  - **D7:** rename the contcube extension `'fCon'` → `'fCON'` only if nothing in CAFE, CRETA or my scripts reads `'fCon'`.
    - Result: only the line that writes it mentions `'fCon'`.
    - My pre-sync notebooks read `contcube['fCON']` and the other upper-case names.
    - astropy stores EXTNAME in upper case (`FCON` in both cases) and looks it up case-insensitively, so the rename changes nothing on disk.
    - So: rename.
  - **D8:** my input files (inpars, opt, line tables, CRETA parameter files) stay out of the shipped defaults.
  - **D2–D6:** when we reach each group, show me the options, the current GOALS behaviour and your recommendation.
  - Work one group at a time. Group 1 first, then stop for my review.
- 2026-11-14: **Standing rule: review of every code change** (CLAUDE.md §2). For every code change, on any branch, show me:
  - the full diff, hunk by hunk;
  - for each change, a short paragraph on the reason for it (what the problem was) and how it is addressed.

  Nothing is pushed and no next group starts until I approve it. GOALS changes also follow the GOALS rule. Applied first to M3 group 1 (`6d62e73`..`2263c17`).
- 2026-11-14: **M3 group 1 approved.** `dev` pushed to my fork with my OK (`8e0291b`→`f45a02b`, 7 commits, all mine, each with the Claude co-author trailer allowed on fork-only M3 commits). Then group 2 starts with D2 only, and stops for my decision before anything is ported.
- 2026-11-14: **D2: option C.**
  - The photometric weights keep only the interval term R₀·Δλ/λ, without the factor (median SNR_spec / median SNR_phot)². So each photometric point keeps its own uncertainty.
  - Before: GOALS weighted photometry by plain 1/σ²; my local formula had the SNR factor.
  - Then port group 2, each change shown hunk by hunk with its reason (standing rule).
- 2026-11-14: **M3 group 2: commits 1–3 approved** (`2063569`, `44f0d34`, `ee33a5d`).
  - Commit 4 is redone, not added as a new commit, with the five `np.gradient` lines in `cafe_grinder` in place of `calc_phot_weights`.
  - Also asked for: a check of groups 1–2 for other simplifications; one real fit with photometry; G1 logged as a GOALS bug.
  - For the real fit I chose the 3 test points plus the 2 FAKE points of my notebook (5 points), and the shipped `photometry_opt.cafe`.
- 2026-11-14: **Standing rule: the simplest form when bringing in my local changes** (CLAUDE.md §8).
  - Faithfulness to my old code is not a goal. Write each change in the simplest form that gives the same result (personal rule on simplicity).
  - If my old code can be replaced by something shorter, or by an existing NumPy, astropy or lmfit function, do that, and say so in the change's paragraph.
  - Applied first to group 2 commit 4: `calc_phot_weights` (47 lines) became five lines with `np.gradient` in `cafe_grinder`.
- 2026-11-14: **New commit 4 (`d7f07bb`) and CLAUDE.md §8 approved.**
- 2026-11-14: **A short GOALS round for G3 and G1, before group 3.** On a branch from `upstream/master`, named after its content (`GOALS-photometry-fixes-2026-11`). One commit each, minimal, each with its failing case shown first. These commits go to GOALS, so no Claude co-author trailer.
  - G3: in `synphot`, do the unit conversion on a copy, so the model isn't modified in place.
  - G1: `read_phot` sorts the photometry by wavelength.
  - Then, on that branch, rerun the photometry fit with `photometry_opt.cafe` (`DoFilter = True`) to confirm it works. Show me the diff hunk by hunk with the reason paragraphs.
  - G2 stays for the dead-code clean-up.
- 2026-11-14: **Both hunks of the G3/G1 round approved, then a change of plan: no more pushes or PRs to GOALS** (CLAUDE.md §2).
  - From now on, fixes to GOALS bugs go only into `dev` on my fork. My fork's `master` stays equal to GOALS `master`.
  - Applied at once: cherry-pick `f44f96e` and `c0bd2c6` onto `dev`, delete the local branch `GOALS-photometry-fixes-2026-11` (never pushed), and rerun the photometry fit with `photometry_opt.cafe` on `dev`. Then wait before group 3.
- 2026-11-15: **D2 option C stays as the photometry weighting.** The spectral error budget is a separate physics decision, to be settled with a synthetic known-truth test: one CAFE model with known parameters, a spectrum at realistic SNR, photometry, a ~5% calibration offset and a ~1–2% model mismatch. Variants: (1) option C alone; (2) option C plus a per-channel 1–2% model-error floor; (3) option C plus one free spectrum-to-photometry scale with a 5.6% prior. Run from the work folder, no code change on `dev`, then stop for my decision.
- 2026-11-15: **One last synthetic check of the floor, and the scale factor deferred.** Same setup, from the work folder, no code change on `dev`: true mismatch 1.5%, fitted with floors of 0.75% and 3%, to see whether the recovery of the dust shape and the far-IR bands still holds. The free scale factor for the calibration offset is logged as an idea for later (under "Later"), not tested. Then stop for my decision on the floor.
- 2026-11-15: **Spectral error floor: 1% of the observed flux** (physics decision). Added in quadrature to the quoted spectral uncertainties and used only in the fit's χ²; the saved products and `check_fit_pars` keep the quoted errors. One option in the opt file's `[FIT OPTIONS]`, default 0.01, so it can be changed or set to 0. Implemented on `dev` as its own change, in the simplest form, then shown to me hunk by hunk with its reason paragraph for my approval.
- 2026-11-15: **Commit `1f6bca0` (spectral error floor) approved; keep the fallback** of 0.01 for opt files without the option. Push `dev` to my fork, showing me first what it publishes. **Update `DESIGN.md` once, at the end of M3, covering all M3 changes.** Then start group 3: show me D3, the normalisation scope and #11, with the options, the current behaviour and your recommendation, and stop for my decision.
- 2026-11-15: **D3 decided (group 3).** Physics/numerics decisions:
  - D3e (c): automatic per-spectrum normalisation by the spectrum's own median |flux| (each spaxel's own in cubes) before the fit, scaled back after. It replaces my `norm_factor`, which is not ported. `read_spec(flux_scale=…)` stays as it is.
  - D3a (c): no change in `check_fit_pars`; its absolute 10⁻⁵ peak tolerance then acts relative to the spectrum's median |flux|.
  - D3b–d, as proposed: the spectrum's and the photometry's flux and errors are divided; only the line/PAH `_Peak` (`g_*`, `d*_*`) value, stderr, min and max are scaled (not `o_*_Peak`, not `_FLX`); the parcube is fully in physical units; `cont_profs['flux0']` is scaled back for the products.
  - Two commits, in the simplest form (CLAUDE.md §8): `fit_spec`, then `fit_cube`. Each is shown hunk by hunk with its reason paragraph and approved before the next.
  - Push `dev` to my fork now, showing first what it publishes (done: `f45a02b`→`1523059`, the range shown to me the turn before).
- 2026-11-15: **The normalisation commit approved, with a wording change** (now `476c6ef`; the amended hunk is shown to me before the push).
  - **Standing convention: CAFE's units are fixed**, fluxes in Jy and wavelengths in µm. Never describe anything as depending on "flux units". When a result changes with the flux scale, describe it as depending on the source's flux level (brightness). Recorded in CLAUDE.md §4, here and in `DESIGN.md` (this entry ahead of the end-of-M3 update). The existing mentions in the commit's comment and in this brief are corrected.
  - The non-unique convergence is logged as an important finding for M4 (see M4). Fit settings stay my decision.
  - Then push `dev` to my fork, showing first what it publishes, and go on to group 4: show me D4 and D5 with the options, the current behaviour and your recommendation, and stop.
- 2026-11-15: **`dev` pushed** (`1523059`→`7880a8d`, the 5 commits shown to me). **D4 and D5 decided (group 4):**
  - D4 (a): the reference-PAH continuum window stays at ±10,000 km/s, as in GOALS. My local ±γ_PAH is not brought in.
  - D5 (a): the photometry-only model grid stays at 250 points per decade, as in GOALS. My local R × λ_min is not brought in.
  - Then group 5: show me D6 with the options, the current behaviour and your recommendation, and stop.
- 2026-11-15: **D6 changed: one general option for the reference band, instead of porting `stitch_to_shortest`.**
  - The user chooses the band the spectrum is stitched to. The current default (the last band) and `stitch_to_shortest` (the first band) become special cases, so only one option exists.
  - Compute the cumulative factors as before, chaining through gaps with the unknown ratio set to 1.0 (D6 a), then divide by the reference band's factor, so every band lands on the reference band's level.
  - Default: the last band, as now. This changes the default only for spectra with gaps.
  - The grid extraction gets the option too if it uses the same stitching code.
  - First show me how the user specifies the band (names, where it is set), then the diff hunk by hunk with its reason paragraph and the test, and wait for my approval.
- 2026-11-15: **Commit `be4201c` (the reference band for stitching) approved.** Push `dev`, showing me first what it publishes. Then fix G4 on `dev`: pass `w.celestial` in `doGridPhotometry`, as the single extraction does; show the failing case first, then the diff hunk by hunk with its reason paragraph, and rerun the real NGC7469 grid test in `cafe-dev`. G5 and G6 stay logged for later.
- 2026-11-15: **`dev` pushed** (`7880a8d`→`beb8cf6`, the 5 approved commits). **Commit `5c7085a` (G4) approved.** The photutils-version finding is logged as it is (see "Biases"). After confirming that the M3 list is done apart from the `DESIGN.md` update, fix the new grid problems: G7, G8, and `w.celestial` in `doPSFGridPhotometry` (its path stays untested until G6); leave `sliceGridExtractionPhotometry` for the dead-code clean-up. Show the failing cases, then the diff hunk by hunk with reason paragraphs, and rerun the real NGC7469 grid extraction in `cafe-dev` without the test-side stand-ins. Update `DESIGN.md` last, then stop.
- 2026-11-15: **Before marking M3 complete, fix G5 and G6.** G6: confirm it with a real NGC7469 grid extraction with aperture correction, then fix it; show the failing case, the diff hunk by hunk with reason paragraphs, and the rerun. G5: tell me whether the `parameter_file=False` path is used anywhere (CRETA, my notebooks and scripts in the pre-sync folder), then propose the simplest fix, or removing that path if nothing uses it, and wait for my decision.
- 2026-11-15: **Approved: `56b4c75`, `d41e6b1`, `1e66caf` (the grid fixes) and `82539c1` (G6).** **G9: use `r_ap` for the PSF photometry**, the same aperture as the data, which is what an aperture correction requires; show me the diff hunk by hunk with its reason paragraph. The path stays untested end to end until CRETA's PSF cubes are found. **G10 stays logged.** **G5: option (a)**; show me its diff too. In `DESIGN.md`, change the cube flow's "the M2 target" to "the M4 target", and add the G6, G9 and G5 commits to the M3 list. Then wait for my approval before pushing.
- 2026-11-15: **`dev` pushed** (`beb8cf6`→`1926c7b`, the 12 commits shown to me). **G9 is recorded as a typo fix** (`r` was meant to be `r_ap`), not a physics decision. **Fix G12 now**: the metadata must record `bkg_r_in` and `bkg_an_w` from the parameter file; show the failing case, the diff hunk by hunk with its reason paragraph, and the rerun. **G10, G11 and G11's two related problems are one item, "CRETA aperture-correction path"**, to be fixed and tested end to end together once CRETA's PSF cubes are found; not with stand-in PSFs. After I approve G12, mark M3 complete in the brief and stop.
- 2026-11-15: **Naming rule (standing; CLAUDE.md §9):** variable names must identify what they hold; no generic names such as `r_in`, `width`, `s`, `dl`, `norm` or `factor`. It applies to all code written or changed from now on, and to the code added in M3. Apply it now: rename `r_in` and `width` in `singleExtraction` (e.g. `bkg_ann_r_in`, `bkg_ann_width`), and list the generic names introduced in M3's commits with proposed names. Generic names elsewhere in CAFE and CRETA go on the clean-up list, not changed now. Show me the renames hunk by hunk with their reason paragraphs, and wait for my approval before marking M3 complete or pushing.
- 2026-11-15: **Commit `2297264` approved.** Apply the proposed M3 names, with two changes: `norm` → `spec_norm_factor` (it is the factor the spectrum is normalised by), and `spec_fit` → `spec_with_unc_floor` (it holds the whole spectrum, not only its uncertainties). Include `ratio`, `xx` and `yy` as proposed; the other older names go on the clean-up list. One commit per file area, each shown hunk by hunk with tests (outputs bit-identical). Remove the scratch worktree `cmp/rename_before`. Then wait for my approval.
- 2026-11-15: **Approved: `1fc4f5a` (G12) and `5b0b051`.** **Addition to the naming rule (CLAUDE.md §9):** the more fundamental a variable is, the less explicit its name needs to be. Core names such as `wave`, `flux`, `z` or `params` stay as they are, and natural derived names stay too, e.g. `par` for one item of `params`. Explicit names are for secondary variables: helpers, indices and intermediate results. The same quantity keeps the same name across functions. Don't propose renaming core or natural names. Apply it now, amending `dd2c22e` and `b4d547a`: `par` stays `par` (not `fit_param`, not `par_name`); `scale_peaks` takes `spec_norm_factor` under that name and divides by it, the normalisation calls `scale_peaks(params, spec_norm_factor)` and the scaling back `scale_peaks(result.params, 1 / spec_norm_factor)`; in the photometry weights, keep `wave` and `R_0` as they were, with the original comment. Show me the amended hunks, then wait for my approval.
- 2026-11-15: **`scale_peaks` multiplies**, and its argument is called `scaling_factor`: `scale_peaks(params, scaling_factor)` multiplies the line and PAH peaks (value, bounds, stderr) by `scaling_factor`; the calls are `scale_peaks(params, 1 / spec_norm_factor)` going in and `scale_peaks(result.params, spec_norm_factor)` coming back. Keep `par`. Amend `a763bd4` accordingly. **`b113094` approved.** Then check the renamed code statically for undefined names, leftover old names, and accidental reassignment or shadowing; fit results don't need to be bit-identical. **M4 order:** first check that fitting a JWST spectrum alone works well, including the non-unique convergence; then fits with real photometry; then cube-fit performance. **Standing rules for tests (CLAUDE.md §10):** every test report starts with its setup (spectrum file and z, inpars and opt files, the photometry with values and origin, the number of free parameters); the fake-photometry setup is only for functional checks that compare code versions on identical input, never for judging parameter values or fit stability.
- 2026-11-15: **Commit `2ae9cb4` approved. M3 complete.** Push `dev` to my fork, showing me first what it publishes.
- 2026-11-15: **`dev` pushed** (`1926c7b`→`6b9136c`, the 10 commits shown to me). Attribution: commit attribution was turned on (PR attribution off) when I approved M3; CLAUDE.md §2 describes that state, and nothing for GOALS carries a Claude line.
- 2026-11-15: **Milestone split; don't start M4 yet.** M4: fitting a JWST spectrum alone, including the non-unique convergence. M5: fits with real photometry. M6: cube-fit performance and parallelisation, including the fitting order (#6). M7: clean-up and packaging. The CRETA aperture-correction path stays a separate item until the PSF cubes are found. Each milestone starts only after my approval. Earlier entries that give cube-fit performance as M4 mean M6.
- 2026-11-15: **`dev` pushed** (`6b9136c`→`fa348d8`, the 3 commits shown to me: the attribution text in CLAUDE.md §2, the record of the previous push, the milestone split).
- 2026-11-16: **M4 approved**, with the plan's recommended choices: NGC3256 nuc1 from my existing extraction as the second real spectrum; rounding-level perturbations only; S1 noise at the floored errors; Δχ² < 1 in the floored χ² as "the same fit"; NIRSpec + MIRI decided after stage 1. Except: 10 fits per setup, not 20. The report starts with one short summary table per setup; the full details go in a report file in the work folder.
- 2026-11-17: **Brief update with the M4 stage 1 results committed** (`5777ff7`).
- 2026-11-17: **Zero-flux freeze.** When a continuum component's `_FLX` reaches 0, its other parameters are fixed (TMP, TAU, MIX, COV, and the starburst's age parameters), as `check_fit_pars` already does for line and PAH peaks.
- 2026-11-17: **The `flux0` mismatch is to be fixed** (see "Biases", 2026-11-16), including the 0–2 `_FLX` limit when a component's reference wavelength is outside the data. The design is still open.
- 2026-11-17: **Commit `d6bd782` approved.**
- 2026-11-17: **One principle for the freeze: fix a parameter only when it no longer affects the model.** So (a) when a component's TAU reaches 0, its MIX and COV are fixed too; (b) the freeze leaves free any parameter that another component's expression uses (e.g. `WRM_TAU` through `PAH_TAU`).
- 2026-11-17: **Commit `672749d` approved.** Go on to M4 step 2.
- 2026-11-17: **M4 order: stage 2 first; the `flux0` fix stays in M4, after stage 2.** Stage 2 as planned (diagnostic runs; no default changes): R1 with a tighter FTOL and restarts from each end point (`x_scale='jac'` only if that is inconclusive); R2 the same with `FIT_CHK` off; S1 rebuilt so that its truth uses only the lines the fit keeps. Also report, from the stage 1 and stage 2 fits, whether `HOT_FLX` and `STB_FLX` are anticorrelated across fits at equal χ², and S1's fitted values against its truth.
- 2026-11-18: **Order of the dust temperatures:** set by sensible, non-overlapping T ranges in the inpars files, with no code change. A ratio constraint like Onion's is logged for future development (see "Later"). The T ranges for each shipped inpars file are proposed to me, starting from my pre-sync values where they exist; no inpars file changes until I choose them. *(Superseded 2026-12-01 for COO and WRM: `COO_TMP` and `WRM_TMP` run from 0 to ∞ in every shipped inpars file, as on GOALS master, so nothing keeps the order; see the entry of that date.)*
- 2026-11-18: **M4 next: the G14 fix.** Choose the two grid temperatures that bracket T; keep the log–log interpolation, the values at the grid points and the behaviour outside the grid unchanged. Failing case (`emissivity_jumps.py`), then the diff hunk by hunk with its reason paragraph, then the test. No PR to GOALS.
- 2026-11-18: **Commit `93a90dc` (G14 fix) approved.**
- 2026-11-18: **Dust T ranges applied to the shipped inpars files, except `inpars_jwst_miri_IIZw096.ini`** (unchanged for now): COO 3–50 K, WRM 50–200 K, HOT 200–1027.2 K. COO's start becomes 40 K where 75 K lies outside its range. Diff shown to me file by file. Then a rerun plan: R1, R2 and S1b regenerated with the fixed model and the new ranges.
- 2026-11-18: **Commit `4ab23ea` (dust T ranges) approved.**
- 2026-11-18: **M4 stage 3 reruns as proposed, before the `flux0` fix.** R1, R2 and S1c; sets plain, restart and `x_scale='jac'` + restart; 10 fits each. Restart rule: stop when 5 successive restarts together lower χ² by less than 1. S1c: the lines that `init_feats` drops on S1c's own data are set to 0 in its truth, with a check that the fit's line set keeps every true line. Then report and stop.
- 2026-11-18: **After M4 stage 3:** no more diagnostics in M4. HOT keeps its 200–1027.2 K range. The shipped fit settings stay as they are (`default_opt.cafe`: its FTOL, no restarts, no `x_scale`). R1's two end states and channel 4C, S1c with several noise seeds, and NIRSpec + MIRI go under "Later".
- 2026-11-18: **M4 next: the `flux0` fix.** Each component's `flux0` is the median flux of N = 20 channels around its reference wavelength λ₀, one-sided at the data edges. Diff hunk by hunk with its reason paragraph and its test; then stop.
- 2026-11-18: **Commit `c071ab1` (`flux0` fix) approved.**
- 2026-11-18: **M4's last step: the baseline.** Plain fits only, with the shipped settings, on R1 and R2, 10 each with the stage 1 rounding-level inputs, as the reference for M6. Then DESIGN.md brought up to date with all M4 changes.
- 2026-11-19: **M4 closed.** Push of `dev` to my fork approved. First M6 item: R2's fits at the 50 K wall between the COO and WRM ranges; M6's cube fits will show how often it happens, and the ratio constraint under "Later" is the candidate remedy. The M4 fit times are not a timing baseline.
- 2026-11-19: **Three items, then report and stop.** (1) Read-only, from the stage 3 records: the cost per fit in model evaluations (nfev; the machine was loaded) and wall time; for the restart chains, the distance to the chain's end point after 1, 2, 3, 5, 10 and 20 restarts, with the cumulative nfev relative to the plain fit. (2) Fix `mask_spec`: stop dropping channels with flux < 0 in both branches, keep the DQ, NaN and outlier masks; list, without changing it, any other code that drops negative channels or assumes positive flux; own commit with a synthetic test (a faint spectrum, S/N ~1 per channel); add it to the GOALS bug list, no PR. (3) On top of (2), a better line pre-selection in `init_feats`, keeping the rule "a line is fitted if its estimated peak is > 0": the peak as a least-squares amplitude over the channels within ±1 instrumental FWHM, weighted by the line's Gaussian profile; the continuum as the mean of the two sides' medians of the nearest 5 channels beyond 2 FWHM that are not within ±1 FWHM of another line in the tables. Keep the three-pass subtraction, the ×2 on the guesses, `force_all` and the PAH and opacity estimates. Own commit with a synthetic test over many noise realisations.
- 2026-11-19: **Commits `3fd7e7e` (`mask_spec`, G15) and `5e70c62` (`init_feats` peak estimate) approved as they are.** Both readings stay: the continuum windows avoid only the candidate lines, and the amplitude is Σ g (F − C) / Σ g². Logged, not acted on:
  - (a) intrinsically broad lines (see "Biases");
  - (b) the S/N 1 continuum shortfall (see "Biases");
  - (c) the other code that assumes positive flux, as listed with the `mask_spec` fix, except `flux0`, which changes.
- 2026-11-19: **No restarts and no `x_scale` by default** (from the stage 3 cost tables). Their cost is revisited in M6, where spaxels start from their neighbours' fits.
- 2026-11-19: **The HOT–STB degeneracy goes to M5** (near-IR photometry) **and to NIRSpec + MIRI for NGC7469.** R1 without channel 4C stays under "Later".
- 2026-11-19: **The M4 baseline is rerun with the current code at the start of M6**, since `init_feats` now changes R1's line set and starting values.
- 2026-11-19: **`flux0` becomes the median |flux| of the same 20 channels**, the convention `spec_norm_factor` already uses, so that channels < 0 never make it ≤ 0. `flux0` only sets the scale of `_FLX`.
  - Own commit, with its diff, reason and test: bit-identical when all 20 channels are > 0; on a faint synthetic spectrum whose window median is ≤ 0, `flux0` > 0 and the component fluxes in Jy recovered.
  - Commit the brief.
  - Read-only: is there an extracted NIRSpec + MIRI spectrum of NGC7469 in the pre-sync folder? Then report and stop.
- 2026-11-19: **Commit `688a02a` (`flux0` = median |flux|) approved.** In the faint test, "recovered" means within 2 stderr of the truth, for the components whose stderr is smaller than their flux. COO passes.
  - Logged: `NGC7469_NIRSpec+MIRI_reg1_04arcsec.dat` is in the rest frame (read it with z = 0), and `script/NIRSpec-MIRI_spec_script.py` reads it with z = 0.0163.
  - Commit the brief, show what a push of `dev` to my fork would publish, and stop.
- 2026-11-19: **Push of `dev` to my fork approved** (`84dc4c1`→`9b381cd`).
- 2026-11-19: **M5 approved.** First step: the NGC7469 NIRSpec + MIRI spectrum, with CRETA only (its single extraction and parameter files; no custom extraction code).
  1. Check that the NIRSpec and MIRI data folders can be read, and list the NGC7469 cubes in each (gratings, channels and bands, file names, pipeline version, date).
  2. Find out whether CRETA can take NIRSpec and MIRI cubes in one single extraction and stitch across the two instruments.
     - If it can, extract into the work folder with these settings:
       - centre on the nucleus with CRETA's centring, at the same sky position for every cube;
       - radius 1.5″ in every cube, as R1;
       - no aperture correction;
       - stitching reference band MIRI ch1-short.
     - If CRETA can't do any of these as stated, stop and tell me before extracting.
     - Then show the stitching ratios between bands and at the NIRSpec–MIRI join. Compare the new spectrum with R1 (the MIRI part, ratio per band) and with reg1 (read with z = 0; shape only, normalised, since the apertures differ).
     - If it can't: don't extract. The NIRSpec + MIRI spectrum is then reg1 (read with z = 0); tell me what CRETA would need to combine the two instruments.
  3. Report and stop; no fits yet.
- 2026-11-19: **M5 step 1's extraction choices approved:** the `wcsfix` NIRSpec cubes, all three gratings, centring at 5.4 µm.
- 2026-11-19: **M5 step 2: fit the NIRSpec + MIRI spectrum** (z = 0.0163) with `inpars_jwst_nirspec-miri_AGN.ini` and the shipped `default_opt.cafe`, no photometry: 10 plain fits with the rounding-level inputs.
  - For these fits only, in a work-folder copy of the inpars (the shipped file untouched): `read_spec(ignore_DQ=True)`; `STR_FLX = 0.2, True, 0., 2.` with STR_TAU fixed at 0; `Source_HOT = 'AGN'`; line resolving powers as they are.
  - Report the χ² spread and how many fits agree (Δχ² < 1); HOT, STB and STR per fit and their correlation; HOT's and STB's fractions of the continuum over 5–6 µm against R1's states A and B.
  - Log, not fixed yet: (a) CRETA's DQ, (b) the line resolving powers, (c) the shipped `nirspec-miri_AGN` inpars heating HOT with the ISRF. Then propose fixes for (a) and (b), no code, and stop.
- 2026-11-20: **Fixes (a) and (b) approved as proposed**, each its own commit, shown hunk by hunk with its reason and the tests listed in the proposals. Spectra without band names keep today's rule.
  - Also, read-only: where HOT_TMP's upper bound of 1027.2 comes from (code, tables, inpars history), what HOT_TMP represents (the radiation field's T_bb or a grain temperature), and what the emissivity grid allows at the top. I decide HOT's range from that. Then stop.
- 2026-11-20: **Review of (a) and (b).** `a1ff60a` approved. `9e8ccd5` approved with one change: `bandname` becomes an optional keyword at the end of `CAFE_param_generator`'s arguments (default: today's rule), so scripts that build it with the old arguments keep working; show me that hunk.
  - A band with no table in the inpars raises an error that names the band. Add the missing NIRSpec tables to the `SB_and_AGN` and `_reg` inpars; show me that diff.
  - Carbon sublimation: `sSubCar` = 1750 K for carbon grains; silicates stay at 1400 K. Its own commit, the diff hunk by hunk with its reason, and a test: silicate emissivities unchanged; carbon grains between 1400 and 1750 K kept; HOT's shape against T_bb up to the grid's top.
  - Then, in the work-folder inpars copy only, HOT_TMP's upper bound at 1750 K (the grid's top). Rerun the 10 plain NIRSpec + MIRI fits on the DQ-fixed extraction, without `ignore_DQ`. Report the χ² spread, HOT_TMP, and HOT's and DSK's fractions of the 5–6 µm continuum, against step 2. Shipped inpars unchanged until I've seen it. Then stop.
- 2026-11-20: **`5f3a533`, `173f758`, `fb585da` and `5073617` approved.** Fix the wording of `5073617`'s message (61% at 1027.2 K) before any push. *(Done: `076adbd`, same tree.)*
  - `_reg`: option (i), `read_inst` matches table names case-insensitively. Its own commit, hunk by hunk, with a test (the `_reg` inpars loads; every other shipped inpars gets the same tables as before). *(On hold: (i) alone does not make `_reg` load; see "Awaiting my OK".)*
  - Log, don't fix: DSK taking the near-power-law continuum is a limitation of CAFE's dust components (a temperature gradient seen as a power law), not something to fix.
  - Shipped inpars, all seven, one commit shown file by file *(done: `9ffc4b7`)*:
    - every free `_TAU` of COO, WRM, HOT and STB starts at 0.1, so extinction grows only where the data need it;
    - wherever DSK is free, `DSK_TAU = 0.0, False` (`miri_AGN`, `nirspec-miri_AGN`, `NGC7469_NIRSpec+MIRI_reg`), as `SB_and_AGN` already has it, so the disc can't take over other components' shape *(replaced 2026-11-22: `0.1, True, 0., 0.5`, commit `72e9edd`)*;
    - HOT_TMP's upper bound becomes 1750 K (the grid's top, now that carbon survives to 1750 K). *(Replaced 2026-11-27: 1521.3 K; see the decision of that date.)*
    - Every other bound, vary flag and expression stays as it is.
  - Then rerun the 10 NIRSpec + MIRI fits with the same changes in the work-folder copy (DQ-fixed extraction, no `ignore_DQ`). Report against `hot1750`: the χ² spread and end states, every `_TAU`, HOT_TMP, and HOT's, DSK's and STR's fractions of the 5–6 µm continuum. Then stop.
- 2026-11-20: **`9ffc4b7`: keep the 0.1 starts and HOT_TMP's bound; DSK_TAU's fix is under review.**
  - `inpars_jwst_NGC7469_NIRSpec+MIRI_reg.ini` goes to the M7 clean-up list (it can't load). Nothing else on it now.
  - One set that tests the candidate: NIRSpec + MIRI fits with the `tau01` copy, changing only DSK_TAU to `0.1, True, 0., 0.5` (DQ-fixed extraction, no `ignore_DQ`). Changed the same day: only j = 0, 1 and 2 (one batch of 3), not 10.
  - Report against `hot1750` and `tau01`: the χ² spread and end states, every `_TAU` (and whether DSK_TAU ends at its bound), HOT_TMP and COO_TMP (and whether at a bound), DSK_FLX, and HOT's, DSK's, WRM's, STR's and STB's fractions of the 5–6 µm continuum. Commit the brief; then stop.
- 2026-11-22: **DSK_TAU's shipped default: `0.1, True, 0., 0.5` wherever DSK is free** (`miri_AGN`, `nirspec-miri_AGN`, and `SB_and_AGN`, which I confirmed when asked; `_reg` stays on the M7 list). Its own commit, shown file by file *(done: `72e9edd`)*.
  - Log, don't act: (a) with DSK free, HOT_TAU and COO_TAU still end at 8–9 despite the 0.1 starts. Like DSK's role, this is the single-temperature dust components being bent toward a power law, part of the logged limitation. (b) The NGC7469 NIRSpec + MIRI fits have two end states 2% apart in χ². In one, STR is at 0 and DSK_TAU is 0.09. In the other, STR is on and DSK_TAU is 0.39. With the 0.1 starts the fits reach the STR-on one.
  - This closes the NIRSpec + MIRI step: NIRSpec removes M4's MIRI-only valley.
  - Commit the brief, show me what a push of `dev` to my fork would publish, and stop.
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
  - *(Done 2026-11-23: commit `9017022`, approved 2026-11-23 with the multiple and the minimum; see the next entry.)*
- 2026-11-23: **Commit `9017022` approved:** CRETA's per-plane annulus for point sources, with the multiple 2 (`r_ann_in = 2 × user_r_ap`) and a minimum of 50 valid annulus pixels per plane.
  - For when W2246's PSF arrives: compute the aperture correction with the same cone and annulus as the data. MIRI's real PSF wings put some of the source's light in the annulus (see "CRETA aperture-correction path").
  - Next, its own commit on top of `9017022` for my review, with the W2246 extraction on hold: for point sources, scale the cone and the annulus's inner radius with the PSF's FWHM instead of with wavelength, r(λ) = r_ap × FWHM(λ) / FWHM(λ_ap), so the aperture stays a fixed number of FWHM.
    - One FWHM function per instrument, chosen from the cube. MIRI MRS follows Law et al. 2023: FWHM = 0.033″ (λ/µm) + 0.106″.
    - NIRSpec: FWHM ∝ λ, so its behaviour is unchanged until I choose a NIRSpec law.
    - FWHM(λ_ap) comes from the instrument that covers λ_ap. Extended sources unchanged.
  - Test it on synthetic data with known truth: Gaussian point sources whose FWHM follows Law et al. The fraction of flux in the cone must be the same at every wavelength, and is shown varying before the change. NGC7469's extractions must stay bit-identical.
  - For W2246, r_ap = 0.2842″ at 5.4 µm (one FWHM) and r_ann_in = 0.5684″ (two FWHM): say how they fit in all 12 bands.
  - *(Done 2026-11-23: commit `2818075`, approved 2026-11-23 with my choices in it; see the next entry.)*
- 2026-11-23: **Commit `2818075` approved**, with its three choices:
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
  - *(Done 2026-11-23: commit `2383c67`, approved 2026-11-23 with my choices in it; see the next entry.)*
- 2026-11-23: **Commit `2383c67` approved**, with its three choices: `ann_width` ≤ 0 with a point source stops with a `ValueError`; "no room" means the fitted inner edge inside the largest cone radius; and the per-band messages.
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
- 2026-11-23: **W2246 step 2 goes on with the stitched spectrum without ch1-short.** The failed ch1-short → ch1-medium ratio sets only ch1-short's own factor, and ch1-short is excluded. In the setup, give per band the ratio of the channel-to-channel scatter to CRETA's quoted errors, since the fit weights by those errors. *(Done 2026-11-23; see M5.)*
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
  - *(Done 2026-11-23: inpars copy `tests/M5/params/inpars_jwst_miri_W2246_M5_spec.ini`, run set `w2246`; see M5.)*
- 2026-11-23: **Change to W2246's setup: Paα 1.875, Paβ 1.282 and Brα 4.051 µm unmasked.**
  - Each is one Gaussian with its width free, with no broad second component. Every other line and opacity feature stays masked.
  - Show the three lines' width bounds in km/s, and stop before fitting if they would stop a broad line.
  - Then rerun the 3 fits with the lines unmasked and report both runs side by side.
  - *(2026-11-23: set up in `inpars_jwst_miri_W2246_M5_spec_lines.ini`, with a work-folder copy of my H table that has those three lines at MASK = 0.)*
  - *(Stopped before fitting: `EPSGamma_LIN_N = 400` km/s caps each width at 400 km/s, which would stop a broad line. See M5.)*
  - *(Replaced 2026-11-23 by the next entry.)*
- 2026-11-23: **W2246's lines, final choice** (W2246's setup; it replaces my previous line choices above).
  - Paβ, Paα and Brα each get a narrow and a broad component: their double-component flag is set in the work-folder copy of my H table. Every other line and opacity feature stays masked.
  - **Narrow components:** widths free up to 400 km/s; centres fixed at z = 4.601.
  - **Broad components:** widths free up to 3,000 km/s; centres free within ±1,500 km/s of z = 4.601.
  - **`force_all_lines = True`.** With every other line masked, it forces only these three lines.
  - Show the copy's diff against my files and every resulting bound in km/s. Stop before fitting if CAFE can't set the narrow and broad components' options separately as stated.
  - Then 3 plain fits (j = 0, 1, 2), reported next to the first run (lines masked).
  - **No fit until the PSF arrives.**
  - Commit the brief, show me what a push of `dev` to my fork would publish, and stop.
- 2026-11-24: **W2246 test closed** (see M5): it was to check CAFE and CRETA, not to fit W2246's science; no more W2246 runs. Only its general findings go in the brief; W2246's specific results stay as they are. *(Changed 2026-11-27: the rule on particularities of the test data (CLAUDE.md §7) replaces this for W2246's band values, which are removed; its fit results stay.)* **New milestone M8** after M7 (point-source cubes prepared before CRETA); it starts only after my approval.
- 2026-11-24: **After the W2246 test.**
  - **Finding (1) is general:** CRETA's errors are too small in every band of both sources (see M5, finding 1).
  - **NIRSpec FWHM law:** read-only search for a published formula first, then my choice before any code (see "Later").
  - **The PSF-based aperture correction becomes part of M8.** It won't wait for PSFs here; the "when W2246's PSF arrives" to-do is closed.
  - **G16 fixed now:** own commit, failing case first, diff hunk by hunk with its reason, and a test.
  - **Photometry for now: HST and ALMA only, monochromatic only, so no filter curves.** Plan first, no code: a calibration floor per instrument, points beyond 1000 µm rest not used, and the reference wavelength of a monochromatic point (see "Awaiting my OK").
- 2026-11-25: **Commit `6e7aee1` (G16) approved as it is.** With `PAH_FLX = 0` the lines are not dimmed, in both paths of `get_model_fluxes`.
- 2026-11-25: **NIRSpec FWHM law and photometry.**
  - **NIRSpec FWHM law:** CRETA keeps FWHM ∝ λ for now. We fit our own law from the calibration-star cubes in M8, with the rest of the PSF work. *(Changed 2026-11-30: no NIRSpec scaling until then; see the entry of that date.)*
  - **No calibration floor for photometric points:** the literature errors already include the calibration uncertainty.
  - **The photometry file keeps its five columns.** Column 1 is a unique label that identifies the filter: instrument and filter in one string without spaces (e.g. `HST_WFC3IR_F160W`, `ALMA_B7`). Future filter curves will be keyed on it.
  - **Photometry is HST and ALMA, monochromatic only.**
    - HST points are given at the filter's pivot wavelength (`PHOTPLAM`).
    - ALMA points are given at the continuum image's reference frequency.
  - **`read_phot` checks**, each a `ValueError` naming the point, in their own commit with failing case, diff, reasons and test:
    - a repeated label;
    - a width other than 0;
    - a point beyond 1000 µm rest, with its observed and rest wavelength.
  - Document the label convention and the two reference wavelengths in DESIGN.md and in the README. FAQ 4 in `docs/source/faqs.rst` was chosen over `README.rst`, which has no usage section.
  - *(Done 2026-11-25: commit `95aef4d`; approved the same day, with its comment reworded under the new comment rule, `52ac944`.)*
- 2026-11-25: **Approve `95aef4d`, with its code comment reworded** to say what the code is for, not the current choices it enforces; the error messages stay. **Fix now the crash of `read_phot` on a file with a single point** (G17), its own commit with failing case, diff, reason and test. **Add G16 (`6e7aee1`) to DESIGN.md.**
  - *(Done 2026-11-25: `52ac944` (comment), `71ae6e1` (G17), `f39333c` (DESIGN.md: G16, and G17 with it); approved 2026-11-25.)*
- 2026-11-25: **Commits `52ac944`, `71ae6e1` and `f39333c` approved.** **The comment audit's proposals approved as they are:** the three rewordings, dropping the parenthesis at `cafe.py:55`, and `widths`/`width` → `filter_widths`/`filter_width` in `read_phot`. One commit, shown hunk by hunk, with the `read_phot` test and the comment audit rerun. Then show what a push of `dev` to my fork would publish.
  - *(Done 2026-11-25: `fd0ebbf`. The `read_phot` test passes (the valid file reads exactly as with `71ae6e1`). The audit's 71 lines differ only in the five reworded ones, and no line matches "as before", "yet", "for now", "decid", "chosen", "until", "currently", "temporar", "PAH_TAU = WRM_TAU" or "0.01 for".)*
- 2026-11-25: **New project rule: code comments** (CLAUDE.md §11, `d3ffcd4`).
  - Comments describe the code's intent, briefly. A comment on a variable's definition may say what it holds and its units.
  - They never record a particular choice or decision made now ("for now", "only HST and ALMA", "as decided", "monochromatic only until…"). Those can be broadened later; decisions and their reasons belong in this brief.
  - The rule applies retroactively. List every comment added or changed on `dev` since `legacy-2026-11` that breaks it, with a proposed rewording, and stop for my approval (see "Awaiting my OK").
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
- 2026-11-26: **CRETA: per-instrument centring in the single extraction, as its own commit for my review.**
  - With centring on, each instrument is always centred on its own data, and its cubes use that centre. There is no switch back to a single position.
  - `lambda_cent_miri` and `lambda_cent_nirspec` replace `lambda_cent`, and the shipped parameter files are updated.
    - A file still using `lambda_cent` makes CRETA stop with a message naming the new keywords.
    - With only one instrument's cubes, only its keyword is needed.
    - If the grid extraction or anything else also reads `lambda_cent`, tell me before changing it.
  - The box is re-placed on the last centre and refitted until it moves by less than 0.01 pixel, in both instruments.
  - CRETA reports the NIRSpec − MIRI offset (east, north, total) and writes it, with NIRSpec's position, into the metadata and the csv and FITS headers.
  - With centring off, `nirspec_offset` (east, north in arcsec; default 0, 0) moves only the NIRSpec extraction position. A non-zero value with centring on stops with an error.
  - One pair of centring wavelengths for all five GOALS fields: propose a NIRSpec and a MIRI wavelength close to each other near 5 µm, both in feature-free continuum in every field. Check CAFE's line and PAH lists at each field's z, CO absorption, and the spectra themselves. The values are my decision.
  - Tests:
    - synthetic cubes with known truth (a point source, a fainter neighbour, noise; NIRSpec coordinates shifted by 0, (+0.30″, −0.10″) and (+0.60″, 0″)), failing case first;
    - the reported offset within 0.01″ of the truth; `nirspec_offset` reproducing the centred NIRSpec spectrum; the error cases;
    - NGC7469's extractions with centring off bit-identical to `dev` before the change;
    - for MIRI-only runs, how much the centres and fluxes change;
    - on real data, with the proposed pair: the five main sources' offsets against the cross-correlation offsets.
  - *(Done 2026-11-26: commit `8468f03`; my fixes are the next entry. Approved 2026-11-27.)*
- 2026-11-26: **Fixes to `8468f03`, as a separate commit for my review.**
  - **Centring wavelengths:** 5.12 µm observed for both MIRI and NIRSpec, as in `single_params.txt`. `IIZw096_single_params.txt` and `NGC7469_MIRI_single_params.txt` get `lambda_cent_miri = 5.12`; `NGC7469_single_params.txt` gets `lambda_cent_nirspec = 5.12`.
  - **Re-placement:** the box is re-placed until the centre moves by less than 0.1 pixel (about 0.01″), at most 10 times. The warning stays.
  - **Spelling:** what `8468f03` added follows the code's existing spelling (center, centering): its names (`centres`, `centring_meta`, `centring_lines`, `centring_key`, `CENTRE_CONVERGENCE_PIX` and any others) and the words in its comments, printed messages and docs. Existing names stay as they are.
  - **The `nirspec_offset` test:** with centring off at the MIRI centre and `nirspec_offset` as written to the outputs, NIRSpec's extraction position is within 0.01″ of its centred position. No spectrum comparison.
  - **Stitching stops** if any ratio lies outside 0.5–2 (which includes ≤ 0). *(Changed 2026-11-27: S/N < 3 is no longer a stop, only a warning; CRETA checks both, see the stitching check of 2026-11-27.)*
  - **Regions extracted at given coordinates without centring:** the coordinates are MIRI's, and NIRSpec is moved by the offset measured on the main source in the same NIRSpec cube.
  - **The grid extraction** moves to per-instrument centring in M6 (see M6).
  - *(Done 2026-11-26: commit `ee068a1`; the synthetic and NGC7469 tests rerun, see M5, GOALS step 3. Approved 2026-11-27.)*
- 2026-11-26: **New project rule: precision is set by what matters physically** (CLAUDE.md §4, `bef6a67`). Flux comparisons use 0.1%, positions 0.01″. Tolerances, thresholds and convergence criteria are no finer than that.
- 2026-11-27: **`8468f03`, `ee068a1`, `bef6a67` and `7304835` approved.** The GOALS offsets are not rerun with the 0.1-pixel criterion. The note that CRETA's outputs record positions to 10⁻⁸ deg is removed from "Biases": it records nothing that matters.
- 2026-11-27: **Comments never refer to milestones or other stages of development** (CLAUDE.md §11, `839f000`); that history belongs in `HISTORY.md`. A search of everything added or changed on `dev` since `legacy-2026-11` (code comments, docstrings, the comments of the shipped parameter files) found no such reference, so there is no code commit.
- 2026-11-27: **Stitching check in CRETA's single extraction.**
  - For every aperture, CRETA checks each band-to-band stitching ratio. A ratio outside 0.5–2 (which includes ≤ 0) stops CRETA with an error naming the two bands, the aperture, the ratio and the keyword `stitch_check`.
  - New keyword `stitch_check`, True by default. With False, the same message is printed as a warning and CRETA continues. It goes into the shipped single-extraction parameter files and the README.
  - A ratio with S/N below 3 only prints a warning, whatever `stitch_check` is. The S/N comes from the errors of the overlapping channels, with the same estimate as in the W2246 runs. *(Changed 2026-11-27: from the scatter of the flux; see the next entry.)*
  - Where CRETA can't measure a ratio (the cubes don't overlap, or one has no valid data in the overlap) and uses 1, it only prints a warning naming the bands and the aperture.
  - The grid extraction stays unchanged; how it handles stitching is decided in M6 (see M6).
  - *(Done 2026-11-27: commit `712ca70`, approved 2026-11-27; tests in M5, "Stitching check".)*
- 2026-11-27: **The stitching ratio's S/N comes from the scatter of the flux.** Each band's median over its N valid overlap channels has the error 1.2533 × std / √N. One synthetic case puts the stitching reference in the middle of the band list, as in NIRSpec + MIRI runs with ch1-short as reference: at every join, the check must name the right two bands and their ratio. I review `712ca70` and this commit together.
  - *(Done 2026-11-27: commit `7c08580`, approved 2026-11-27; tests in M5, "Stitching check".)*
- 2026-11-27: **Printed messages follow the comment rule** (CLAUDE.md §11, `b5dc267`): they say what the code expects or does, never what it used to do or what is planned. The two found (`creta.py:117`, `cube_preproc.py:238`) are reworded; every other message added or changed on `dev` since `legacy-2026-11` was checked.
  - *(Done 2026-11-27: commit `a220844`, approved 2026-11-27; test in M5, "Reworded error messages".)*
- 2026-11-27: **DESIGN.md carries no milestone tags**; the history stays in `HISTORY.md` and in git. *(Done 2026-11-27: commit `c624e2e`, approved 2026-11-27.)*
- 2026-11-27: **A misspelt `stitch_check` value is left as it is:** any value other than `True` counts as False, so the stop becomes a printed warning.
- 2026-11-27: **In `inpars_jwst_nirspec-miri_AGN.ini`, HOT is heated by the AGN** (`Source_HOT = 'AGN'`), as in `inpars_jwst_miri_AGN.ini`. This settles (c), which leaves M5's physics questions.
- 2026-11-27: **In `inpars_jwst_nirspec-miri_SB_and_AGN.ini`, HOT is heated by the AGN too** (`Source_HOT = 'AGN'`), as in the two AGN files.
- 2026-11-27: **HOT_TMP's upper limit is 1521.3 K in all seven shipped inpars files, IIZw096's included**; it replaces the 1750 K limit. HOT_TMP sets the heating, not the grain temperature. Heating above the point where grains start to sublimate is physical, and the code removes the grains above their sublimation temperatures. The only unphysical range is between the last two grid points, 1521.3 K and 1750 K, where HOT is interpolated toward the grid's top, at which no carbon grain survives.
  - The rest of each `HOT_TMP` line stays. The sublimation cuts in `grainSizeDF` stay: silicates above 1400 K, carbonaceous grains above 1750 K.
  - The comment `_HOT_TMP = 571.6 -> <HOT_TMP> = 1250K` is removed from the seven files.
- 2026-11-27: **The GOALS extractions on the MAST cubes have no local background** (`background_sub = False` in all 11 regions). The MIRI cubes are master-background subtracted, and an annulus this close to the nuclei would include the galaxies' own emission; NIRSpec stays without a background subtraction.
- 2026-11-30: **CRETA uses no NIRSpec FWHM law.** In NIRSpec cubes, a point-source aperture doesn't scale with the FWHM: the cone's radius `user_r_ap` and the background ring's inner edge `r_ann_in`, given at `lambda_ap`, hold at every wavelength. MIRI cubes keep their scaling with the MRS FWHM law (Law et al. 2023). It replaces FWHM ∝ λ (`2818075`; 2026-11-25), and our own NIRSpec law, fitted in M8, replaces it.
  - *(Done 2026-11-30: commit `e7689df`; tests in `HISTORY.md`, M5. Approved 2026-11-30, with `27c7d86` and `22fffcb`.)*
- 2026-11-30: **`e7689df`, `27c7d86` and `22fffcb` approved.** The shipped single-extraction parameter files describe `point_source` and `lambda_ap` with the README's wording, in their own commit, with no test.
  - *(Done 2026-11-30: commit `527e70a`.)*
- 2026-11-30: **`dc7831b` and `d265194` approved.**
- 2026-12-01: **`COO_TMP` and `WRM_TMP` go back to GOALS master's lines** in the six shipped inpars files that `4ab23ea` changed; `HOT_TMP` keeps its 200 K lower bound. With `COO_TMP` capped at 50 K, region 1's fit (NGC7469, GOALS MAST extraction) stalls far from its minimum (`COO_TMP` = 51.7 K) and never converges (work-folder test log, GOALS fits). The temperature-ratio constraint stays planned in M6.
- 2026-12-01; CO₂ and the upper limit 2026-12-02: **Water-ice, CO₂, HAC and CO ro-vibrational absorption are switched on in the three NIRSpec + MIRI inpars files** (`inpars_jwst_nirspec-miri_AGN.ini`, `_SB.ini` and `_SB_and_AGN.ini`). In each, `ICE3_TAU`, `ICE6_TAU`, `CO2_TAU`, `HAC_TAU` and `CORV_TAU` are set to `0.1, True, 0., 5.`. These features are common in obscured nuclei, and without them the files cannot fit them. The upper limit is 5 because deep features need more than 2: in the GOALS fits of 2026-12-02, `ICE3_TAU` and `CO2_TAU` ended at 2 in one region (test log). The `CO2ice` row of the Gaussian opacity table (`gauss_opacity.ecsv`) stays masked, so that CO₂ is not fitted twice. `CRYSI_233_TAU` and the rest of the Gaussian opacity table stay as they are.
- 2026-12-02: **The three NIRSpec + MIRI inpars files fit only the lines that are prominent in starburst and AGN spectra** (`inpars_jwst_nirspec-miri_AGN.ini`, `_SB.ini` and `_SB_and_AGN.ini`). Weak lines and broad components with nothing to fit add free parameters that end at 0 or at a bound, or take flux from their neighbours (GOALS rerun, 2026-12-01).
  - The files name four new tables (contents in DESIGN.md): `lines.H_recombination_prominent.txt` and `lines.molecular_prominent.txt` in all three; `lines.atomic_prominent_SB.txt`, without high-ionization lines (ions that need ≥ 54.4 eV), in `_SB.ini`; `lines.atomic_prominent_AGN.txt`, the same plus O I 1.1290 µm, the prominent high-ionization lines and [Si VII] 2.483 µm, in `_AGN.ini` and `_SB_and_AGN.ini`.
  - Only strong hydrogen recombination lines, He I 1.0833 µm and strong high-ionization lines get a broad component: Pa α–γ, Br α–γ and He I 1.0833 µm in all three files, and [Ne VI] 7.65, [Ne V] 14.32 and 24.32 and [O IV] 25.89 µm in the AGN table.
  - In `inpars_jwst_nirspec-miri_AGN.ini` only, a broad component's FWHM can reach 5000 km/s (`EPSGamma_LIN_B`), instead of 2000 km/s, so that the broad lines of type-1 nuclei can be fitted.
  - He I 1.0833 µm's broad component in the SB table and O I 1.1290 µm in the AGN table were added after the GOALS fits of 2026-12-02 (test log), where χ² rose most at He I 1.083 µm in an SB region and around O I 1.129 µm in the AGN region, and broad H I and He I widths ended at 2000 km/s.
  - The selection follows multi-galaxy compilations: Riffel et al. 2006 (A&A 457, 61) and Martins et al. 2013 (MNRAS 431, 1823) at 0.8–2.4 µm; Rodríguez-Ardila et al. 2011 (ApJ 743, 100) for near-IR coronal lines; Sturm et al. 2002 (A&A 393, 821) and Verma et al. 2003 (A&A 403, 829), ISO-SWS at 2.4–45 µm; Bernard-Salas et al. 2009 (ApJS 184, 230), Inami et al. 2013 (ApJ 777, 156) and Tommasin & Spinoglio 2010 (arXiv:0911.3348), Spitzer IRS at 10–37 µm. Case B strengths from Storey & Hummer 1995 (MNRAS 272, 41).
  - Lines already tabulated keep their names and wavelengths; [S III] 0.9071 and 0.9533 µm are new rows, with NIST vacuum wavelengths. The other shipped inpars files and the existing tables are unchanged.
- 2026-11-06: **Exception to the testing rule, for the six M2 fixes only.** They are evident fixes: check them by reading and the import smoke test only, with no data tests.
  - Before this, a few data tests had started. They stay in the work folder:
    - `tests/m2/test_numpy_attrs.py`, a static scan for NumPy attributes that the installed NumPy lacks: 4 hits before #1 (the `np.NaN` lines), 0 after;
    - `tests/m2/run_creta_grid.py`, run once on the unfixed branch, where it failed at `creta.py:867` as expected;
    - logs in `tests/m2/logs`, and the empty output folder `tests/m2/out/t1_grid_before`.

### Awaiting my OK

- Which real cube is the M6 benchmark (cube-fit performance; M4 before the split of 2026-11-15).

### Biases and small issues flagged

- 2026-11-04: The repo lives inside a Syncthing folder, which already has `.sync-conflict` files. A sync in the middle of a git operation could corrupt `.git`. Not acted on.
- 2026-11-04: The cube fitting order uses a flux sum as its "SNR" (candidate issue 7), which favours bright spaxels over high-SNR ones. Not acted on.
- 2026-11-04: `read_spec` writes `./dummy.fits` into the current directory.
- 2026-11-04: GOALS `master` is not branch-protected (GitHub API: `protected: false`), and I have push rights there. A stray `git push upstream` would land directly. Not acted on. *(2026-11-06: push to `upstream` is now disabled in the project clone and the work-folder clone. The read-only pre-sync repo still has a live `upstream` push URL, and a push that names the GOALS URL directly would still go through.)*
- 2026-11-04: GOALS has open PRs that may overlap the M1 sync PR: #98 (hexagon aperture for extraction, 2026-10-24), #93 (draft, YAML conversion), #56 (PAH EQW), #47 (tutorial notebook). Not acted on.
- 2026-11-04: `cafe-legacy` runs Python 3.11.18, not the old 3.11.5 (patch release only). The old env was x86_64; this Mac is arm64. Not acted on.
- 2026-11-04: In `cafe-legacy`, `pip check` reports that `imagecodecs` 2026.3.6 requires numpy>=2. It arrives via photutils 1.10.0 → scikit-image → tifffile, and it imports fine with numpy 1.26.2. A metadata mismatch only. Not acted on.
- 2026-11-04: Invalid escape sequence `'\,'` in strings: GOALS `cafe_lib.py:1499–1514` (SyntaxWarning on 3.12), fork `cafe_lib.py:1137–1140`. A future Python will make this an error. For a later milestone.
- 2026-11-04: scikit-learn is used in `CRETA/cube_handler.py:323,612` (all three versions) but is missing from `setup.py`. For the packaging milestone.
- 2026-11-04: Correction to an M0 statement. `cafe-legacy` has had scikit-learn 1.9.1 since it was created, because conda-forge's photutils 1.10.0 build requires `scikit-learn>=1.0`. So the first sklearn decision's "neither env has it" was wrong for `cafe-legacy`. The old `cafe_env` (pip-installed photutils) had no scikit-learn.
- 2026-11-06: After a `git stash` / `git stash pop` in the worktree `cmp/m2-fixes`, its index was empty: every file was listed as deleted and untracked. No data was lost. The working tree matched the stash byte for byte, and the commits were intact. `git read-tree HEAD` rebuilt the index. The cause is unknown; the worktree's git data lives in the Syncthing-synced `.git` (see the first entry). `git stash` is no longer used here.
- 2026-11-06: `CRETA/cube_handler.py:129` (`self.delta_factor_list * len(self.rs)`) throws its result away, the same pattern as #9. It has no effect, because `delta_factor_list` is never read. For the dead-code clean-up under "Later".
- 2026-11-06: The CRETA `.py` files have CRLF line endings, while the CAFE files have LF. The M2 edits keep each file's endings.
- 2026-11-14: Photometric weights (D2, now in `cafe_grinder`), end points: the first and last points of the combined spectral + photometric wavelength list get the full gap to their one neighbour as Δλ, while interior points get half the distance between their two neighbours. So an end photometric point (e.g. the longest far-IR band) gets about twice its share. Not acted on.
- 2026-11-14: Photometric weights (D2), R₀: it is estimated from the mean sampling over the whole spectrum, assuming 2 channels per resolution element. In the tutorial spectrum R₀ = 2,513, while the sampling at 24 µm gives 2,000. Not acted on.
- 2026-11-14: `make_profcube` calls `get_model_fluxes` once per profile per spaxel. With the 10 contcube profiles of M3 1d (3 before), building the contcube takes about 3.3× as long. It doesn't matter for 1D spectra, but it adds up for cubes. Information for M4 (now M6, cube-fit performance).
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
- 2026-11-19: **`script/NIRSpec-MIRI_spec_script.py` (pre-sync folder, July 2023) reads `NGC7469_NIRSpec+MIRI_reg1_04arcsec.dat` with z = 0.0163, but the file is in the rest frame** (read it with z = 0; see "Later", NIRSpec + MIRI). The path is commented out in the script, so only a run that restores it is affected. Logged, not acted on (the pre-sync folder is read only).
- 2026-11-19: **The stitching reference sets the absolute flux level** (M5 step 1).
  - With photometry (M5) the absolute level matters; which band, if any, is right is not known.
  - Not acted on.
- 2026-11-19: **CRETA's "contains all NaNs" warning in `singleExtraction` checks only the first plane of each band** (`final_apers` holds plane 0 of each band). It fires for bands whose first plane is NaN. For the clean-up list.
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
  - Not acted on. *(2026-11-23: changed for point sources by commit `9017022`, approved 2026-11-23.)*
- 2026-11-23: **WISE W4 overestimates red sources** (WISE All-Sky Explanatory Supplement, sec. IV.4.h, last updated 2017-08-07; read on IRSA).
  - For F_ν ∝ ν^−α with α ≥ 1, the catalogued W4 flux needs about an 8–10% correction downward; the Supplement's example decreases it by 8%. The stated cause is the uncertain calibration of W4's relative spectral response.
  - Brown et al. (2014, PASA 31, 49) explain the residuals by scaling the W4 response's wavelengths by 1.033, which puts W4's effective wavelength at 22.8 µm (nominal isophotal 22.08 µm). They caution that this may not be unique.
  - The Supplement presents the flux correction and the wavelength shift as ways of handling the same discrepancy, so apply one, not both (my reading; the page does not say so explicitly).
  - Wright et al. (2010) also found red sources too faint in W3, by 17%. The Supplement's correction is for W4 only. Not acted on.
  - To be handled with M5's photometry conventions (my decision, 2026-11-23).
- 2026-11-26: **The GOALS MIRI bands disagree on the sky by up to 0.07″ in ch1–ch3 and 0.13″ in ch4** (`tests/M5/goals/miri_bands.py`; see M5, GOALS step 2).
  - CRETA extracts all MIRI bands at one position, so a point source loses about 2–3% in those bands (a 0.25″ cylinder up to 5% in ch4). The stitching takes most of it out. Not acted on.
- 2026-11-26: **`lambdaBasedCentering`'s `dxdy=True` branch uses an undefined name** (`theCube`, `cube_preproc.py`), so it would stop with a NameError. Nothing calls it with `dxdy=True`. For the clean-up list.
- 2026-11-26: **Equal positions report a NIRSpec − MIRI offset of ~5 × 10⁻¹²″, not 0** (astropy's `spherical_offsets_to`), e.g. with centring off and `nirspec_offset = 0, 0`. Cosmetic. Not acted on.
- 2026-11-26: **`lambda_cent` leftovers outside the single extraction, for the clean-up list.**
  - `singleExtraction` still takes keyword arguments that the parameter file overrides, `lambda_cent` among them, and its comment block documents `@lambda_cent`.
  - `cube_preproc.writeParamsFiles` writes `lambda_cent` into parameter files; its only call is commented out.
  - The notebook `CRETA/notebooks/IIZw096_MIRI_spec_CRETA.ipynb` shows the old `IIZw096_single_params.txt` in an output cell.
  - The grid extraction still reads `lambda_cent`, unchanged. *(It moves to per-instrument centring in M6, decided 2026-11-26.)*
- 2026-11-26: **`getFieldRadii` (`cube_preproc.py`, `9017022`, M5) spells "centre"** in its comment and in `x_centre`, `y_centre`; the code elsewhere spells it "center". The spelling decision of 2026-11-26 covers `8468f03` only. For the clean-up list.
- 2026-11-20: **`grainEQTemp` finds each grain's T_eq by inverting a table built on the T_bb values it is given** (`T = T_bb`, `interp1d` in log, extrapolating beyond the ends). So what `grainSizeDF` keeps at one T_bb depends on the other T_bb values in the same call. Example (AGN, carbon cut at 1400 K): 0.317 of the carbon mass at 1148.3 K on the fit's 30-point grid, 0.359 with T_bb = [996.9, 1027.2, 1148.3].
  - The fit always passes its fixed grid. Adding points to it leaves the values at its points unchanged (996.9–1521.3 K, both cuts), so the fit is not affected. Only direct calls with a short T_bb list are. Not acted on.
- 2026-11-20: **The inpars comment `_HOT_TMP = 571.6 -> <HOT_TMP> = 1250K` is not reproduced** by the grain model. At T_bb = 571.6 K the mass-weighted mean T_eq of the surviving grains is 1196 K (silicates) and 926 K (carbon) for the AGN SED, and 1015 K and 988 K for the ISRF. For the clean-up list. *(Removed from the seven files 2026-11-27.)*
- 2026-11-17: **The cool and warm dust components can swap temperatures**: both TMP bounds are [0, ∞) in the shipped inpars, with no order between them. In R2 (M4 stage 2), 7 of 10 stage 1 fits end with COO at 59.4 K and WRM at 29.5 K, about 3,000 higher in χ² than the other state, because `PAH_TAU = WRM_TAU` makes the two labellings differ. Not acted on (see "Awaiting my OK").
- 2026-11-17: **The restart test in M4 stage 2 (stop when a restart lowers χ² by < 1) ended R1's chains while they were still falling ~2 per restart.** A diagnostic setting only; R1's minimum along the valley is not reached.
- 2026-11-17: **Line components at their lower bound stay there.** In R2, the end points within the better minimum differ by which narrow or broad component of H I Humphreys 9–6 (5.91 µm) and 7–6 (12.37 µm) sits at 0; restarts don't bring it back. TRF's step shrinks for parameters near a bound, which may hold them there (not tested). Not acted on.
- 2026-11-17: **In R2, two first `minimize` calls end on the evaluation limit** (47,200, j = 2 and 4, at χ² 4.1–4.7×10⁵, also in stage 1). The refit loop (or a restart) rescues them. Not acted on.
- 2026-11-18: **G14 affected my pre-sync fits.** In the 269 `fitpars.ini` files of my pre-sync folder (121 distinct fits), 51 fits have a free temperature on a G14 jump. CLD_TMP sits on the 6.351 K jump in 42 of the 91 fits where it was free, mostly in the CYGNUS (Spitzer U/LIRG) sample; the others are COO at 19.12 K, WRM at 83.38, 119.4 and 141.5 K, and HOT at several jumps (119–865 K). Those results would change with the fix. Not acted on.
