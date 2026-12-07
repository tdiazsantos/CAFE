# CRETA: The CAFE Region Extraction Tool Automaton

## Introduction

CRETA is a spectral extraction tool for astronomical IFU cubes obtained with JWST. It has two different modes: single region (line of sight) and grid extractions. CRETA also provides a rich set of preprocessing options and extractions that can be customized via parameter files. 

 ![picture alt](https://github.com/roumpakis/CRETA/blob/main/Images/22.png?raw=true "CRETA")

### Files & Folders Description
| Filename    |Description |
|--------------|:-----|
| creta.py              | Contains main functionality of CRETA, the only object that user will interact with |   
| cube_handler.py       | Represents the information associated with each sub-band/cube |
| cube_preproc.py       | Class with functionalities |
| UserAPI.py            | Class for file handling |   
| mylmfit2dfun.py       | Function to perform fitting tasks  |   
| single_params.txt     | Text file that contains parameters for single extraction |
| grid_params.txt       | Text file that contains parameters for grid extraction |

| Folder    |Description |
|--------------|:-----|
| Data              | Contains data .fits files  |   
| PSFs              | Contains PSF fits files|
| PSF_infaps        | Infinite Flux per PSF sub band  |   
| PSF_centroids_sky | Centroids of PSF sub bands in sky coordinates |
| PSF_Centroids     | Centroids of PSF sub bands in pixel coordinates |
| extractions       | Folder where CRETA saves output files by default |

### How to run it
1. Create a ```cube_cp``` object that gives access to both extraction options:
```python 
c = creta()
```

2. Extraction with default options. Run a single region extraction with ```singleExtraction``` or a grid extraction with ```gridExtraction```. The parameters for the extractions are read from the parameter file(s):
```python 
c.singleExtraction()
c.gridExtraction()
```

### Parameter files

Single Extraction parameters:

```cubes```: NIRSpec/IFU and/or MIRI/MRS cubes to perform the extraction from.<br/>
```user_r_ap```: Radius of the circular aperture [arcsec].<br/>
```user_ra```: Center RA coordinates [hh:mm:ss or degrees].<br/>
```user_dec```: Center Dec coordinates [dd:mm:ss or degrees].<br/>
```point_source```: Point source or extended source (cylinder) extraction. A point source gets a cone in the MIRI cubes and a cylinder in the NIRSpec cubes (see ```lambda_ap```).<br/>
```lambda_ap```: When point source extractions, the reference wavelength for the aperture radius [um]. In the MIRI cubes the radius scales with the PSF's FWHM, so the aperture stays a fixed number of FWHM: FWHM = 0.033" (lambda/um) + 0.106" (Law et al. 2023), which needs ```lambda_ap``` within MIRI MRS (from 4.9 um). The NIRSpec cubes have no FWHM law: their radius is ```user_r_ap``` at every wavelength. Ignored otherwise.<br/>
```apperture_correction```: Whether to perform aperture correction.<br/>
```centering```: Whether to center the extraction on the source. The cubes of each instrument are centered on their own data: a centroid in a 11x11 pixel box around the user given coordinates, with the box re-placed on the centroid until the centroid moves by less than 0.1 pixel. The MIRI and the NIRSpec cubes are then extracted at their own positions, and CRETA reports the NIRSpec - MIRI offset (printout, csv header, metadata and ```_cube.fits``` header).<br/>
```lambda_cent_miri```, ```lambda_cent_nirspec```: When centering is requested, the wavelengths at which the MIRI and the NIRSpec cubes are centered [um]; each is needed only when that instrument's cubes are extracted. Ignored otherwise.<br/>
```nirspec_offset```: Without centering, the NIRSpec - MIRI offset [arcsec east, arcsec north] by which the NIRSpec extraction position is moved from the user given coordinates, such as the offset CRETA reports for a centered extraction of the field's main source. Default 0, 0; it must be 0, 0 with centering.<br/>
```background```: Whether to perform a background annulus subtraction prior to aperture photometry.<br/>
```r_ann_in```: When background subtraction is requested, the inner radius of the annulus [arcsec]. For a point source it is set at ```lambda_ap```, scales like the aperture, and moves inward in any plane where the ring would leave the largest circle around the source inside the cube's field, but never inside the aperture (such a plane gets a NaN background). Ignored otherwise.<br/>
```width```: When background subtraction is requested, the width of the annulus [arcsec], the same at every wavelength; it must be > 0 for a point source. Ignored otherwise.<br/>
```stitch_check```: Whether a band-to-band stitching ratio outside 0.5-2 stops the extraction with an error (True, the default) or only prints a warning (False). A ratio with S/N below 3, or one that cannot be measured (the bands do not overlap, or one has no valid data in the overlap) and is set to 1, prints a warning either way.<br/>
```aperture_type```:  Aperture type: 0 for Circular, 1 for Rectangular.<br/>
```convolve:```:  Not currently supported. Whether to onvolve the cubes to a given resolution (PSF size at a given wavelength).<br/>

---

Grid Extraction parameters:

```cubes```: NIRSpec/IFU and/or MIRI/MRS cubes to perform the extraction from.<br/>
```user_ra```: Center RA coordinates [degrees].<br/>
```user_dec```: Center Dec coordinates [degrees].<br/>
```user_center```: Use the user-defined center. Otherwise the center will be set to the FOV center of the last cube.<br/>
```centering```: With ```user_center```, whether to center the grid on the source. As in the single extraction, the cubes of each instrument are centered on their own data around the user given coordinates. Each instrument's cubes are then extracted on the same grid of spaxels, centered on that instrument's position, and CRETA reports the NIRSpec - MIRI offset (printout, metadata and ```_cube.fits``` header). The positions written to the outputs are those of the MIRI grid (the NIRSpec grid's without MIRI cubes).<br/>
```lambda_cent_miri```, ```lambda_cent_nirspec```: When centering is requested, the wavelengths at which the MIRI and the NIRSpec cubes are centered [um]; each is needed only when that instrument's cubes are extracted. Ignored otherwise.<br/>
```nirspec_offset```: Without centering, the NIRSpec - MIRI offset [arcsec east, arcsec north] by which the NIRSpec grid is moved from the user given coordinates (or from the cube center without ```user_center```). Default 0, 0; it must be 0, 0 with centering.<br/>
```nx_steps```: Number of grid points in X coordinate. Use -1 value for default option.<br/>
```ny_steps```: Number of grid points in Y coordinate. Use -1 value for default option. <br/>
```spax_size```: Size of the box side used for extraction at each grid point. Use -1 value for defalut option, which is the same size as the distance between two points.<br/>
```step_size:```: Distance between two grid points. Use -1 for default option, which is the pixel scale of the longest wavelength cube.<br/>
```stitch_check```: As in the single extraction, for every spaxel: a band-to-band stitching ratio outside 0.5-2 stops the extraction with an error that names the spaxel (True, the default) or only prints a warning (False). A ratio with S/N below 3, or one that cannot be measured and is set to 1, prints a warning either way.<br/>
```convolve:```:  Not currently supported. Whether to onvolve the cubes to a given resolution (PSF size at a given wavelength).<br/>

---
#### Single Extraction Parameters
| Parameter    | Default Value | Data Type |
|--------------|------:|-----------:|
| cubes                |   None |    list|
| user_ra              |  0     |   float|
| user_dec             |  0     |   float|
| user_r_ap            | [0.25] |    list|
| point_source         | True   |    bool|
| lambda_ap            |  5     |   float|
| apperture_correction |  False |    bool|
| centering            |  False |    bool|
| lambda_cent_miri     |   None |   float|
| lambda_cent_nirspec  |   None |   float|
| nirspec_offset       |   0, 0 |    list|
| background           |  False |    bool|
| r_ann_in             |   None |   float|
| ann_width            |   None |   float|
| stitch_check         |   True |    bool|
| aperture_type        |      0 |     int|
| convolve             | False |     bool|


#### Grid Extraction Parameters
| Parameter    | Default Value | Data Type |
|--------------|------:|-----------:|
| cubes                | False |     bool|
| user_ra              |  0    |    float|
| user_dec             |  0    |    float|
| user_center          | True  |     bool|
| centering            | False |     bool|
| lambda_cent_miri     |  None |    float|
| lambda_cent_nirspec  |  None |    float|
| nirspec_offset       |  0, 0 |     list|
| nx_steps             | -1    |      int|
| ny_steps             | -1    |      int|
| spax_size            | -1    |    float|
| step_size            | -1    |    float|
| stitch_check         | True  |     bool|
| convolve             | False |     bool|






