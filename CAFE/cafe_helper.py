import numpy as np
import copy
import lmfit as lm # https://dx.doi.org/10.5281/zenodo.11813
from astropy.io import fits
from astropy.table import Table
from specutils import Spectrum, SpectrumList
from astropy.nddata import StdDevUncertainty
import astropy.units as u

import CAFE
from CAFE.component_model import gauss_prof, drude_prof, pah_drude
from CAFE.dustgrainfunc import *
from CAFE.cafe_io import *
from CAFE.cafe_lib import *

cafeio = cafe_io()

#import ipdb

# The opacity tables, in tables/opacity/, of the absorption features whose optical depth is fixed at 0 where the data do not cover them
opacity_tables = {'ICE3': 'ice_opacity_idl_3um_upsampled.txt', 'ICE6': 'ice_opacity_idl_6um_upsampled.txt', 'HAC': 'hac_opacity_upsampled.txt',
                  'CORV': 'corv_opacity_upsampled.txt', 'CO2': 'CO2_opacity_4um.ecsv'}


class CAFE_param_generator:

    def __init__(self, spec, inparfile, optfile, cafe_path=None, bandname=None, phot_wave=None):

        # The data is read from a spectrum1D object
        self.wave = spec.spectral_axis.value
        self.flux = spec.flux.value
        self.flux_unc = spec.uncertainty.quantity.value
        self.z = spec.redshift.value
        self.bandname = bandname
        self.phot_wave = phot_wave # rest-frame wavelengths of the photometry fitted with the spectrum [um], or None
        
        # Read in and opt files into dictionaries
        self.inpars = cafeio.read_inifile(inparfile)
        self.inopts = cafeio.read_inifile(optfile)

        tablePath, _ = cafeio.init_paths(self.inopts, cafe_path=cafe_path)
        self.tablePath = tablePath
        

    def make_parobj(self, get_all=False, force_all=False, parobj_update=False, init_parobj=False):
        """
        Build the Parameters object for lmfit based on the input spectrum.
        This function combines the Parameter obj output from "make_cont_pars"
        and "make_feat_pars".

        Parameters
        ----------
            obswave:
                wavelength in the rest frame
        """
        inpars = self.inpars
        inopts = self.inopts

        # Make continuum parameter object from input file
        try:
            params = self.make_cont_pars(inpars['CONTINUA INITIAL VALUES AND OPTIONS'], parobj_update=parobj_update, init_parobj=init_parobj, Onion=inopts['SWITCHES']['ONION'])
        except:
            raise IOError('Input parameter file not found')
        # Note that if a parameter object (= parobj_update) is provided, the continuum parameters will still have the original limits as specified in the input file
        # However, the parameter .value's will be replaced by those in the parameter object
        # The dust temperatures' lower limits are at least the cosmic microwave background's temperature at the galaxy's redshift
        # [K], and their infinite upper limits become HOT_TMP's upper limit; a value outside the new limits is moved to the nearest
        cmb_temperature = 2.7255 * (1 + self.z)
        for parname in ('CIR_TMP', 'CLD_TMP', 'COO_TMP', 'WRM_TMP', 'HOT_TMP'):
            lower_limit = max(params[parname].min, cmb_temperature)
            upper_limit = params['HOT_TMP'].max if params[parname].max == np.inf else params[parname].max
            params[parname].set(min=lower_limit, max=upper_limit)
            params[parname].value = np.clip(params[parname].value, lower_limit, upper_limit)

        # A component whose reference wavelength is shorter than the data's shortest rest-frame wavelength divided by 2.5, or
        # longer than their longest times 2.5 (photometry included), has its flux fixed at 0 and its other parameters fixed,
        # since they no longer change the model. With Onion, WRM_TAU and COO_TAU are computed from HOT_TAU and the two ratios:
        # HOT_TAU is fixed only when HOT, WRM and COO all are, HOT_WRM stays free only while HOT and WRM or COO remain, and
        # WRM_COO only while WRM and COO remain. A ratio fixed here is set to 1, so that the optical depths it ties keep their
        # full range
        data_wave = self.wave if self.phot_wave is None else np.concatenate((self.wave, self.phot_wave))
        shortest_wave, longest_wave = data_wave.min(), data_wave.max()
        reference_waves = {comp_name: inopts['REFERENCE WAVELENGTHS']['WAVE_' + comp_name] for comp_name in ('CIR', 'CLD', 'COO', 'WRM', 'HOT', 'STR', 'STB', 'DSK')}
        outside_comps = [comp_name for comp_name, reference_wave in reference_waves.items() if reference_wave < shortest_wave / 2.5 or reference_wave > longest_wave * 2.5]
        onion_fixed = {}
        if inopts['SWITCHES']['ONION']:
            onion_fixed = {'HOT_TAU': {'HOT', 'WRM', 'COO'}.issubset(outside_comps),
                           'HOT_WRM': 'HOT' in outside_comps or {'WRM', 'COO'}.issubset(outside_comps),
                           'WRM_COO': 'WRM' in outside_comps or 'COO' in outside_comps}
        for comp_name in outside_comps:
            comp_parnames = [parname for parname in params if parname.startswith(comp_name + '_') and parname not in onion_fixed]
            # The message is printed once per spectrum, when its own parameters are made from the inpars file
            if not parobj_update and not get_all and (params[comp_name + '_FLX'].value != 0 or any(params[parname].vary for parname in comp_parnames)):
                print('The', comp_name, 'component is fixed, with its flux at 0: its reference wavelength,', reference_waves[comp_name],
                      'um, lies more than 2.5 times beyond the data\'s rest-frame range,', np.round(shortest_wave, 3), '-', np.round(longest_wave, 3), 'um')
            params[comp_name + '_FLX'].value = 0.
            for parname in comp_parnames: params[parname].vary = False
        for parname, is_fixed in onion_fixed.items():
            if is_fixed: params[parname].vary = False
            if is_fixed and parname in ('HOT_WRM', 'WRM_COO'): params[parname].value = 1.0
        # The tied values follow the ratios' new values, for the starting model
        if onion_fixed: params.update_constraints()

        # An absorption feature whose opacity profile stays below 1% of its peak at every channel has its optical depth fixed at 0
        for feat_name, opacity_table in opacity_tables.items():
            opacity_profile = load_opacity(np.concatenate((self.wave, np.linspace(1., 30., 30000))), self.tablePath + 'opacity/' + opacity_table)
            if opacity_profile[:self.wave.size].max() < 0.01 * opacity_profile.max():
                # The message is printed once per spectrum, when its own parameters are made from the inpars file
                if not parobj_update and not get_all and (params[feat_name + '_TAU'].value != 0 or params[feat_name + '_TAU'].vary):
                    print('The', feat_name, 'absorption is fixed, with its optical depth at 0: its opacity stays below 1% of its peak at every channel of the spectrum')
                params[feat_name + '_TAU'].set(value=0., vary=False)

        # Make feature parameters object
        if inpars['MODULES & TABLES']['RESOLUTIONS'] != '':
            instnames = inpars['MODULES & TABLES']['RESOLUTIONS']
            if isinstance(instnames, str): instnames = [instnames] #raise ValueError('The instrument/module names is not a list')
        else: raise IOError('No spectral modules specified')
        self.instnames = instnames
       
        if parobj_update is False:
            # Initialize the feature waves, gammas and peaks (and names for lines or complexes for PAHs) from input file
            # Note that these are just individual features, and do not include broad components or the parameters themselves
            gauss, drude, gauss_opc, line_noise = self.init_feats(self.wave, self.flux, self.flux_unc, self.z, self.tablePath, instnames, bandname=self.bandname, get_all=get_all, force_all=force_all,
                                                      atomic_table=inpars['MODULES & TABLES']['ATOMIC_INPUT'],
                                                      molecular_table=inpars['MODULES & TABLES']['MOLECULAR_INPUT'],
                                                      hrecomb_table=inpars['MODULES & TABLES']['HRECOMB_INPUT'],
                                                      pah_table=inpars['MODULES & TABLES']['PAH_INPUT'],
                                                      gopacity_table=inpars['MODULES & TABLES']['GOPACITIES_INPUT'])
            # Each candidate line's rest wavelength [um], instrumental gamma and noise in its continuum windows [Jy], for
            # the line table's upper limits
            self.candidate_lines = {name: (line_wave, line_gamma, noise) for line_wave, line_gamma, name, noise in zip(gauss[0], gauss[1], gauss[3], line_noise)}
            
        else:
            # Read the feature waves, gammas and peaks from the provided parameter object
            gauss, drude, gauss_opc = self.get_feats(parobj_update) # We do NOT apply VGRAD to the wavelengths
            
        if not inopts['FIT OPTIONS']['FITLINS']:
            gauss = np.asarray([[], [], [], [], []])
        if not inopts['FIT OPTIONS']['FITPAHS']:
            drude = np.asarray([[], [], [], []])
        if not inopts['FIT OPTIONS']['FITOPCS']:
            gauss_opc = np.asarray([[], [], [], [], []])
            
        # Transform features into LMFIT parameters
        # Contrary to the continuum parameters, the feature parameters are constructed in an extra step
        # make_feat_pars() basically rebuilds the vary, lims and args
        feat_params = self.make_feat_pars(inpars['PAH & LINE OPTIONS'], gauss, drude, gauss_opc, get_all=get_all, parobj_update=parobj_update, init_parobj=init_parobj)
        for key in feat_params: params.add(feat_params[key])
        
        # Params is a dictionary with all the initialized LMFIT parameters
        if get_all == True and len(feat_params) != (len(gauss[0])+len(drude[0])+len(gauss_opc[0])+int(np.sum(gauss[4])))*3+1:
            raise ValueError('There has been a rejection during the creation of the parameters, which should not have happened')
        #print(len(gauss[0]),'lines,',len(drude[0]),'PAHs,',len(gauss_opc[0]),'extra opacity features have been set for fitting, of which',sum(gauss[2] == 0.),',',sum(drude[2] == 0.),', and',sum(gauss_opc[2] == 0.),'have not been found by the guesser. Plus there are',len(params)-len(feat_params),'continuum parameters')
        if get_all == True:
            print('The parameter object has',int((len(feat_params)-1)/3)-sum(gauss[4] == 1)-(len(drude[0])+len(gauss_opc[0])),'lines (of which',sum(gauss[4] == 1),'have double components),',len(drude[0]),'PAHs,',len(gauss_opc[0]),'extra opacity features,',len(params)-len(feat_params),'continuum parameters, and the VGRAD parameter')
        else:
            print('The parameter object has',int((len(feat_params)-1)/3)-sum((gauss[2] > 0) & (gauss[4] == 1))-(len(drude[0])+len(gauss_opc[0])),'lines (of which',sum((gauss[2] > 0) & (gauss[4] == 1)),'have double components),',len(drude[0]),'PAHs,',len(gauss_opc[0]),'extra opacity features,',len(params)-len(feat_params),'continuum parameters, and the VGRAD parameter')
            if inopts['FIT OPTIONS']['FITLINS'] is False: print('Note that lines have been set to NOT be fitted')
            if inopts['FIT OPTIONS']['FITPAHS'] is False: print('Note that PAHs have been set to NOT be fitted')
            if inopts['FIT OPTIONS']['FITOPCS'] is False: print('Note that Gauss opacities have been set to NOT be fitted')
        
        return params


    @staticmethod
    def init_feats(wave, flux, flux_unc, z,
                   tablePath,
                   instnames,
                   get_all=False,
                   force_all=False,
                   atomic_table=None, 
                   molecular_table=None, 
                   hrecomb_table=None,
                   pah_table=None,
                   gopacity_table=None,
                   bandname=None):
        ''' Initialize line parameters with an iterative estimate

        Drude peaks are a bit different (few ppt) compared with IDL version but I think it's
        fine, verified 9/10/20. This is the first part of the jam_fitfeatures.pro IDL routine.

        Arguments:
        wave -- rest wavelengths to compute spectrum at
        flux -- measured fluxes at those wavelengths
        flux_unc -- uncertainty in measured flux

        Keyword Arguments:
        minWave -- minimum wavelength cutoff to apply to lines (default None)
        maxWave -- max wavelength cutoff to apply to lines (default None)
        ref_pah_wave -- Reference wavelength for PAH features (default 6.22)
        extPAH -- extinction to apply to PAHs (default 1)
        tablePath -- Directory with line parameter tables (default 'tables/')
        atomic_table -- List of input atomic features if set (default None)
        molecular_table -- List of input molecular features if set (default None)
        hrecomb_table -- List of input hydrogen recombination features if set (default None)
        pah_table -- List of input PAH features if set (default None)
        gopacity_table -- List of input gaussian opacity features if set (default None)
        bandname -- band of each channel (CRETA: 'G140H', ..., 'ch1_SHORT', ...; 'UNKNOWN' for plain tables), or None
                    to give every line the first table whose range holds it (default None). Every band other than
                    'UNKNOWN' must have its table in instnames

        Returns: Initial guesses for gaussian and drude line profile parameters for
        lines in the wavelength range, and each line's noise in its continuum windows (NaN where not measured)
        '''

        # Read the instrument wavelength coverages as DataFrames
        inst_df = cafeio.read_inst(instnames, wave, tablePath)
        
        minWave = np.nanmin(wave)
        maxWave = np.nanmax(wave)

        #for i in range(len(inst_df)):
        #    if (minWave*(1+z) > inst_df.iloc[i].wMin) or (maxWave*(1+z) < inst_df.iloc[i].wMax): print(inst_df.inst[i]+' is defined in .ini file but either there is no associated cube or the module definition extends beyond the spectrum waves.')
        #if (minWave*(1+z) < inst_df.iloc[0].wMin): print(inst_df.inst[0]+' is defined in .ini file but the spectrum waves extends beyond the module definition.')
        #if (maxWave*(1+z) > inst_df.iloc[-1].wMax): print(inst_df.inst[-1]+' is defined in .ini file but the spectrum waves extends beyond the module definition.')

        # ---------------------
        # Get atomic line table
        # ---------------------
        data = np.genfromtxt(tablePath+atomic_table, comments=';', dtype='str')
        if data.ndim == 1: data = np.expand_dims(data, 0)

        aNames = data[:,0]
        aWave0 = data[:,1].astype(float)
        aMask = data[:,3].astype(float)
        aDoub = data[:,4].astype(float)

        # Note that the lines that are assigned to a module/cube are eliminated
        aNames_kept = [] ; aWave0_kept = [] ; aDoub_kept = [] ; aGam = []
        for i in range(len(inst_df)):
            idx = ((aMask == 0) & (aWave0*(1+z) > inst_df.iloc[i].wMin) & (aWave0*(1+z) < inst_df.iloc[i].wMax) \
                   & (aWave0 >= minWave) & (aWave0 <= maxWave))
            aGam = np.concatenate((aGam, 1./(inst_df.iloc[i].rSlope * aWave0[idx]*(1+z) + inst_df.iloc[i].rBias)))
            aNames_kept, aNames = np.concatenate((aNames_kept, aNames[idx])), aNames[~idx]
            aWave0_kept, aWave0 = np.concatenate((aWave0_kept, aWave0[idx])), aWave0[~idx]
            aDoub_kept, aDoub = np.concatenate((aDoub_kept, aDoub[idx])), aDoub[~idx]
            aMask = np.delete(aMask, idx, 0)

        for i, name in enumerate(aNames_kept): aNames_kept[i] = name.replace(')', '').replace('(', '').replace('-', '').replace(')', '')+'_'+str(round(aWave0_kept[i]*1e4))

        # ------------------------
        # Get molecular line table
        # ------------------------
        data = np.genfromtxt(tablePath+molecular_table, comments=';', dtype='str')
        if data.ndim == 1: data = np.expand_dims(data, 0)
        
        mNames = data[:,0]
        mWave0 = data[:,1].astype(float)
        mMask = data[:,2].astype(float)
        mDoub = data[:,3].astype(float)

        mNames_kept = [] ; mWave0_kept = [] ; mDoub_kept = [] ; mGam = []
        for i in range(len(inst_df)):
            idx = ((mMask == 0) & (mWave0*(1+z) > inst_df.iloc[i].wMin) & (mWave0*(1+z) < inst_df.iloc[i].wMax) \
                   & (mWave0 >= minWave) & (mWave0 <= maxWave))
            mGam = np.concatenate((mGam, 1./(inst_df.iloc[i].rSlope * mWave0[idx]*(1+z) + inst_df.iloc[i].rBias)))
            mNames_kept, mNames = np.concatenate((mNames_kept, mNames[idx])), mNames[~idx]
            mWave0_kept, mWave0 = np.concatenate((mWave0_kept, mWave0[idx])), mWave0[~idx]
            mDoub_kept, mDoub = np.concatenate((mDoub_kept, mDoub[idx])), mDoub[~idx]
            mMask = np.delete(mMask, idx, 0)

        for i, name in enumerate(mNames_kept): mNames_kept[i] = name.replace(')', '').replace('(', '').replace('-', '').replace(')', '')+'_'+str(round(mWave0_kept[i]*1e4))
        
        # ----------------------------
        # Get recombination line table
        # ----------------------------
        data = np.genfromtxt(tablePath+hrecomb_table, comments=';', dtype='str')
        if data.ndim == 1: data = np.expand_dims(data, 0)

        hNames = data[:,0]
        hWave0 = data[:,1].astype(float)
        hMask = data[:,2].astype(float)
        hDoub = data[:,3].astype(float)
        
        hNames_kept = [] ;  hWave0_kept = [] ; hDoub_kept = [] ; hGam = []
        for i in range(len(inst_df)):
            idx = ((hMask == 0) & (hWave0*(1+z) > inst_df.iloc[i].wMin) & (hWave0*(1+z) < inst_df.iloc[i].wMax) \
                   & (hWave0 >= minWave) & (hWave0 <= maxWave))
            hGam = np.concatenate((hGam, 1./(inst_df.iloc[i].rSlope * hWave0[idx]*(1+z) + inst_df.iloc[i].rBias)))
            hNames_kept, hNames = np.concatenate((hNames_kept, hNames[idx])), hNames[~idx]
            hWave0_kept, hWave0 = np.concatenate((hWave0_kept, hWave0[idx])), hWave0[~idx]
            hDoub_kept, hDoub = np.concatenate((hDoub_kept, hDoub[idx])), hDoub[~idx]
            hMask = np.delete(hMask, idx, 0)
        
        for i, name in enumerate(hNames_kept): hNames_kept[i] = name.replace(')', '').replace('(', '').replace('-', '').replace(')', '')+'_'+str(round(hWave0_kept[i]*1e4))
        

        # -----------------
        # Create total list
        # -----------------
        gam = np.concatenate((aGam, mGam, hGam))
        names = np.concatenate((aNames_kept, mNames_kept, hNames_kept))
        wave0 = np.concatenate((aWave0_kept, mWave0_kept, hWave0_kept))
        doubs = np.concatenate((aDoub_kept, mDoub_kept, hDoub_kept))
        inds = np.argsort(wave0)
        gam = gam[inds]
        names = names[inds]
        wave0 = wave0[inds]
        doubs = doubs[inds]

        # A line takes the resolving power of the band of its nearest channel, from that band's table (e.g. 'ch1_SHORT'
        # -> 'MIRI_CH1S'). Lines on 'UNKNOWN' bands keep the first table whose range holds them
        if bandname is not None:
            line_bands = bandname[np.abs(wave[np.newaxis, :] - wave0[:, np.newaxis]).argmin(axis=1)]
            for band in np.unique(bandname[bandname != 'UNKNOWN']):
                band_key = band.upper().replace('_SHORT', 'S').replace('_MEDIUM', 'M').replace('_LONG', 'L')
                band_inst = next((inst for inst in inst_df.itertuples() if band_key in inst.inst.upper()), None)
                if band_inst is None:
                    raise ValueError('The RESOLUTIONS in the inpars have no table for band ' + band)
                in_band = line_bands == band
                gam[in_band] = 1. / (band_inst.rSlope * wave0[in_band]*(1+z) + band_inst.rBias)
        
        # --------------------------
        # Calculate peaks
        # --------------------------
        # fwhm = gam*wave0
        # A line's peak is the least-squares amplitude of its Gaussian profile (the instrument's FWHM) over the channels
        # within 1 FWHM of wave0, above the continuum. The continuum is the mean of the medians of its continuum windows: on
        # each side, the nearest n_cont_channels channels beyond 2 FWHM, ending before the first one within 2 FWHM of another
        # line, so that a window never passes a neighbour; a side with fewer than 2 such channels is not used
        # A line's noise is the pooled standard deviation of the flux in its continuum windows: each side's mean removed, the
        # summed squares divided by the number of channels minus the number of sides; NaN for a line with no channel within
        # 1 FWHM of wave0 or no continuum window, which is not measured. A line is fitted if its estimated peak is at least 2 times its noise
        peaks = np.zeros(wave0.shape)
        line_noise = np.full(wave0.shape, np.nan)
        if get_all == False:
            inst_fwhm = gam * wave0
            n_cont_channels = 5
            in_line_window = np.abs(wave[np.newaxis, :] - wave0[:, np.newaxis]) <= inst_fwhm[:, np.newaxis]
            near_line = np.abs(wave[np.newaxis, :] - wave0[:, np.newaxis]) <= 2. * inst_fwhm[:, np.newaxis]
            n_lines_near_channel = near_line.sum(axis=0)
            line_channels, line_profiles, cont_channels = [], [], []
            for line_index in range(wave0.size):
                free_of_other_lines = n_lines_near_channel - near_line[line_index] == 0
                left_channels = np.flatnonzero(wave < wave0[line_index] - 2. * inst_fwhm[line_index])[::-1][:n_cont_channels]
                right_channels = np.flatnonzero(wave > wave0[line_index] + 2. * inst_fwhm[line_index])[:n_cont_channels]
                window_sides = [side[np.logical_and.accumulate(free_of_other_lines[side])] for side in (left_channels, right_channels)]
                cont_channels.append([side for side in window_sides if side.size >= 2])
                # A line with no continuum window is not measured, like a line with no channel within 1 FWHM
                line_channels.append(np.flatnonzero(in_line_window[line_index]) if cont_channels[-1] else np.array([], dtype=int))
                line_profiles.append(np.exp(-0.5 * ((wave[line_channels[-1]] - wave0[line_index]) / (inst_fwhm[line_index] / 2.35482)) ** 2))
                if line_channels[-1].size > 0:
                    cont_residuals = np.concatenate([flux[side] - np.mean(flux[side]) for side in cont_channels[-1]])
                    line_noise[line_index] = np.sqrt(np.sum(cont_residuals ** 2) / (cont_residuals.size - len(cont_channels[-1])))

            # Identify gauss features that are absent and set their peak to 0
            nrep = 3
            featflux = np.copy(flux)
            for i in range(nrep):
                peak = np.zeros(wave0.shape)
                for line_index in range(wave0.size):
                    if line_profiles[line_index].size > 0:
                        cont = np.mean([np.median(featflux[side]) for side in cont_channels[line_index]])
                        peak[line_index] = np.sum(line_profiles[line_index] * (featflux[line_channels[line_index]] - cont)) / np.sum(line_profiles[line_index] ** 2)
                peaks += peak
                #featflux -= gauss_prof(wave, gauss['wave'], gauss['gam'], gauss['peak'])
                featflux -= gauss_prof(wave, [wave0, gam, peak])

            if force_all == False:
                peaks[peaks < 2. * line_noise] = 0.0
            else:
                peaks[peaks <= 1e-10] = min(pk for pk in peaks if pk > 1e-10)
        
        # With get_all, only the parameters' names are used: every line starts at 1, so that its peak's limits never collapse to 0
        line_peaks = np.ones(wave0.shape) if get_all else peaks*2.0
        gauss = [np.asarray(wave0), np.asarray(gam), line_peaks, names, np.asarray(doubs)]

        flux_left = flux - gauss_prof(wave, gauss) # Not sure if this is quite right

        if get_all == True:
            if wave0.size != aWave0_kept.size+mWave0_kept.size+hWave0_kept.size: raise ValueError('Not all possible gauss features kept even when get_all=True')
        

        # -------------
        # Get PAH table
        # -------------
        pahTab = np.genfromtxt(tablePath+pah_table, comments=';')
        if pahTab.ndim == 1: pahTab = np.expand_dims(pahTab, 0)
        wave0PAH = pahTab[:,0]
        gamPAH = pahTab[:,1]
        peakPAH = pahTab[:,2]
        compPAH = pahTab[:,3]

        # Remove PAH features outside the observed wavelength range and, in a spectrum, those with no channel within their FWHM (in a gap)
        idx = (wave0PAH >= minWave) & (wave0PAH <= maxWave)
        wave0PAH_in_range = wave0PAH[idx]
        if instnames[0] != 'PHOTOMETRY':
            idx &= np.abs(wave[np.newaxis, :] - wave0PAH[:, np.newaxis]).min(axis=1) <= 0.5 * gamPAH * wave0PAH
        wave0PAH = wave0PAH[idx]
        gamPAH = gamPAH[idx]
        peakPAH = peakPAH[idx]
        compPAH = compPAH[idx]
        
        # The goal here is to get a rough guess on what the input drude peaks should be.
        # Set the order when designating pah_ref_wave.
        pah_inspection_order = [6.22, 11.33, 7.6, 3.3, 17.0]        
        
        ref_pah_found = False
        for ref_pah_wave in pah_inspection_order:
            # Check wheather reference wavelength is within the input spectral range
            # and whether its PAH, the closest one in that range, was kept (it has data)
            if (ref_pah_wave >= minWave) and (ref_pah_wave <= maxWave) and wave0PAH_in_range[np.abs(wave0PAH_in_range - ref_pah_wave).argmin()] in wave0PAH:
                ref_pah_found = True
                # With get_all, only the parameters' names are used: every PAH starts at 1, as the lines do
                if get_all:
                    peakPAH_guess = np.ones(wave0PAH.size)
                    break
                # Get index of the ref PAH
                idx = (np.abs(wave0PAH - ref_pah_wave)).argmin() # PAH band it's closest to the input PAH wavelength
                if instnames[0] != 'PHOTOMETRY':
                    # Get gamma of the selected reference PAH
                    fwhm = gamPAH[idx] * wave0PAH[idx]
                    # We estimate the underlying continuum under the PAHs in terms of velocity, at +/- 10000 km/s
                    waveMinMax = [wave0PAH[idx] * (1. - 10000./2.998e5), wave0PAH[idx] * (1. + 10000./2.998e5)]
                    fluxMinMax = np.interp(waveMinMax, wave, flux_left)
                    cont = 0.5 * (fluxMinMax[0] + fluxMinMax[1])
                    ref_pah_peak = np.interp(wave0PAH[idx], wave, flux_left) - cont
                    peakPAH_guess = peakPAH / peakPAH[idx] * ref_pah_peak
                    break
                else:
                    ref_pah_peak = np.interp(wave0PAH[idx], wave, flux_left)/2.
                    peakPAH_guess = peakPAH / peakPAH[idx] * ref_pah_peak
                    break

        # If none of the listed PAHs are in the wavelength range, no PAH is fitted
        if not ref_pah_found:
            #ref_pah_peak = np.interp(pah_inspection_order[0], wave, flux) * 1e-2
            #peakPAH_guess = peakPAH / peakPAH[0] * ref_pah_peak
            print('The spectrum covers none of the reference PAHs', pah_inspection_order, 'um, so no PAH is fitted')
            wave0PAH, gamPAH, peakPAH_guess, compPAH = np.array([]), np.array([]), np.array([]), np.array([])

        namePAH = []
        for i in range(len(wave0PAH)):
            pah_feature_name = str(int(compPAH[i]))+'_PAH'+str(round(wave0PAH[i]*1e1))+'_'+str(round(wave0PAH[i]*1e4))
            namePAH.append(pah_feature_name)

        drude = [np.asarray(wave0PAH), np.asarray(gamPAH), np.asarray(peakPAH_guess), namePAH, compPAH]


        # ----------------
        # Get gaussian opacity features
        # ----------------
        opcTab = Table.read(tablePath+'/opacity/'+gopacity_table, comment='#')
        #if opcTab.ndim == 1: opcTab = np.expand_dims(opcTab, 0)
        
        oNames = opcTab['name'].value
        oWave0 = opcTab['wave'].value
        oGam = opcTab['gamma'].value
        oPeak = opcTab['peak'].value
        oMask = opcTab['mask'].value
        
        oNames_kept = [] ; oWave0_kept = [] ; oDoub_kept = [] ; oGam_kept = [] ; oPeak_kept = []
        for i in range(len(inst_df)):
            idx = ((oMask == 0) & (oWave0*(1+z) > inst_df.iloc[i].wMin) & (oWave0*(1+z) < inst_df.iloc[i].wMax) \
                   & (oWave0 >= minWave) & (oWave0 <= maxWave))
            oGam_kept, oGam = np.concatenate((oGam_kept, oGam[idx])), oGam[~idx]
            oNames_kept, oNames = np.concatenate((oNames_kept, oNames[idx])), oNames[~idx]
            oWave0_kept, oWave0 = np.concatenate((oWave0_kept, oWave0[idx])), oWave0[~idx]
            oPeak_kept, oPeak = np.concatenate((oPeak_kept, oPeak[idx])), oPeak[~idx]
            oMask = np.delete(oMask, idx, 0)
 
        for i, name in enumerate(oNames_kept): oNames_kept[i] = name.replace(')', '').replace('(', '').replace('-', '').replace(')', '')+'_'+str(round(oWave0_kept[i]*1e4))

        # Now the input values are not used at all. 
        #gauss_opc = [opcTab['wave'].value, opcTab['gamma'].value, opcTab['peak'].value, opcTab['name'].value]
        gauss_opc = [np.asarray(oWave0_kept), np.asarray(oGam_kept), np.asarray(oPeak_kept), oNames_kept]
        

        if get_all == False:
            print('Out of',len(inds),'lines set to be fitted,',sum(peaks == 0.0),'have an estimated peak below 2 times the noise in their continuum windows, or no data within 1 FWHM, or no continuum window, so they will not be fitted. These are:')
            print(names[peaks == 0.0])
            print('If you think this is incorrect, please double check the input redshift and fine tune it')
        #print(len(gauss[0]),len(drude[0]),len(gauss_opc[0]))

        # RETURN THE GAUSS, DRUDE AND GAUSS OPACITY PARAMETERS
        return gauss, drude, gauss_opc, line_noise
   

    @staticmethod
    def get_feats(params, errors=False, apply_vgrad2waves=False):
        ''' Turns lm parameters into gaussian, drude and opacity parameters
    
        Arguments:
        params -- lm Parameters object
        
        Returns: lists of line profile parameters, separated into gaussian, drude and opacity features
        '''
        #p = params.valuesdict()
        pkeys = params.keys()
        lwave = [] ; lgamma = [] ; lpeak = [] ; lname = [] ; ldoub = []
        pwave = [] ; pgamma = [] ; ppeak = [] ; pname = [] ; pcomp = []
        owave = [] ; ogamma = [] ; opeak = [] ; oname = []
        for key in pkeys:
            if key[0] == 'g': # e.g.: g_NeIII_33333B_Wave
                if key[-1] == 'e': # Wave
                    fname = key.split('_')[1]
                    fwave = key.split('_')[2]
                    # If the line is a broad component in the parameter object, skip it.
                    # It will be added to the narrow component when calling make_feat_pars()
                    if fwave[-1] == 'B':
                        continue
                    else:
                        if errors is False:
                            lwave.append(params[key].value)
                            lgamma.append(params[key.replace('Wave','Gamma')].value)
                            lpeak.append(params[key.replace('Wave','Peak')].value)
                        else:
                            lwave.append(params[key].stderr)
                            lgamma.append(params[key.replace('Wave','Gamma')].stderr)
                            lpeak.append(params[key.replace('Wave','Peak')].stderr)
                        lname.append(fname+'_'+fwave[0:-1])
                        # Set up a double component if there is one in the parameter object
                        ldoub.append(1) if 'g_'+fname+'_'+fwave[0:-1]+'B_Wave' in pkeys else ldoub.append(0)
                        if apply_vgrad2waves is True: lwave[-1] *= (1+params['VGRAD']/2.998e5)
                elif key[-1] == 'a' or key[-1] == 'k': continue
                else:
                    raise ValueError('You messed with the feature parameter names')
                
            elif key[0] == 'd':
                if key[-1] == 'e':
                    fname = key[:-5]
                    if errors is False:
                        pwave.append(params[key].value)
                        pgamma.append(params[fname+'_Gamma'].value)
                        ppeak.append(params[fname+'_Peak'].value)
                    else:
                        pwave.append(params[key].stderr)
                        pgamma.append(params[fname+'_Gamma'].stderr)
                        ppeak.append(params[fname+'_Peak'].stderr)
                    pname.append(fname[1:])
                    pcomp.append(key.split('_')[0][1:])
                    if apply_vgrad2waves is True: pwave[-1] *= (1+params['VGRAD']/2.998e5)
                elif key[-1] == 'a' or key[-1] == 'k': continue
                else:
                    raise ValueError('You messed with the feature parameter names')

            elif key[0] == 'o':
                if key[-1] == 'e':
                    fname = key.split('_')[1]
                    fwave = key.split('_')[2]
                    if errors is False:
                        owave.append(params[key].value)
                        ogamma.append(params[key.replace('Wave','Gamma')].value)
                        opeak.append(params[key.replace('Wave','Peak')].value)
                    else:
                        owave.append(params[key].stderr)
                        ogamma.append(params[key.replace('Wave','Gamma')].stderr)
                        opeak.append(params[key.replace('Wave','Peak')].stderr)
                    oname.append(fname+'_'+fwave)
                    if apply_vgrad2waves is True: owave[-1] *= (1+params['VGRAD']/2.998e5)
                elif key[-1] == 'a' or key[-1] == 'k': continue
                else:
                    raise ValueError('You messed with the feature parameter names')
            else:
                continue
            
        gauss = [np.asarray(lwave), np.asarray(lgamma), np.asarray(lpeak), lname, np.asarray(ldoub)]
        drude = [np.asarray(pwave), np.asarray(pgamma), np.asarray(ppeak), pname, pcomp]
        gauss_opc = [np.asarray(owave), np.asarray(ogamma), np.asarray(opeak), oname]
        
        return gauss, drude, gauss_opc


    @staticmethod
    def make_cont_pars(inpars, parobj_update=False, init_parobj=False, Onion=False):
        '''Makes the parameters structure for the continuum fit from the input dictionary

        Arguments:
        inpars -- dictionary of initial parameters/settings read from the runfile

        Returns: lm Parameters object for the CAFE continuum parameters
        '''
        params = lm.Parameters()

        for key in inpars.keys():
            ### Just value and fit flag
            if len(inpars[key]) == 2:
                params.add(key, value=inpars[key][0], vary=bool(inpars[key][1]), min=-np.inf, max=np.inf)
                
            ### Min/max - must specify both (use np.inf if you only want one)
            elif len(inpars[key]) == 4 or (len(inpars[key])==5 and inpars[key][-1] is None):
                params.add(key, value=inpars[key][0], vary=bool(inpars[key][1]), min=inpars[key][2], max=inpars[key][3])
                
            ### Tie parameters - must also set bounds (can be inf)
            elif len(inpars[key]) == 5:
                try:
                    params.add(key, value=inpars[key][0], vary=bool(inpars[key][1]), min=inpars[key][2], max=inpars[key][3], expr=inpars[key][4])
                except NameError:
                    ### This happens when reloading a fit that had onion on, it confuses the expr parser
                    params.add(key, value=inpars[key][0], vary=bool(inpars[key][1]), min=inpars[key][2], max=inpars[key][3])
                    
            if parobj_update:
                params[key].value = parobj_update[key].value
                # If the parameter has been fixed to 0 by the fitter and the parameters are needed as initializers for fitting
                if params[key].value == 0 and params[key].vary != parobj_update[key].vary and init_parobj != False:
                    params[key].value = 1e-3
                

        ### Force HOT_TAU >= WRM_TAU >= COO_TAU, anchored at HOT_TAU, which is free and starts at 1. Each ratio starts at 5, away from
        ### the edge of the nested order (1)
        if Onion:
            params['HOT_TAU'].set(vary=True)
            if not parobj_update: params['HOT_TAU'].value = 1.0
            params.add('HOT_WRM', value=5.0, vary=True, min=1.0, max=np.inf)
            params['WRM_TAU'].set(expr='HOT_TAU / HOT_WRM')
            if parobj_update: params['HOT_WRM'].value = parobj_update['HOT_WRM'].value
            
            params.add('WRM_COO', value=5.0, vary=True, min=1.0, max=np.inf)
            params['COO_TAU'].set(expr='WRM_TAU / WRM_COO')
            if parobj_update: params['WRM_COO'].value = parobj_update['WRM_COO'].value
            # The tied values follow their ties before any fit, for the starting model
            params.update_constraints()


        return params


    @staticmethod
    def make_feat_pars(inpars, gauss, drude, gauss_opc, get_all=False, parobj_update=False, init_parobj=False):
        ''' Turns lists of initial Gaussian and Drude profiles into a parameters object for the fitter.

        Arguments:
        inpars -- dictionary of input parameters read from inpars['PAH & LINE OPTIONS']
        gauss -- first guess at gaussian line profile parameters
        drude -- first guess at drude line profile parameters

        Returns: lm Parameters object for the CAFE feature parameters

        '''
        params = lm.Parameters()
        ### Dictionary of unique species (including ionization states)
        #states = {}
        ### dictionary of fixed-intensity ratio doublets - scale redder line from bluer
        ### Currently using ratio of A_ul values from NIST for OI6302 and NeIII3968. Check other lines,
        ### and check IR lists for previously unresolved doublets
        doublets = {'OIII_5008':['OIII_4960', 2.994], 'NII_6585':['NII_6550', 2.959], 'OI_6366':['OI_6302', 0.32],
                   'NeIII_3969':['NeIII_3870', 0.31], }
        complab = ['N','B']  # narrow and broad
        
        # When calling make_feat_pars with parobj_update, [gauss, drude, gauss_opc] have been already injected with the new updated values through get_feats() instead of init_feats().
        # The latter are passed through init_parobj
        # Note that the B(road) components even if they have been injected in parobj_update, they are not in/passed to gauss, so they will be intitialized with the default set up (which depends on the N components).

        # Line features
        for i in range(gauss[0].size):
            ### May eventually want to replace hardcoded values
            if gauss[2][i] > 0. or get_all == True or parobj_update != False:
                # Double components
                for j in range(int(gauss[4][i])+1):
                    
                    #name = gauss[3][i].replace('(', '').replace('-', '')
                    #name += '_'+str(round(gauss[0][i]*1e4))
                    name = gauss[3][i]

                    ### Do wavelengths ###
                    if inpars['EPSWAVE0_LIN_'+complab[j]] > 0:
                        maxW = gauss[0][i]*(1.+inpars['EPSWAVE0_LIN_'+complab[j]]/2.998e5) # EPSWAVE0_LIN in [km/s]
                        minW = gauss[0][i]/(1.+inpars['EPSWAVE0_LIN_'+complab[j]]/2.998e5)
                    else:
                        maxW =  np.inf
                        minW = -np.inf

                    # The broad component is initialized as j*300 km/s to the blue
                    params.add('g_'+name+complab[j]+'_Wave', value=gauss[0][i]/(1.+j*300./2.998e5), vary=inpars['FITWAVE0_LIN_'+complab[j]], min=minW, max=maxW)
                    if parobj_update:
                        ## Wavelengths are different because the VGRAD has been applied to the feature wavelengths 
                        #pass
                        if params['g_'+name+complab[j]+'_Wave'].value != parobj_update['g_'+name+complab[j]+'_Wave'].value:
                            if j == 0:
                                raise ValueError('Gauss params and parobj_update wavelengths do not concide') # ipdb.set_trace()
                            elif j == 1:
                                params['g_'+name+complab[j]+'_Wave'].value = parobj_update['g_'+name+complab[j]+'_Wave'].value
                    
                    ### Do widths (gammas) ###
                    # The narrow component's starting width is the resolution (gamma). Its minimum is 1/1.05 of it, and the broad component's is twice it
                    narrow_gamma = init_parobj['g_'+name+'N_Gamma'].value if init_parobj != False else gauss[1][i]
                    minG = 2.*narrow_gamma if j == 1 else narrow_gamma/(1.+0.05)
                    if inpars['EPSGAMMA_LIN_'+complab[j]] > 0:
                        maxG = np.max([gauss[1][i]*(1.+0.05), inpars['EPSGAMMA_LIN_'+complab[j]]/2.998e5]) # EPSGAMMA_LIN in [km/s]
                    else:
                        maxG = np.inf

                    params.add('g_'+name+complab[j]+'_Gamma', value=gauss[1][i]*(2*j+1), vary=inpars['FITGAMMA_LIN_'+complab[j]], min=minG, max=maxG) # The i'th component is initialized to have a width 2*j+1 * instrumental FWHM
                    if parobj_update:
                        if params['g_'+name+complab[j]+'_Gamma'].value != parobj_update['g_'+name+complab[j]+'_Gamma'].value:
                            if j == 0:
                                raise ValueError('Gauss params and parobj_update gammas do not concide') # ipdb.set_trace()
                            elif j == 1:
                                params['g_'+name+complab[j]+'_Gamma'].value = parobj_update['g_'+name+complab[j]+'_Gamma'].value
                    
                    ### Do amplitudes ###
                    if inpars['EPSPEAK_LIN'] > 0:
                        maxP = gauss[2][i]*(1.+inpars['EPSPEAK_LIN']) #EPSPEAK_LIN in fraction
                        minP = gauss[2][i]/(1.+inpars['EPSPEAK_LIN'])
                    else:
                        maxP = np.inf
                        minP = 0.
                    
                    params.add('g_'+name+complab[j]+'_Peak', value=gauss[2][i]/(3*j+1), vary=True, min=minP, max=maxP) # The i'th component is initialized to have an amplitude = main component / (3*j+1) 
                    if parobj_update:
                        if params['g_'+name+complab[j]+'_Peak'].value != parobj_update['g_'+name+complab[j]+'_Peak'].value:
                            if j == 0:
                                # The narrow component should have been asigned at the time of calling get_feats(), so there must be something wrong
                                raise ValueError('Gauss params and parobj_update peaks do not concide') # ipdb.set_trace()
                            elif j == 1:
                                # The broad component, though, is not initialized with get_feats(), and depends on the narrow component of the parobj_update initialized through get_feats(), which might be zero!
                                # and therefore different from the stored value of the broad component in the parobj_update
                                # In this case, if the narrow component is zero but there is a fitted broad component, we need to set the broad component to the stored value in parobj_update
                                params['g_'+name+complab[j]+'_Peak'].value = parobj_update['g_'+name+complab[j]+'_Peak'].value
                        if parobj_update['g_'+name+complab[j]+'_Peak'].value == 0 and params['g_'+name+complab[j]+'_Peak'].vary != parobj_update['g_'+name+complab[j]+'_Peak'].vary and init_parobj != False:
                            params['g_'+name+complab[j]+'_Peak'].value = init_parobj['g_'+name+complab[j]+'_Peak'].value

                    ### If in fixed doublet, force the intensity ratio
                    if name in list(doublets.keys()):
                        params['g_'+name+complab[j]+'_Peak'].set(expr='g_'+doublets[name][0]+complab[j]+'_Peak*'+str(doublets[name][1]))


        # Drude features
        for i in range(drude[0].size):
            if drude[1][i] > 0 or get_all == True or parobj_update != False:

                #name = str(round(drude[0][i]*1e1))
                #name += '_'+str(round(drude[0][i]*1e4))
                name = drude[3][i]

                if inpars['EPSWAVE0_PAH'] > 0:
                    maxW = drude[0][i]*(1.+inpars['EPSWAVE0_PAH']/2.998e5)
                    minW = drude[0][i]/(1.+inpars['EPSWAVE0_PAH']/2.998e5)
                else:
                    maxW =  np.inf
                    minW = -np.inf

                params.add('d'+name+'_Wave',  value=drude[0][i], vary=inpars['FITWAVE0_PAH'], min=minW, max=maxW)
                if parobj_update:
                    ## Wavelengths are different because the VGRAD has been applied to the feature wavelengths 
                    #pass
                    if params['d'+name+'_Wave'].value != parobj_update['d'+name+'_Wave'].value:
                        raise ValueError('Drude params and parobj_update wavelengths do not concide') # ipdb.set_trace()

                if inpars['EPSGAMMA_PAH'] > 0:
                    maxG = drude[1][i]*(1.+inpars['EPSGAMMA_PAH']) # EPSGAMMA_PAH in fraction
                    if init_parobj != False:
                        minG = np.min([init_parobj['d'+name+'_Gamma'].value, drude[1][i]/(1.+inpars['EPSGAMMA_PAH'])])
                    else:
                        minG = np.max([drude[1][i]/(1.+0.05), drude[1][i]/(1.+inpars['EPSGAMMA_PAH'])])
                else:
                    maxG =  np.inf
                    minG = 0.

                params.add('d'+name+'_Gamma', value=drude[1][i], vary=inpars['FITGAMMA_PAH'], min=minG, max=maxG)
                if parobj_update:
                    if params['d'+name+'_Gamma'].value != parobj_update['d'+name+'_Gamma'].value:
                        raise ValueError('Drude params and parobj_update gammas do not concide') # ipdb.set_trace()

                if inpars['EPSPEAK_PAH'] > 0:
                    maxP = drude[2][i]*(1.+inpars['EPSPEAK_PAH']) #EPSPEAK_PAH in fraction
                    minP = drude[2][i]/(1.+inpars['EPSPEAK_PAH'])
                else:
                    maxP =  np.inf
                    minP =  0.

                params.add('d'+name+'_Peak',  value=drude[2][i], vary=True,  min=minP, max=maxP)
                if parobj_update:
                    if params['d'+name+'_Peak'].value != parobj_update['d'+name+'_Peak'].value:
                        raise ValueError('Drude params and parobj_update peaks do not concide') # ipdb.set_trace()
                    if parobj_update['d'+name+'_Peak'].value == 0 and params['d'+name+'_Peak'].vary != parobj_update['d'+name+'_Peak'].vary and init_parobj != False:
                        params['d'+name+'_Peak'].value = init_parobj['d'+name+'_Peak'].value


        # Opacity features
        for i in range(gauss_opc[0].size):
            if gauss_opc[1][i] > 0 or get_all == True or parobj_update != False:

                #name = gauss_opc[3][i].replace('(', '').replace('-', '').replace(')', '')
                #name += '_'+str(round(gauss_opc[0][i]*1e4))
                name = gauss_opc[3][i]

                ### Do wavelengths ###
                if inpars['EPSWAVE0_OPC'] > 0:
                    maxW = gauss_opc[0][i]*(1.+inpars['EPSWAVE0_OPC']/2.998e5) # EPSWAVE0_OPC in [km/s]
                    minW = gauss_opc[0][i]/(1.+inpars['EPSWAVE0_OPC']/2.998e5)
                else:
                    maxW =  np.inf
                    minW = -np.inf

                params.add('o_'+name+'_Wave', value=gauss_opc[0][i], vary=inpars['FITWAVE0_OPC'], min=minW, max=maxW)
                if parobj_update:
                    ## Wavelengths are different because the VGRAD has been applied to the feature wavelengths 
                    #pass
                    if params['o_'+name+'_Wave'].value != parobj_update['o_'+name+'_Wave'].value:
                        raise ValueError('Opc params and parobj_update wavelengths do not concide') # ipdb.set_trace()
                    
                ### Do widths (gammas) ###
                if inpars['EPSGAMMA_OPC'] > 0:
                    maxG = gauss_opc[1][i]*(1.+inpars['EPSGAMMA_OPC']) # EPSGAMMA_OPC in fraction
                    if init_parobj != False:
                        minG = np.min([init_parobj['o_'+name+'_Gamma'].value, gauss_opc[1][i]/(1.+inpars['EPSGAMMA_OPC'])])
                    else:
                        minG = np.max([gauss_opc[1][i]/(1.+0.05), gauss_opc[1][i]/(1.+inpars['EPSGAMMA_OPC'])]) # Minimum allowed is set to 1/1.05 the resolution (gamma)
                else:
                    maxG = np.inf
                    minG = 0.

                params.add('o_'+name+'_Gamma', value=gauss_opc[1][i], vary=inpars['FITGAMMA_OPC'], min=minG, max=maxG) # The i'th component is initialized to have a width 2*j+1 * instrumental FWHM
                if parobj_update:
                    if params['o_'+name+'_Gamma'].value != parobj_update['o_'+name+'_Gamma'].value:
                        raise ValueError('Opc params and parobj_update gammas do not concide') # ipdb.set_trace()
                    
                ### Do amplitudes ###
                if inpars['EPSPEAK_OPC'] > 0:
                    maxP = inpars['EPSPEAK_OPC'] #EPSPEAK_OPC in absolute
                    minP = 0.
                else:
                    maxP =  np.inf
                    minP =  0.

                params.add('o_'+name+'_Peak', value=gauss_opc[2][i], vary=True, min=minP, max=maxP) # The i'th component is initialized to have an amplitude = main component / (3*j+1) 
                if parobj_update:
                    if params['o_'+name+'_Peak'].value != parobj_update['o_'+name+'_Peak'].value:
                        raise ValueError('Opc params and parobj_update peaks do not concide') # ipdb.set_trace()
                    if parobj_update['o_'+name+'_Peak'].vary == 0 and params['o_'+name+'_Peak'].vary != parobj_update['o_'+name+'_Peak'].vary and init_parobj != False:
                        params['o_'+name+'_Peak'].value = init_parobj['o_'+name+'_Peak'].value


        # Parameter that allows for the wavelength of all emission features to vary uniformly, simulating any potential velocity gradient
        params.add('VGRAD', value=1., vary=inpars['FITVGRAD'], min=-1.*inpars['EPSVGRAD'], max=1.*inpars['EPSVGRAD'])
        if parobj_update:
            ## WARNING: if parobj_update is True, VGRAD will be updated even if the value has already been applied to the line wavelengths
            #if params['VGRAD'].value != parobj_update['VGRAD'].value: ipdb.set_trace()
            params['VGRAD'].min = parobj_update['VGRAD'].value - 1.*inpars['EPSVGRAD']
            params['VGRAD'].max = parobj_update['VGRAD'].value + 1.*inpars['EPSVGRAD']
            params['VGRAD'].value = parobj_update['VGRAD'].value
            #params['VGRAD'].vary = inpars['FITVGRAD']

            #if params['VGRAD'].min == -200.: ipdb.set_trace()


        #print(len(gauss[0]),len(drude[0]),len(gauss_opc[0]),(len(params)-1)/3)
        #ipdb.set_trace()
        return params



def reference_fluxes(wave, flux, wave0):
    """The flux of a spectrum at each continuum component's reference wavelength in wave0"""
    # The median |flux| of the n_flux0_channels channels around each reference wavelength (half below it, half at or above
    # it), or of the first or the last n_flux0_channels where it lies near or beyond an edge of the data, so that the noise
    # of one channel does not set the scale of the component's _FLX, and channels below 0 do not make it <= 0
    n_flux0_channels = 20
    flux0 = {}
    for comp_name in ['CIR', 'CLD', 'COO', 'WRM', 'HOT', 'STR', 'STB', 'DSK', 'PAH']:
        first_channel = min(max(np.searchsorted(wave, wave0[comp_name]) - n_flux0_channels // 2, 0), wave.size - n_flux0_channels)
        flux0[comp_name] = np.median(np.abs(flux[first_channel:first_channel + n_flux0_channels]))
    return flux0


class CAFE_prof_generator:
    """
    Class for loading all the needed profiles in CAFE.

    Parameters
    ----------
    wave: np.array
        input wavelength
    inpars: dict
        lmfit parameters object
    optfile:

    """
    def __init__(self, spec, inparfile, optfile, phot_dict, cafe_path='../CAFE/'):
        ## Read spec
        wave = spec.spectral_axis.value
        flux = spec.flux.value
        flux_unc = spec.uncertainty.quantity.value
        z = spec.redshift.value
        self.wave = wave
        self.flux = flux
        self.flux_unc = flux_unc
        self.z = z
        
       # Read optfile
        self.inpars = cafeio.read_inifile(inparfile)
        self.inopts = cafeio.read_inifile(optfile)

        tablePath, _ = cafeio.init_paths(self.inopts, cafe_path=cafe_path)
        self.tablePath = tablePath

        # Define blackbody temperatures of ambient radiation field
        #self.T_bb = np.geomspace(3., 1750., num=30)
        # To make a temperature array that is finer at the high temperature end
        self.T_bb = np.geomspace(3.+30., 1750.+30., num=30)-30.
        
        if self.inpars['MODULES & TABLES']['RESOLUTIONS'] != '':
            instnames = self.inpars['MODULES & TABLES']['RESOLUTIONS']
            if isinstance(instnames, str): instnames = [instnames] #raise ValueError('The instrument/module names is not a list')
        else: raise IOError('No spectral modules specified')
        self.instnames = instnames

        if instnames[0] == 'PHOTOMETRY':
            wave = np.geomspace(wave[0], wave[-1], num=int(np.ceil(np.log10(wave[-1]/wave[0])*250))) # This is equivalent to R~100

        # Average sampling of the spectrum
        eqRspec = wave.size/np.log10(np.nanmax(wave)/np.nanmin(wave)) # Equivalent to R

        #undersampUV = 20. # This is a downsampling factor wrt the spectroscopic sampling
        #minUV = 1e-3
        #maxUV = 0.3
        #nUV = int(np.ceil(np.log10(maxUV/minUV)*eqRspec/undersampUV))
        #waveUV = np.geomspace(minUV, maxUV, num=nUV)
        
        if wave[0] >= 1.5:
            undersampNIR = 4. # = 4 times worse than the average sampling of the spectrum 
            minNIR = 1.5 #1. # originally 0.3
            maxNIR = wave[0] - (wave[1]-wave[0])
            nNIR = int(np.ceil(np.log10(maxNIR/minNIR)*eqRspec/undersampNIR))
            waveNIR = np.geomspace(minNIR, maxNIR, num=nNIR)
            waveMod = np.concatenate((waveNIR, wave))
        else:
            waveMod = wave

        if wave[-1] <= 30.:
            undersampMIR = 4
            minMIR = wave[-1] + (wave[-1]-wave[-2])
            maxMIR = 30.
            nMIR = int(np.ceil(np.log10(maxMIR/minMIR)*eqRspec/undersampMIR))
            waveMIR = np.geomspace(minMIR, maxMIR, num=nMIR)
            waveMod = np.concatenate((waveMod, waveMIR)) # waveUV, 
            
        if phot_dict is not None:
            if phot_dict['wave'][0] < waveMod[0]:
                undersampOpt = 4.
                minOpt = phot_dict['wave'][0] - phot_dict['width'][0]
                maxOpt = np.nanmax((waveMod[0] - (waveMod[1]-waveMod[0]), phot_dict['wave'][0]))
                nOpt = int(np.ceil(np.log10(maxOpt/minOpt)*eqRspec/undersampOpt))
                waveOpt = np.geomspace(minOpt, maxOpt, num=nOpt)
                waveMod = np.concatenate((waveOpt, waveMod))

            if phot_dict['wave'][-1] > waveMod[-1]:
                undersampFIR = 4.
                minFIR = np.nanmin((waveMod[-1] + (waveMod[-1]-waveMod[-2]), phot_dict['wave'][-1]))
                maxFIR = phot_dict['wave'][-1] + phot_dict['width'][-1]
                nFIR = int(np.ceil(np.log10(maxFIR/minFIR)*eqRspec/undersampFIR))
                waveFIR = np.geomspace(minFIR, maxFIR, num=nFIR)
                waveMod = np.concatenate((waveMod, waveFIR))
            

        # Remove wavelengths that are too close
        close_wave_sampling = []
        for i in range(waveMod.size-1):
            if waveMod[i+1] - waveMod[i] < 1e-14: close_wave_sampling.append(i)
        waveMod = np.delete(waveMod, close_wave_sampling)

        # A reference wavelength in a gap of the grid is added to it, since the component's profile is normalised there
        for reference_wave in self.inopts['REFERENCE WAVELENGTHS'].values():
            if waveMod[0] < reference_wave < waveMod[-1] and np.abs(waveMod/reference_wave - 1.).min() > 0.001:
                waveMod = np.sort(np.append(waveMod, reference_wave))

        self.waveMod = waveMod



    def load_grain_emissivity(self):

        waveMod = self.waveMod

        inpars = self.inpars
        inopts = self.inopts
        tablePath = self.tablePath

        T_bb = self.T_bb

        # Get the source of the continuum component
        srcs = inpars['COMPONENT SOURCE SEDs']
        sourceTypes = [srcs[key] for key in srcs.keys()]

        # Get silicate abosorption. This should be moved to opacity!!!!
        scaleOHMc = np.genfromtxt(tablePath+'/opacity/ohmc_scale.txt', comments=';')
        if inopts['MODEL OPTIONS']['DRAINE_OR_OHMC'] != 'OHMc':
            scaleOHMc[:,1] = 1
        
        if 'AGN' in sourceTypes:
            E_AGN = grain_emissivity(waveMod, T_bb, 'AGN', scaleOHMc, tablePath)
        if 'ISRF' in sourceTypes:
            E_ISRF = grain_emissivity(waveMod, T_bb, 'ISRF', scaleOHMc, tablePath)
        if 'SB2Myr' in sourceTypes:
            E_SB2Myr = grain_emissivity(waveMod, T_bb, 'SB2Myr', scaleOHMc, tablePath)
        if 'SB10Myr' in sourceTypes:
            E_SB10Myr = grain_emissivity(waveMod, T_bb, 'SB10Myr', scaleOHMc, tablePath)
        if 'SB100Myr' in sourceTypes:
            E_SB100Myr = grain_emissivity(waveMod, T_bb, 'SB100Myr', scaleOHMc, tablePath)
        
        if srcs['SOURCE_HOT'] == 'AGN': E_HOT = E_AGN
        elif srcs['SOURCE_HOT'] == 'ISRF': E_HOT = E_ISRF
        elif srcs['SOURCE_HOT'] == 'SB2Myr': E_HOT = E_SB2Myr
        elif srcs['SOURCE_HOT'] == 'SB10Myr': E_HOT = E_SB10Myr
        elif srcs['SOURCE_HOT'] == 'SB100Myr': E_HOT = E_SB100Myr
        else: raise ValueError('Invalid Source_HOT')
        if srcs['SOURCE_WRM'] == 'AGN': E_WRM = E_AGN
        elif srcs['SOURCE_WRM'] == 'ISRF': E_WRM = E_ISRF
        elif srcs['SOURCE_WRM'] == 'SB2Myr': E_WRM = E_SB2Myr
        elif srcs['SOURCE_WRM'] == 'SB10Myr': E_WRM = E_SB10Myr
        elif srcs['SOURCE_WRM'] == 'SB100Myr': E_WRM = E_SB100Myr
        else: raise ValueError('Invalid Source_WRM')
        if srcs['SOURCE_COO'] == 'AGN': E_COO = E_AGN
        elif srcs['SOURCE_COO'] == 'ISRF': E_COO = E_ISRF
        elif srcs['SOURCE_COO'] == 'SB2Myr': E_COO = E_SB2Myr
        elif srcs['SOURCE_COO'] == 'SB10Myr': E_COO = E_SB10Myr
        elif srcs['SOURCE_COO'] == 'SB100Myr': E_COO = E_SB100Myr
        else: raise ValueError('Invalid Source_COO')
        if srcs['SOURCE_CLD'] == 'AGN': E_CLD = E_AGN
        elif srcs['SOURCE_CLD'] == 'ISRF': E_CLD = E_ISRF
        elif srcs['SOURCE_CLD'] == 'SB2Myr': E_CLD = E_SB2Myr
        elif srcs['SOURCE_CLD'] == 'SB10Myr': E_CLD = E_SB10Myr
        elif srcs['SOURCE_CLD'] == 'SB100Myr': E_CLD = E_SB100Myr
        else: raise ValueError('Invalid Source_CLD')
        if srcs['SOURCE_CIR'] == 'AGN': E_CIR = E_AGN
        elif srcs['SOURCE_CIR'] == 'ISRF': E_CIR = E_ISRF
        elif srcs['SOURCE_CIR'] == 'SB2Myr': E_CIR = E_SB2Myr
        elif srcs['SOURCE_CIR'] == 'SB10Myr': E_CIR = E_SB10Myr
        elif srcs['SOURCE_CIR'] == 'SB100Myr': E_CIR = E_SB100Myr
        else: 
            raise ValueError('Invalid Source_CIR')

        result = {'E_CIR': E_CIR,
                  'E_COO': E_COO,
                  'E_CLD': E_CLD,
                  'E_WRM': E_WRM,
                  'E_HOT': E_HOT,
                  }

        #ipdb.set_trace()
        # Each emissivity returns:
        # {'wave':waveMod, 't_bb':T_bb, 'SilTot':eSilTotOut, 'SilCont':eSilContOut, 'AmoFeat':eAmoFeatOut,
        #    'FstFeat':eFstFeatOut, 'EnsFeat':eEnsFeatOut, 'Carb':eCarbOut}
        return result


    def load_grain_opacity(self):

        waveMod = self.waveMod

        inpars = self.inpars
        inopts = self.inopts
        tablePath = self.tablePath

        T_bb = self.T_bb

        # Load additional opacity sources and Draine/OHMc scaling factors
        scaleOHMc = np.genfromtxt(tablePath+'/opacity/ohmc_scale.txt', comments=';')
        if inopts['MODEL OPTIONS']['DRAINE_OR_OHMC'] != 'OHMc':
            scaleOHMc[:,1] = 1
        kIce3 = load_opacity(waveMod, tablePath+'opacity/'+opacity_tables['ICE3'])
        kIce6 = load_opacity(waveMod, tablePath+'opacity/'+opacity_tables['ICE6'])
        kHac = load_opacity(waveMod, tablePath+'opacity/'+opacity_tables['HAC'])
        kCOrv = load_opacity(waveMod, tablePath+'opacity/'+opacity_tables['CORV'])
        kCO2 = load_opacity(waveMod, tablePath+'opacity/'+opacity_tables['CO2'])
        kCrySi_233 = load_opacity(waveMod, tablePath+'opacity/crystallineSi_opacity_233.ecsv')

        # Temperature is set to 0 to get grain opacities
        kAbs, kExt = grain_opacity(waveMod, 0., scaleOHMc, tablePath, noPAH=False) #, cutoff='big'
        # The peaks at 8.5-11 um of the total (carbonaceous and silicate) opacities, which normalise them, on a grid of their own
        # [um], so that they don't depend on the spectrum's channels. The grid has waveMod's ends, so that grain_opacity
        # interpolates both from the same wavelengths
        wave_peak_window = np.concatenate(([waveMod[0]], np.linspace(8.5, 11., 251), [waveMod[-1]]))
        kAbs_peak_window, kExt_peak_window = grain_opacity(wave_peak_window, 0., scaleOHMc, tablePath, noPAH=False)

        # Consider absorption or absorption+scattering 
        Ext_or_Abs = inopts['MODEL OPTIONS']['EXTORABS']

        result = {'wave': waveMod,
                  'kIce3': kIce3,
                  'kIce6': kIce6,
                  'kHac': kHac,
                  'kCOrv': kCOrv,
                  'kCO2': kCO2,
                  'kCrySi_233': kCrySi_233,
                  'kAbs': kAbs,
                  'kExt': kExt,
                  'kAbsTot0': np.max(kAbs_peak_window['Carb'][1:-1] + kAbs_peak_window['SilAmoTot'][1:-1]),
                  'kExtTot0': np.max(kExt_peak_window['Carb'][1:-1] + kExt_peak_window['SilAmoTot'][1:-1]),
                  }

        # kExt returns
        # {'wave':wave, 't_bb':T_bb, 'SilCont':kExtSilCont,
        #           'SilAmoTot':kExtSilTot, 
        #           'SilAmoFeat':kExtAmoFeat,
        #           'SilFstFeat':kExtFstFeat,
        #           'SilEnsFeat':kExtEnsFeat,
        #           'Carb':kExtCarb}
        return result


    def get_sed(self):

        waveMod = self.waveMod

        tablePath = self.tablePath        

        source2Myr = sourceSED(waveMod, 'SB2Myr', tablePath, norm=True, Jy=True)[1]
        source10Myr = sourceSED(waveMod, 'SB10Myr', tablePath, norm=True, Jy=True)[1]
        source100Myr = sourceSED(waveMod, 'SB100Myr', tablePath, norm=True, Jy=True)[1]
        sourceStr = sourceSED(waveMod, 'ISRF', tablePath, norm=True, Jy=True)[1]
        sourceDsk = sourceSED(waveMod, 'AGN', tablePath, norm=True, Jy=True)[1]

        #ipdb.set_trace()
        result = {'source2Myr': source2Myr,
                  'source10Myr': source10Myr,
                  'source100Myr': source100Myr,
                  'sourceStr': sourceStr,
                  'sourceDsk': sourceDsk,
                 }

        return result


    def make_cont_profs(self):
        
        wave = self.wave
        flux = self.flux
        z = self.z
        
        inpars = self.inpars
        inopts = self.inopts

        # waveMod
        # -------
        waveMod = self.waveMod
        
        # wave0
        # -----
        # Read reference wavelength (wave0) of the continuum components together with 
        # PAH listed in the optfile and output reference wavelength dictionary, 
        # i.e., 'WAVE_CIR' -> 'CIR'
        wave0 = {}
        for key in inopts['REFERENCE WAVELENGTHS'].keys():
            keystr = str(key)
            wave0[keystr.split('_')[1]] = inopts['REFERENCE WAVELENGTHS'][key]
            
        # flux0
        # -----
        flux0 = reference_fluxes(wave, flux, wave0)
        
        # =================
        # Grain emissivity
        # =================
        grain_emissivity_dict = self.load_grain_emissivity()
        
        E_CIR = grain_emissivity_dict['E_CIR']
        E_COO = grain_emissivity_dict['E_COO']
        E_CLD = grain_emissivity_dict['E_CLD']
        E_WRM = grain_emissivity_dict['E_WRM']
        E_HOT = grain_emissivity_dict['E_HOT']
        
        # ========================================================================
        # Opacity profiles (kIce3, kIce6, kHac, kCOrv) & grain opacity (kAbs, kExt)
        # ========================================================================
        grain_opacity_dict = self.load_grain_opacity()
        
        kIce3 = grain_opacity_dict['kIce3']
        kIce6 = grain_opacity_dict['kIce6']
        kHac = grain_opacity_dict['kHac']
        kCOrv = grain_opacity_dict['kCOrv']
        kCO2 = grain_opacity_dict['kCO2']
        kCrySi_233 = grain_opacity_dict['kCrySi_233']
        kAbs = grain_opacity_dict['kAbs']
        kExt = grain_opacity_dict['kExt']
        
        # ========
        # Load SED
        # ========
        sed = self.get_sed()
        
        source2Myr = sed['source2Myr']
        source10Myr = sed['source10Myr']
        source100Myr = sed['source100Myr']
        sourceStr = sed['sourceStr']
        sourceDsk = sed['sourceDsk']
        
        #ipdb.set_trace()
        # ---
        cont_profs = {'waveMod':waveMod, # wavelength sampling
                      'wave0':wave0, 'flux0':flux0, # reference wavelengths and fluxes at those waves of continuum features
                      
                      'E_CIR':E_CIR, 'E_COO':E_COO, 'E_CLD':E_CLD, 'E_WRM':E_WRM, 'E_HOT':E_HOT, # dust emissivities
                      
                      'kIce3':kIce3, 'kIce6':kIce6, 'kHac':kHac, 'kCOrv':kCOrv, 'kCO2':kCO2, # molecules and non-amorphous dust opacity
                      'kCrySi_233': kCrySi_233, # crystalline silicate opacity
                      'kAbs':kAbs, 'kExt':kExt, # (Carb, Sil) grain opacity
                      'kAbsTot0':grain_opacity_dict['kAbsTot0'], 'kExtTot0':grain_opacity_dict['kExtTot0'], # their totals' peaks at 8.5-11 um
                      
                      'source100Myr':source100Myr, 'source10Myr':source10Myr, # SED
                      'source2Myr':source2Myr, 'sourceDSK':sourceDsk, 'sourceSTR':sourceStr, # SED
                      
                      #'pwaves':pwave, 'filters':pfilt, # photometry info
                      'pwaves':None, 'filters':None, # tmp - Don't consider photometry
                      
                      'Resolutions':self.instnames, # setting
                      'DoFilter':inopts['MODEL OPTIONS']['DOFILTER'], # setting
                      'ExtOrAbs':inopts['MODEL OPTIONS']['EXTORABS'], # setting
                      'FASTTEMP':inopts['FIT OPTIONS']['FASTTEMP'], # setting
                      'z': z,
        } 
        
        return cont_profs



class CAFE_cube_generator:

    def __init__(self, cube):

        self.cafe_dir = cube.cafe_dir
        self.cube = cube # = self at cafe.py

        if hasattr(cube, 'parcube'): self.parcube = cube.parcube

        
    def make_parcube(self, params):    

        self.params = params

        keys = list(self.params.keys())
        
        ini_parcube = np.full((len(keys), self.cube.ny, self.cube.nx), np.nan)
        primary_hdu = fits.PrimaryHDU() # What should we put in primary?
        
        parcube = fits.HDUList(primary_hdu)

        header = self.sky_header(self.cube.header)
        name_list = ['VALUE', 'STDERR', 'VARY', 'MIN', 'MAX']
        for name in name_list:
            globals()[name] = fits.ImageHDU(ini_parcube.copy(), name=name, header=header)
            parcube.append(globals()[name])
        
        # create Bin table to store EXPR and PARNAME
        #expr_arr = np.full((len(keys), self.ny, self.nx), '')
        #expr_rec = np.rec.array((expr_arr), formats='U24', names='expr')
        
        #expr = fits.BinTableHDU(data=expr_rec.copy(), name='EXPR')
        #expr = fits.FITS_rec(btbl_expr.copy(), name='EXPR')
        
        expr_arr = np.full((len(keys)), '')
        expr_tbl = [(i, k) for i, k in zip(np.arange(len(keys)), expr_arr)]
        expr_rec = np.rec.array(expr_tbl, formats='int16, U24', names='idx, expr')
        
        expr = fits.BinTableHDU(expr_rec.copy(), name='EXPR')
        parcube.append(expr)
        
        parname_tbl = [(i, k) for i, k in zip(np.arange(len(keys)), keys)]
        parname_rec = np.rec.array(parname_tbl, formats='int16, U32', names='idx, parname')

        parname = fits.BinTableHDU(parname_rec.copy(), name='PARNAME')
        parcube.append(parname)

        self.parcube = parcube
        
        return parcube
    
    
    @staticmethod
    def sky_header(header):
        """A copy of a cube's header without its third axis, for images and cubes whose planes are not the data's channels"""
        header = header.copy()
        for keyword in ['CRPIX3', 'CRVAL3', 'CDELT3', 'CTYPE3', 'CUNIT3', 'PC1_3', 'PC2_3', 'PC3_1', 'PC3_2', 'PC3_3']:
            header.remove(keyword, ignore_missing=True)
        header['WCSAXES'] = 2

        return header


    def make_profcube(self, inparfile, optfile, prof_names):    
 
        if hasattr(self, 'parcube') is False:
            raise AttributeError('The CAFE object does not have a parameter cube (parcube) yet. The spectrum has not been fitted or a preexisting parameter cube has not been loaded. Please use cafe.read_parcube_file() to load it from disk or use cafe.fit_spec() to fit a spectrum.')

        parnames = self.parcube['PARNAME'].data['parname']
        for prof_type, prof_label in prof_names.values():
            if prof_type == 'Feat' and not any(prof_label in parname for parname in parnames):
                raise ValueError(f"The feature {prof_label} is not in the parameter cube. Use s.parcube['PARNAME'].data['parname'] to list the available parameters")

        # The profiles are built once, on every channel where some fitted spaxel has data; the reference fluxes are each spaxel's own
        is_fitted = np.isfinite(self.parcube['VALUE'].data).any(axis=0)
        spaxel_waves = [mask_spec(self.cube, i, j)[0] for j, i in np.argwhere(is_fitted)]
        self.wave = np.unique(np.concatenate(spaxel_waves))
        placeholder_flux = np.ones(self.wave.size)
        self.spec = Spectrum(spectral_axis=self.wave*u.micron, flux=placeholder_flux*u.Jy, uncertainty=StdDevUncertainty(placeholder_flux), redshift=self.cube.z)

        prof_gen = CAFE_prof_generator(self.spec, inparfile, optfile, self.cube.phot_dict, cafe_path=self.cafe_dir)
        self.cont_profs = prof_gen.make_cont_profs()
        waveMod = self.cont_profs['waveMod']

        ini_profcube = np.full((len(waveMod), self.cube.ny, self.cube.nx), np.nan)            
        primary_hdu = fits.PrimaryHDU() # What should we put in primary?
        
        profcube = fits.HDUList(primary_hdu)

        header = self.sky_header(self.parcube['VALUE'].header)
        for prof_name, prof_pars in prof_names.items():
            globals()[prof_name] = fits.ImageHDU(ini_profcube.copy(), name=prof_name, header=header)
            profcube.append(globals()[prof_name])

            for i in range(self.cube.nx):
                for j in range(self.cube.ny):
                    if not is_fitted[j, i]: continue
                    spaxel_wave, spaxel_flux = mask_spec(self.cube, i, j)[:2]
                    self.cont_profs['flux0'] = reference_fluxes(spaxel_wave, spaxel_flux, self.cont_profs['wave0'])
                    params = parcube2parobj(self.parcube, x=i, y=j)
                    CompFluxes, CompFluxes_0, extComps, e0, tau0, vgrad = get_model_fluxes(params, self.wave, self.cont_profs, comps=True)
                    if prof_pars[0] == 'Comp':
                        profcube[prof_name].data[:, j, i] = CompFluxes[prof_pars[1]]
                    elif prof_pars[0] == 'Comp_0':
                        profcube[prof_name].data[:, j, i] = CompFluxes_0[prof_pars[1]]
                    
                    elif prof_pars[0] == 'Feat':
                        # VGRAD and the feature's Wave, Gamma and Peak; only VGRAD in a spaxel fitted without the feature, left as NaN
                        feat_params = {name: par for name, par in params.items() if name == 'VGRAD' or prof_pars[1] in name}
                        if len(feat_params) > 4: raise ValueError('More than one feature found. Make sure the name of the feature is unique')
                        gauss, drude, gauss_opc = get_feat_pars(feat_params, apply_vgrad2waves=True)
                    
                        if gauss[0].size > 0:
                            profcube[prof_name].data[:, j, i] = gauss_prof(waveMod, gauss, ext=extComps['extPAH'])
                        elif drude[0].size > 0:
                            profcube[prof_name].data[:, j, i] = drude_prof(waveMod, drude, ext=extComps['extPAH'])


        waves_tbl = [(i, k) for i, k in zip(np.arange(len(waveMod)), self.cont_profs['waveMod'])]
        waves_rec = np.rec.array(waves_tbl, formats='int16, float32', names='idx, wave')
        
        waves = fits.BinTableHDU(waves_rec.copy(), name='WAVE')
        profcube.append(waves)

        return profcube

    
    
    def pah_extinction(self, wavemap, inparfile, optfile):
        """The PAH component's extinction (observed over intrinsic flux) of each spaxel at its wavelength in wavemap [um]"""
        if inparfile is None or optfile is None:
            raise ValueError("The map of an observed flux needs the fit's inparfile and optfile. One corrected for extinction (extinction_corrected=True) does not")
        if np.isnan(wavemap).all(): return wavemap # no spaxel was fitted with the feature
        # The profiles are built once, around the map's wavelengths
        wave_min, wave_max = np.nanmin(wavemap), np.nanmax(wavemap)
        wave = np.linspace(0.99*wave_min, 1.01*wave_max, 100)
        placeholder_flux = np.ones(wave.size)
        spec = Spectrum(spectral_axis=wave*u.micron, flux=placeholder_flux*u.Jy, uncertainty=StdDevUncertainty(placeholder_flux))
        cont_profs = CAFE_prof_generator(spec, inparfile, optfile, None, cafe_path=self.cafe_dir).make_cont_profs()

        extinction = np.full(wavemap.shape, np.nan)
        for y, x in np.argwhere(np.isfinite(wavemap)):
            params = parcube2parobj(self.parcube, x=x, y=y)
            extComps = get_model_fluxes(params, wave, cont_profs, comps=True)[2]
            extinction[y, x] = np.interp(wavemap[y, x], cont_profs['waveMod'], extComps['extPAH'])

        return extinction


    def make_parmap(self, parname, inparfile=None, optfile=None, extinction_corrected=False, integrated_cont=False):
        """The map of parname (see cubemod.make_parmap) with its ERROR and SNR images"""

        if hasattr(self, 'parcube') is False:
            raise AttributeError('The spectrum is not fitted yet. Missing fitted result - parcube.')
        continuum_flx = parname[-4:] == '_FLX' and parname != 'PAH_FLX'
        if integrated_cont and not continuum_flx:
            raise ValueError('integrated_cont applies only to the continuum components (their _FLX): line and PAH fluxes are always integrated')
        if extinction_corrected and continuum_flx and not integrated_cont:
            raise ValueError("A continuum component's flux density at its reference wavelength is given observed only: extinction_corrected=True needs integrated_cont=True")

        # The flux of a PAH complex is the sum of its PAHs', NaN in a spaxel fitted with only part of them
        pah_names = [name[:-5] for name in self.parcube['PARNAME'].data['parname'] if name[0] == 'd' and name[-5:] == '_Wave'
                     and f"{pah_complex_name(float(name.split('_')[2])/1e4)}_Flux" == parname]
        if pah_names:
            parmaps = [self.make_parmap(pah_name+'_Flux', inparfile, optfile, extinction_corrected) for pah_name in pah_names]
            parmaps[0]['IMAGE'].data = sum(parmap['IMAGE'].data for parmap in parmaps)
            complex_error = np.sqrt(np.nansum([parmap['ERROR'].data**2 for parmap in parmaps], axis=0))
            parmaps[0]['ERROR'].data = np.where((complex_error == 0) | np.isnan(parmaps[0]['IMAGE'].data), np.nan, complex_error)
            parmaps[0]['SNR'].data = parmaps[0]['IMAGE'].data / parmaps[0]['ERROR'].data
            return parmaps[0]

        try:
            ind = self.parcube['PARNAME'].data['parname'].tolist().index(parname) # find the index (parameter) that matches the parname in the z dimension of the cube
        except:
            if 'Flux' or 'Sigma' or 'FWHM' in parname:
                try:
                    wave_parname = parname.replace(parname.split('_')[-1], 'Wave')
                    ind = self.parcube['PARNAME'].data['parname'].tolist().index(wave_parname)
                except:
                    #ipdb.set_trace()
                    raise ValueError("Parameter is not in parameter cube. Use s.parcube['PARNAME'].data['parname'] to list the available parameters")
            else:
                raise ValueError("Parameter is not in parameter cube or 'Flux', 'Sigma', or 'FWHM'. Use s.parcube['PARNAME'].data['parname'] to list the available parameters")

        # Each parameter's stored 1-sigma error: 0 for a parameter fixed in the fit, NaN in a spaxel fitted without error bars
        errors = self.parcube['STDERR'].data
        # A line's or PAH's relative errors of its wavelength and width
        with np.errstate(divide='ignore', invalid='ignore'): relative_errors = errors[ind:ind+2] / self.parcube['VALUE'].data[ind:ind+2]

        if 'Flux' in parname:
            if parname[0] == 'g' or parname[0] == 'o':
                flux_per_peak = np.sqrt(2.*np.pi) * const.c.to(u.micron/u.s) * u.Jy * self.parcube['VALUE'].data[ind+1]/2.35482 / (self.parcube['VALUE'].data[ind]*u.micron)
            elif parname[0] == 'd':
                flux_per_peak = np.pi / 2. * const.c.to(u.micron/u.s) * u.Jy * self.parcube['VALUE'].data[ind+1] / (self.parcube['VALUE'].data[ind]*u.micron)
            # Units of [W m^-2] per Jy of peak
            flux_per_peak = flux_per_peak.to(u.Watt/u.m**2).value
            if not extinction_corrected: flux_per_peak *= self.pah_extinction(self.parcube['VALUE'].data[ind], inparfile, optfile)
            parmap = flux_per_peak * self.parcube['VALUE'].data[ind+2]
            errmap = np.sqrt((flux_per_peak * errors[ind+2])**2 + parmap**2 * np.sum(relative_errors**2, axis=0))
            parmap_unit = 'W/m2'
        elif 'Sigma' in parname:
            parmap = self.parcube['VALUE'].data[ind+1] * self.parcube['VALUE'].data[ind] / 2.35482
            errmap = parmap * np.sqrt(np.sum(relative_errors**2, axis=0))
            parmap_unit = 'um'
        elif 'FWHM' in parname:
            parmap = self.parcube['VALUE'].data[ind+1] * self.parcube['VALUE'].data[ind]
            errmap = parmap * np.sqrt(np.sum(relative_errors**2, axis=0))
            parmap_unit = 'um'
        elif continuum_flx:
            comp_name = parname[:-4]
            wave0 = {key.split('_')[1]: reference_wave for key, reference_wave in cafeio.read_inifile(optfile)['REFERENCE WAVELENGTHS'].items()}
            if integrated_cont:
                # The component is integrated from the start of the starburst spectra's tables to the end of the grains' [um]
                wave = np.geomspace(0.0091, 1000., 5000)
                placeholder_flux = np.ones(wave.size)
                spec = Spectrum(spectral_axis=wave*u.micron, flux=placeholder_flux*u.Jy, uncertainty=StdDevUncertainty(placeholder_flux))
                cont_profs = CAFE_prof_generator(spec, inparfile, optfile, None, cafe_path=self.cafe_dir).make_cont_profs()
            parmap = self.parcube['VALUE'].data[ind].copy()
            # No error for an integrated flux, which depends strongly on the component's temperature and optical depth
            errmap = np.full(parmap.shape, np.nan) if integrated_cont else errors[ind].copy()
            for y, x in np.argwhere(np.isfinite(parmap)):
                spaxel_wave, spaxel_flux = mask_spec(self.cube, x, y)[:2]
                flux0 = reference_fluxes(spaxel_wave, spaxel_flux, wave0)
                if integrated_cont:
                    cont_profs['flux0'] = flux0
                    params = parcube2parobj(self.parcube, x=x, y=y)
                    CompFluxes, CompFluxes_0 = get_model_fluxes(params, wave, cont_profs, comps=True)[:2]
                    comp_flux = CompFluxes_0['f'+comp_name+'0'] if extinction_corrected else CompFluxes['f'+comp_name]
                    # From [Jy] to [W m^-2]
                    parmap[y, x] = 1e-26 * const.c.to(u.micron/u.s).value * np.trapezoid(comp_flux/CompFluxes['wave'], np.log(CompFluxes['wave']))
                else:
                    parmap[y, x] *= flux0[comp_name]
                    errmap[y, x] *= flux0[comp_name]
            parmap_unit = 'W/m2' if integrated_cont else 'Jy'
        else:
            parmap = self.parcube['VALUE'].data[ind]
            errmap = errors[ind]
            # The other parameters are dimensionless
            parmap_unit = {'Wave': 'um', 'Peak': '' if parname[0] == 'o' else 'Jy', 'VGRAD': 'km/s', 'TMP': 'K'}.get(parname.split('_')[-1], '')
        
        NAXIS1, NAXIS2 = parmap.shape
        hdu = fits.PrimaryHDU()
        header = self.sky_header(self.parcube['VALUE'].header)
        hdu_map = fits.ImageHDU(parmap, name='IMAGE', header=header)
        hdu_map.header['BUNIT'] = parmap_unit
        if parmap_unit == 'W/m2': hdu_map.header['EXTCORR'] = (extinction_corrected, 'Corrected for extinction (T) or observed (F)')
        # An error of 0 means that every parameter behind the value was fixed in the fit
        errmap = np.where(errmap == 0, np.nan, errmap)
        hdu_error = fits.ImageHDU(errmap, name='ERROR', header=hdu_map.header)
        hdu_snr = fits.ImageHDU(parmap/errmap, name='SNR', header=header)
        hdu_snr.header['BUNIT'] = ''

        parmap = fits.HDUList([hdu, hdu_map, hdu_error, hdu_snr])
        #hdulist.writeto(self.parcube_dir+self.result_file_name+'_'+parname+'_map.fits', overwrite=True)
        #hdulist.close()

        return parmap

        
def parobj2parcube(parobj, parcube, x=0, y=0):
    """
    Insert values in the Parameter object into an existing parcube
    
        Parameters
        ----------
        parobj: (Parameter object)
        parcube: (hdul)
        x, y: 
            spaxel coordinate    
    """

    # Check parobj is a Parameter object
    if not isinstance(parobj, lm.Parameters):
        raise TypeError("Input parobj should be a Parameter object")
    if not isinstance(parcube, fits.HDUList):
        raise TypeError("Input parcube should be a HDUList")

    for parname in parobj.keys():
        value = parobj[parname].value
        stderr = parobj[parname].stderr  # will keep nan if stderr is None
        vary = parobj[parname].vary  # will be 0 if vary is False or 1 if it's True
        vmin = parobj[parname].min
        vmax = parobj[parname].max
        expr = parobj[parname].expr  # 

        try:
            ind = parcube['PARNAME'].data['parname'].tolist().index(parname) # find the index (parameter) that matches the parname in the z dimension
        except:
            #ipdb.set_trace()
            raise ValueError('Parameter in parameter object is not in parameter cube, which should have all the parameters')
        else:
            for i, item in zip(['VALUE', 'STDERR', 'VARY', 'MIN', 'MAX'], [value, stderr, vary, vmin, vmax]):
                parcube[i].data[ind, y, x] = item
            parcube['EXPR'].data['expr'][ind] = expr
        
    return parcube



def parcube2parobj(parcube, x=0, y=0, init_parobj=None):
    """
    Turn parameters in parcube at a specific spaxel into a Parameter object
    
        Parameters
        ----------
        parcube: Parameter cube (hdul)
        x, y: Spaxel coordinate
        ini_parobj: Parameter object (lmfit parameters)
    
        If ini_parobj is provided the parcube parameters that are in ini_parobj will be injected in parobj
        and len(parobj) will have len(parobj) and not len(parcube)
    """

    if init_parobj is None:
        parobj = lm.Parameters()

        # Expressions are set once every parameter is in, since an expression can name a parameter that comes later in the parcube
        par_exprs = {}
        for z, parname in enumerate(parcube['PARNAME'].data['parname']):
            if np.isnan(parcube['VALUE'].data[z, y, x]) == False:
                vmin = parcube['MIN'].data[z, y, x]
                vmax = parcube['MAX'].data[z, y, x]
                value = parcube['VALUE'].data[z, y, x]
                stderr = None if np.isnan(parcube['STDERR'].data[z, y, x]) else parcube['STDERR'].data[z, y, x]
                vary = False if parcube['VARY'].data[z, y, x] == 0. else True
                expr = None if parcube['EXPR'].data['expr'][z] == 'None' else parcube['EXPR'].data['expr'][z]
                
                parobj.add(parname, value=value, vary=vary, min=vmin, max=vmax)
                parobj[parname].stderr = stderr
                if expr is not None: par_exprs[parname] = expr

        for parname, expr in par_exprs.items():
            parobj[parname].set(expr=expr)

    else:
        parobj = copy.copy(init_parobj)

        count=0
        for z, parname in enumerate(parcube['PARNAME'].data['parname']):
            try:
                ind = list(parobj.keys()).index(parname)
            except:
                continue
            else:
                if ~np.isnan(parcube['VALUE'].data[z, y, x]):
                    parobj[parname].min = parcube['MIN'].data[z, y, x]
                    parobj[parname].max = parcube['MAX'].data[z, y, x]
                    parobj[parname].value = parcube['VALUE'].data[z, y, x]
                    parobj[parname].stderr =  None if np.isnan(parcube['STDERR'].data[z, y, x]) else parcube['STDERR'].data[z, y, x]
                    parobj[parname].vary = False if parcube['VARY'].data[z, y, x] == 0. else True
                    parobj[parname].expr = None if parcube['EXPR'].data['expr'][z] == 'None' else parcube['EXPR'].data['expr'][z]
                else:
                    pass
                    #ipdb.set_trace()
                    #raise ValueError(parname+' in parcube is NaN')
                    
                count += 1

        if count != len(parobj.keys()):
            #ipdb.set_trace()
            raise ValueError('Some parameters in the parcube are missing in the ini_parjobj')

    return parobj



def parobj2df(parobj):
    """
        Convert a parameter object to a DataFrame
        """
    key_list = []
    value_list = []
    stderr_list = []
    
    for k in parobj.keys():
        value_list.append(parobj[k].value)
        stderr_list.append(parobj[k].stderr)
        
    df = pd.DataFrame({'parname': list(parobj.keys()), 
                       'value': value_list, 
                       'stderr': stderr_list})
    df.set_index('parname', inplace=True)
    
    return df


def parcube2df(parcube, x, y):
    """
        Convert a parameter object to a DataFrame
        """
    key_list = []
    value_list = []
    stderr_list = []
    
    for z, key in enumerate(parcube['PARNAME'].data['parname']):
        value_list.append(parcube['VALUE'].data[z,y,x])
        stderr_list.append(parcube['STDERR'].data[z,y,x])
        
    df = pd.DataFrame({'parname': list(parcube['PARNAME'].data['parname']), 
                       'value': value_list, 
                       'stderr': stderr_list})
    df.set_index('parname', inplace=True)
    
    return df
