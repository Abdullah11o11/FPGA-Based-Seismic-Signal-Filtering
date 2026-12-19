
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import lfilter

# Locate project folders
project = Path(__file__).resolve().parents[1]

data_folder = project / "01_Data" / "Processed"
filter_folder = project / "06_Analysis" / "FIR"
figure_folder = project / "06_Analysis" / "Figures"

figure_folder.mkdir(parents=True, exist_ok=True)

# Load the existing Mission 03 dataset
with np.load(data_folder / "M03_Seismic_With_Noise.npz") as data:
    original = data["original"].astype(np.float64)
    noisy = data["noisy"].astype(np.float64)
    fs = float(data["fs"])

# Load FIR coefficients generated in Step 01
coefficients = np.loadtxt(
    filter_folder / "M04_FIR_Coefficients.csv",
    delimiter=","
)

# Apply the FIR filter
# This is the causal output we will use for FPGA verification
filtered_causal = lfilter(coefficients, [1.0], noisy)

# Calculate filter group delay
delay_samples = (len(coefficients) - 1) // 2
delay_seconds = delay_samples / fs

# Create a delay-compensated copy for visualization
# The original causal output remains unchanged
filtered_aligned = np.full_like(filtered_causal, np.nan)

if delay_samples > 0:
    filtered_aligned[:-delay_samples] = (
        filtered_causal[delay_samples:]
    )
else:
    filtered_aligned[:] = filtered_causal

# Create time axis
t = np.arange(len(original)) / fs

# Save results for future FPGA comparison
np.savez(
    data_folder / "M04_Filtered_Seismic.npz",
    original=original,
    noisy=noisy,
    filtered_causal=filtered_causal,
    filtered_aligned=filtered_aligned,
    coefficients=coefficients,
    fs=fs,
    group_delay_samples=delay_samples
)

# Plot the same time interval used in Mission 03
mask = (t >= 84) & (t <= 86)

fig, axes = plt.subplots(
    3, 1,
    figsize=(11, 8),
    sharex=True,
    sharey=True
)

axes[0].plot(t[mask], original[mask], linewidth=0.8)
axes[0].set_title("Original Seismic Recording")

axes[1].plot(t[mask], noisy[mask], linewidth=0.8)
axes[1].set_title("Seismic Signal With Added Noise")

axes[2].plot(
    t[mask],
    filtered_aligned[mask],
    linewidth=0.8
)
axes[2].set_title("FIR Filtered Seismic Signal")

for ax in axes:
    ax.set_ylabel("Amplitude (counts)")
    ax.grid(True)

axes[2].set_xlabel("Time (seconds)")

plt.tight_layout()

# Save the comparison graph
plt.savefig(
    figure_folder / "M04_Original_Noisy_Filtered.png",
    dpi=200
)

# Print important results
print("Sampling frequency:", fs, "Hz")
print("Number of samples:", len(original))
print("FIR taps:", len(coefficients))
print("Group delay:", delay_samples, "samples")
print("Group delay in seconds:", delay_seconds)
print("Filtered samples:", len(filtered_causal))

print("Filtering completed successfully!")

plt.show()
