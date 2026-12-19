
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

# ====================================
# 1. Project paths
# ====================================

project = Path(__file__).resolve().parents[1]

fpga_file = Path(
    r"E:\Vivado_Projects\M06_Seismic_FIR"
    r"\M08_Verilog_Output.txt"
)

expected_file = (
    project / "03_Verilog" / "Test_Vectors"
    / "M05_Expected_Output.mem"
)

data_file = (
    project / "01_Data" / "Processed"
    / "M04_Filtered_Seismic.npz"
)

results_folder = project / "06_Analysis" / "FIR"
figures_folder = project / "06_Analysis" / "Figures"

results_folder.mkdir(parents=True, exist_ok=True)
figures_folder.mkdir(parents=True, exist_ok=True)

# ====================================
# 2. Load actual Verilog output
# ====================================

verilog_output = np.loadtxt(
    fpga_file,
    dtype=np.int64,
    ndmin=1
)

# Load expected hexadecimal samples
with open(expected_file, "r") as f:
    expected_unsigned = np.array(
        [int(line.strip(), 16)
         for line in f if line.strip()],
        dtype=np.int64
    )

# Convert 16-bit two's complement
# hexadecimal to signed integers
expected_output = np.where(
    expected_unsigned >= 32768,
    expected_unsigned - 65536,
    expected_unsigned
)

# Check sample counts
assert len(verilog_output) == 36000, \
    "Verilog output sample count is incorrect!"

assert len(expected_output) == 36000, \
    "Expected output sample count is incorrect!"

# ====================================
# 3. Compare all samples
# ====================================

difference = verilog_output - expected_output

mismatches = np.count_nonzero(difference)
max_difference = np.max(np.abs(difference))

print("=== MISSION 08 VERIFICATION ===")
print("Verilog samples:", len(verilog_output))
print("Expected samples:", len(expected_output))
print("Mismatches:", mismatches)
print("Maximum integer difference:", max_difference)

if mismatches == 0:
    print("PYTHON VS VERILOG: EXACT MATCH!")
else:
    raise AssertionError(
        f"Verification failed: {mismatches} mismatches!"
    )

# ====================================
# 4. Load original seismic data
# ====================================

with np.load(data_file) as data:
    original = data["original"].astype(np.float64)
    noisy = data["noisy"].astype(np.float64)
    fs = float(data["fs"])
    delay = int(data["group_delay_samples"])

assert len(original) == len(verilog_output)
assert len(noisy) == len(original)

# Align the causal Verilog FIR output
# with the original recording.
#
# FIR output at n + delay corresponds
# to reference input at n.

fpga_aligned = np.full(
    len(original), np.nan, dtype=np.float64
)

fpga_aligned[:-delay] = verilog_output[delay:]

# Same evaluation range as Mission 04
valid = slice(delay, len(original) - delay)

ref = original[valid]
noisy_valid = noisy[valid]
fpga_valid = fpga_aligned[valid]

# ====================================
# 5. Calculate SNR and RMSE
# ====================================

def calculate_metrics(reference, measured):
    error = measured - reference

    signal_power = np.mean(reference ** 2)
    error_power = np.mean(error ** 2)

    snr = 10 * np.log10(
        signal_power / error_power
    )

    rmse = np.sqrt(error_power)

    return snr, rmse

snr_before, rmse_before = calculate_metrics(
    ref, noisy_valid
)

snr_after, rmse_after = calculate_metrics(
    ref, fpga_valid
)

snr_improvement = snr_after - snr_before

print("\n=== FILTER PERFORMANCE ===")
print("Samples evaluated:", len(ref))
print("Input SNR:", round(snr_before, 2), "dB")
print("Output SNR:", round(snr_after, 2), "dB")
print("SNR improvement:",
      round(snr_improvement, 2), "dB")
print("RMSE before:", round(rmse_before, 2))
print("RMSE after:", round(rmse_after, 2))

# ====================================
# 6. Save numerical results
# ====================================

summary = (
    "MISSION 08 - VERILOG OUTPUT VERIFICATION\n"
    f"Verilog samples: {len(verilog_output)}\n"
    f"Integer mismatches: {mismatches}\n"
    f"Maximum integer difference: {max_difference}\n"
    f"Samples evaluated: {len(ref)}\n"
    f"Input SNR: {snr_before:.4f} dB\n"
    f"Output SNR: {snr_after:.4f} dB\n"
    f"SNR improvement: {snr_improvement:.4f} dB\n"
    f"RMSE before: {rmse_before:.4f}\n"
    f"RMSE after: {rmse_after:.4f}\n"
)

(
    results_folder / "M08_Verification_Results.txt"
).write_text(summary, encoding="utf-8")

# ====================================
# 7. Plot final output comparison
# ====================================

time = np.arange(len(original)) / fs

# Show the same earthquake segment
# we examined in Mission 04
mask = (time >= 84) & (time <= 86)

plt.figure(figsize=(12, 8))

plt.subplot(3, 1, 1)
plt.plot(time[mask], original[mask])
plt.title("Original Seismic Recording")
plt.ylabel("Amplitude (counts)")
plt.grid(True)

plt.subplot(3, 1, 2)
plt.plot(time[mask], noisy[mask])
plt.title("Seismic Signal With Added Noise")
plt.ylabel("Amplitude (counts)")
plt.grid(True)

plt.subplot(3, 1, 3)
plt.plot(time[mask], fpga_aligned[mask])
plt.title("FPGA-Simulated FIR Filter Output")
plt.xlabel("Time (seconds)")
plt.ylabel("Amplitude (counts)")
plt.grid(True)

plt.tight_layout()

plt.savefig(
    figures_folder / "M08_FPGA_Output_Comparison.png",
    dpi=200
)

print("\nMission 08 verification completed successfully!")

plt.show()
