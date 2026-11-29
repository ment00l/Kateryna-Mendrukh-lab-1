"""Visualization module for rendering audio signal waveforms and spectrograms."""

import logging
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np

from config import PlotConfig

logger = logging.getLogger(__name__)


class PlotterError(Exception):
    """Raised when audio signal visualization fails."""


class Plotter:
    """Renders time-domain waveforms and frequency-domain spectrograms using Matplotlib.

    Args:
        config: Plotting configuration defining output directories and display settings.
    """

    def __init__(self, config: PlotConfig) -> None:
        self.config = config

    def plot_signal(
        self,
        audio_data: np.ndarray,
        sample_rate: int,
        audio_filename: str = "output.wav",
    ) -> Path | None:
        """Plot and optionally display or save the time-domain audio waveform.

        Args:
            audio_data: 1D or 2D NumPy array of audio sample values.
            sample_rate: Sampling frequency in Hz.
            audio_filename: Name of the audio file for title and plot filename.

        Returns:
            Path | None: Resolved path of saved plot image, or None if save disabled.

        Raises:
            PlotterError: If signal data is empty or plotting fails.
        """
        if not self.config.enabled:
            logger.info("Plotting is disabled by configuration.")
            return None

        if audio_data is None or audio_data.size == 0:
            raise PlotterError("Cannot plot empty audio data.")

        logger.info("Generating audio signal waveform plot...")

        try:
            num_samples = len(audio_data)
            time_axis = np.linspace(0, num_samples / sample_rate, num_samples)

            fig, ax = plt.subplots(figsize=(10, 4))
            ax.plot(time_axis, audio_data, color="#1f77b4", alpha=0.85, linewidth=1.0)
            ax.set_title(f"Audio Signal: {Path(audio_filename).name}", fontsize=12)
            ax.set_xlabel("Time (seconds)", fontsize=10)
            ax.set_ylabel("Amplitude", fontsize=10)
            ax.grid(True, linestyle="--", alpha=0.6)
            fig.tight_layout()

            target_path = self.config.get_figure_path(audio_filename)
            target_path.parent.mkdir(parents=True, exist_ok=True)
            fig.savefig(target_path, dpi=self.config.dpi)

            resolved_path = target_path.resolve()
            logger.info("Waveform plot successfully saved to: %s", resolved_path)

            if self.config.show:
                plt.show()

            plt.close(fig)
            return resolved_path

        except Exception as err:
            logger.error("Failed to render audio plot: %s", err)
            raise PlotterError(f"Could not render audio signal plot: {err}") from err

    def plot_spectrogram(
        self,
        audio_data: np.ndarray,
        sample_rate: int,
        audio_filename: str = "output.wav",
        nfft: int = 1024,
        noverlap: int = 512,
    ) -> Path | None:
        """Compute, display, and save the time-frequency spectrogram of an audio signal.

        Args:
            audio_data: 1D or 2D NumPy array of audio sample values.
            sample_rate: Sampling frequency in Hz.
            audio_filename: Name of the audio file for title and spectrogram filename.
            nfft: Number of data points used in each block for the FFT.
            noverlap: Number of points of overlap between blocks.

        Returns:
            Path | None: Resolved path of saved spectrogram image, or None if disabled.

        Raises:
            PlotterError: If signal data is empty or spectrogram rendering fails.
        """
        if not self.config.enabled:
            logger.info("Plotting is disabled by configuration.")
            return None

        if audio_data is None or audio_data.size == 0:
            raise PlotterError("Cannot plot spectrogram for empty audio data.")

        logger.info("Generating audio signal spectrogram...")

        try:
            # Flatten to 1D mono array for specgram calculation
            signal_1d = audio_data[:, 0] if audio_data.ndim > 1 else audio_data

            # Adjust NFFT if trimmed signal is shorter than default window
            effective_nfft = min(nfft, len(signal_1d))
            effective_noverlap = min(noverlap, effective_nfft // 2)

            fig, ax = plt.subplots(figsize=(10, 4.5))
            _, _, _, im = ax.specgram(
                signal_1d,
                NFFT=effective_nfft,
                Fs=sample_rate,
                noverlap=effective_noverlap,
                cmap="inferno",
            )

            cbar = fig.colorbar(im, ax=ax)
            cbar.set_label("Intensity / Power Spectral Density (dB)", fontsize=9)

            ax.set_title(f"Spectrogram: {Path(audio_filename).name}", fontsize=12)
            ax.set_xlabel("Time (seconds)", fontsize=10)
            ax.set_ylabel("Frequency (Hz)", fontsize=10)
            fig.tight_layout()

            stem = Path(audio_filename).stem
            target_path = self.config.figures_dir / f"{stem}_spectrogram.png"
            target_path.parent.mkdir(parents=True, exist_ok=True)
            fig.savefig(target_path, dpi=self.config.dpi)

            resolved_path = target_path.resolve()
            logger.info("Spectrogram image successfully saved to: %s", resolved_path)

            if self.config.show:
                plt.show()

            plt.close(fig)
            return resolved_path

        except Exception as err:
            logger.error("Failed to render spectrogram: %s", err)
            raise PlotterError(f"Could not render audio spectrogram: {err}") from err