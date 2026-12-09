from setuptools import setup, find_packages

setup(
    name='CAFE',
    version='1.1.0',    
    url='',
    author='Thomas Lai, Tanio Diaz-Santos, Luke Finnerty, and the GOALS Team',
    author_email='goals.lirg.survey',
    license='GPL-3',
    long_description='Astronomical spectroscopy decomposition.',

    packages=find_packages(),

    include_package_data = True,

    data_files=[
        ('./CAFE', []),
        ('./CRETA/data', []),
    ],

    install_requires=[
        'asdf>=3.2.0',
        'astropy>=6.1.0',
        'lmfit>=1.3.0',
        'matplotlib>=3.8.4',
        'numpy>=2.0.0',
        'pandas>=2.2.2',
        'photutils>=3.1.0',
        'scikit-learn>=1.4.2',
        'scipy>=1.13.0',
        'specutils>=2.0.0',
        'threadpoolctl>=3.0.0'
    ]
)
