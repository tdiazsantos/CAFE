# CAFE development — project brief

Owner: Tanio Díaz-Santos. Started 2026-11-04.

## Goal

Develop CAFE and CRETA on my fork's `dev` branch: separate velocity fields for the AGN and star-formation lines (M10), the internal clean-up (M7 part 2), point-source cubes prepared before CRETA (M8) and dust attenuation chosen by the user (M9). The first goals, one checked and synchronised state of my three CAFE versions and the freeze of the old setup, were reached on 2026-11-06, fits of JWST spectra with real photometry (M5) on 2026-12-04, the speed of cube fitting (M6) on 2026-12-09, and the user-facing clean-up and packaging (M7 part 1) on 2026-12-09 (`HISTORY.md`).

## Repositories and folders

- **GOALS upstream:** https://github.com/GOALS-survey/CAFE, remote `upstream`. `master` @ `ca10c84` since PR #102 (2026-11-06). Push to `upstream` is disabled in the project clone and the work-folder clone (`git remote set-url --push upstream DISABLED-no-push-to-GOALS`), so that nothing reaches GOALS by accident; fetching works.
- **My fork:** https://github.com/tdiazsantos/CAFE, remote `origin`. Its `master` equals GOALS `master` (CLAUDE.md §2); branch `dev` holds the project and environment files.
- **Project folder:** `/Users/tanio/Sync/pywork/CAFE`, the clone of my fork made at the freeze (2026-11-06).
- **Pre-sync folder:** `/Users/tanio/Sync/pywork/CAFE_presync_2026-11`, read only (CLAUDE.md §5). My old work in progress is on its branch `local-wip-2026-11` (`135aa70`), also on my fork as a backup.
- **Tag `legacy-2026-11`** → `7299306`: the stable synced version (GOALS `master` after PR #99), on my fork.
- **Data folders (read only):** `/Volumes/Gluon/lowz/goals/jwst/miri/mrs/data` and `/Volumes/Gluon/lowz/goals/jwst/nirspec/ifu/data`, one subfolder per galaxy (IIZw096, NGC3256, NGC7469, VV114). They hold pipeline `s3d` cubes, e.g. NGC7469 MIRI/MRS: the 12 sub-band GOALS HLSP v2.0 cubes. `cubemod` needs a CRETA cube made from them. The NGC7469 tutorial 1D spectrum is not in them (checked by name and content 2026-11-04), so it comes from the tutorial link (see "Commands").

## Milestones

The records of finished work and its tests, the bugs and each milestone's summary are in `HISTORY.md`; the steps taken only to make the tests possible are in the work folder's `tests/TEST_LOG.md`. Pointers in this brief to a milestone's records, to "GOALS bugs found after M2" or to a milestone's settled questions lead there. Each milestone starts only after my approval (CLAUDE.md §1).

**Done:** M0 setup and M1 code comparison (2026-11-04 to 2026-11-05); the freeze (2026-11-06); M2, bugs in the synced version, through GOALS PRs #99–#102 (2026-11-06); M3, my local changes (2026-11-14 to 2026-11-15); M4, fitting a JWST spectrum alone (2026-11-16 to 2026-11-19); M5, fits with real photometry (2026-11-19 to 2026-12-04); M6, cube-fit performance and parallelisation (2026-12-04 to 2026-12-09); M7 part 1, the user-facing clean-up and packaging (2026-12-09).

**Next, in this order** (decided 2026-12-09; M10 first, 2026-12-17): M10, M9, M8, and last M7 part 2 (the internal tidy-up, in one pass over all the code). Milestone numbers are labels, not the order. The two separate items below M7, composite cubes and the Onion option, are to be planned now.

### M10 — Separate velocity fields for AGN and star-formation lines (added 2026-12-17)

- **Problem.** One velocity field, `VGRAD`, shifts all narrow lines (and also the PAHs, the Gaussian opacity features and the dust and absorption opacities), and the narrow lines are fixed at the instrumental width. In NGC 7469's north-west spaxels (17, 18), (16, 19) and (18, 19), [Cl II] 14.37 µm and [Fe II] 25.99 µm sit at `VGRAD` (the disk), but the cores of [Ne V] 14.32 µm and [O IV] 25.89 µm sit 170–220 km/s bluer and are 2–3 times the instrumental width, and a blue pedestal reaches about −1,500 km/s. The narrow component gets flux 0, the broad component fits the core, and the pedestal is not fitted; in (18, 19) the broad [Ne V] spreads over the continuum instead.
- **[Ne V] and [O IV] in the composite's north-west** (logged 2026-12-16, moved here from "Later"): they are real lines, 180–225 km/s bluer than VGRAD, which follows the disk ([Ne II], H₂), and their narrow component cannot move off VGRAD, so it ends at 0 there and the broad component takes the line (`HISTORY.md`, "Composite cubes"). In (18, 19) the broad [Ne V] still fits the continuum with [Cl II] fitted: [Cl II] sits at VGRAD, while the [Ne V] core is about 220 km/s bluer (logged 2026-12-17).
- **Line classification.** The atomic lines are split by their ionization potential (the EP column of the line tables) into high-ionization (AGN) and low-ionization lines. The threshold is decided at the milestone's start; the candidate is 54.4 eV, the He II edge, which already defines the high-ionization lines in `lines.atomic_prominent_AGN.txt`. The hydrogen recombination lines, He I and H₂ count as low-ionization lines.
  - Not chosen, kept for reference: giving every line with `DOUBLE` = 1 its own velocity field. Rejected because `DOUBLE` = 1 is also set for He I 1.083 µm and many hydrogen lines, whose narrow components are mostly star formation.
- **Done step by step, each step tested before the next:**
  - Step 1. The narrow components of the high-ionization lines get their own velocity field, free to diverge from `VGRAD`, with its own spaxel-to-spaxel limit like `EPSVgrad`. Everything else stays on `VGRAD`. In spaxels where the high-ionization lines are not detected, this velocity field stays at its parent's value or follows `VGRAD`; which of the two is decided in this step.
  - Step 2. The narrow components of the high-ionization lines get a free width, shared among them; the low-ionization lines stay fixed at the instrumental width. Reason: the north-west cores are 2–3 times the instrumental width, so a component fixed at it cannot fit them even at the right velocity.
  - Step 3. The broad components start at bluer velocities, so that they can reach the pedestal (they now start 300 km/s to the blue and are free within ±500 km/s). The new starting velocity and range, and the velocity they are measured from, are decided in this step.
- This requires rewriting the line set-up.
- Test spaxels: the three north-west spaxels and the nucleus.

### M7 part 2 — The internal tidy-up (last, after M8), in one pass over all the code

- Logging instead of `print`.
- Generic variable names elsewhere in CAFE and CRETA (naming rule, CLAUDE.md §9, 2026-11-15): rename them to names that identify what they hold. Includes the older names on lines M3 rewrote: `tab` in `read_phot`, `cmap` in `gridExtraction`, `aper` in `doPSFGridPhotometry`, `stitchSpectrum`'s `idx`, `ratio_list` and `spectrum`, and the parameters `r_in`, `width` of `getSubCubes` and `doBackgroundSubtraction`.
- Removing dead and commented-out code. Includes `sliceGridExtractionPhotometry` in `CRETA/cube_handler.py` (not called; it still passes the cube's 3-D WCS to `aperture_photometry`, G4), CRETA's `write_single_fitscube.py` and `write_grid_fitscube.py` (imported by `creta.py` but never called; they read a column, `Flux_ap`, that CRETA's tables no longer have), `creta.customFITSReader` (only a commented-out line calls it), and `CAFE/tables/opacity/gauss_opacity.ecsv~`, an editor's backup of the Gaussian opacity table that git tracks and nothing reads.
- The names that M3's static check found shadowing others (`HISTORY.md`, M3): local `time`, `user` and `preprocess` and a local import of `drude_int_fluxes`, which shadow module names, and generator-expression variables that reuse loop-variable names.
- The other items logged for the clean-up in this brief and in `HISTORY.md` (e.g. keywords the parameter file overrides, the README's keyword tables, the line table's row order, G13, G18).

### Composite cubes (separate item, to plan after M7 part 1; added 2026-12-09)

- Test cube fits with `inpars_jwst_nirspec-miri_SB_and_AGN.ini` on a grid of NGC 7469 that reaches the starburst ring.
- The grid (2026-12-10, my decision): 0.3″ spaxels centred on the nucleus, the smallest grid that holds every spaxel any of ch3's three bands covers wholly (31 × 33 spaxels). In this test only, the script empties the spaxels with only ch4 before `fit_cube`, so they are skipped like spaxels without data; nothing in CAFE or CRETA changes for it. Extraction and fit after the commits of the stitching and parameter-cube changes (`HISTORY.md`, "Composite cubes").
- **Refitted 2026-12-17 with the committed code** (`26c2ba4`, with G40, G41 and G42's fixes, the absorption rule and the [Cl II] line; starlight, 8 processes): no fit failed, and the last attempt was accepted with error bars in all 513 spaxels; 4 fits are out of dust order, all outer (`HISTORY.md`, "Composite cubes"). The refit is kept in the work folder (`tests/M7/composite/final_refit/`) as M10's baseline.
- **Uncertainty and S/N maps** (done 2026-12-17, `80c2677`): every map of `make_parmap` also holds ERROR and SNR, tested on the composite refit (DESIGN.md; `HISTORY.md`, "Composite cubes").

### The Onion option (separate item, to plan after M7 part 1; added 2026-12-09)

- Test that `Onion = True` (opt file, `[SWITCHES]`) works with the current code, on R2 and the benchmark cube: the fits run and converge, the optical depths keep `HOT_TAU` ≥ `WRM_TAU` ≥ `COO_TAU`, and the dust-order check reports the tie instead of relabelling.
- Tested 2026-12-10, after G22–G24's fixes: the fits run, converge, keep `HOT_TAU` ≥ `WRM_TAU` ≥ `COO_TAU` and write all their products. No fit ended with COO warmer than WRM, so the tie case is untested (`HISTORY.md`, "The Onion option").
- Tested 2026-12-14 anchored at `HOT_TAU`, with the optical depths' limit of 20: the order holds in all 25 of the benchmark cube's spaxels and in R2; in six spaxels all three optical depths end at 0 (`HISTORY.md`, "The Onion option").

### M8 — Point-source cubes prepared before CRETA (added 2026-11-24)

- Rebuild point-source cubes from the stage-2 cal files with `adaptive_trace_model`, apply the 1-D residual-fringe correction (Law & Clarke 2026, arXiv:2603.26916), and test it.
- **A NIRSpec IFU FWHM law, our own** (2026-11-25, my decision): fit it to the calibration-star cubes (PIDs 1128, 1219, 1222, 1536, 1537 and 3399) with the rest of the PSF work. Until then, CRETA's NIRSpec point-source apertures don't scale with wavelength (see "Decisions", 2026-11-30). The published laws are under "Later".
- **Bring the cubes to a common PSF** (2026-12-07, my decision), for the grid extraction's spaxels (DESIGN.md, stitching).
- **G31** (2026-12-11, my decision): the grid extraction with `aperture_correction=True` stops with an `IndexError`; it is fixed with the PSF cubes, since nothing related to the PSF changes before them (`HISTORY.md`, G31).
- **Edge data with no signal** (logged 2026-12-10): at NGC 7469's west field edge (2.4″ west of the nucleus), the MAST ch1-short cube has finite pixels with no signal at 4.90–5.10 µm, consistent with zero, with DQ = 0 and normal weights, so CRETA extracts them as data and the stitching scales NIRSpec to them (ratio 0.08; `HISTORY.md`, "Composite cubes"). Check how the cubes rebuilt from the stage-2 files treat a field's edge.
- **The PSF-based aperture correction is part of M8** (2026-11-24, my decision). Compute it with the same cone and the same background annulus as the data: MIRI's real PSF wings put some of the source's light in the annulus, so the PSF must lose the same annulus background (decided for W2246, 2026-11-23).
- Why (W2246 test, M5, finding 4):
  - MAST's MRS cubes skip both steps.
  - The 1-D fitter with its defaults fails in faint ch1.
- Needs:
  - the cal files, which my MAST downloads don't include (checked for W2246, 2026-11-24);
  - jwst ≥ 3.0.0 (env `cafe-jwst`). There, `adaptive_trace_model` is off by default and runs in calwebb_spec3 before cube_build; its oversampling factor is `oversample`.

### M9 — Dust attenuation chosen by the user (added 2026-12-07)

- Let the user change the dust attenuation, either through a file that modifies Draine's silicate cross sections (as `ohmc_scale.txt` does for OHMc) or by adding another grain model.
- **The change applies consistently to both attenuation and emission** (2026-12-07, my decision), as OHMc's does now.
- **Optical depths are not determined in spectra without the 9.7 µm silicate feature** (logged 2026-12-16). In the composite fit of 2026-12-15 (`dafa247`), `PAH_TAU` ends above 5 in 99 of the 198 spaxels with only ch3 and ch4, and in 14 of the other 315. The line and PAH fluxes corrected for extinction there are set by the optical depth's upper limit, not by the data: with the limit at 5 instead of 20, nearly all of them fall by 5 to 2,000 times, with χ² at most 8% higher, while the observed fluxes of the well-measured lines change by at most 4% (`HISTORY.md`, "Composite cubes").
- **`HOT_TMP` ends at one of its limits in most spaxels with hot dust** (logged 2026-12-16). In the composite fit of 2026-12-15 (`dafa247`), of the 286 spaxels with `HOT_FLX` > 0, 148 end within 1% of the upper limit (1521 K) and 34 within 1% of the lower one (200 K).
- **`DSK_FLX`, the AGN's disk, gets flux in scattered outer spaxels** (logged 2026-12-16). In the composite fit of 2026-12-15 (`dafa247`) it is above 0 in 215 of the 400 fitted spaxels beyond 1.8″, and above 0.1 in 105 of them.
- **Dust temperatures span the whole allowed range in outer spaxels** (logged 2026-12-17). `COO_TMP` and `WRM_TMP` may each go from the CMB floor (2.77 K) to 1521.3 K, so either can act as a cold or a hot component. In the composite refit, WRM is above 1000 K in 9 spaxels, all on the bottom edge and 8 of them at 1521.3 K, and at 600–850 K in 56, mostly along the right and bottom edges; COO is at 640 and 750 K in two bottom-edge spaxels; COO is at 2.8–5.9 K in 18 spaxels (5 of them at the floor), and WRM at 3.7–4.6 K in 3. Consequences: the dust temperatures are out of order in 4 spaxels, (5, 13), (13, 4), (16, 3) and (19, 2), and the integrated COO and WRM maps are dominated by spaxels below 5 K: COO's 16 hold 99.96% of its map's total, and WRM's 3 reach up to 13 billion times the nucleus. The integral is correct; the fit cannot constrain these temperatures.
- **The 6 µm ice table ends while the band is still at 1.7% of its peak** (logged 2026-12-17). `ice_opacity_idl_6um_upsampled.txt` ends at 8.0 µm, so the `ICE6` profile drops abruptly to 0 there. In spaxels whose data start between 6.1 and 8.0 µm, the absorption rule keeps `ICE6_TAU` free, constrained only by that cut-off wing next to the 7.7 µm PAH complex. In the composite refit's 61 such spaxels, `ICE6_TAU` has a median of 0.81 (95th percentile 2.8, largest 3.6), against a median of 0.18 (95th percentile 1.0) in the 233 whose data cover the band centre.
- **Integrated fluxes corrected for extinction inherit the components' optical depths** (logged 2026-12-17), which are not constrained in many outer spaxels, as with the corrected line maps.
- **In the composite's (16, 19), `PAH_TAU` fell from 2.2 to 0.25 when [Cl II] was added** (logged 2026-12-17), changing the corrected [Ne V] flux by 41%.
- Not planned yet.

### CRETA aperture-correction path (separate item, not a milestone)

- G10, G11 and G11's two related problems (see "GOALS bugs found after M2"): fixed and tested end to end together once CRETA's PSF cubes are found, not with stand-in PSFs.
- With them, the aperture-correction branch of `checkStitchRatios` (`712ca70`), untested so far.

### CRETA's errors (separate item, not a milestone)
- CRETA's errors are 2–6× smaller than the channel-to-channel scatter of its spectra (W2246 test, finding 1, `HISTORY.md`, M5), taken up together with how photutils weights the errors in the aperture sum (σ²·w in 1.10, σ²·w² in 3.1.1), a physics choice that is mine (see "Biases", 2026-11-15).

### CRETA's grid extraction: memory and time on large grids (separate item, not a milestone; logged 2026-12-11)

No change yet (my decision). The composite grid (31 × 33 = 1,023 spaxels; 15 bands, 22,976 channels) held 10 GB on the Mac's 8.6 GB, swapped, and was stopped after 1 h 51 min with 46 min of CPU; the strip's 25 spaxels took 39 s on an idle Mac. On quasar (AMD Opteron 6376 at 2.3 GHz, 128 GB) the same extraction took 56.6 min, with a peak of 18.6 GB (`/usr/bin/time -v`). Costs, measured on 20 planes per band (`HISTORY.md`, "Composite cubes"):
- Every spaxel's spectrum table, `Spectrum` object and line in the overview figure are kept until the end, so the memory grows with the number of spaxels.
- The per-spaxel step reads each plane's photometry-table row: about 1 s per spaxel (22,976 planes, about 40 µs each).
- The DQ step converts the whole grid's DQ photometry (every band, plane and grid point) inside each spaxel's step: 0.5 s per spaxel at 1,023 points (0.1 s at 25), so its total grows with the square of the number of spaxels (8 min here).
- Spaxels with no data in any band (270 of the 1,023) go through every per-spaxel step; skipping them would save about 26% of the per-spaxel time and memory (about 12 lines).
- The overview figure holds every spaxel's spectrum (1,023 lines of about 23,000 points, each with a legend entry) and is saved at 500 dpi.
- By comparison, the photometry of all bands takes about 3 min for the whole grid; leaving out the spaxels outside each band's field would save about 1 min (about 15 lines).

### Later (do not start)

- Tests and CI.
- **Published NIRSpec FWHM laws, for M8's own law** (logged 2026-11-23).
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
- R1's two end states (M4 stage 3, logged 2026-11-18): A (HOT 665 K, STB ≈ 0) and B, 773 lower (HOT at its 200 K lower bound, STB_FLX 0.58, COO 16 K), whose net gain comes from MIRI channel 4C (24.4–28.8 µm observed; 39% of R1's χ²). Look at channel 4C's data and what drives B. R1 fitted without channel 4C stays here too (decided 2026-11-19).
- S1c with several noise seeds (M4 stage 3, logged 2026-11-18), to tell a bias in COO_TMP, COO_TAU and WRM from the noise of one realisation.
- Refit, with the G14 fix (`93a90dc`), my pre-sync fits that have a temperature on a G14 jump: 51 of 121 distinct fits, CLD_TMP at 6.351 K in 42 of the 91 with CLD free, mostly the CYGNUS fits (logged 2026-11-18).
- The HOT–STB degeneracy, with near-IR photometry (logged 2026-11-19). A NIRSpec + MIRI spectrum already removes M4's MIRI-only valley (`HISTORY.md`, M5).
- **The PAH table's grouping into complexes** (`cafe_io.pah_table`, logged 2026-12-16): the 16.45 µm PAH is a complex of its own (`PAH164`), outside the 17 µm one (`PAH170_C`: 17.04, 17.375 and 17.87 µm), and `PAH174` can never be filled, since `PAH170_C` comes first and takes the 17.375 µm PAH.
- **The 17 and 12.6 µm PAH complexes are brightest on the nucleus in the composite's maps of observed flux** (logged 2026-12-16), which may be the fit using broad PAH features for the AGN's continuum.
- **The integrated STB and DSK fluxes are mostly ultraviolet flux from their template shapes** (logged 2026-12-17), not constrained by the data: at the composite's nucleus, 9–26% of each lies within 0.955–30 µm.
- **A free continuum component whose reference wavelength lies beyond the end of the model's wavelength list** (logged 2026-12-17): CAFE reads the component's value at the list's last point instead (the interpolation does not extrapolate), so its `_FLX` and its maps do not describe it at its reference wavelength. The fit itself is unaffected. It does not happen for JWST spectra, where the reference-wavelength rule fixes CLD and CIR. It does happen for CLD (70 µm) with spectra ending between 28 and 70 µm and no photometry beyond (e.g. Spitzer IRS to 38 µm), and for CIR (450 µm) with photometry ending between 180 and 450 µm.
- **The benchmark's reference is remade at its next run** (logged 2026-12-17): its inpars file names `lines.atomic_prominent_AGN.txt`, which has [Cl II] since `c32c593`.
- **The composite refit's χ² against the last fit** (logged 2026-12-17). χ² rose by more than 10% in 10 spaxels (largest +31.7% at (20, 3)) and fell by more than 10% in 26. All five absorption tables are 0 beyond 8 µm, so in spaxels whose data start there, the depths that the absorption rule fixes had no effect on the model; the rises most likely come from fits landing in different solutions, starting from their parents' changed values. (20, 3), whose data cover 11.5–28.2 µm, shows this (`tests/M7/maps/final/figures/round4/spaxel_20_3_last_fit_vs_refit.png`). The last fit had COO at 29 K and WRM at 650 K, with DSK off. The refit has COO off, WRM at 28 K in COO's place and DSK on (`DSK_FLX` 0.41), so its continuum does not follow the data's rise towards 11.5 µm: 74% of the rise in χ² lies at 11.5–12.5 µm. Its first attempt already ended at the final χ². In the last fit, the five absorption depths had ended at 1.8–5.0, without effect on the model.
- **In 3 composite spaxels the χ² of the stored parameters differs from the fit's by more than 0.1%** (logged 2026-12-17; 45 in the last fit). The worst is (1, 11), by +4.3%. Probably `check_fit_pars` setting values near a bound to the bound.
- **`tables/opacity/corv_opacity_upsampled.txt` ends with a malformed line** (logged 2026-12-17): "5.506751 5.506751", out of wavelength order. It produces no opacity at any wavelength (checked against the table without it), so it is harmless. It is deleted in M7 part 2's clean-up.
- Spitzer IRS and MIRI LRS support.
- Docs.
- Idea, logged 2026-11-15 (not tested, by my decision): one free spectrum-to-photometry scale factor, with a prior of the instrument's calibration uncertainty (MRS 5.6%). It would remove the calibration offset that a spectral error floor leaves in everything the spectrum pins down. It goes together with a floor: on its own, in the synthetic test, it stayed at its prior (s = 1.007 ± 0.044, truth 1.05).
- **Every part of the model cached within a fit (M6's step 2), for when running times get too long** (logged 2026-12-07, my decision). Each part of the model (the opacities, the absorption features, each component's extinction, emissivity and flux, the PAH and line profiles) is computed by a helper that receives only the values it uses, through one generic mechanism: a helper's result is reused while its arguments that can change during a fit are the same to the bit and its arguments fixed for a fit (wavelengths, tables) are the same objects. Measured: the fits stay bit-identical, and the benchmark cube fits 1.86× faster than with step 1 alone (`HISTORY.md`, M6). Not adopted: it makes `get_model_fluxes` too hard to follow for its gain.
- **A synthetic cube with known truth** (from M6's baseline, logged 2026-12-07).
- **A cheaper `get_model_fluxes` for building the continuum cube** (from M6): `make_profcube` calls it once per profile per spaxel ("Biases", 2026-11-14).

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

threadpoolctl (2026-12-08), which `fit_cube`'s pool uses, is in `environment-dev.yml` and `setup.py`. Both `cafe-dev` envs already had it, as a dependency of scikit-learn: 3.7.0 on the Mac, 3.8.0 on starlight.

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

**quasar** (2026-12-11, for grids of more than 100 spaxels; rules in CLAUDE.md §12). The ssh access check, run from the Mac (fails rather than asking for a password):
```
ssh -o BatchMode=yes quasar.physics.uoc.gr 'hostname; whoami; nproc; free -g'
```
`cafe-dev` on quasar, from the repository copy's `environment-dev.yml`, with quasar's conda (`/opt/anaconda3`, conda 24.9.2), into `~/.conda/envs/cafe-dev`:
```
ssh -o BatchMode=yes quasar.physics.uoc.gr 'mkdir -p /data/tanio/cafe_work/setup && cd /data/tanio/cafe_work/setup && nohup /opt/anaconda3/bin/conda env create -f /home/tanio/Sync/pywork/CAFE/environment-dev.yml > env_create.log 2>&1 < /dev/null &'
```
The repository copy's `CAFE/` and `CRETA/` against the Mac's, by checksum, over the files git tracks (from the Mac; no output from `diff` means identical):
```
cd /Users/tanio/Sync/pywork/CAFE && W=/Users/tanio/pywork/cafe_work/tests/M7/composite && git ls-files CAFE CRETA | grep -v __pycache__ > $W/quasar_files.txt && tr '\n' '\0' < $W/quasar_files.txt | xargs -0 shasum -a 256 | awk '{print $1, $2}' > $W/mac_sums.txt
ssh -o BatchMode=yes quasar.physics.uoc.gr 'cd ~/Sync/pywork/CAFE && tr "\n" "\0" | xargs -0 sha256sum' < $W/quasar_files.txt | awk '{print $1, $2}' > $W/quasar_sums.txt; diff $W/mac_sums.txt $W/quasar_sums.txt
```
Inputs to the quasar work folder, keeping their paths (`-L` copies the files behind the Mac's symbolic links):
```
cd /Users/tanio/pywork/cafe_work && rsync -aL data/mast/202611/cubes_nirspec+miri/NGC7469/ quasar.physics.uoc.gr:/data/tanio/cafe_work/data/mast/202611/cubes_nirspec+miri/NGC7469/
cd /Users/tanio/pywork/cafe_work && rsync -a <files> quasar.physics.uoc.gr:/data/tanio/cafe_work/<the same folder>/
```
A run on quasar, kept going if the ssh connection drops, with unbuffered output, one BLAS thread per process and without the user site (`~/.local`):
```
ssh -o BatchMode=yes quasar.physics.uoc.gr 'cd /data/tanio/cafe_work && (nohup setsid env PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MPLBACKEND=Agg OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=/home/tanio/Sync/pywork/CAFE bash -c "/usr/bin/time -v ~/.conda/envs/cafe-dev/bin/python <script> <arguments> > <log> 2>&1; echo \$? > <log>.done" > /dev/null 2>&1 < /dev/null &)'
```
Outputs back to the Mac's work folder, under the same relative path (one remote source per call):
```
cd /Users/tanio/pywork/cafe_work && rsync -a quasar.physics.uoc.gr:/data/tanio/cafe_work/<folder>/ <folder>/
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

## Decisions & biases

All entries are dated. Record a decision only after I approve it. Log biases as soon as you notice them. List defaults that still need my OK under "Awaiting my OK".

### Decisions (approved)

Grouped by topic. Each decision is in its current form, with its reason and what it applies to; a later change replaces the entry. How each was reached is in `HISTORY.md` ("Milestones" and the test records).

#### Workflow

- 2026-11-05: **The authorship rule (CLAUDE.md §2) covers the commits made in this project.** Commits by GOALS contributors that arrive unchanged (e.g. through a fast-forward) are not covered.
- 2026-11-06: **Branch names describe their content, not milestones** (e.g. `GOALS-fixes-2026-11`, not `m2-fixes-2026-11`). `m2-fixes-2026-11` kept its name, because renaming it would have closed PR #100.
- 2026-11-04; D8 2026-11-14: **My own input files stay personal.** My tables, inpars, opt and CRETA parameter files are not shipped defaults and not upstream candidates unless I say otherwise.
- 2026-11-05: **Old run outputs stay in the work folder** (`runs/m1_1d`, `runs/m1_1d_gi`, `runs/creta_grid`, `data/NGC7469/creta_grid3x3`, `scratch/`).

#### Environments

- 2026-12-11; fits 2026-12-14: **Every CAFE fit runs on starlight, at most 8 at a time, whatever the grid's size; a grid of more than 100 spaxels is extracted on quasar** (at most 32 cores in total, RAM as needed; shared with my jobs from other projects), and every other extraction on the Mac. Reason for the fits (2026-12-14): starlight's model evaluations are 2–5 times faster than quasar's, and with each spaxel started when its parent is fitted, the composite would take 1.5–4.1 h on starlight with 6 processes against 6.7–9.3 h on quasar with 31 (`HISTORY.md`, composite cubes). A reference fit is rerun on the machine of the fit it is compared with (CLAUDE.md §12).
- 2026-11-04: **`cafe-legacy` reproduces the local version's last env:** Python 3.11 and the package versions of `/usr/local/anaconda3/envs/cafe_env`, with specutils 1.12.0 from pip, since conda-forge doesn't have it. So the fork and local versions run unchanged (CLAUDE.md §6).
- 2026-11-04: **`ipdb` is installed in `cafe-legacy` only,** so the local version imports unchanged. It is not in `cafe-dev` and not a code dependency.
- 2026-11-04: **scikit-learn is installed in both envs,** because CRETA calls it at run time. In `cafe-legacy`, the old `cafe_env`'s version, or one compatible with its pins.

#### Packaging

- 2026-12-09: **CAFE is installed from its GitHub repository with pip, through `setup.py` and `MANIFEST.in`; no `pyproject.toml` and no PyPI.** Version 1.1.0.
  - `setup.py` lists only the packages the code imports.
  - Minimum versions: NumPy 2.0, which the code needs (`np.trapezoid`); specutils 2.0 (`Spectrum`); photutils from the first release whose rectangle overlaps and error sums match 3.1.1's, so that CRETA's results do not depend on the version ("Biases", 2026-11-15); every other package from its first release that supports NumPy 2.
  - The resulting minimums are in `setup.py`, with their sources in `HISTORY.md` (M7 part 1). photutils 3.1.0, the first with exact rectangle overlaps and errors weighted by the squared overlap, itself requires Python ≥ 3.12, astropy ≥ 7.0 and scipy ≥ 1.15, so CAFE does too (Python ≥ 3.12 accepted, 2026-12-09).

#### Fit settings and physics

- 2026-12-16 (`6102407`): **A continuum component is always normalised at its reference wavelength, also when that falls in a gap of the spectrum:** the reference wavelength is then added to the model's wavelength grid. Reason: read on a straight line across the gap, the component's flux there was not its `_FLX`, by up to hundreds of times (`HISTORY.md`, G41).
- 2026-12-16 (`3a6bad5`): **The optical depth of ICE3, ICE6, HAC, CORV or CO₂ is fixed at 0 when the feature's opacity stays below 1% of its peak at every channel,** with a message when this changes the parameter. Reason: the data cannot constrain it; 10 of 10 outer composite spaxels then end with error bars, against 3 (`HISTORY.md`, "Composite cubes").
- 2026-12-16 (`f2229c5`): **The absorption features (ices, HAC, CO₂, CO, crystalline silicates, Gaussian opacities) dim every component with a `_TAU`, also when it is 0,** as a cold screen around all of them. So a `_TAU` fixed at 0 does not exempt a component from them. Reason: a `_TAU` that ended near 0 was stored as 0, which took the absorption features off its component, and the stored model differed from the fitted one (`HISTORY.md`, G40).
- 2026-12-15 (`212d90a`): **After an attempt stops at the evaluation limit, the next one continues from where it stopped, and the retries end when a continued attempt also stops at the limit and lowers χ² by less than 1%;** a continued attempt that converges, with or without error bars, goes through the usual retries. A stopped point whose model is NaN, from which the continued attempt would stop with an error, is left unguarded: it has not happened, and the spaxel would be listed as failed. Reason: restarting from the stopped attempt's start repeated the same path; in 10 composite fits whose five attempts had all stopped at the limit, 2 ended with error bars and the other 8 with a lower χ², in 108 min against 272 min (`HISTORY.md`, composite cubes).
- 2026-12-15 (`05defe3`): **A fit without an accepted attempt keeps its attempt with the lowest χ²,** not the last one. Reason: in the composite rerun, 142 of the 264 fits without an accepted attempt had an earlier attempt with a lower χ² than the last, by at least 1% in 43 and up to 41.5%; a retry after an attempt at the evaluation limit restarts from that attempt's start, so a later attempt can end worse (`HISTORY.md`, composite cubes).
- 2026-12-15 (`248e65a`): **A continuum component whose reference wavelength lies more than 2.5 times beyond the data's rest-frame range has its flux fixed at 0 and its other parameters fixed** (CIR, CLD, COO, WRM, HOT, STR, STB and DSK; a reference wavelength below the shortest wavelength divided by 2.5, or above the longest times 2.5; the fitted photometry included; in a cube, each spaxel's own channels). With `Onion = True`, `HOT_TAU` is fixed only when HOT, WRM and COO all are; `HOT_WRM` is fixed when HOT is, or when WRM and COO both are, and `WRM_COO` when WRM or COO is, each at 1, so that the optical depths they tie keep their full range. A message names each component fixed, when this changes its parameters. Reason: the data do not constrain a component so far beyond their range, and with no flux its other parameters no longer change the model. It does not explain the fits that end without error bars: refitted with it, 9 of 10 such composite spaxels still did (`HISTORY.md`, composite cubes).
- 2026-12-10: **With `Onion = True`, both ratios, `HOT_WRM` and `WRM_COO`, start at 5, with limits 1 to ∞, and a ratio that ends at its lower bound of 1 is fixed there,** as CAFE treats any parameter at a bound, with a warning that the fit ended with the optical depths at the edge of the nested order. Since 2026-12-14 (`b5e288b`) the optical depths are anchored at `HOT_TAU`, which is free and starts at 1, with `WRM_TAU = HOT_TAU / HOT_WRM` and `COO_TAU = WRM_TAU / WRM_COO`. Reason: the shipped starts put both ratios at 1, their bound, and a ratio at 1 stopped the fit (G22, G23); for the anchoring, of the two benchmark-cube runs with the optical depths' limit of 20, this one took 8.4 min instead of 38.6, accepted 22 spaxels instead of 19 and reached a lower summed χ² (`HISTORY.md`, "The Onion option").
- 2026-12-10: **A PAH with no channel within its FWHM (λ₀ ± FWHM/2) is left out, as lines without data are, and the reference PAH for the starting peaks is chosen among the PAHs kept.** Reason: PAHs in a gap between bands were fitted with no data under them, and the reference could be measured across the gap (G25).
- 2026-12-10: **In a cube, a spaxel with no fitted neighbour is its own parent, a starting spaxel,** started from the inpars (or `init_parcube`), not from the brightest spaxel's fit.
- 2026-12-10: **A spaxel whose fit fails no longer stops `fit_cube`:** it is left unfitted, as one without data, the others are fitted, and the failed spaxels are listed at the end with their errors. A spaxel whose parent failed starts from the brightest of its neighbours within 1.5 spaxels fitted in an earlier level, so that the result is the same with any number of processes, or from the inpars when there is none.
- 2026-12-10: **A spectrum that covers none of the five reference PAHs (3.3, 6.22, 7.6, 11.33 and 17.0 µm) has no PAH fitted;** everything else is fitted as usual (G27).
- 2026-11-15: **Spectral error floor: 1% of the observed flux,** added in quadrature to the quoted uncertainties and used only in the fit's χ². The saved products and `check_fit_pars` keep the quoted errors. One option, `SPEC_UNC_FLOOR` in the opt file's `[FIT OPTIONS]`: 0.01 by default and for opt files without it, 0 for none. Reason: with the quoted errors the spectrum outweighs everything else in the fit, photometry included (the tutorial fit's median error is 0.028% of the flux, its model mismatch 1.2%); in the synthetic known-truth tests a floor of 0.75–3% recovered the dust shape and the far-IR bands that the fit without a floor missed (`HISTORY.md`, M3).
- 2026-11-15 (D3): **Each spectrum, and each spaxel in cubes, is divided by its own median |flux| before the fit and scaled back after,** so that the fit's inputs do not depend on the source's flux level (at 10⁻⁴ of the tutorial spectrum's flux, 57 of 84 peaks ended at 0 without it; `HISTORY.md`, M3).
  - The spectrum's and the photometry's fluxes and errors are divided. Only the line and PAH `_Peak` (value, stderr, min, max) are scaled, not `o_*_Peak` and not `_FLX`. The parcube is in physical units, and `cont_profs['flux0']` is scaled back for the products.
  - `check_fit_pars` is unchanged, so its absolute 10⁻⁵ tolerance at the peaks' lower bound acts relative to the median |flux| (D3a, #11). A relative test would never fire at a bound of 0.
  - It replaces my local `norm_factor`, which is not ported. `read_spec(flux_scale=…)` stays.
- 2026-11-15 (D4, D5): **As in GOALS: the reference-PAH continuum window is ±10,000 km/s, and the photometry-only model grid has 250 points per decade.** Reason: with the usual 6.2 µm reference, the window's guess on real data is as good as the alternatives, and a different start moves every fit without a gain shown; the 250-point grid is within 0.3% of a dense grid at every band tested (`HISTORY.md`, M3). My local variants (±γ of the reference PAH; R × λ_min per decade) are not brought in.
- 2026-11-17: **A parameter is fixed only when it no longer affects the model,** since lmfit returns no error bars while such a parameter is free (`check_fit_pars`, after each fit): a component's other parameters when its `_FLX` is 0 (TMP, TAU, MIX, COV, the starburst's age parameters), and its MIX and COV when its TAU and every absorption feature are 0. A parameter that another component's expression uses stays free (e.g. `WRM_TAU` through `PAH_TAU`).
- 2026-11-17 to 2026-11-19: **`flux0` is the median |flux| of the 20 channels around the component's reference wavelength** (one-sided at the data's edges). Reason: it was `np.interp` of one or two channels, whose noise set the scale of every `_FLX`; with channels < 0 now kept, a median could be ≤ 0, while the median |flux| stays > 0. `flux0` sets only the scale of `_FLX`, not the model.
- 2026-11-18 (G14): **The grain emissivities are interpolated between the two grid temperatures that bracket T,** keeping the log–log interpolation, the values at the grid points and the behaviour outside the grid.
- 2026-11-19: **`mask_spec` keeps channels with flux < 0;** it drops DQ-flagged, NaN and outlier channels. Dropping the negative channels biased faint spectra high (G15).
- 2026-11-19; 2026-12-05: **`init_feats` estimates a line's peak as the least-squares amplitude Σ g (F − C) / Σ g²** of its Gaussian profile g over the channels within ±1 instrumental FWHM, above a continuum C: the mean of the medians of its continuum windows. Each side's window (2026-12-05) holds the nearest 5 channels beyond 2 FWHM and ends before the first channel within 2 FWHM of another candidate line, so it never passes a neighbour; a side with fewer than 2 such channels is not used, and a line with no usable side is left out with no limit, like a line with no data. Reason: a window that passed a bright neighbour took in the wing on its far side (R1's [Mg VII] 5.503 µm and [Fe II] 25.988 µm, `HISTORY.md`, M6). Which lines are fitted: 2026-12-04, under "Lines and resolving power". The three-pass subtraction, the ×2 on the guesses, `force_all` and the PAH and opacity estimates stay as they were. Intrinsically broad lines and the S/N 1 continuum shortfall are logged, not acted on (DESIGN.md).
- 2026-11-18 to 2026-11-19: **The shipped fit settings stay as they are:** `default_opt.cafe`'s FTOL, with no restarts and no `x_scale` by default. Reason: M4 stage 3's cost tables (on R1, restarts cost 5.5–19× a plain fit's evaluations).
- 2026-12-08: **After the fit, a warning when two dust components end out of order, both with flux, and COO and WRM relabelled when COO ends warmer** (`check_dust_order`, in `cafe_grinder`): COO above WRM, WRM above HOT, and COO above HOT while WRM has no flux. The warning names the spaxel, or the spectrum's file, and the two temperatures, says this should not happen in principle, and says what was done. COO and WRM are relabelled if they have the same heating source and the same constraints in the inpars, and no parameter expression involves either: they swap parameters, with each `_FLX` converted between their reference wavelengths, so that the model and χ² are the same with COO the colder component. Otherwise, or when a value would fall outside its new parameter's bounds, the fit is kept and the warning says why. HOT is never relabelled; its warnings say the fit is kept as it is. Reason: COO and WRM are the same kind of component, told apart only by their labels once no other parameter is tied to one of them; HOT has its own heating source and bounds.
- 2026-12-09: **The cube's fitting order is by brightness, by design** (`get_fit_sequence`'s `'brightness'` mode, formerly `'snr'`, and `fit_cube`'s default): spaxels in decreasing order of `fit_cube`'s image, the flux summed over all wavelengths. Reason: the noise is roughly uniform across a cube.
- 2026-12-07 to 2026-12-08; per parent since 2026-12-14: **`fit_cube` fits a cube's spaxels in parallel, each as soon as its parent has been fitted** (`326f449`; by levels before, option A): the levels are built from `get_fit_sequence`'s order and parents alone, every starting spaxel is started as the first one is, and a spaxel whose parent failed waits until its neighbours in earlier levels have ended, so that its new parent is the same with any number of processes. Reason for the change: by levels, the composite test kept 4.3 of its 31 processes busy on average; per parent, the same fits would take 6.65 h instead of 12.5 h (`HISTORY.md`, composite cubes). The number of processes is the only setting, `fit_cube`'s `ncores`, by default half of the computer's cores, with the plain loop and no process pool for 1; `NPROC` is removed from the opt files and no longer read. Everything else is automatic on Linux and macOS, from a notebook or a script: each process is limited to one BLAS thread with threadpoolctl (a new dependency) and spawned so that it imports only CAFE and never the user's script, with no `__main__` guard needed; it gets the cube's data and `init_parcube`'s without open files, and its messages appear as they are printed. A process lost during the fit stops it with an error (`ProcessPoolExecutor`). Reason: the fits are identical to the plain loop's, in less time (`HISTORY.md`, M6).
- 2026-11-20: **Carbonaceous grains sublimate at 1750 K, silicates at 1400 K** (`grainSizeDF`). `sSubCar = 1750` was defined but unused, and both species were cut at the silicates' 1400 K.
- 2026-11-20; 2026-11-22: **DSK taking the near-power-law part of the continuum is a limitation of CAFE's dust components, not something to fix:** a temperature gradient, which looks like a power law, has no component of its own. The high optical depths that the single-temperature components still reach with DSK free belong to the same limitation.

#### Shipped inpars files and line tables

- 2026-11-20 (`9ffc4b7`): **In all nine shipped inpars files, every free optical depth of COO, WRM, HOT and STB starts at 0.1,** so that extinction grows only where the data need it.
- 2026-11-22 (`72e9edd`): **`DSK_TAU = 0.1, True, 0., 0.5` wherever DSK is free** (`inpars_jwst_miri_AGN.ini`, `inpars_jwst_nirspec-miri_AGN.ini`, `inpars_jwst_nirspec-miri_SB_and_AGN.ini`), after the NGC7469 NIRSpec + MIRI fits with DSK fixed and free (`HISTORY.md`, M5).
- 2026-11-27: **HOT is heated by the AGN (`Source_HOT = 'AGN'`) in `inpars_jwst_nirspec-miri_AGN.ini` and `inpars_jwst_nirspec-miri_SB_and_AGN.ini`,** as in `inpars_jwst_miri_AGN.ini`. The NIRSpec + MIRI AGN file differed from the MIRI one only there (finding (c), `HISTORY.md`).
- 2026-11-27: **HOT_TMP's upper limit is 1521.3 K in all nine shipped inpars files, IIZw096's included**; it replaces the 1750 K limit. HOT_TMP sets the heating, not the grain temperature. Heating above the point where grains start to sublimate is physical, and the code removes the grains above their sublimation temperatures. The only unphysical range is between the last two grid points, 1521.3 K and 1750 K, where HOT is interpolated toward the grid's top, at which no carbon grain survives.
  - The rest of each `HOT_TMP` line stays. The sublimation cuts in `grainSizeDF` stay: silicates above 1400 K, carbonaceous grains above 1750 K.
  - The comment `_HOT_TMP = 571.6 -> <HOT_TMP> = 1250K` is removed from the seven files.
- 2026-12-01: **`COO_TMP` and `WRM_TMP` go back to GOALS master's lines** in the six shipped inpars files that `4ab23ea` changed; `HOT_TMP` keeps its 200 K lower bound. With `COO_TMP` capped at 50 K, region 1's fit (NGC7469, GOALS MAST extraction) stalls far from its minimum (`COO_TMP` = 51.7 K) and never converges (`HISTORY.md`, M5).
- 2026-12-14 (`213cb7e`): **The SB_and_AGN files take the AGN files' continuum starting values** (`COO_FLX` 0.65, `COO_TMP` 75, `WRM_FLX` 0.3, `WRM_TMP` 135, `HOT_FLX` 0.3, `HOT_TMP` 500, `STB_FLX` 0.2, `DSK_FLX` 0.15), **`STB_010` free from 0.8, and `EPSVgrad` 100**; in the `+phot` file `STR_FLX` starts at 0.2, its `STB_FLX`. The three AGN files fit the Gaussian opacity features' widths (`FitGamma_OPC = True`), which changes no fit while the shipped table masks all five. Reason: the brightest spaxel of the composite took 20.7 min with the SB_and_AGN file's own starting values, 5.3 min with the AGN starts, and 0.9 min with the whole change, reaching the AGN file's solution (χ²/(N − free) 7.10; `HISTORY.md`, composite cubes).
- 2026-12-14 (`d8a55d5`): **The upper limit of `COO_TAU`, `WRM_TAU`, `HOT_TAU`, `STR_TAU`, `STB_TAU` and `PAH_TAU` is 20 in all nine shipped inpars files,** instead of ∞; the limits below 20 stay (`DSK_TAU` 0.5, the absorption features 2 or 5). In the inpars files, not in the code. Reason: the deepest silicate absorptions observed in galaxies have apparent depths of 4.0–4.2 and inferred true depths of 12–17; in the composite, optical depths in the hundreds to thousands, in outer spectra without data below 11.4 µm, made their children start 10⁵–10¹²² times above their data and stop at their parents' values (`HISTORY.md`, composite cubes).
- 2026-12-14: **Every dust temperature's lower limit (CIR, CLD, COO, WRM and HOT) is at least the CMB temperature at the galaxy's redshift, 2.7255 (1 + z) K, and an infinite upper limit becomes `HOT_TMP`'s upper limit** (`make_parobj`, from z, when the parameters are made). The inpars file's other limits are kept, the `+phot` files' `CLD_TMP` included, and a fixed temperature below the CMB is raised to it. Reason: dust can't be colder than the CMB; in the composite test, the unbounded temperatures reached 0.0053 K, where the model is NaN (G33), and 5,900 K in spectra without data below 11.4 µm (`HISTORY.md`, composite cubes).
- 2026-12-01; CO₂ and the upper limit 2026-12-02: **Water-ice, CO₂, HAC and CO ro-vibrational absorption are switched on in the three NIRSpec + MIRI inpars files** (`inpars_jwst_nirspec-miri_AGN.ini`, `_SB.ini` and `_SB_and_AGN.ini`). In each, `ICE3_TAU`, `ICE6_TAU`, `CO2_TAU`, `HAC_TAU` and `CORV_TAU` are set to `0.1, True, 0., 5.`. These features are common in obscured nuclei, and without them the files cannot fit them. The upper limit is 5 because deep features need more than 2: in the GOALS fits of 2026-12-02, `ICE3_TAU` and `CO2_TAU` ended at 2 in one region (`HISTORY.md`, M5). The `CO2ice` row of the Gaussian opacity table (`gauss_opacity.ecsv`) stays masked, so that CO₂ is not fitted twice. `CRYSI_233_TAU` and the rest of the Gaussian opacity table stay as they are.
- 2026-12-02: **The three NIRSpec + MIRI inpars files fit only the lines that are prominent in starburst and AGN spectra** (`inpars_jwst_nirspec-miri_AGN.ini`, `_SB.ini` and `_SB_and_AGN.ini`). Weak lines and broad components with nothing to fit add free parameters that end at 0 or at a bound, or take flux from their neighbours (GOALS rerun, 2026-12-01, `HISTORY.md`, M5).
  - The files name four new tables (contents in DESIGN.md): `lines.H_recombination_prominent.txt` and `lines.molecular_prominent.txt` in all three; `lines.atomic_prominent_SB.txt`, without high-ionization lines (ions that need ≥ 54.4 eV), in `_SB.ini`; `lines.atomic_prominent_AGN.txt`, the same plus O I 1.1290 µm, the prominent high-ionization lines and [Si VII] 2.483 µm, in `_AGN.ini` and `_SB_and_AGN.ini`.
  - Only strong hydrogen recombination lines, He I 1.0833 µm and strong high-ionization lines get a broad component: Pa α–γ, Br α–γ and He I 1.0833 µm in all three files, and [Ne VI] 7.65, [Ne V] 14.32 and 24.32 and [O IV] 25.89 µm in the AGN table.
  - In the AGN and SB_and_AGN files, a broad component's FWHM can reach 5000 km/s (`EPSGamma_LIN_B`), instead of 2000 km/s, so that the broad lines of type-1 nuclei can be fitted: `inpars_jwst_nirspec-miri_AGN.ini` and its `+phot` file, and since 2026-12-14 the SB_and_AGN files and `inpars_jwst_miri_AGN.ini`. In the composite test, the nucleus's broad H I and He I widths ended at the SB_and_AGN file's 2000 km/s (`HISTORY.md`, composite cubes).
  - He I 1.0833 µm's broad component in the SB table and O I 1.1290 µm in the AGN table were added after the GOALS fits of 2026-12-02 (`HISTORY.md`, M5), where χ² rose most at He I 1.083 µm in an SB region and around O I 1.129 µm in the AGN region, and broad H I and He I widths ended at 2000 km/s.
  - The selection follows multi-galaxy compilations: Riffel et al. 2006 (A&A 457, 61) and Martins et al. 2013 (MNRAS 431, 1823) at 0.8–2.4 µm; Rodríguez-Ardila et al. 2011 (ApJ 743, 100) for near-IR coronal lines; Sturm et al. 2002 (A&A 393, 821) and Verma et al. 2003 (A&A 403, 829), ISO-SWS at 2.4–45 µm; Bernard-Salas et al. 2009 (ApJS 184, 230), Inami et al. 2013 (ApJ 777, 156) and Tommasin & Spinoglio 2010 (arXiv:0911.3348), Spitzer IRS at 10–37 µm. Case B strengths from Storey & Hummer 1995 (MNRAS 272, 41).
  - Lines already tabulated keep their names and wavelengths; [S III] 0.9071 and 0.9533 µm are new rows, with NIST vacuum wavelengths. The other shipped inpars files and the existing tables are unchanged.
- 2026-12-04: **Three `+phot` inpars files ship for NIRSpec + MIRI fits with photometry beyond the spectrum:** `inpars_jwst_nirspec-miri_AGN+phot.ini`, `_SB+phot.ini` and `_SB_and_AGN+phot.ini`. Each is its NIRSpec + MIRI file with four lines changed: `CLD_FLX = 5., True, 0., 20.` and `CLD_TMP = 10., True, 5., 25.` (the values of my `inpars_jwst_miri+phot.ini`), `STR_FLX` free from the file's `STB_FLX` start between 0 and 2, and `STR_TAU = 0.1, True, 0., 'np.inf'`. FAQ 4 and DESIGN.md point to them. In the GOALS photometry tests (2026-12-03 and 04), the far-IR points lay 6–212× above the model with the cold dust off, and 0.66–2.5× with it free.
- 2026-12-08: **`PAH_TAU` is a free parameter, as a screen, in all nine shipped inpars files:** `PAH_TAU = 0.1, True, 0., 'np.inf'` (`WRM_TAU`'s start and bounds) and `PAH_MIX = 0., False, 0., 1.`, instead of the tie to `WRM_TAU` with a mixed geometry. Reason: in the benchmark cube, the tie put the dust temperatures out of order in 8 of 25 spaxels, since the fit could get a large extinction of the PAHs and lines only by burying WRM; untied but mixed, `PAH_TAU` ran to 12–1,819, undetermined in 22 of 25; untied as a screen, it stays at 0–4.2, determined in 23 of 25, every spaxel ends in order, and the cube's χ² is 3.9% below the tied fit's (`HISTORY.md`, M6).
- 2026-12-09: **The six line tables that no shipped inpars file names stay, as alternatives a user can name:** `lines.{atomic,molecular,H_recombination}_SB_and_AGN.txt` and `lines.{atomic,molecular,H_recombination}_SB_narrow_only.txt`.
- 2026-12-16 (`c32c593`): **The two prominent atomic tables also fit [Cl II] 14.3678 µm,** without a broad component, with the full tables' wavelength and EP. Reason: it is a real line about 970 km/s to the red of [Ne V] 14.32 µm, left without a component in the composite's north-west (`HISTORY.md`, "Composite cubes").
- 2026-12-09: **The four full atomic tables hold [S VIII] 0.9916, [S IX] 1.2523 and [Si X] 1.43049 µm, and `lines.atomic_prominent_AGN.txt` fits all three** (`lines.atomic_AGN.txt`, `_SB.txt`, `_SB_and_AGN.txt` and `_SB_narrow_only.txt`).
  - The masked row `SiIX 1.2520` was [S IX] under the wrong ion. It is renamed `SIX` and keeps its mask; its wavelength is NIST's vacuum 1.2523 µm and its EP 328.79 eV.
  - [S VIII] and [Si X] are new rows, with vacuum wavelengths and EP from the NIST Atomic Spectra Database (280.95 and 351.28 eV). In each table they are masked or fitted as [Si VI] is there.
  - Reason for checking the wavelengths: the shipped inpars fix the narrow lines' centres (`FitWave0_LIN_N = False`; `VGRAD` shifts all lines together), so an error in a rest wavelength stays in every fit of that line.
  - [Si VI] keeps 1.9634 µm, the value of the atomic tables' source, the MPE ISO list of fine-structure lines (measured, ± 0.0001 µm). NIST's 1.9646 µm comes from a level given to 1 cm⁻¹ (59 km/s at 1.96 µm), with no uncertainty. The other lines keep their wavelengths too.
  - A table's EP is the energy needed to create the ion: the ionisation energy of the stage below.

#### Lines and resolving power

- 2026-12-04: **A candidate line is fitted only if `init_feats`' estimate of its peak is at least 2 times its noise, and the line table gives 1σ upper limits for the lines with no flux.** It replaces the rule that let in every line with an estimate > 0 (≥ 10⁻¹⁰ Jy), so that faint undetected lines no longer enter.
  - A line's noise is the pooled standard deviation of the flux in `init_feats`' two continuum windows: each side's mean removed, and the summed squares divided by the number of channels minus 2 (minus 1 for a line with one usable window). A line left out gets no broad component.
  - The limit is the strength of a line at the instrumental width whose peak equals the noise: observed, and intrinsic (divided by the extinction at the line), in two new columns of the line table, `line_strength_obs_uplim` and `line_strength_int_uplim`. Limits are 1σ, multiplied for other levels.
  - It is on the narrow row of each line left out, or whose peak ends at 0 after the fit; for a line with a broad component, only when both components end at 0. It is blank for detected lines, on broad rows, and for a line not measured: with no channel within 1 FWHM (e.g. in a detector gap), or with no usable continuum window.
- 2026-12-16 (`1dafc01`): **A broad line component starts 300 km/s to the blue of the narrow one** (200 before).
- 2026-12-16 (`141c15d`): **A broad line component's minimum width is 2 times the narrow component's width,** which is the instrumental one; the narrow component's minimum stays the resolution divided by 1.05. Reason: it was 2.86 times in a spaxel started from its parent, too wide for the north-west's [O IV], and 0.95 times in the others (`HISTORY.md`, G42).
- 2026-12-04: **CAFE keeps dimming the lines with the PAH extinction** (`extPAH`: `PAH_TAU`, free as a screen in the shipped inpars files since 2026-12-08, plus the absorption features). So a line's intrinsic strength (`line_strength_int`) depends on the fit through that extinction, while its observed strength (`line_strength_obs`) is what the data measure. FAQ 5 and DESIGN.md say so. The question came from the W2246 test (finding 3).
- 2026-11-20: **Each line takes the resolving power of the band its data come from** (`9e8ccd5`). `bandname` is an optional last keyword of `CAFE_param_generator`, so scripts that build it with the old arguments keep working. Spectra without band names keep the old rule (the first table, in the inpars' order, whose range holds the line). A band in the data without a table in the inpars raises an error that names it. Reason: the tables' ranges are wider than the bands' data, and narrow-line widths are fixed at that resolving power (finding (b), `HISTORY.md`).

#### Photometry

- 2026-11-14; 2026-11-15 (D2, option C); 2026-12-03: **Photometric weights are R₀·Δλ/λ only, with Δλ the point's width,** without my local factor (median SNR_spec / median SNR_phot)², so each photometric point keeps its own uncertainty. GOALS weighted by plain 1/σ². On W2246 the three schemes gave nearly the same fit (`HISTORY.md`, M3); the spectral error budget is set by the floor above.
- 2026-11-23: **A photometric point enters a fit only once its origin is known:** the band, the instrument and the aperture.
- 2026-11-24; 2026-11-25; 2026-12-03: **Photometry is HST and ALMA, without filter curves.**
  - HST points are given at the filter's pivot wavelength (`PHOTPLAM`), ALMA points at the continuum image's reference frequency (CASA `reffreq`, `CRVAL3`), as c/ν in µm.
  - Each point has a positive width, the wavelength range it samples: the filter's effective width for HST; for ALMA, the summed bandwidth of the spectral windows that make the continuum image. It sets the point's weight, and with `DoFilter = True` the top-hat over which the model is averaged.
  - No calibration floor for photometric points: the literature errors already include the calibration uncertainty.
  - The photometry file keeps its five columns. Column 1 is a unique label that identifies the filter: instrument and filter in one string without spaces (e.g. `HST_WFC3IR_F160W`, `ALMA_B7`). Future filter curves will be keyed on it.
  - `read_phot` stops with a `ValueError` naming the points for a repeated label, a width of 0 or less, or a point beyond 1000 µm rest (with its observed and rest wavelength). The conventions are in DESIGN.md and FAQ 4 of `docs/source/faqs.rst`.

#### CRETA

- 2026-12-11: **A stitching ratio is not applied when either band's median over the overlap is no more than 3 errors above 0** (median ≤ 3 × error, negative medians included): it is set to 1, like one that can't be measured, with a warning. Each median's error is 2 × 1.2533 × the channels' scatter / √N; the factor 2, one fixed number, is for the correlation of neighbouring channels in the resampled cubes, which grows with the number of channels and differs between bands (`HISTORY.md`, the stitching S/N record). Reason: a join measured on a band with no flux moves whole bands.
- 2026-12-10: **An aperture or spaxel without data in the reference band takes the first band in `cubes` with data there as its reference.**
- 2026-11-15 (D6): **One option, `stitch_band`, sets the band the spectrum is stitched to.** The cumulative factors chain through gaps with the unknown ratio set to 1.0 (D6 a) and are divided by the reference band's factor, so every band lands on the reference band's level. Default: the last band, as before, which changes the default only for spectra with gaps. It replaces porting my local `stitch_to_shortest` (the first band), now a special case.
- 2026-11-23 to 2026-11-30: **Point-source apertures** (`point_source = True`):
  - In MIRI cubes, the cone's radius and the background ring's inner edge scale with the MRS PSF's FWHM (Law et al. 2023: FWHM = 0.033″ (λ/µm) + 0.106″) from their values at `lambda_ap`, so the aperture stays a fixed number of FWHM (`2818075`). A MIRI cube with `lambda_ap` below 4.9 µm, MRS's shortest wavelength, stops with a `ValueError`.
  - In NIRSpec cubes, `user_r_ap` and `r_ann_in` hold at every wavelength (`e7689df`, 2026-11-30): there is no NIRSpec FWHM law until our own, fitted in M8.
  - The background is subtracted plane by plane, in a ring of fixed width `ann_width` whose inner edge scales like the cone (`2383c67`). Where the ring would leave the largest circle inside the field, it is pulled inward just enough to fit, never inside the cone; if it can't fit outside the cone, that plane's background is NaN, and CRETA says how many such planes there are. A plane needs at least 20 valid ring pixels (`MIN_ANNULUS_PIXELS`). `ann_width` ≤ 0 with a point source stops with a `ValueError`. Reason: CRETA's annulus was fixed in arcsec, which a faint point source in small fields could not use in every band (W2246 test, `HISTORY.md`, M5).
  - The aperture correction, when it comes (M8), is computed with the same cone and ring as the data: MIRI's PSF wings put some of the source's light in the ring.
- 2026-11-26: **With centring on, the single extraction centres each instrument on its own data,** and its cubes use that centre; there is no switch back to one position (`8468f03`, `ee068a1`).
  - `lambda_cent_miri` and `lambda_cent_nirspec` replace `lambda_cent`; a file still using `lambda_cent` stops CRETA with a message naming the new keywords. With one instrument's cubes, only its keyword is needed. The shipped single-extraction parameter files use 5.12 µm (observed) for both.
  - The box is re-placed on the last centre until it moves by less than 0.1 pixel (about 0.01″), at most 10 times; otherwise a warning.
  - CRETA reports the NIRSpec − MIRI offset (east, north, total) and writes it, with NIRSpec's position, into the metadata and the csv and FITS headers.
  - With centring off, `nirspec_offset` (east, north in arcsec; default 0, 0) moves only the NIRSpec extraction position. A non-zero value with centring on stops with an error. A region extracted at given coordinates takes them as MIRI's, and NIRSpec is moved by the offset measured on the field's main source.
  - Names, comments and messages added for it follow the code's spelling ("center").
  - The grid extraction does the same since 2026-12-05 (below).
- 2026-11-27: **The single extraction checks every stitching ratio** (`712ca70`, `7c08580`).
  - A ratio outside 0.5–2 (which includes ≤ 0) stops CRETA with an error naming the two bands, the aperture, the ratio and the keyword `stitch_check`. With `stitch_check = False` (True by default) the same message is a warning and CRETA continues. A misspelt value counts as False, as for the other True/False keywords; it is left as it is.
  - A ratio with S/N below 3 only prints a warning, whatever `stitch_check` is. The S/N comes from the scatter of the flux: each band's median over its N valid overlap channels has the error 1.2533 × std / √N.
  - Where CRETA can't measure a ratio (no overlap, or no valid data in it) and uses 1, it prints a warning naming the bands and the aperture.
  - The grid extraction checks every spaxel's ratios in the same way since 2026-12-05 (below).
- 2026-12-05: **The grid extraction has the single extraction's centring and stitching options** (my request), with the code shared between the two extractions.
  - With centring on, each instrument's cubes are centred on their own data (`lambda_cent_miri`, `lambda_cent_nirspec`; the box re-placed until it converges) and extracted on the same grid of spaxels, centred on that instrument's position. `lambda_cent` stops CRETA with the single extraction's message. With `perband_cent`, each band's re-centring starts from its instrument's position.
  - With centring off, `nirspec_offset` moves the NIRSpec grid from `user_ra`, `user_dec`, or from the cube's centre with `user_center = False`; a non-zero value with centring on stops with the single extraction's error.
  - `stitch_check` (default True) checks each spaxel's ratios, with messages that name the spaxel: a ratio outside 0.5–2 stops the whole extraction, or warns with `stitch_check = False`; the S/N and unmeasured-join warnings as in the single extraction.
  - The output records each instrument's centring wavelength, the NIRSpec position and the NIRSpec − MIRI offset (metadata and `_cube.fits` header). The positions written are the MIRI grid's (the NIRSpec grid's without MIRI cubes).
  - Aperture correction is unchanged; `point_source`, the background annulus and multiple radii stay out of the grid.

#### Fit products

- 2026-12-16: **The observed flux of a PAH is its intrinsic flux times the PAH component's extinction at the PAH's central wavelength,** as for the lines: the PAH table's definition, also for a map's. The extinction changes across a PAH's width: integrated over the profile instead, the observed flux differs, for `PAH_TAU` below 5, by −4% to +4% (medians of the 6.2, 7.7, 11.3, 12.6 and 17 µm complexes in the composite fit; up to 18%), and at 17 µm, for higher `PAH_TAU`, by up to 2.8 times.
- 2026-12-16 (`e0bff0e`, `32777e9`): **`make_parmap`'s flux maps are observed fluxes; `extinction_corrected=True` gives the intrinsic ones. The map of a PAH complex is NaN in a spaxel fitted with only part of its PAHs,** instead of a partial sum.
- 2026-12-17 (`ab4d8af`, `4130061`): **A continuum component's `_FLX` map is its observed flux density at its reference wavelength, in Jy. With `integrated_cont=True` it is the component's flux integrated over frequency between 0.0091 and 1000 µm, in W/m², observed or without its own extinction.** The limits are where the starburst spectra's tables start and where the grains' end: only the full range gives a component's total flux, the starburst spectra hold less than 10⁻⁷ of their flux beyond their tables' end (160 µm), and cold dust needs the longer range. The flux density is given observed only; `integrated_cont` applies only to the continuum components, since line and PAH fluxes are always integrated.
- 2026-12-17 (`80c2677`): **Every map of `make_parmap` also holds ERROR, its 1σ error from the parameter cube's `STDERR`, and SNR = IMAGE/ERROR.** `VARY` is not used, since `check_fit_pars` fixes parameters after the fit and keeps their errors. A flux's error from its peak is the peak's error times the flux per unit of peak, so that a peak set to 0 after the fit keeps an error (S/N 0). A complex adds its PAHs' errors ignoring NaN and is NaN where its flux is. An integrated continuum flux has no error, since it depends strongly on the component's temperature and optical depth.
- 2026-12-16: **The map and component-cube functions keep the simplest code that agrees with each spaxel's own model to about 1%,** not an exact rebuild of it: the details that differ change the maps by about 1%.
- 2026-11-14 (D7): **The continuum cube's extension is `'fCON'`** (from `'fCon'`). Nothing in CAFE, CRETA or my scripts reads `'fCon'`, my notebooks read the upper-case names, and astropy stores EXTNAME in upper case and looks it up case-insensitively, so nothing changes on disk.

#### Tests

- 2026-11-14 (D1): **One NGC7469 tutorial 1D fit is the shared fixture for the product tests.**
- 2026-11-16: **"The same fit" means Δχ² < 1 in the floored χ²,** and repeated fits use rounding-level input perturbations (`flux_scale = 1 + j × 10⁻⁷`).
- 2026-12-05; 2026-12-07: **The benchmark cube for cube fits:** NGC 7469's nucleus, 5 × 5 spaxels of 0.3″ (step = spaxel size), CRETA's grid extraction centred on region 1's MIRI position, from the MAST cubes of the GOALS tests (NIRSpec G140H, G235H and G395H; MIRI c set), each instrument centred at 5.12 µm, stitching reference ch1-short, `stitch_check = False` (`tests/M6/benchmark/`). Its fits use `inpars_jwst_nirspec-miri_AGN.ini`, `default_opt.cafe` and z = 0.0163, with CAFE's shipped settings.
- 2026-12-07: **Speed-ups that keep the fits bit-identical come first,** tested by exact equality with the code before them (every minimize call, the reported parameters and every product array). A speed-up that changes results is a physics decision for me (CLAUDE.md §4); M4's non-unique convergence sets how far it can move them.

### Awaiting my OK

None.

### Biases and small issues flagged

Open items only; the ones fixed or specific to the test data are in `HISTORY.md`, and the code's limitations are described in DESIGN.md.

- 2026-11-04: **The repository is inside a Syncthing folder,** which already has `.sync-conflict` files: a sync during a git operation could corrupt `.git`. (After a `git stash` in a worktree on 2026-11-06 its index was empty; `git stash` is not used here.)
- 2026-11-04: **A push that names the GOALS URL directly would still reach GOALS:** its `master` is not branch-protected, and I have push rights there. Push to `upstream` is disabled in the project and work-folder clones, but the read-only pre-sync repo still has a live `upstream` push URL.
- 2026-11-04: In `cafe-legacy`, `pip check` reports that `imagecodecs` 2026.3.6 requires numpy ≥ 2 (via photutils 1.10.0 → scikit-image → tifffile). It imports fine with numpy 1.26.2: a metadata mismatch only.
- 2026-11-06: The CRETA `.py` files have CRLF line endings, the CAFE files LF. Edits keep each file's endings.
- 2026-11-06: `CRETA/cube_handler.py:129` (`self.delta_factor_list * len(self.rs)`) throws its result away. No effect, since `delta_factor_list` is never read (M7, dead code).
- 2026-12-10: `CRETA/creta.py`'s grid extraction sets `all_s_ratios = []` and overwrites it two lines later (M7 part 2, dead code).
- 2026-11-14: `make_profcube` calls `get_model_fluxes` once per profile per spaxel. With the 10 contcube profiles (3 before), building the contcube takes about 3.3× as long; it adds up for cubes ("Later").
- 2026-11-15: **CRETA's extracted fluxes and errors depend on the photutils version.** For rectangles (the grid's spaxels), photutils 1.10 samples 32×32 subpixels where 3.1.1 computes the exact overlap; for errors, 1.10 sums σ²·w over the aperture and 3.1.1 sums σ²·w². Which is right depends on how correlated the cubes' pixels are: a physics choice, mine, taken up with "CRETA's errors" (numbers in `HISTORY.md`, M3).
- 2026-11-19: **The stitching reference sets the absolute flux level.** With photometry (M5) the absolute level matters, and which band, if any, is right is not known.
- 2026-11-19: CRETA's "contains all NaNs" warning in `singleExtraction` checks only the first plane of each band (G18; M7).
- 2026-11-26: `lambdaBasedCentering`'s `dxdy=True` branch uses an undefined name (`theCube`, `cube_preproc.py`), so it would stop with a NameError. Nothing calls it with `dxdy=True` (M7).
- 2026-11-26: **`lambda_cent` leftovers outside the extractions' code** (M7): `singleExtraction`'s and `gridExtraction`'s keyword arguments, which the parameter file overrides, and `singleExtraction`'s comment block; `cube_preproc.writeParamsFiles`, whose only call is commented out; the output cell of `CRETA/notebooks/IIZw096_MIRI_spec_CRETA.ipynb`; and `docs/source/extract_spec.rst`, which still lists `lambda_cent` for the single extraction.
- 2026-11-26: `getFieldRadii` (`cube_preproc.py`) spells "centre" in its comment and in `x_centre`, `y_centre`; the code elsewhere spells it "center" (M7).
- 2026-12-05: **`init_feats`' continuum windows take in the wing of a neighbour broader than the instrument** (`cafe_helper.py`). They start 2 instrumental FWHM from the line and end before the channels within 2 instrumental FWHM of another candidate line, so a bright neighbour whose own FWHM is larger still has flux in them. In the synthetic test, [Fe II] 25.988 µm at 4σ, 5.6 instrumental FWHM from [O IV] at 200σ, is fitted with [O IV] at 1.5 × the instrumental FWHM and left out at 2 × (noise 2.0σ) (`HISTORY.md`, M6). Not acted on.
- 2026-12-05: **CRETA creates only its default output folder** (`userAPI.create_output_path`): an `output_path` given to `singleExtraction` or `gridExtraction` must already exist, or the extraction stops when it writes its first file (M7).
- 2026-12-08: **The relabelled `_FLX`'s uncertainty is approximate** (`check_dust_order`): it keeps the other component's relative error, ignoring the `TMP` and `TAU` uncertainty in carrying the flux from one reference wavelength to the other, so it is somewhat small. The swapped parameters' correlations are not relabelled; only `corrmatrixplot`, which nothing calls, reads them. Not acted on.
- 2026-12-09: **pip does not install CRETA's example parameter files (`CRETA/param_files/`), README or notebook,** since `MANIFEST.in` does not list them; `docs/source/install.rst` still suggests Python 3.11.5, below the 3.12 that CAFE now needs ("Later", Docs).
- 2026-12-16: **The CO absorption's table, `corv_opacity_upsampled.txt`, ends with a wrong row** (wavelength 5.506751 µm, opacity 5.506751, after a row at 5.507144 µm). No wavelength is interpolated from it except exactly 5.506751 µm, so no fit has used it. Same in GOALS. Not acted on.
- 2026-12-09: **Line-table EPs that differ from the NIST Atomic Spectra Database:** [Si IX] 2.584 and 3.936 µm have 303.17 eV (NIST: 303.59) and [Si VII] 2.483 and 6.492 µm 205.05 eV (NIST: 205.28). No code reads EP.
- 2026-12-09: **Prominent-table wavelengths that differ from their references by more than rounding** (`HISTORY.md`, M7 part 1); not changed (my decision). Pf α 7.45780 and Hu α 12.36800 µm are 82 and 95 km/s bluer than NIST's 7.45984 and 12.37191 µm. The H₂ lines equal Gemini's near-IR list (Black & van Dishoeck 1987), but 0-0 S(0), S(4), S(5) and S(7) differ by +23, +28, −18 and +17 km/s from the MPE ISO list by the same authors.
