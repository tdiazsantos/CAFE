#!/usr/bin/env python3

import numpy as np
import numpy.ma as ma
#import ipdb

def fitting_levels(ind_seq, ref_ind_seq):
    """The spaxels (y,x) by fitting level, from get_fit_sequence's fitting order (ind_seq) and parents (ref_ind_seq) alone:
    level 1 holds the starting spaxels (their own parents), each later level the spaxels whose parent is in the level before,
    each level in fitting order"""
    spaxel_levels = {}
    for spaxel in zip(ind_seq[0], ind_seq[1]):
        parent = (ref_ind_seq[0, spaxel[0], spaxel[1]], ref_ind_seq[1, spaxel[0], spaxel[1]])
        spaxel_levels[spaxel] = 1 if parent == spaxel else spaxel_levels[parent] + 1
    return [[spaxel for spaxel in spaxel_levels if spaxel_levels[spaxel] == level] for level in range(1, max(spaxel_levels.values()) + 1)]


def get_fit_sequence(image, brightness_ind_seq=None, sorting_seq='brightness', neighbor_dist=1.5, verbose=True, **kwargs):
        
        if verbose == True: print('Generating fitting sequence. Mode:',sorting_seq)

        image_copy = image.copy()
        # If the image is not masked then 
        if not isinstance(image_copy, np.ma.MaskedArray):
            image_copy = ma.masked_array(image_copy)
            image_copy.mask = False
            image_copy.fill_value = np.nan
            image_copy[image <= 0.] = ma.masked

        brightness_image = image_copy.copy()
                
        # Store the 2D indices of the (masked) brightness image ranked from max to min brightness
        if brightness_ind_seq == None: brightness_ind_seq = np.unravel_index(np.flip(brightness_image.argsort(axis=None,endwith=False)), brightness_image.shape)
        if brightness_image.mask[brightness_ind_seq[0][0], brightness_ind_seq[1][0]] == True: raise ValueError('The first element of the sequence is masked, which is a bad thing.')
        #snr_nunmasked = snr_image.count(axis=None)
        
        # Initialize dictionary containing a matrix that will store, in each pixel, the indices of the spaxel
        # to be used for the parameter initialization, as well as a tracking image used to know what spaxels
        # have been already "fitted" in previous steps
        param_ind_seq = {'parini_spx_ind': np.full((2,)+brightness_image.shape, -99), 'track': np.full(brightness_image.shape, False)}
        
        
        if sorting_seq == 'brightness':
            print('Brightness sequence selected')
                
            x, y = np.meshgrid(np.arange(brightness_image.shape[1]), np.arange(brightness_image.shape[0]))
            
            # For each spaxel
            for brightness_ind in zip(brightness_ind_seq[0], brightness_ind_seq[1]): # (y,x)
                
                if brightness_image.mask[brightness_ind] == False:
                    # First spaxel
                    if brightness_ind == (brightness_ind_seq[0][0], brightness_ind_seq[1][0]):
                        ind_seq = (np.array([brightness_ind[0]]), np.array([brightness_ind[1]]))
                        param_ind_seq['parini_spx_ind'][:,brightness_ind[0],brightness_ind[1]] = brightness_ind
                        param_ind_seq['track'][brightness_ind] = True
                    else:
                        # Mask with closest neighbors
                        neighbors = np.sqrt((x-brightness_ind[1])**2 + (y-brightness_ind[0])**2) <= neighbor_dist
                        # Mask with closest neighbors that have been already fitted
                        fitted_neighbor_inds = np.logical_and(param_ind_seq['track'], neighbors)
                        # If there is any
                        if fitted_neighbor_inds.any():
                            # Chose the brightest one
                            brightness_image[~fitted_neighbor_inds] = ma.masked
                            brightest_fitted_neighbor_ind = np.where(brightness_image == ma.max(brightness_image))
                            brightness_image.mask = image_copy.mask #if isinstance(image, np.ma.MaskedArray) else False 
                        else:
                            # Chose the first (brightest) spaxel in the image
                            brightest_fitted_neighbor_ind = (np.array([brightness_ind_seq[0][0]]), np.array([brightness_ind_seq[1][0]]))
                            ## Assign its own index
                            #max_snr_fitted_neighbor_ind = (np.array([snr_ind[0]]), np.array([snr_ind[1]]))
                        # Assign the indices to the sequence
                        ind_seq = np.concatenate((ind_seq, (np.array([brightness_ind[0]]),np.array([brightness_ind[1]]))), axis=1)
                        param_ind_seq['parini_spx_ind'][:,brightness_ind[0],brightness_ind[1]] = np.concatenate(brightest_fitted_neighbor_ind)
                        param_ind_seq['track'][brightness_ind] = True
        
            # Returns the indices of the brightness-sorted image, and the initiaziation indices of each spaxel
            return (ind_seq[0],ind_seq[1]), param_ind_seq['parini_spx_ind'].astype(int) # (y,x)
        
        
        elif sorting_seq == 'squared_spiral':
            print('Squared spiral sequence selected')
            
            # Square spiral around the brightest spaxel, as if the image had no edges: legs of 1, 1, 2, 2, 3, 3, ... steps towards
            # +y, +x, -y and -x in turn (clockwise as the image is displayed with x to the right and y up), skipping positions
            # outside the image, until every spaxel of the image has been reached
            y, x = brightness_ind_seq[0][0], brightness_ind_seq[1][0]
            spiral_y, spiral_x = [y], [x]
            step_directions = [(1, 0), (0, 1), (-1, 0), (0, -1)] # (dy, dx) of a step towards +y, +x, -y and -x
            leg_number = 0
            while len(spiral_y) < brightness_image.size:
                dy, dx = step_directions[leg_number % 4]
                for _ in range(leg_number // 2 + 1):
                    y, x = y + dy, x + dx
                    if 0 <= y < brightness_image.shape[0] and 0 <= x < brightness_image.shape[1]:
                        spiral_y.append(y)
                        spiral_x.append(x)
                leg_number += 1
            
            # Now call the sequencer to trim masked spaxels and assign initial spaxels based on brightness
            return get_fit_sequence(image, brightness_ind_seq=(np.array(spiral_y), np.array(spiral_x)), sorting_seq='brightness', neighbor_dist=neighbor_dist, verbose=False, **kwargs)

        elif sorting_seq in ('distance', 'round_spiral'):
            # Every spaxel's offset from the brightest spaxel, and its angle from +y, clockwise as the image is displayed with x
            # to the right and y up
            dy, dx = np.indices(brightness_image.shape).reshape(2, -1) - np.array([[brightness_ind_seq[0][0]], [brightness_ind_seq[1][0]]])
            angle_from_y = np.mod(np.arctan2(dx, dy), 2*np.pi)
            if sorting_seq == 'distance':
                print('Distance sequence selected')
                # By distance (its exact square), then by angle
                pattern_order = np.lexsort((angle_from_y, dy**2 + dx**2))
            else:
                print('Round spiral sequence selected')
                # By annulus (the distance rounded to the nearest whole spaxel), then by angle
                pattern_order = np.lexsort((angle_from_y, np.rint(np.hypot(dy, dx))))
            
            # Now call the sequencer to trim masked spaxels and assign initial spaxels based on brightness
            return get_fit_sequence(image, brightness_ind_seq=np.unravel_index(pattern_order, brightness_image.shape), sorting_seq='brightness', neighbor_dist=neighbor_dist, verbose=False, **kwargs)

        else:
            raise ValueError(f"Unknown sorting_seq {sorting_seq!r}; use 'brightness', 'squared_spiral', 'distance' or 'round_spiral'")



