# CAFE — design notes

This describes my fork's **`dev`** branch. The parts that no change on `dev` touched come from a first read of GOALS `master` @ `39e298b`, not a full review. Keep it current as the code changes.

## What the code does
CAFE (Continuum And Feature Extraction) decomposes infrared spectra into physical components by least-squares fitting with lmfit. The inputs are JWST NIRSpec and MIRI or Spitzer IRS spectra, optionally with photometry. The components are:
- dust continua (with their heating sources);
- stellar, starburst and AGN-disk emission;
- PAH features;
- emission lines;
- absorption features.

No component describes a range of dust temperatures, whose summed emission looks like a power law. In fits, the AGN disk (DSK) takes that near-power-law part of the continuum, and the single-temperature dust components bend toward it.

The repo contains two packages:
- **CRETA** (CAFE Region Extraction Tool Automaton) extracts spectra from JWST IFU cubes. It makes either a single-aperture 1D spectrum or a grid of apertures, written out as a cube.
- **CAFE** fits a single spectrum (`specmod`) or every spaxel of a cube (`cubemod`).

## Repository layout

### CAFE/ (code)
- `cafe.py`
  - User entry points: `specmod` and `cubemod`.
  - `cafe_grinder()`: the fit driver.
  - `plot_cafefit()`.
- `cafe_helper.py`
  - `CAFE_param_generator`: builds lmfit `Parameters` from the inpars/opt files and the spectrum, including the initial guesses for features.
  - `CAFE_prof_generator`: loads tables and builds the unscaled continuum profiles (`cont_profs`).
  - `CAFE_cube_generator`: parameter cubes, maps and component cubes.
  - `parobj2parcube` / `parcube2parobj`: convert between a parameter object and a parameter cube.
- `cafe_lib.py`
  - Model and fit machinery: `trim_overlapping`, `mask_spec`, `chisquare` (the objective), `get_model_fluxes` (model evaluation, about 630 lines), `get_feat_pars`, `synphot`, and `check_fit_pars` (the accept-or-refit decision).
  - Plotting: `cafeplot` and others. `cafeplot`'s log flux axis runs from 0.1 × the spectrum's smallest positive flux to 2 × its largest flux (a spectrum with no positive flux stops it with a `ValueError`).
- `cafe_io.py`
  - `cafe_io` class:
    - paths (`init_paths`);
    - CRETA cube and FITS readers;
    - instrument resolving power (`read_inst`);
    - `.ini` read and write;
    - PAH and line tables;
    - ASDF output (`save_asdf`). With `file_name=None` it reads `self.cafe_dir`, undefined there, and stops (G13).
- `component_model.py`: feature profiles. Drude for PAHs, Gauss for lines, and integrated Drude fluxes.
  - `gauss_prof` samples a unit Gaussian at −5 … +4.8σ and interpolates it with `np.interp`, which holds the end values beyond: every line adds 3.7×10⁻⁶ of its peak at all shorter wavelengths and 9.9×10⁻⁶ at all longer ones. The fit's line model (`fLIN`), the Gaussian opacities and `init_feats`' peak estimates use it.
    - Summed over many lines this matters at the 0.1% level: in a NIRSpec + MIRI fit with 126 line components (peaks summing to 18.6 Jy), the constant is 0.14% of the flux in G140H (median; up to 0.30%), 0.08% in G235H, 0.05% in G395H and ≤ 0.04% in MIRI, below the 1% error floor (`HISTORY.md`, M5 findings).
- `dustgrainfunc.py`: dust-grain emissivities.
  - `grain_totemissivity` interpolates log j linearly in log T between the two grid temperatures that bracket T, or between the first two or the last two outside the grid. With `FASTTEMP` (False in the shipped opt files) it takes the nearest grid temperature instead.
  - `grainSizeDF` removes the grains hotter than their sublimation temperature: silicates above 1400 K (`tSubSil`), carbonaceous grains above 1750 K (`sSubCar`).
    - At T_bb = 1750 K, the grid's top, every carbon grain is above 1750 K, so HOT has no emission there. Between the 1521.3 K grid point and 1750 K, the log-j interpolation flattens HOT toward a flat F_ν: the grain model does not set those shapes.
  - `grainEQTemp` finds each grain's T_eq by inverting a table built on the T_bb values it is given (`interp1d` in log, extrapolating beyond the ends), so what `grainSizeDF` keeps at one T_bb depends on the other T_bb values of the same call. The fit always passes the same fixed grid.
- `sourceSED.py`: heating-source SEDs (ISRF, AGN, starburst from SB99), the Planck function and the opacity loader.
- `get_fit_sequence.py`: decides the order in which spaxels are fitted, and which already-fitted neighbour initialises each one.
- `mathfunc.py`: small helpers that duplicate `spline` and `intTab` in cafe_lib.

### CAFE/ (inputs, tables and outputs)
- `inp_parfiles/*.ini`: model definition per setup ("inpars").
- `opt_parfiles/*.cafe`: fit and run options ("inopts").
- `tables/`: grain optical constants, opacities (`opacity/`), line lists, PAH templates, SB99 SEDs and instrument resolving power (`resolving_power/`).
- `output/`: example output for NGC7469.

### CRETA/
- `creta.py`: the `creta` class, with `singleExtraction` and `gridExtraction`.
- `cube_handler.py`: one sub-band cube. It multiplies `delta_factor_list` by `len(self.rs)` and discards the result; nothing reads `delta_factor_list`.
- `cube_preproc.py`: aperture photometry, centring and stitching.
- `userAPI.py`: file handling and FITS-cube writers.
- `param_files/`, `PSF_centroids/`, `PSF_infaps/`.

### Other folders
- `notebooks/CAFE_tutorial_NGC7469_1D.ipynb`: tutorial. It downloads its input spectrum.
- `script/`: example scripts.
- `docs/`: Sphinx docs (readthedocs).

## Configuration
Each fit reads two files, both with `cafe_io.read_inifile`.

**inpars (`.ini`)** has these sections:
- `[METADATA]`
- `[COMPONENT SOURCE SEDs]`
- `[MODULES & TABLES]`, which includes `RESOLUTIONS` (instrument resolving-power tables)
  - `read_inst` looks for each name in `RESOLUTIONS` as a substring of the file names in `tables/resolving_power/`, regardless of case (e.g. `g395h` or `JWST_NIRSpec_G395H` for `R_JWST_NIRSpec_G395H.txt`).
  - The line tables, in `tables/`, are named by `atomic_input`, `molecular_input` and `hrecomb_input`. A row with `MASK = 1` is skipped; `DOUBLE = 1` adds a broad component. `EP` is the energy needed to create the ion, in eV (the ionisation energy of the stage below); no code reads it.
    - `inpars_jwst_nirspec-miri_AGN.ini`, `_SB.ini` and `_SB_and_AGN.ini` name the tables of prominent lines:
      - `lines.H_recombination_prominent.txt`, in all three: Pa α–δ, Br α–δ, Pf α–γ and Hu α (12 lines), with broad components on Pa α–γ and Br α–γ.
      - `lines.molecular_prominent.txt`, in all three: H₂ 0-0 S(0)–S(7), 1-0 S(0)–S(3), Q(1), Q(3) and O(3), and 2-1 S(1) (16 lines), none broad.
      - `lines.atomic_prominent_SB.txt`, in `_SB.ini`: [S III] 0.9071 and 0.9533, He I 1.0833 and 2.0587, [Fe II] 1.2570, 1.6440, 5.340 and 25.99, [Ar II] 6.985, [Ar III] 8.991, [S IV] 10.51, [Ne II] 12.81, [Cl II] 14.37, [Ne III] 15.56 and [S III] 18.71 µm (15 lines), with a broad component on He I 1.0833.
      - `lines.atomic_prominent_AGN.txt`, in `_AGN.ini` and `_SB_and_AGN.ini`: the same 15 plus O I 1.1290, He II 1.0126, [S VIII] 0.9916, [S IX] 1.2523, [Si X] 1.4305, [Si VI] 1.963, [Si VII] 2.483, [Mg VIII] 3.028, [Si IX] 3.936, [Mg IV] 4.487, [Ar VI] 4.530, [Mg VII] 5.503, [Mg V] 5.610, [Ne VI] 7.652, [Fe VII] 7.815, [Ne V] 14.32 and 24.32, and [O IV] 25.89 µm (33 lines), with broad components on He I 1.0833, [Ne VI], both [Ne V] lines and [O IV].
      - These tables hold no line bluer than [S III] 0.9071 µm. NIRSpec IFU G140H data start at 0.95 µm (F070LP) or 0.97 µm (F100LP), so from z ≈ 0.05 on they reach lines bluer than that, which are not fitted. The rest-optical lines (Hα, [N II], [S II], [O I]) enter from z ≈ 0.41 ([S II], F070LP) to z ≈ 0.54 ([O I], F100LP).
    - The MIRI-only files name `lines.*_AGN.txt` (`inpars_jwst_miri_AGN.ini`) and `lines.*_SB.txt` (`inpars_jwst_miri_SB.ini` and `inpars_jwst_miri_IIZw096.ini`). No shipped file names `lines.*_SB_and_AGN.txt` or `lines.*_SB_narrow_only.txt`.
- `[PAH & LINE OPTIONS]`
  - `EPSGamma_LIN_B` caps a broad component's FWHM, in km/s; where 1.05 × the instrumental FWHM is larger, that is the cap. Its minimum is 2 × the narrow component's starting FWHM, the instrumental one; the narrow component's is the instrumental FWHM / 1.05. It is 5000 km/s in the AGN and SB_and_AGN files (`inpars_jwst_miri_AGN.ini`, `inpars_jwst_nirspec-miri_AGN.ini`, `inpars_jwst_nirspec-miri_SB_and_AGN.ini` and their `+phot` files) and 2000 km/s in the others.
- `[CONTINUA INITIAL VALUES AND OPTIONS]`. Each line is `value, vary[, min, max[, expr]]`.
  - `make_parobj` sets each dust temperature's lower limit (CIR, CLD, COO, WRM and HOT) to at least the cosmic microwave background's temperature at the galaxy's redshift, 2.7255 (1 + z) K, and an infinite upper limit to `HOT_TMP`'s; the inpars file's other limits are kept, and a starting value outside the new limits is moved to the nearest one, since a free value outside them would stop the fit. At low z that limit is below the emissivity grid's lowest temperature, 3 K, where the emissivity is extrapolated from the two lowest grid temperatures.
  - `make_parobj` fixes a component (CIR, CLD, COO, WRM, HOT, STR, STB or DSK) whose reference wavelength (`[REFERENCE WAVELENGTHS]`) is shorter than the data's shortest rest-frame wavelength divided by 2.5, or longer than their longest times 2.5: its `_FLX` at 0, and its other parameters at their values. The range includes the fitted photometry (`CAFE_param_generator`'s `phot_wave`), and in a cube it is each spaxel's own channels.
    - With `Onion = True`, `HOT_TAU` is fixed only when HOT, WRM and COO all are; `HOT_WRM` is fixed at 1 when HOT is, or when WRM and COO both are, and `WRM_COO` at 1 when WRM or COO is. So each of the three that remains has one free optical-depth parameter, with its full range.
    - A message names each component fixed, once per spectrum, when that changes its parameters (none for CIR, which the shipped files fix at 0).
    - With the default reference wavelengths, a MIRI spectrum leaves out CIR and STR, and CLD when it ends below 28 µm rest, all three fixed at 0 in the shipped MIRI files anyway; a spectrum that starts above 5 µm rest also leaves out STB, and above 8.75 µm HOT.
  - The dust temperatures' ranges do not keep the components in order. In every shipped inpars file, `COO_TMP` and `WRM_TMP` run from 2.7255 (1 + z) K to 1521.3 K, so COO and WRM can swap temperatures and WRM can end hotter than HOT. `HOT_TMP` runs from 200 K to 1521.3 K, except in `inpars_jwst_miri_IIZw096.ini`, where it runs from 100 K. After the fit, `check_dust_order` warns when COO ends warmer than WRM, WRM warmer than HOT, or COO warmer than HOT while WRM has no flux, and relabels COO and WRM when they are interchangeable (1D flow); nothing corrects a component ending hotter than HOT.
    - `HOT_TMP` is the heating temperature (T_bb), not the grains' temperature; `grainSizeDF` removes the grains above their sublimation temperatures. Its upper limit in every shipped file, 1521.3 K, is the emissivity grid's last point below its top (1750 K): between the two, HOT is interpolated toward the top, where no carbon grain survives.
  - In the shipped inpars files, every free optical depth of COO, WRM, HOT and STB starts at 0.1. Where DSK is free, `DSK_TAU` is free from 0.1 with an upper bound of 0.5. The upper limit of `COO_TAU`, `WRM_TAU`, `HOT_TAU`, `STR_TAU`, `STB_TAU` and `PAH_TAU` is 20; lmfit keeps a tied optical depth within its limits too.
  - The additional absorption features:
    - In `inpars_jwst_nirspec-miri_AGN.ini`, `_SB.ini` and `_SB_and_AGN.ini`, `ICE3_TAU`, `ICE6_TAU`, `CO2_TAU`, `HAC_TAU` and `CORV_TAU` are free from 0.1, between 0 and 5, and `CRYSI_233_TAU` is fixed at 0.
    - In the MIRI-only files, all six are fixed at 0.
    - `make_parobj` fixes `ICE3_TAU`, `ICE6_TAU`, `HAC_TAU`, `CORV_TAU` or `CO2_TAU` at 0 when that feature's opacity stays below 1% of its peak at every channel of the spectrum (in a cube, of the spaxel), with a message when this changes the parameter.
    - Every row of the Gaussian opacity table, `gauss_opacity.ecsv`, `CO2ice` included, is masked.
- **The `+phot` files,** `inpars_jwst_nirspec-miri_AGN+phot.ini`, `_SB+phot.ini` and `_SB_and_AGN+phot.ini`, are for NIRSpec + MIRI fits with photometry beyond the spectrum. Each is its NIRSpec + MIRI file with four lines changed: `CLD_FLX = 5., True, 0., 20.`, `CLD_TMP = 10., True, 5., 25.`, `STR_FLX` free from the file's `STB_FLX` start (0.2 in `_AGN`, 0.5 in the others) between 0 and 2, and `STR_TAU = 0.1, True, 0., 'np.inf'`. What this document says of a NIRSpec + MIRI file holds for its `+phot` file, apart from those four lines.

**inopts (`.cafe`)** has these sections:
- `[PATHS]`
- `[FIT OPTIONS]`: `FTOL`, `SPEC_UNC_FLOOR`, `FIT_CHK`, `MAX_LOOPS`, …
  - `SPEC_UNC_FLOOR` is the spectral error floor, as a fraction of the observed flux: 0.01 in the three shipped opt files, and 0.01 for opt files without it; 0 for none.
- `[SWITCHES]`
- `[OUTPUT FILE OPTIONS]`
- `[PLOT OPTIONS]`
- `[MODEL OPTIONS]`, e.g. `FITPHOT`
- `[REFERENCE WAVELENGTHS]`

## Parameter naming
- **Continuum:** `<COMP>_<QTY>`.
  - `COMP` is one of:
    - dust: `CIR`, `CLD`, `COO`, `WRM`, `HOT`;
    - stars: `STR`;
    - starburst: `STB`;
    - AGN disk: `DSK`;
    - PAH continuum scaling: `PAH`.
  - `QTY` is `FLX`, `TMP`, `TAU`, `MIX` or `COV`.
  - There are a few others, e.g. `STB_100`, `STB_010`, `HOT_WRM`, `WRM_COO`. See `make_cont_pars`.
  - `_FLX` is a **ratio to the observed flux at the component's reference wavelength** (`flux0`: the median |flux| of the 20 channels around it, or of the first or last 20 where it lies near or beyond an edge of the data), not an absolute flux.
    - For a component whose reference wavelength lies outside the data (e.g. HOT, STR, STB, CLD and CIR for a MIRI spectrum), `flux0` is the flux at the data's edge, not at the reference wavelength.
    - Where the 20 channels' S/N is ≪ 1, `flux0` measures the noise (about 0.67σ). It sets each `_FLX`'s starting flux and upper limit (`_FLX` × `flux0`; the limit is 2 in the shipped inpars, 20 for `CLD_FLX` in the `+phot` files), not the model.
  - `PAH_FLX` only switches the PAH continuum component on (> 0) or off: the model uses `fPAH = jPAH`, without the `PAH_FLX` scaling. The shipped inpars files fix it at 1.
- **Absorption:** `ICE3_TAU`, `ICE6_TAU`, `CO2_TAU`, `HAC_TAU`, `CORV_TAU`, `CRYSI_233_TAU`.
- **Features:**
  - lines: `g_<name><comp>_{Wave,Gamma,Peak}`;
  - PAHs: `d<name>…`;
  - opacity features: `o_<name>…`.
  - `_Peak` is in Jy for lines and PAHs, and an optical depth (unitless) for opacity features.
  - The feature lists in cafe.py name the width `'width'`; the parameter suffix is `_Gamma`.
- **`VGRAD`:** a global velocity shift in km/s, applied to the feature wavelengths.

## 1D flow (`specmod`)
1. **`read_spec(file, z, …)`**
   - Reads `.txt`/`.dat`, a CRETA `.csv`, or a CRETA `.fits` (`extract='Flux_st'` is the stitched spectrum).
   - Trims overlapping band edges (`trim_overlapping`).
   - Moves to the rest frame: `wave/(1+z)`, `flux/(1+z)`, `flux_unc/(1+z)`.
   - Options: `flux_scale` multiplies the fluxes and uncertainties; `ignore_DQ=True` sets all DQ masks to 0.
   - Side effect: when the input is not a CRETA cube, writes `./dummy.fits` into the current directory.
2. **`read_phot(file_name, file_dir)`**: optional, after `read_spec` (it uses z). Sorts the points by wavelength. `CAFE_prof_generator` relies on that order: when the first point lies below the model grid, it extends the grid down to one width below that point, and likewise above the last point.
   - The file has five columns: label, wavelength [µm], flux density [Jy], uncertainty [Jy], width [µm]. A file with a single point is read as one row.
   - The label identifies the filter: instrument and filter in one string without spaces, e.g. `HST_WFC3IR_F160W` or `ALMA_B7`.
   - Photometry is HST and ALMA, without filter curves.
     - HST points are given at the filter's pivot wavelength (`PHOTPLAM`).
     - ALMA points are given at the continuum image's reference frequency (CASA `reffreq`, `CRVAL3` in the FITS image), as c/ν in µm.
     - A point's width is the wavelength range it samples: the filter's effective width for HST; for ALMA, the summed bandwidth of the spectral windows that make the continuum image, as a wavelength range at the point.
     - CAFE adds no calibration floor to photometric uncertainties; they should already include it.
   - NIRSpec + MIRI fits with photometry beyond the spectrum use the `+phot` inpars files (see "Configuration"), with `photometry_opt.cafe`.
   - The model at a point (`synphot`, through `get_model_fluxes`) depends on `DoFilter` in the opt file's `[MODEL OPTIONS]`:
     - `DoFilter = True` (`photometry_opt.cafe`): the model averaged over a top-hat of the point's width centred on its wavelength, sampled at 100 points evenly spaced in λ and interpolated in log λ on the model grid. The average is photon-weighted in F_λ, ∫ λ F_λ dλ / ∫ λ dλ, and converted back to F_ν at the top-hat's photon-weighted mean wavelength, ∫ λ² dλ / ∫ λ dλ = λ + w²/(12λ).
       - A first or last point that lies inside the grid gets no extension, so the part of its top-hat beyond the grid takes the grid's edge value (`np.interp`), e.g. a near-IR filter wider than the gap to the spectrum's start, with no point below it.
     - `DoFilter = False` (`default_opt.cafe`): the model at the point's wavelength.
   - It raises a `ValueError` naming the points for any of three cases, and the object keeps its previous photometry:
     - a repeated label;
     - a width of 0 or less;
     - a point beyond 1000 µm rest (with its observed and rest wavelength), where CAFE's source SEDs and grain tables end.
3. **`fit_spec(inparfile, optfile)`**
   1. `mask_spec` produces `spec_dict` with `wave`, `flux`, `flux_unc` and `weight`.
      - It drops the channels flagged in the DQ mask, NaN channels and channels more than 1000 × the MAD-based σ above the median. It keeps channels with flux < 0.
   2. `CAFE_param_generator.make_parobj(get_all=True)` sets the parcube layout. `make_parobj()` then builds the parameters actually fitted.
      - Each line's instrumental FWHM comes from the resolving-power tables listed in `RESOLUTIONS`. With band names (CRETA spectra; the `bandname` keyword of `CAFE_param_generator`), a line takes the table of the band of its nearest channel, and a band in the data without its table raises a `ValueError`. Without band names, and on `'UNKNOWN'` bands, a line takes the first table whose range holds it. Narrow lines keep that width in the fit (`FitGamma_LIN_N = False` in the shipped inpars).
      - Its `init_feats` keeps a line when its estimated peak is at least 2 times the line's noise (`force_all_lines` keeps every line); a line left out gets no broad component either. A broad component that starts fresh starts 300 km/s to the blue of the narrow one, with 3 times its width and a quarter of its peak. The estimate is the least-squares amplitude of the line's Gaussian profile (the instrument's FWHM) over the channels within 1 FWHM of λ₀, above a continuum: the mean of the medians of its continuum windows. On each side, the window holds the nearest 5 channels beyond 2 FWHM and ends before the first channel within 2 FWHM of another candidate line, so it never passes a neighbour; a side with fewer than 2 such channels is not used. It runs three passes, each on the data minus the lines estimated so far, and the starting peaks are twice the estimate.
        - The line's noise is the pooled standard deviation of the flux in those continuum windows: each side's mean is removed, and the summed squares are divided by the number of channels minus the number of sides used (2, or 1), on the data before the line estimates are subtracted.
        - A line with no channel within 1 FWHM of λ₀ (e.g. in a detector gap), or with no usable side (e.g. between two candidate lines a few FWHM away), has its estimate at 0 and no noise (NaN): it is left out and not measured.
        - So the selection depends on the noise in each line's core.
        - The continuum windows start 2 instrumental FWHM from λ₀, so a line broader than the instrument has its own wings in them, and its selection rests on its narrow core.
      - Its PAHs are the PAH table's features within the spectrum's range that have a channel within their FWHM (λ₀ ± FWHM/2), so a PAH in a gap between bands is left out (with `RESOLUTIONS = PHOTOMETRY`, the range alone). Their starting peaks are the table's, scaled to a reference PAH, measured on the data minus the lines: the PAH closest to the first of 6.22, 11.33, 7.6, 3.3 and 17.0 µm within the spectrum's range, among the PAHs in that range, skipping one that was left out. A spectrum with none of them, e.g. one with ch4 alone, gets no PAH, as with `FITPAHS = False`: no PAH is fitted or adds flux, and in a cube that spaxel's PAH values stay unfitted (NaN). With `get_all=True` (the parameter cube's layout, the only use of `init_feats` with it), no reference PAH is measured, and every line and PAH kept starts with a peak of 1. Only the names are used; a starting peak of 0 would give a peak's limits of 0 to 0 with `EPSPEAK_LIN` or `EPSPEAK_PAH` above 0, which lmfit refuses.
   3. `CAFE_prof_generator.make_cont_profs()` builds `cont_profs`, which holds:
      - `waveMod`, `wave0` and `flux0`;
        - `waveMod`, the model grid, is the spectrum's channels, extended down to 1.5 µm when the spectrum starts at or above 1.5 µm and up to 30 µm when it ends at or below 30 µm, at a quarter of the spectrum's mean sampling, and to the photometry. Inside a gap, only the components' reference wavelengths are added: each one more than 0.1% from every wavelength of the grid, since its component is normalised there.
        - `get_model_fluxes` normalises the total grain opacities (carbonaceous plus silicate) by their peaks within 8.5–11 µm, which `load_grain_opacity` computes on a grid of its own (`waveMod`'s ends and 251 points over 8.5–11 µm), so they don't depend on the spectrum's channels.
      - grain emissivities and opacities;
      - source SEDs;
      - filters.
   4. `cafe_grinder` runs `lm.Minimizer(chisquare, method='least_squares', ftol=FTOL, max_nfev=200*(npar+1))`.
      - **Normalisation:** before the fit, it divides the spectrum and the photometry (fluxes and uncertainties) by the spectrum's median |flux| n. It also divides the line and PAH `_Peak` (value, min, max) and `cont_profs['flux0']` by n (`scale_peaks`). After the fit, it multiplies the peaks (with their stderr) and `flux0` back by n. Everything outside `cafe_grinder` is physical.
        - So the fit's inputs do not depend on the source's flux level. Its fitted values still can: rounding-level input differences move the end point (`HISTORY.md`, M3 findings, 2026-11-15).
        - Outside the fit, two things still depend on it: with `force_all_lines`, `init_feats`' absolute 10⁻¹⁰ Jy floor on the estimates (lines at or below it take the smallest estimate above it), and a spectrum whose median |flux| is 0, which divides by 0.
        - `check_fit_pars`'s absolute 1e-5 tolerance at lower bounds acts on the normalised peaks, i.e. relative to n.
      - **Spectral error floor:** `chisquare` gets the uncertainties sqrt(unc² + (f·F)²), with F the observed flux and f = `SPEC_UNC_FLOOR`. `check_fit_pars` and the products keep the quoted uncertainties.
        - The parameters' uncertainties come from the fit (lmfit's `scale_covar=True`), so they reflect the floored χ²: the parcube's `STDERR` and `check_fit_pars`' relative-error tests (`REL_ERR_*`). Only its 0.5σ peak test uses the quoted spectral errors.
      - **Photometric weights:** each photometric point's χ² term is multiplied by R₀·Δλ/λ, computed once per fit.
      - **Model cache:** `cafe_grinder` keeps a cache for one fit (all its attempts), passed through `chisquare` to `get_model_fluxes`. Each dust component's emissivity (`dust_emissivity`) is reused while the component's temperature is the same to the bit, so the fit is bit-identical to one that computes it every time. Callers without the cache (the products, `comps=True`) compute every part.
        - R₀ comes from the spectral sampling: the mean wavelength times half the number of channels, over the wavelength range (2 channels per resolution element): one value for the whole spectrum, whatever the local sampling.
        - Δλ is the point's width, so a point weighs as many spectral elements as fit in the range it samples, whatever its neighbours.
      - `check_fit_pars` then accepts the fit or asks for a refit.
        - It also fixes every free parameter that no longer affects the model, since lmfit returns no error bars while such a parameter is free. These are all other parameters of a component whose `_FLX` is 0, and the `MIX` and `COV` of a component whose `_TAU` is 0 when every absorption feature is 0 too. A parameter that another component's expression uses stays free (e.g. `WRM_TAU` in an inpars file with `PAH_TAU = WRM_TAU`). The onion ratios `HOT_WRM` and `WRM_COO` have their own check before it.
          - A parameter that another component's expression uses stays free even when the component using it is off (`WRM_TAU` with `WRM_FLX` and `PAH_FLX` both 0), where it has no effect.
          - It acts only after a fit: a `_FLX` or `_TAU` fixed at 0 in the inpars, with that component's other parameters free, leaves the first fit without error bars, and one refit follows.
          - With `Onion = True` (`Onion = False` in the shipped opt files), the optical depths are anchored at `HOT_TAU`, which is free and starts at 1 (a child keeps its parent's value): `WRM_TAU = HOT_TAU / HOT_WRM` and `COO_TAU = WRM_TAU / WRM_COO`. Both ratios start at 5, and a ratio that ends at its lower bound of 1 is fixed there, as any parameter at a bound, with a warning that the fit ended with the optical depths at the edge of the nested order.
        - Its 0.5σ test also reaches opacity-feature peaks, which are optical depths: it compares them with the normalised flux error and sets those below half of it to 0, a threshold without meaning there.
      - On a refit, the scaling parameters (`Peak`, `FLX`, `TMP`, `TAU`, `RAT`) are perturbed by 1% and the fit is repeated, up to `MAX_LOOPS` times. Every refit starts from where the previous attempt ended; after an attempt that stopped at the evaluation limit (`max_nfev`), that is the point the fitter last requested, usually a finite-difference point next to its position. The retries end when an attempt that continues one stopped at the limit stops there too and lowers χ² by less than 1%. If the point where an attempt stopped has a NaN model, the continued attempt stops with an error (in a cube, the spaxel is listed as failed).
      - After the accepted fit, `check_dust_order` prints a warning when the fit ends with COO warmer than WRM, WRM warmer than HOT, or, while WRM has no flux, COO warmer than HOT, both with flux. Each warning names the spaxel, or the spectrum's file when the spectrum comes from no spaxel, and the two temperatures, and says what was done. `cafe_grinder` gets the spaxel (y,x) as a value: `fit_spaxel` passes its own, and `fit_spec` the one `read_spec` read with `xy`, or None.
        - COO and WRM are relabelled when they are interchangeable: the same heating source, the same constraints in the inpars (`_FLX` free in both, and each of `TMP`, `TAU`, `MIX` and `COV` free in both or fixed at the same value), and no parameter expression involving either. A constraint set on one label would otherwise move to the other, and in a cube reach every spaxel started from this one. Their `TMP`, `TAU`, `MIX` and `COV` swap, with their stderr and vary flags, and each `_FLX` becomes the other component's flux at its own reference wavelength over `flux0` there, its stderr scaled with it; so the model and χ² are the same, with COO the colder component. Its warning gives the temperatures as the fit ended.
        - When they are not interchangeable, or a moved value would fall outside the bounds of the parameter it moves to (most likely an `_FLX` whose `flux0` comes from the data's edge, in a spectrum that doesn't reach the reference wavelength), the fit is left as it is, and the warning says why.
        - HOT is never relabelled, since it differs from COO and WRM in heating source or bounds; its warning says the fit is kept as it is. It comes after the COO and WRM relabelling, so it can concern a WRM that the relabelling made warmer.
        - The covariance and the correlations are not relabelled; nothing in CAFE reads them after the fit.
        - When no attempt is accepted, `cafe_grinder` keeps the attempt with the lowest χ² and says which; a converged attempt keeps the values `check_fit_pars` left it with, since the 1% perturbation acts on a copy.
        - lmfit runs with `nan_policy='propagate'`: the fitter rejects a trial step where the model is NaN in any channel, and a fit whose start or finite-difference derivative has a NaN model stops with an error. So does a channel with a NaN uncertainty, or a zero uncertainty where the flux is 0.
      - A line component that ends at its lower bound 0 tends to stay there; refits and restarts don't bring it back.
      - At S/N ≈ 1 per channel, the fitted continuum sits 2–4% below the data's mean (synthetic power law); the lines and PAHs, whose peaks are ≥ 0, may absorb the positive noise.
   5. `parobj2parcube` stores the results. `get_model_fluxes(comps=True)` gives the component spectra. `CompFluxes_0` includes `fFTS0`, the intrinsic PAHs plus lines.
      - Lines are dimmed by the PAH extinction: `fLIN = extPAH ×` the Gaussians. `extPAH` comes from the optical depth `PAH_TAU` × κ(λ) plus that of the absorption features (`tauFeats`: water ice, CO₂, HAC, CO ro-vibrational, crystalline silicates and the Gaussian opacities), split between screen and mixed by `PAH_MIX`, with the covering factor `PAH_COV`. In the shipped inpars files, `PAH_TAU` is a free parameter of its own (from 0.1, between 0 and 20), and `PAH_MIX = 0`: a screen.
        - The free line and PAH peaks absorb the extinction's level, so only its shape across wavelengths constrains `PAH_TAU`. A mixed geometry's shape tends to 1/κ at large τ, the same for every large τ, so `PAH_TAU` can run to very large values, undetermined; a screen's, e^(−τκ), keeps changing with τ.
        - So a line's intrinsic strength, the fitted Gaussian (`line_strength_int` in the line table), depends on the fit through that extinction: through `PAH_TAU`, plus the absorption features. Its observed strength, the intrinsic one times `extPAH` at the line (`line_strength_obs`), is what the data measure.
      - The absorption features dim every component with a `_TAU`, also when it is 0. So with `PAH_TAU = 0` they still dim the lines and the PAHs.
      - With the PAH component off (`PAH_FLX = 0`), `extPAH = 1` in both paths (`comps` True or False), so the lines are not dimmed.
   6. `save_products` writes the outputs.
4. **Outputs:** `<name>_parcube.fits`, the continuum cube, `_fitpars.ini`, `_cafefit.asdf`, `_fitfigure.png`, `_pahtable.ecsv` (only when a PAH was fitted) and `_linetable.ecsv`.
   - The continuum cube (`_contcube`) has 10 profile extensions: `fCON`, `fDSK`, `fHOT`, `fWRM` and `fCOO` (extinguished, from `CompFluxes`), and `fCON0` … `fCOO0` (intrinsic, from `CompFluxes_0`; `make_profcube`'s `'Comp_0'`). It is built on the fit's model grid, which includes the photometry when photometry is fitted. Its `WAVE` table is float32, so wavelengths closer than float32 can separate (e.g. in the sub-band overlaps) come out equal; the fit's grid is float64.
   - `_cafefit.asdf` stores each parameter's stderr as `fitParsErr`, next to `fitPars`.
   - The fit figure's y-range includes the photometry.
     - Its residual panel uses the combined spectral and photometric arrays: it joins the photometric residuals to the spectral ones with a line, and its ±4σ range includes them.
   - `_linetable.ecsv` has a row for every candidate line's component, sorted by `line_lam_rest`, the line's rest wavelength in the line list, which every row gives, also for the lines left out. `line_lam` is the fitted centroid, blank for the lines left out.
     - A line's narrow and broad rows share its rest wavelength, so their order follows Python's string hashing (`list(set(...))` in `line_table`) and can change from run to run.
     - `line_table` called without `candidate_lines` gives no `line_lam_rest` and sorts by `line_lam`, with the rows of lines not fitted last, in that hashing order.
     - `line_strength_obs_uplim` and `line_strength_int_uplim` [W/m²] are 1σ upper limits; multiply them for other levels (e.g. by 3 for 3σ). Each is on the narrow row of a line with no flux: one that `init_feats` left out, or whose components' peaks all end at 0. The observed limit is the strength of a line at the instrumental width (λ₀ / R) whose peak equals the line's noise in `init_feats`; the intrinsic one is the observed limit divided by `extPAH` at λ₀.
     - They are blank for lines with flux, on broad rows, and for lines not measured (no channel within 1 FWHM, or no usable continuum window).
     - Only `fit_spec` writes the line table, so cube fits apply `init_feats`' threshold in every spaxel but give no limits.

## Cube flow (`cubemod`)
1. **`read_cube`**
   - Reads a CRETA cube (`cafe_io.read_cretacube`). Wavelengths must be in µm.
   - Trims overlaps and moves to the rest frame, as in 1D.
2. **`fit_cube(inparfile, optfile, output_path, init_parcube, force_all_lines, pattern, ncores)`**
   1. **Brightness image** = `nansum(fluxes)`, the flux summed over all channels: the fitting order is by brightness (#6).
      - `get_fit_sequence` masks every spaxel whose summed flux is ≤ 0: those without data, and those whose flux sums to a negative value, which are not fitted; `fit_cube` lists these at the end, with their summed flux.
   2. **`get_fit_sequence(image, sorting_seq=pattern)`** returns:
      - `ind_seq`: the order in which spaxels are fitted, as (y, x);
      - `ref_ind_seq`: for each spaxel, the already-fitted neighbour (within 1.5 px, the brightest) that initialises it. A spaxel with no fitted neighbour is its own: a starting spaxel.
      - The modes are `'brightness'` (by brightness) and three patterns from the brightest spaxel, which cover every spaxel of the grid and then pass their order to `'brightness'` to drop the masked spaxels and choose the initialising neighbours; any other mode raises an error. Directions are in grid terms, with the grid displayed with x to the right and y up:
        - `'squared_spiral'`: a square spiral as if the grid had no edges, legs of 1, 1, 2, 2, … spaxels towards +y, +x, −y and −x (clockwise), skipping positions outside the grid;
        - `'distance'`: by exact distance from the start, then by angle (from +y, clockwise);
        - `'round_spiral'`: by annulus (distance rounded to the nearest whole spaxel), outwards, then by angle.
   3. The parcube is created with a plane for every parameter that any spaxel can fit (`CAFE_cube_generator.make_parcube`): those of `make_parobj(get_all=True)` on a placeholder spectrum over every channel where some spaxel has data, with a flux and uncertainty of 1, since the planes depend only on the wavelengths covered. So it holds every continuum parameter and every line, PAH and opacity feature that the inpars select within the cube's range (a PAH with no channel within its FWHM in any spaxel is left out, as no spaxel can fit it). Each spaxel stores only the parameters it fitted; its other planes stay NaN.
   4. **The spaxels are fitted by `fit_spaxel`**, and `parobj2parcube` stores each result in the parcube. The argument `ncores` sets how many processes fit spaxels at the same time; by default, half of the computer's cores (`os.cpu_count() // 2`, at least 1).
      - The levels: level 1 holds the starting spaxels (their own parents); each later level, the spaxels whose parent is in the level before. A spaxel is fitted after its parent, and a spaxel whose parent failed after its neighbours in earlier levels.
      - **`ncores = 1`**: one after another, level by level, each level in the fitting order, in the calling process, without a process pool. BLAS uses the threads the environment gives it.
      - **`ncores > 1`**: with a pool of `ncores` processes (`concurrent.futures.ProcessPoolExecutor`). Each spaxel is submitted, in fitting order, as soon as its parent has been fitted.
        - The levels come from `get_fit_sequence`'s order and parents alone, so every pattern works, with any number of starting spaxels.
        - The processes are spawned on every platform, when the pool first needs them, as new interpreters that import CAFE but never the user's script or notebook: `__main__` is replaced by an empty module while the spaxels are fitted, so a script needs no `if __name__ == '__main__':` guard.
        - Each process gets once, through the pool's initializer (`prepare_pool_process`), a new cube object with only the data a spaxel's fit uses (wavelengths, fluxes, errors, masks, band names, `z`, inpars, options and the file name) and an in-memory copy of `init_parcube`, since nothing sent to a spawned process may hold an open file. The initializer also limits the process to one BLAS thread with `threadpoolctl`, as the processes share the cores, and makes its standard output line-buffered, so that each message reaches the notebook or the log as it is printed. Each task gets the parcube as it is when the spaxel is submitted, with its parent's values final, and returns the fitted parameters, which are written into the parcube as each fit ends.
        - If a process ends during the fit, for example when memory runs out, the pool breaks and the fit stops with `BrokenProcessPool`. Whenever the fit stops before its end (a lost process, an interrupt), the remaining processes are terminated at once, since the pool would otherwise first fit every spaxel already submitted.
        - Each process also ends on its own as soon as the calling process ends, even when that one is killed (for example a notebook's kernel that dies during a fit): a thread waits for it (`multiprocessing.parent_process().join()`).
        - Limitation: the processes start in the calling process's current folder with its `sys.path`, so a relative path to CAFE in `sys.path`, followed by a change of folder, keeps them from importing CAFE, and the fit stops with `BrokenProcessPool`.
        - A spaxel's fit depends only on its spectrum, its parent's values in the parcube and the parameters' tie expressions, which the parcube keeps once for the whole cube and which are the same for every spaxel (inpars ties, Onion, line doublets). So the fits are the same as with `ncores = 1` and one BLAS thread. With more BLAS threads, the plain loop's fits may differ at the rounding level, if the thread count changes the order of BLAS's sums.
      - **A spaxel whose fit fails** (any error in `fit_spaxel`) is left unfitted, as one without data (NaN in the parcube), and the others are fitted. The failed spaxels are listed at the end with their errors; if the first (brightest) one failed, no `_fitpars.ini` is written.
        - A spaxel whose parent failed is initialised from the brightest of its neighbours within 1.5 spaxels fitted in an earlier level or, if there is none, as a starting spaxel. With more than one process it waits until its neighbours in earlier levels have ended, so the choice is the same with any `ncores`.
      - For each spaxel, `fit_spaxel`:
        - gets its spectrum with `mask_spec`;
        - runs `make_parobj` with a new `CAFE_param_generator`;
        - runs `make_cont_profs` with a **new `CAFE_prof_generator`, re-reading the tables and rebuilding every continuum profile**;
        - if it is not a starting spaxel, takes its parent's values with `parcube2parobj`, and `make_parobj(parobj_update=…)` resets vary flags and limits around them; a starting spaxel starts from `init_parcube` when given, else from the inpars file with its lines and PAHs estimated from its own spectrum;
        - fits it with `cafe_grinder`, normalised by the spaxel's own median |flux|, with the error floor.
   5. Writes the parcube FITS and the `_fitpars.ini` of the first (brightest) spaxel.
3. **Maps and component cubes**, from the parameter cube, loaded with `read_parcube_file`. Their header is the parameter cube's without a third axis, whose planes are parameters and not channels.
   - **`make_parmap(parname, map_dir, inparfile, optfile, extinction_corrected, integrated_cont)`** writes `<parcube's name>_<parname>_map.fits`. Only a continuum component's `_FLX` needs the data cube, read before the parameter cube (read after it, the file takes the data cube's name).
     - `parname` is any parameter of the cube, or a line's or PAH's name followed by `_Flux`, `_Sigma` or `_FWHM`.
     - A flux is the observed one: the intrinsic flux times `extPAH` at the feature's central wavelength, as in the line and PAH tables. It needs the fit's inpars and opt files, with which `extPAH` is computed in each spaxel from its own parameters on a grid around the line (`pah_extinction`). With `extinction_corrected=True` the flux is the intrinsic one, needs neither file, and the file name gets `_corrected`. The header's `EXTCORR` says which.
     - A continuum component's `_FLX` (CIR, CLD, COO, WRM, HOT, STR, STB or DSK) gives its observed flux density at its reference wavelength, in Jy: `_FLX` times the spaxel's reference flux (`reference_fluxes`). It needs the opt file. The ratio itself is not mapped, since the reference flux is measured at other wavelengths where a spaxel has no data at the reference wavelength.
     - With `integrated_cont=True` it gives the component's flux integrated over frequency between 0.0091 and 1000 µm, in W/m², from its model in each spaxel on a grid over those wavelengths; the file name gets `_integrated`. It is the observed one or, with `extinction_corrected=True`, the one without the component's own extinction, and needs both files. `extinction_corrected=True` without `integrated_cont=True` on a continuum component's `_FLX`, and `integrated_cont=True` on any other parameter, stop with a message.
     - Limitation: when a free continuum component's reference wavelength lies beyond the end of the model's wavelength list, CAFE reads the component at the list's last point (the interpolation does not extrapolate), so its `_FLX` and its maps do not describe it at its reference wavelength; the fit is unaffected. In JWST spectra the reference-wavelength rule fixes CLD and CIR; it happens for CLD (70 µm) with spectra that end between 28 and 70 µm and no photometry beyond, and for CIR (450 µm) with photometry that ends between 180 and 450 µm.
     - `<complex>_Flux`, with a complex's name in the PAH table (`cafe_io.mainpah_dict`, e.g. `PAH77_C_Flux`), is the sum of its PAHs' fluxes, NaN in a spaxel fitted with only part of them. Limitation: a PAH that no spaxel of the cube covers is not in the parameter cube, so the sum leaves it out everywhere, without a message.
     - The PAH table interpolates `extPAH` across a gap of the spectrum, so its observed flux of a PAH centred in a gap (e.g. 7.42 µm) can be tens of per cent off the map's.
     - The file also holds ERROR, the map's 1σ error in IMAGE's unit, and SNR = IMAGE/ERROR. The errors are the parameter cube's `STDERR`, lmfit's: 0 for a parameter fixed in the fit, NaN in a spaxel fitted without error bars, propagated for a parameter tied by an expression. `VARY` is not used, since `check_fit_pars` fixes parameters after the fit and keeps their errors.
       - A parameter: its stored error. A continuum component's flux density: its `_FLX` error times the reference flux. An integrated flux: NaN.
       - A line's or PAH's flux: the Peak's error times the flux per unit of Peak, and the flux times the relative errors of the width and the wavelength, in quadrature, without their correlations. `_Sigma` and `_FWHM`: from the width and the wavelength.
       - A PAH complex: its PAHs' errors in quadrature, ignoring NaN; NaN where its flux is NaN.
       - An error of 0, where every parameter behind the value was fixed, becomes NaN.
   - **`make_profcube(inparfile, optfile, prof_names)`** (a method of `CAFE_cube_generator`) makes the cube of a component (`'Comp'` observed, `'Comp_0'` intrinsic) or of one line or PAH (`'Feat'`, by its name in the parameter cube, which must be there). It needs the data cube, since each spaxel's reference fluxes come from its own spectrum. The profiles are built once, on every channel where a fitted spaxel has data.
     - Limitation: in a spaxel whose spectrum has gaps, a component's cube can differ from the fit's own component by a few per cent (up to about 4% in 12 refitted spaxels of the composite), because the fit shifts the opacities by VGRAD with an interpolation that smears them across the gap.
4. **Facts relevant to performance:**
   - Tables are read and profiles rebuilt for every spaxel. Only `flux0`, the observed flux around the reference wavelengths, really depends on the spaxel.
   - `make_profcube` calls `get_model_fluxes` once per profile and spaxel (10 profiles for the continuum cube).
   - The neighbour initialisation creates a dependency between spaxels: each spaxel waits for its parent, so the longest chain of parents sets the shortest time a cube's fit can take.
   - `least_squares` estimates the Jacobian numerically, so the cost is about (npar+1) evaluations of `get_model_fluxes` per iteration, times the number of refit loops.
     - In a Jacobian each evaluation moves one parameter, so most of them reuse the cached dust emissivities.
   - The end point moves with rounding-level input differences. The cube-fit baseline in HISTORY.md measures this spread for two runs, R1 and R2.

## CRETA extraction and stitching
Both extractions read their parameters from the parameter file (`single_params.txt`, `grid_params.txt` or the user's copy). `parameter_file=False` raises a `ValueError`. `singleExtraction`'s keyword arguments that the parameter file also sets (e.g. `lambda_cent`) are overridden by it. `cube_preproc.writeParamsFiles` writes `lambda_cent` into parameter files; nothing calls it. `userAPI.read_inipars` keeps every value as a string: it calls `ast.literal_eval` without importing `ast` and catches the `NameError`. Both extractions rely on this, since they split off each value's comment (`.split("#")`) themselves; with `ast` imported, a commented value such as `False  # …` would become a Python value and those calls would fail.
1. Each band (sub-band cube) is measured slice by slice with photutils `aperture_photometry`, given the cube's celestial (2-D) WCS.
   - The single extraction uses one aperture. Its DQ for each plane is the maximum DQ over the pixels the aperture covers (`getApertureDQList`); the grid extraction sums the DQ over each spaxel.
   - The single extraction's "contains all NaNs" warning tests one plane per band, not the whole band (G18).
   - The grid extraction uses a grid of square spaxels; it takes each grid point's pixel centre from the aperture's `positions`.
   - Aperture correction in the grid: the PSF cubes are matched to `cubes` and loaded in the same order as the data, and measured with the data's aperture, `r_ap`.
   - Aperture correction (`aperture_correction = True`) is untested end to end, since CRETA's PSF cubes are not available, and it stops at open bugs:
     - both extractions read `self.creta_path`, which is never set (G11);
     - the single extraction looks for the PSF centroids in `centroids/`, while the repo folder is `PSF_centroids/`;
     - the writers for missing PSF tables write relative to the current directory;
     - with `convolve`, the grid calls `fixConvolved` before the PSF cubes are loaded (G10).
   - **Point source** (`point_source = True`): the cone's radius is `user_r_ap` at `lambda_ap`, scaled with the PSF's FWHM where the cube's instrument has an FWHM law, r(λ) = r_ap × FWHM(λ) / FWHM(λ_ap), so it stays a fixed number of FWHM (`getRpixPointSource`).
     - The FWHM law is chosen from each cube's `INSTRUME`. MIRI MRS: FWHM = 0.033″ (λ/µm) + 0.106″ (Law et al. 2023, Eq. 1), with FWHM(λ_ap) from MIRI. A `lambda_ap` below 4.9 µm, where only NIRSpec has data, stops the extraction with a `ValueError`.
     - NIRSpec: no FWHM law, so the cone's radius is `user_r_ap` at every wavelength: a cylinder.
     - Extended sources keep the same radius at every wavelength.
   - **Centering** (single and grid extractions, `centering = True`): the cubes of each instrument (`INSTRUME`) are centered on their own data and extracted at that center (`instrumentCenters`, shared by both).
     - `lambdaBasedCentering` sums the 5 planes nearest the instrument's wavelength (`lambda_cent_miri`, `lambda_cent_nirspec` [µm]) in the first of its cubes that covers it, and runs `centroid_2dg` in an 11 × 11 pixel box at the user's position. The box is then re-placed on the last centroid until the centroid moves by < 0.1 pixel (`CENTER_CONVERGENCE_PIX`), at most 10 times (`MAX_BOX_REPLACEMENTS`; a warning if it has not converged).
     - When the box's sum is ≤ 0, NaN or inf, `userCentroid` returns the start position and only prints a message; the extraction goes on, and its metadata say `Centering: True`.
     - All bands of an instrument are extracted at that instrument's one position: CRETA assumes they agree on the sky.
     - `lambdaBasedCentering`'s `dxdy=True` branch uses an undefined name (`theCube`) and would stop with a `NameError`; nothing calls it with `dxdy=True`.
     - The recorded extraction position (`extraction_RA/DEC` in the metadata, "New [RA,dec]" in the csv, `CRVAL1/2` in `_cube.fits`) is MIRI's, or NIRSpec's when there are no MIRI cubes.
     - With both instruments, CRETA prints the NIRSpec − MIRI offset and writes it, with NIRSpec's position, into the metadata (`NIRSpec_RA/DEC`, `NIRSpec_MIRI_east/north/total` [arcsec]), the csv header and the `_cube.fits` header (`NRS_RA`, `NRS_DEC`, `NRSOFF_E`, `NRSOFF_N`, `NRSOFF`).
     - Without centering, `nirspec_offset = east, north` [arcsec] (default `0, 0`) moves the NIRSpec extraction position away from the user's. A non-zero value with centering on, and `lambda_cent` in the parameter file, stop with a `ValueError`.
     - The grid extraction lays each instrument's spaxels out in the first cube's pixel axes around that instrument's position (`createGridInArcSec`): each instrument's cubes are extracted on the same grid, centered on its own position. Its recorded positions (metadata `extraction_RA/DEC` and `grid_center_RA/DEC`, `_cube.fits` `CRVAL1/2`) are the MIRI grid's, or the NIRSpec grid's without MIRI cubes; the NIRSpec position and the offset are recorded as in the single extraction.
     - The grid's centering needs `user_center = True`. With `user_center = False` the grid is at the center of the longest-wavelength cube's field, without centering, and `nirspec_offset` moves the NIRSpec grid from there.
     - With `perband_cent` (a keyword of `gridExtraction`, not of the parameter file), each band is re-centered starting from its instrument's position and gets a grid laid out in its own pixel axes; the recorded grid is then that of the recorded instrument's last band.
     - `_cube.fits` gets a north-up WCS (`RA---TAN`, `DEC--TAN`, `PC1_1 = -1`, `PC2_2 = 1`, `CDELT` = the step), while the spaxels follow the first cube's pixel axes: with a rotated first cube the written WCS does not match the spaxels. The MAST cubes of the GOALS tests are north up.
     - The single extraction's `_cube.fits` has `CDELT1 = CDELT2 = 0`, a singular matrix, so astropy cannot build its WCS.
   - **Background** (single extraction, `background_sub = True`): each plane loses the sigma-clipped median of an annulus around the source; zeros and NaN don't count. The median goes into the output's `Background` column [MJy/sr].
     - Extended source: the annulus runs from `r_ann_in` to `r_ann_in + ann_width` [arcsec], the same at every wavelength.
     - Point source: a ring `ann_width` wide [arcsec] at every wavelength; `ann_width` must be > 0.
       - Its inner edge is `r_ann_in`, set at `lambda_ap` and scaled like the cone, so it is a fixed multiple, `r_ann_in / user_r_ap`, of the cone radius (in NIRSpec, `r_ann_in` at every wavelength).
       - In a plane where the ring would leave the largest circle around the source inside the cube's field (`getFieldRadii`: the pixels with data in the cube's median image), it moves inward just enough to fit.
       - It never moves inside the cone. A plane where the ring cannot fit outside the cone gets a NaN background, and so a NaN flux.
       - CRETA prints, per band, how many planes have the ring pulled in and how many have no room for it.
     - For a point source, a plane whose ring has fewer than `MIN_ANNULUS_PIXELS` (20, `cube_handler.py`) valid pixels also gets a NaN background and flux. CRETA prints how many planes per band.
2. **Stitching** works per aperture or grid point, over the bands in the order of `cubes` in the parameter file.
   - `calculateStitchRatios` gives, for each pair of adjacent bands, r = median(next band) / median(this band) over their overlap. It is 1.0 when they do not overlap or the overlap has no valid data.
   - `stitchSpectrum` multiplies band i by prod(r[i:]) / prod(r[ref:]), so every band lands on the flux level of the reference band `ref`, which sets the spectrum's absolute level. A gap is chained through with its ratio of 1.0.
     - So a band without data (in the grid, one whose field misses the spaxel) is chained through as if the bands on its two sides matched: they keep their levels relative to each other, and both move with the reference's side.
     - An aperture or spaxel without data in the reference band takes as its reference the first band in `cubes` that has data there, with a warning (`stitchReferenceIndex`).
   - `stitch_band` in the parameter file names the reference band as written in `cubes`, e.g. `ch1-short`. Default: the last entry of `cubes`. A name not in `cubes` stops the extraction with a `ValueError`.
   - The single extraction checks every ratio of every aperture, the grid extraction every ratio of every spaxel (`checkStitchRatios`). A ratio outside 0.5–2 stops the extraction with a `ValueError` that names the bands, the aperture or the spaxel (`spaxel (x, y)`, its indices in `_cube.fits`), the ratio and `stitch_check`; with `stitch_check = False` (default True) the same message is a warning. A ratio not measured is set to 1.0, and so is one where either band's median over the overlap is no more than 3 errors above 0 (median ≤ 3 × error, negative medians included); the 0.5–2 check skips it. Both give a warning. Each median's error is 2 × 1.2533 × std / √N, from the scatter of its N valid channels; the factor 2 (`STITCH_CHANNEL_CORRELATION_FACTOR`) is for the correlation of neighbouring channels in the resampled cubes.
     - One factor is an approximation: the factor the correlation gives grows with the number of channels averaged and differs between bands (`HISTORY.md`, the stitching S/N record).
     - The scatter counts real spectral structure (a slope, a line) as noise, so it overestimates the error of a band with strong features.
     - A band with one valid channel in the overlap has zero scatter, so its median counts as far from 0 whatever its value.
   - The single and grid extractions use the same code. The grid stitches every band, the last one included.
   - In the grid, NIRSpec's and MIRI's PSFs differ, so a spaxel's bands take different fractions of a compact source's light; the stitching matches their levels but not the light they sample, and its ratios carry that mismatch.
   - `Flux` and `Err` are unstitched. `Flux_st` and `Err_st` carry the stitching factors.
3. **Environment:** the results depend on the photutils version (see the brief, "Biases", 2026-11-15).
   - For rectangles (the grid's spaxels), photutils 1.10 replaces `method='exact'` with 32×32 subpixels, while 3.1.1 computes the exact overlap.
   - For the errors, 1.10 sums σ²·w, while 3.1.1 sums σ²·w² (w = the fraction of the pixel inside the aperture).
   - Which error sum is right depends on how correlated the cube's resampled pixels are.

## Conventions and invariants
- **Units are fixed:** fluxes in Jy, wavelengths in µm. The reading code labels the data so (`Spectrum(..., flux=...*u.Jy)`) without converting them. Nothing depends on "flux units": a result that changes with the flux scale depends on the source's flux level (brightness).
- Only `cafe_grinder` works on normalised data. Everything it receives, stores or returns is physical: the parcube (VALUE, STDERR, MIN, MAX), `cont_profs['flux0']` and the products.
- Wavelengths are in the rest frame after reading. The redshift is stored on the object.
- Parcube: FITS image HDUs (e.g. `VALUE`) with shape `(n_params, ny, nx)`. In the tutorial, `parcube['VALUE'].data[-1,0,0]` is `VGRAD`.
- Index order is mixed:
  - `ind_seq` and `ref_ind_seq` are (y, x);
  - several helpers take `(x, y)`; see comments such as "indexation is (x=1,y=0)".
  - Check carefully when touching the loop.
- `cafe_dir` points to the CAFE package folder, and tables are found through it and `[PATHS]`. The tutorial uses `site-packages`. To compare versions side by side, pass each checkout's `CAFE/` path.
- Dependencies in `setup.py`: the packages the code imports, asdf, astropy, lmfit, matplotlib, numpy (≥ 2.0), pandas, photutils (≥ 3.1.0), scikit-learn, scipy, specutils (≥ 2.0) and threadpoolctl. Through photutils 3.1.0, CAFE needs Python ≥ 3.12.
- The spectra are specutils `Spectrum` objects, which need specutils ≥ 2.0.
- CRETA's `.py` files have CRLF line endings; CAFE's have LF.
- GOALS master needs `scipy.integrate.simpson` and `trapezoid`. The fork and local versions still use `simps` and `np.trapz`.
