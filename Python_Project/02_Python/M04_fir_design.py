
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import firwin, freqz

# Locate project folder
project = Path(__file__).resolve().parents[1]

# Existing Mission 03 dataset
data_file = (
    project / "01_Data" / "Processed"
    / "M03_Seismic_With_Noise.npz"
)

# Output folders
figure_folder = project / "06_Analysis" / "Figures"
filter_folder = project / "06_Analysis" / "FIR"

figure_folder.mkdir(parents=True, exist_ok=True)
filter_folder.mkdir(parents=True, exist_ok=True)

# Read sampling frequency from Mission 03
with np.load(data_file) as data:
    fs = float(data["fs"])

# FIR filter parameters
num_taps = 31
cutoff_hz = 20.0

# Design low-pass FIR filter
coefficients = firwin(
    numtaps=num_taps,
    cutoff=cutoff_hz,
    window="hamming",
    fs=fs,
    pass_zero="lowpass"
)

# Calculate frequency response
frequency, response = freqz(
    coefficients,
    worN=8192,
    fs=fs
)

magnitude_db = 20 * np.log10(
    np.maximum(np.abs(response), 1e-12)
)

# Estimate attenuation at 55 Hz
magnitude_55 = np.interp(
    55.0,
    frequency,
    np.abs(response)
)

attenuation_55_db = 20 * np.log10(
    max(magnitude_55, 1e-12)
)

# Save original floating-point coefficients
np.savetxt(
    filter_folder / "M04_FIR_Coefficients.csv",
    coefficients,
    delimiter=",",
    fmt="%.12f"
)

# Display design parameters
print("Sampling frequency:", fs, "Hz")
print("Filter type: FIR Low-Pass")
print("Number of taps:", num_taps)
print("Cutoff frequency:", cutoff_hz, "Hz")
print("Window: Hamming")
print("Coefficient sum:", round(np.sum(coefficients), 6))
print("55 Hz response:", round(attenuation_55_db, 2), "dB")
print("Group delay:", (num_taps - 1) / 2, "samples")

# Plot filter frequency response
plt.figure(figsize=(11, 5))

plt.plot(frequency, magnitude_db)

plt.axvline(
    cutoff_hz,
    color="orange",
    linestyle="--",
    label="Cutoff: 20 Hz"
)

plt.axvline(
    55,
    color="red",
    linestyle="--",
    label="Interference: 55 Hz"
)

plt.title("FIR Low-Pass Filter Frequency Response")
plt.xlabel("Frequency (Hz)")
plt.ylabel("Magnitude (dB)")
plt.xlim(0, fs / 2)
plt.ylim(-100, 5)
plt.grid(True)
plt.legend()
plt.tight_layout()

# Save figure
plt.savefig(
    figure_folder / "M04_FIR_Frequency_Response.png",
    dpi=200
)

print("FIR filter design completed successfully!")

plt.show()
