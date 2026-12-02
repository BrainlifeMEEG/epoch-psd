<h1 align="center">Power Spectral Density of Epoched MEG/EEG Data</h1>

<p align="center">
  Computes the multitaper power spectral density of epoched MEG/EEG data for each channel type, saves it as TSV tables and plots it.
</p>

<p align="center">
  <a href="https://github.com/brainlife/abcd-spec"><img src="https://img.shields.io/badge/ABCD_Spec-v1.1-green.svg" alt="ABCD Spec v1.1"></a>
  <a href="https://doi.org/10.25663/brainlife.app.587"><img src="https://img.shields.io/badge/Brainlife-brainlife.app.587-blue.svg" alt="Run on brainlife.io"></a>
  <a href="license.txt"><img src="https://img.shields.io/badge/License-AGPL--3.0-lightgrey.svg" alt="License"></a>
</p>

## At a glance

<!-- brainlife-app:begin (generated from the App manifest; edit the manifest, not this block) -->

> **Computes the multitaper power spectral density of epoched MEG/EEG data for each channel type, saves it as TSV tables and plots it.**

Calls `Epochs.compute_psd(method='multitaper')` separately for the EEG, gradiometer and magnetometer channels present in the data, averages the PSD over epochs and converts it to dB (EEG in µV²/Hz, gradiometers in (fT/cm)²/Hz, magnetometers in fT²/Hz). It saves one TSV table per channel type (channels × frequencies), a plot of these PSDs (`psd_computed.png`) and the MNE-Python PSD plot of all data channels (`psd_mne.png`); `product.json` shows the two plots. Use it to inspect the spectrum of epoched data. It needs an epoched `.fif` file with at least two of the channel types EEG, gradiometers and magnetometers (see Limitations).

| | |
|---|---|
| **Inputs** | `neuro/meeg/mne/epochs` |
| **Outputs** | `neuro/meeg/psd` · `raw` |
| **Container** | `brainlifemeeg/mne:1.12.1` |
| **Resources** | 8 CPUs · 0.17 h walltime |
| **Run it** | [doi.org/10.25663/brainlife.app.587](https://doi.org/10.25663/brainlife.app.587) |

#### Inputs

| Input | Datatype | Required | Description |
|---|---|---|---|
| `epo` | `neuro/meeg/mne/epochs` (tag `epochs`) | yes | Epoched MEG/EEG data (`epo.fif`). |

#### Outputs

| Output | Datatype | Description |
|---|---|---|
| `out_psd_eeg` | `neuro/meeg/psd` (tags `psd`, `eeg`, `epoched`) | PSD of the EEG channels in dB (`psd.tsv`), written only if the data contain EEG channels. |
| `out_psd_grad` | `neuro/meeg/psd` (tags `psd`, `grad`, `epoched`) | PSD of the gradiometers in dB (`psd.tsv`), written only if the data contain gradiometers. |
| `out_psd_mag` | `neuro/meeg/psd` (tags `psd`, `mag`, `epoched`) | PSD of the magnetometers in dB (`psd.tsv`), written only if the data contain magnetometers. |
| `out_figs` | `raw` (tags `psd_image`, `epoched`) | PSD plots: computed PSD per channel type (`psd_computed.png`) and MNE-Python PSD plot (`psd_mne.png`). |

<details>
<summary><b>Parameters</b> (9)</summary>

| Parameter | Type | Default | Description |
|---|---|---|---|
| `fmin` | number | `required` | Lower frequency bound (Hz) of the PSD. A blank value stops the App with an error message in `product.json`. |
| `fmax` | number | `required` | Upper frequency bound (Hz) of the PSD. A blank value stops the App with an error message in `product.json`. |
| `tmin` | number | `required` | Start time (s) of the window of each epoch used for the PSD. Blank means the start of the epoch; `0` is treated like blank. |
| `tmax` | number | `required` | End time (s) of the window of each epoch used for the PSD. Blank means the end of the epoch; `0` is treated like blank. |
| `bandwidth` | number | `required` | Bandwidth (Hz) of the multitaper windowing function. Blank (`None`) uses the MNE default. |
| `adaptive` | boolean | `required` | Use adaptive weights to combine the tapered spectra into the PSD (slower). Blank behaves as `false`. |
| `low_bias` | boolean | `required` | Only use tapers with more than 90% spectral concentration within the bandwidth. Blank behaves as `false`. |
| `normalization` | enum | `required` | `length` (PSD normalised by the length of the signal) or `full` (also normalised by the sampling rate, as in nitime). A blank value is rejected by MNE (`ValueError`). |
| `proj` | boolean | `required` | Apply the SSP projection vectors to the data before computing the PSD. Blank behaves as `false`. |

</details>

<!-- brainlife-app:end -->

## Running the App

### On brainlife.io

1. Open the App at [doi.org/10.25663/brainlife.app.587](https://doi.org/10.25663/brainlife.app.587).
2. Select the input `epo`: a `neuro/meeg/mne/epochs` dataset from your project.
3. Set the frequency range `fmin` and `fmax`, and optionally the time window `tmin` and `tmax` and the multitaper parameters.
4. Press **Execute**.
5. The PSD tables (`psd.tsv`, one per channel type) and the two PSD plots are saved to your project.

### Locally

You need Singularity/Apptainer, which pulls the image `brainlifemeeg/mne:1.12.1` named in `main`.

1. Clone the App with its `brainlife_utils` submodule:

   ```bash
   git clone --recurse-submodules --branch v1.0 https://github.com/BrainlifeMEEG/epoch-psd.git
   cd epoch-psd
   ```

2. Create a `config.json` with the input path and the parameters:

   ```bash
   cat > config.json <<'EOF'
   {
       "epo": "/path/to/sub-01_task-example_epo.fif",
       "fmin": 0,
       "fmax": 40,
       "tmin": null,
       "tmax": null,
       "bandwidth": null,
       "adaptive": false,
       "low_bias": true,
       "normalization": "length",
       "proj": false
   }
   EOF
   ```

3. Run the App:

   ```bash
   ./main
   ```

   The tables are written to `out_psd_eeg/`, `out_psd_grad/` and `out_psd_mag/` and the plots to `out_figs/`; `product.json` is written to the current directory.

## Configuration Parameters

The input path is the config key `epo` (an epoched `.fif` file); a missing or blank `epo`, `fmin` or `fmax` stops the App with an error message in `product.json`. The other keys are the multitaper parameters below. The App reads every one of them directly, so each must be present in `config.json` (an absent key raises a `KeyError`), and `load_config()` converts blank strings to `None` before use; the `config.json` shipped with the App holds example values, not defaults. A blank value works for `tmin`, `tmax` and `bandwidth`, and for `adaptive`, `low_bias` and `proj`, where it behaves as `false`; a blank `normalization` is rejected by MNE.

| key | type | default | description |
|---|---|---|---|
| `fmin` | number | `required` | Lower frequency bound (Hz) of the PSD. A blank value stops the App with an error message in `product.json`. |
| `fmax` | number | `required` | Upper frequency bound (Hz) of the PSD. A blank value stops the App with an error message in `product.json`. |
| `tmin` | number | `required` | Start time (s) of the window of each epoch used for the PSD. Blank means the start of the epoch; `0` is treated like blank. |
| `tmax` | number | `required` | End time (s) of the window of each epoch used for the PSD. Blank means the end of the epoch; `0` is treated like blank. |
| `bandwidth` | number | `required` | Bandwidth (Hz) of the multitaper windowing function. Blank (`None`) uses the MNE default. |
| `adaptive` | boolean | `required` | Use adaptive weights to combine the tapered spectra into the PSD (slower). Blank behaves as `false`. |
| `low_bias` | boolean | `required` | Only use tapers with more than 90% spectral concentration within the bandwidth. Blank behaves as `false`. |
| `normalization` | enum | `required` | `length` (PSD normalised by the length of the signal) or `full` (also normalised by the sampling rate, as in nitime). A blank value is rejected by MNE (`ValueError`). |
| `proj` | boolean | `required` | Apply the SSP projection vectors to the data before computing the PSD. Blank behaves as `false`. |

## Technical Details

For each of the channel types EEG, gradiometers and magnetometers that the epochs contain, the App picks those channels and calls `Epochs.compute_psd(method='multitaper', ...)` with the parameters above, then averages the PSD over epochs and converts it to dB (`10·log10`) in µV²/Hz (EEG), (fT/cm)²/Hz (gradiometers) or fT²/Hz (magnetometers). The result is saved as a TSV table with channels as rows and frequencies as columns. Other channel types (for example EOG, ECG or stimulus channels) are not included in the tables or in `psd_computed.png`. `psd_mne.png` is the MNE-Python `Spectrum.plot` of all data channels, in dB with a linear frequency axis. The `out_psd_*` directories are created for all three channel types, so a directory stays empty when the data hold no channels of that type.

## Limitations

- `psd_computed.png` has one panel per channel type, and the plotting code needs at least two of the types EEG, gradiometers and magnetometers. With epochs that hold exactly one of them (for example EEG-only epochs), the App stops with a `TypeError` after writing that type's `psd.tsv`, and no `product.json` is produced. With none of the three types it also fails.
- The multitaper PSD is computed with one job (`n_jobs=1`); `adaptive` weighting can be slow on large data sets.

## Citing

If you use this App, please cite it, the software it builds on and brainlife.io:

- Power Spectral Density of Epoched MEG/EEG Data. brainlife.io App. [doi:10.25663/brainlife.app.587](https://doi.org/10.25663/brainlife.app.587)
- Gramfort A, et al. MEG and EEG data analysis with MNE-Python. Front Neurosci 7(267):1-13 (2013). [doi:10.3389/fnins.2013.00267](https://doi.org/10.3389/fnins.2013.00267)
- Hayashi S, Caron BA, Heinsfeld AS, et al. brainlife.io: a decentralized and open-source cloud platform to support neuroscience research. *Nature Methods* 21:809–813 (2024). [doi:10.1038/s41592-024-02237-2](https://doi.org/10.1038/s41592-024-02237-2)
- Avesani P, McPherson B, Hayashi S, et al. The open diffusion data derivatives, brain data upcycling via integrated publishing of derivatives and reproducible open cloud services. *Scientific Data* 6:69 (2019). [doi:10.1038/s41597-019-0073-y](https://doi.org/10.1038/s41597-019-0073-y)

## Authors

- Guiomar Niso (https://github.com/guiomar)

## Funding

[![Wellcome-226486/Z/22/Z](https://img.shields.io/badge/Wellcome-226486%2FZ%2F22%2FZ-purple.svg)](https://wellcome.org/)
[![NIH-NINDS-U24NS140384](https://img.shields.io/badge/NIH_NINDS-U24NS140384-green.svg)](https://reporter.nih.gov/project-details/11261037)
[![NIH-NINDS-UM1NS132207](https://img.shields.io/badge/NIH_NINDS-UM1NS132207-green.svg)](https://reporter.nih.gov/project-details/11411328)
[![NIH-NIBIB-R01EB029272](https://img.shields.io/badge/NIH_NIBIB-R01EB029272-green.svg)](https://reporter.nih.gov/project-details/10262925)
[![NIH-NIBIB-R01EB030896](https://img.shields.io/badge/NIH_NIBIB-R01EB030896-green.svg)](https://reporter.nih.gov/project-details/10428625)
[![NIH-NIMH-R01MH126699](https://img.shields.io/badge/NIH_NIMH-R01MH126699-green.svg)](https://reporter.nih.gov/project-details/10460628)
[![NIH-NIDCD-R01DC020088](https://img.shields.io/badge/NIH_NIDCD-R01DC020088-green.svg)](https://reporter.nih.gov/project-details/11140284)
[![NSF-BCS-1734853](https://img.shields.io/badge/NSF_BCS-1734853-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=1734853)
[![NSF-BCS-2203524](https://img.shields.io/badge/NSF_BCS-2203524-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2203524)
[![NSF-IIS-1636893](https://img.shields.io/badge/NSF_IIS-1636893-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=1636893)
[![NSF-OAC-2148729](https://img.shields.io/badge/NSF_OAC-2148729-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2148729)
[![NSF-IIS-1912270](https://img.shields.io/badge/NSF_IIS-1912270-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=1912270)
[![NSF-IIS-2148700](https://img.shields.io/badge/NSF_IIS-2148700-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=2148700)
[![NSF-OAC-1916518](https://img.shields.io/badge/NSF_OAC-1916518-blue.svg)](https://www.nsf.gov/awardsearch/showAward?AWD_ID=1916518)
[![ANR-20-NEUC-0004](https://img.shields.io/badge/ANR-20--NEUC--0004-orange.svg)](https://anr.fr/Project-ANR-20-NEUC-0004/)

<sub>brainlife.io, which runs this App, is publicly funded by Wellcome, the U.S. National Institutes of Health and the U.S. National Science Foundation; acknowledging that support helps keep it running. These Apps were also supported by the French Agence Nationale de la Recherche (ANR-20-NEUC-0004).</sub>

## License

Copyright (c) 2026 MEEG Brainlife team. Licensed under AGPL-3.0, see [license.txt](license.txt).
