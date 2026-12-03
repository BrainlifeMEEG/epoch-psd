"""
Compute power spectral density (PSD) of epoched data.

This app loads epoched MNE data and computes PSD per channel type
(EEG/gradiometers/magnetometers) via multitaper estimation, saving TSV
tables and PSD plots.

Inputs:
    - epo: Path to epoched MNE data (.fif)
    - fmin, fmax: Frequency range
    - tmin, tmax: Optional time range
    - bandwidth, adaptive, low_bias, normalization: Multitaper PSD parameters
    - proj: Whether to apply SSP projectors

Outputs:
    - out_psd_eeg/psd.tsv, out_psd_grad/psd.tsv, out_psd_mag/psd.tsv: Per-channel-type PSD tables
    - out_figs/psd_computed.png: Computed PSD plot
    - out_figs/psd_mne.png: MNE PSD plot
    - product.json: Metadata about the computed PSD
"""

# Copyright (c) 2026 brainlife.io
#
# Author: Guiomar Niso

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'brainlife_utils'))

# Standard imports
import mne
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Import shared utilities
from brainlife_utils import (
    load_config,
    setup_matplotlib_backend,
    ensure_output_dirs,
    create_product_json,
    add_info_to_product,
    add_image_to_product,
    require_config_keys
)

# Set up matplotlib for headless execution
setup_matplotlib_backend()

# Ensure output directories exist
ensure_output_dirs('out_psd_eeg', 'out_psd_grad', 'out_psd_mag', 'out_figs')

# Load configuration
config = load_config()
require_config_keys(config, ['epo', 'fmin', 'fmax'])

# == LOAD DATA ==
fname = config['epo']
epochs = mne.read_epochs(fname)

# == GET CONFIG VALUES ==
fmin = config['fmin']
fmax = config['fmax']
# Advanced parameters
tmin = config.get('tmin')
tmax = config.get('tmax')

bandwidth = config['bandwidth']
adaptive = config['adaptive']
low_bias = config['low_bias']
normalization = config['normalization']
proj = config['proj']
n_jobs = 1
picks = None

# == COMPUTE PSD ==

# psd shape from EpochsSpectrum.get_data(): Nepochs x Nchannels x Nfreqs

# Types of channels in the data
# e.g. ['ecg', 'eog', 'grad', 'mag', 'eeg','misc', 'stim']
ch_types = np.unique(epochs.get_channel_types())

psd_paths = []

if picks == None:

    # FIGURE 1
    # Number of subplots: one per channel type present
    bb = 0
    for i in ['grad', 'mag', 'eeg']:
        if i in ch_types: bb = bb + 1
    if bb == 0:
        product_items = []
        add_info_to_product(product_items,
                            f'No EEG, gradiometer or magnetometer channels in the epochs (channel types: {list(ch_types)})',
                            'error')
        create_product_json(product_items)
        sys.exit(1)
    plt.figure(1)
    # squeeze=False keeps axs a 2-D array even for a single channel type
    fig, axs = plt.subplots(bb, squeeze=False)
    axs = axs[:, 0]
    fig.subplots_adjust(hspace=.5, wspace=.2)

    aa = 0

    if 'eeg' in ch_types:
        epochs_eeg = epochs.copy().pick('eeg')
        ch_eeg = epochs_eeg.ch_names
        spectrum_eeg = epochs_eeg.compute_psd(method='multitaper',
                            fmin=fmin, fmax=fmax, tmin=tmin, tmax=tmax,
                            bandwidth=bandwidth, adaptive=adaptive, low_bias=low_bias, normalization=normalization,
                            picks='eeg', proj=proj, n_jobs=n_jobs, verbose=None)
        psd_welch_eeg, freqs_eeg = spectrum_eeg.get_data(return_freqs=True)
        # Convert power to dB scale: V^2/hz -> uV^2/Hz
        psd_welch_eeg = 10*(np.log10(psd_welch_eeg.mean(axis=0)*1e6**2))

        # Save to TSV file
        df_psd = pd.DataFrame(psd_welch_eeg, index=ch_eeg, columns=freqs_eeg)
        df_psd.index.name = 'channels'
        df_psd.columns.name = 'freqs'
        eeg_tsv_path = os.path.join('out_psd_eeg', 'psd.tsv')
        df_psd.to_csv(eeg_tsv_path, sep='\t')
        psd_paths.append(eeg_tsv_path)

        # Figure
        axs[aa].plot(freqs_eeg, psd_welch_eeg.transpose(), zorder=1)
        axs[aa].set_xlim(xmin=0, xmax=max(freqs_eeg))
        axs[aa].set_xlabel('Frequency (Hz)')
        axs[aa].set_ylabel('uV^2/Hz [dB]')
        axs[aa].set_title('PSD - EEG')
        axs[aa].grid(linestyle=':')
        aa = aa + 1

    if 'grad' in ch_types:
        epochs_grad = epochs.copy().pick('grad')
        ch_grad = epochs_grad.ch_names
        spectrum_grad = epochs_grad.compute_psd(method='multitaper',
                            fmin=fmin, fmax=fmax, tmin=tmin, tmax=tmax,
                            bandwidth=bandwidth, adaptive=adaptive, low_bias=low_bias, normalization=normalization,
                            picks='grad', proj=proj, n_jobs=n_jobs, verbose=None)
        psd_welch_grad, freqs_grad = spectrum_grad.get_data(return_freqs=True)
        # Convert power to dB scale: (T/m)^2/hz -> (fT/cm)^2/Hz
        psd_welch_grad = 10*(np.log10(psd_welch_grad.mean(axis=0)*1e13**2))

        # Save to TSV file
        df_psd = pd.DataFrame(psd_welch_grad, index=ch_grad, columns=freqs_grad)
        df_psd.index.name = 'channels'
        df_psd.columns.name = 'freqs'
        grad_tsv_path = os.path.join('out_psd_grad', 'psd.tsv')
        df_psd.to_csv(grad_tsv_path, sep='\t')
        psd_paths.append(grad_tsv_path)

        # Figure
        axs[aa].plot(freqs_grad, psd_welch_grad.transpose(), zorder=1)
        axs[aa].set_xlim(xmin=0, xmax=max(freqs_grad))
        axs[aa].set_xlabel('Frequency (Hz)')
        axs[aa].set_ylabel('(fT/cm)^2/Hz [dB]')
        axs[aa].set_title('PSD - Gradieometers')
        axs[aa].grid(linestyle=':')
        aa = aa + 1

    if 'mag' in ch_types:
        epochs_mag = epochs.copy().pick('mag')
        ch_mag = epochs_mag.ch_names
        spectrum_mag = epochs_mag.compute_psd(method='multitaper',
                            fmin=fmin, fmax=fmax, tmin=tmin, tmax=tmax,
                            bandwidth=bandwidth, adaptive=adaptive, low_bias=low_bias, normalization=normalization,
                            picks='mag', proj=proj, n_jobs=n_jobs, verbose=None)
        psd_welch_mag, freqs_mag = spectrum_mag.get_data(return_freqs=True)
        # Convert power to dB scale: T^2/hz -> fT^2/Hz
        psd_welch_mag = 10*(np.log10(psd_welch_mag.mean(axis=0)*1e15**2))

        # Save to TSV file
        df_psd = pd.DataFrame(psd_welch_mag, index=ch_mag, columns=freqs_mag)
        df_psd.index.name = 'channels'
        df_psd.columns.name = 'freqs'
        mag_tsv_path = os.path.join('out_psd_mag', 'psd.tsv')
        df_psd.to_csv(mag_tsv_path, sep='\t')
        psd_paths.append(mag_tsv_path)

        # Figure
        axs[aa].plot(freqs_mag, psd_welch_mag.transpose(), zorder=1)
        axs[aa].set_xlim(xmin=0, xmax=max(freqs_mag))
        axs[aa].set_xlabel('Frequency (Hz)')
        axs[aa].set_ylabel('fT^2/Hz [dB]')
        axs[aa].set_title('PSD - Magnetometers')
        axs[aa].grid(linestyle=':')
        aa = aa + 1

    # Save fig
    psd_computed_path = os.path.join('out_figs', 'psd_computed.png')
    plt.savefig(psd_computed_path)
    plt.close(fig)

# ==== PLOT FIGURES ====
# FIGURE 2
# Plot MNE PSD
spectrum = epochs.compute_psd(method='multitaper', fmin=fmin, fmax=fmax, tmin=tmin, tmax=tmax,
            proj=proj, picks=picks,
            bandwidth=bandwidth, adaptive=adaptive, low_bias=low_bias, normalization=normalization,
            n_jobs=n_jobs, verbose=None)
fig2 = spectrum.plot(dB=True, xscale='linear', ci='sd', ci_alpha=0.33,
            color='black', alpha=None, spatial_colors=True, sphere=None,
            average=False, show=False)

# Save fig
psd_mne_path = os.path.join('out_figs', 'psd_mne.png')
fig2.savefig(psd_mne_path)
plt.close(fig2)

# == CREATE PRODUCT.JSON ==
product_items = []
add_info_to_product(product_items, f'Computed PSD for channel types: {list(ch_types)}', 'success')
add_image_to_product(product_items, 'Computed PSD', filepath=psd_computed_path)
add_image_to_product(product_items, 'MNE PSD', filepath=psd_mne_path)
create_product_json(product_items)
