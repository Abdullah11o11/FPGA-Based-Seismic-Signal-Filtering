
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from obspy import read

# Locate project folders
project = Path(__file__).resolve().parents[1]

data_file = project / "01_Data" / "Raw" / "RJOB_061005_072159.ehz.new"
data_folder = project / "01_Data" / "Processed"
figure_folder = project / "06_Analysis" / "Figures"

data_folder.mkdir(parents=True, exist_ok=True)
figure_folder.mkdir(parents=True, exist_ok=True)

# Load original seismic signal
trace = read(str(data_file))[0]

fs = float(trace.stats.sampling_rate)
original = np.asarray(trace.data, dtype=np.float64)
original = original - np.mean(original)

# Time axis
t = np.arange(len(original)) / fs

# Generate reproducible noise
seed = 42
rng = np.random.default_rng(seed)

signal_std = np.std(original)

white_noise = 0.20 * signal_std * rng.standard_normal(len(original))

tone_frequency = 55.0
sinusoidal_noise = (
    0.35 * signal_std *
    np.sin(2 * np.pi * tone_frequency * t)
)

# Combine noise components
added_noise = white_noise + sinusoidal_noise

# Create noisy seismic signal
noisy = original + added_noise

# Calculate SNR relative to original recording
signal_power = np.mean(original ** 2)
noise_power = np.mean(added_noise ** 2)

snr_db = 10 * np.log10(signal_power / noise_power)

# Save data for future FPGA testing
np.savez(
    data_folder / "M03_Seismic_With_Noise.npz",
    original=original,
    noisy=noisy,
    added_noise=added_noise,
    fs=fs,
    seed=seed,
    tone_frequency=tone_frequency
)

# Plot a short segment for clear comparison
mask = (t >= 84) & (t <= 86)

fig, axes = plt.subplots(2, 1, figsize=(11, 6), sharex=True)

axes[0].plot(t[mask], original[mask], linewidth=0.8)
axes[0].set_title("Original Seismic Signal")
axes[0].set_ylabel("Amplitude (counts)")
axes[0].grid(True)

axes[1].plot(t[mask], noisy[mask], linewidth=0.8)
axes[1].set_title("Seismic Signal With Added Noise")
axes[1].set_xlabel("Time (seconds)")
axes[1].set_ylabel("Amplitude (counts)")
axes[1].grid(True)

plt.tight_layout()

plt.savefig(
    figure_folder / "M03_Original_vs_Noisy_Signal.png",
    dpi=200
)

print("Sampling frequency:", fs, "Hz")
print("Number of samples:", len(original))
print("Noise frequency:", tone_frequency, "Hz")
print("Random seed:", seed)
print("Added-noise SNR:", round(snr_db, 2), "dB")
print("Noise generation completed successfully!")

plt.show()
