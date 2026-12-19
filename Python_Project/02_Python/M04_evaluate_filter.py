
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import welch

# Project folders
project = Path(__file__).resolve().parents[1]

data_file = (
    project / "01_Data" / "Processed"
    / "M04_Filtered_Seismic.npz"
)

figure_folder = project / "06_Analysis" / "Figures"
results_folder = project / "06_Analysis" / "FIR"

figure_folder.mkdir(parents=True, exist_ok=True)
results_folder.mkdir(parents=True, exist_ok=True)

# Load previously verified filtered data
with np.load(data_file) as data:
    original = data["original"]
    noisy = data["noisy"]
    filtered = data["filtered_aligned"]
    fs = float(data["fs"])
    delay = int(data["group_delay_samples"])

# Exclude samples affected by filtering boundaries
valid = slice(delay, len(original) - delay)

ref = original[valid]
noisy_valid = noisy[valid]
filtered_valid = filtered[valid]

assert np.all(np.isfinite(filtered_valid))

# Calculate SNR and RMSE relative to recording
def calculate_metrics(reference, measured):
    error = measured - reference

    signal_power = np.mean(reference ** 2)
    error_power = np.mean(error ** 2)

    snr = 10 * np.log10(signal_power / error_power)
    rmse = np.sqrt(error_power)

    return snr, rmse

snr_before, rmse_before = calculate_metrics(
    ref, noisy_valid
)

snr_after, rmse_after = calculate_metrics(
    ref, filtered_valid
)

snr_improvement = snr_after - snr_before

# Print numerical performance
print("=== FIR FILTER PERFORMANCE ===")
print("Sampling frequency:", fs, "Hz")
print("Samples evaluated:", len(ref))

print("Input SNR:", round(snr_before, 2), "dB")
print("Output SNR:", round(snr_after, 2), "dB")
print("SNR change:", round(snr_improvement, 2), "dB")

print("RMSE before:", round(rmse_before, 2))
print("RMSE after:", round(rmse_after, 2))

# Save numerical results
results_text = (
    "FIR Filter Performance Evaluation\n"
    "Reference: Original recorded seismic signal\n"
    f"Sampling frequency: {fs} Hz\n"
    f"Samples evaluated: {len(ref)}\n"
    f"Input SNR: {snr_before:.4f} dB\n"
    f"Output SNR: {snr_after:.4f} dB\n"
    f"SNR change: {snr_improvement:.4f} dB\n"
    f"RMSE before: {rmse_before:.4f}\n"
    f"RMSE after: {rmse_after:.4f}\n"
)

(results_folder / "M04_Filter_Evaluation.txt").write_text(
    results_text, encoding="utf-8"
)

# Estimate power spectral densities
freq, psd_original = welch(
    ref, fs=fs, nperseg=4096
)

_, psd_noisy = welch(
    noisy_valid, fs=fs, nperseg=4096
)

_, psd_filtered = welch(
    filtered_valid, fs=fs, nperseg=4096
)

# Compare frequency content
plt.figure(figsize=(11, 5))

eps = 1e-20

plt.plot(
    freq,
    10 * np.log10(psd_original + eps),
    label="Original recording",
    alpha=0.8
)

plt.plot(
    freq,
    10 * np.log10(psd_noisy + eps),
    label="Noisy signal",
    alpha=0.8
)

plt.plot(
    freq,
    10 * np.log10(psd_filtered + eps),
    label="FIR filtered signal",
    alpha=0.8
)

plt.axvline(
    55,
    color="red",
    linestyle="--",
    label="55 Hz interference"
)

plt.title("Seismic Signal Spectral Comparison")
plt.xlabel("Frequency (Hz)")
plt.ylabel("Power Spectral Density (dB/Hz)")
plt.xlim(0, 100)
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.savefig(
    figure_folder / "M04_Spectral_Comparison.png",
    dpi=200
)

print("Performance evaluation completed successfully!")

plt.show()
