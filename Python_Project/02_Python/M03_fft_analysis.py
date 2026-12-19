
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from obspy import read

# Locate project folders
project = Path(__file__).resolve().parents[1]

data_file = project / "01_Data" / "Raw" / "RJOB_061005_072159.ehz.new"
figure_folder = project / "06_Analysis" / "Figures"

figure_folder.mkdir(parents=True, exist_ok=True)

# Load the original seismic recording
trace = read(str(data_file))[0]

fs = float(trace.stats.sampling_rate)
signal = np.asarray(trace.data, dtype=np.float64)

# Remove DC offset
signal = signal - np.mean(signal)

# Apply Hann window
window = np.hanning(len(signal))
windowed_signal = signal * window

# Compute FFT
fft_values = np.fft.rfft(windowed_signal)
frequencies = np.fft.rfftfreq(len(signal), d=1 / fs)

# Calculate one-sided amplitude spectrum
amplitude = 2 * np.abs(fft_values) / np.sum(window)
amplitude[0] /= 2

if len(signal) % 2 == 0:
    amplitude[-1] /= 2

# Print numerical information
print("Sampling frequency:", fs, "Hz")
print("Number of samples:", len(signal))
print("Nyquist frequency:", fs / 2, "Hz")
print("Frequency resolution:", fs / len(signal), "Hz")

# Plot frequency spectrum
plt.figure(figsize=(11, 4))

plt.semilogy(
    frequencies,
    np.maximum(amplitude, 1e-12)
)

plt.title("FFT Spectrum of Original Seismic Signal")
plt.xlabel("Frequency (Hz)")
plt.ylabel("Amplitude Spectrum (counts)")
plt.xlim(0, fs / 2)
plt.grid(True)
plt.tight_layout()

# Save graph
plt.savefig(
    figure_folder / "M03_Original_FFT_Spectrum.png",
    dpi=200
)

plt.show()

print("FFT analysis completed successfully!")
