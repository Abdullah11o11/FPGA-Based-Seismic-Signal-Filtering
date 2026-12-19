
from pathlib import Path
import numpy as np

# Project folders
project = Path(__file__).resolve().parents[1]

data_file = (
    project / "01_Data" / "Processed"
    / "M04_Filtered_Seismic.npz"
)

output_folder = project / "03_Verilog" / "Test_Vectors"
output_folder.mkdir(parents=True, exist_ok=True)

# Load the verified Mission 04 dataset
with np.load(data_file) as data:
    noisy = np.asarray(data["noisy"], dtype=np.float64)
    coefficients = np.asarray(
        data["coefficients"], dtype=np.float64
    )
    floating_reference = np.asarray(
        data["filtered_causal"], dtype=np.float64
    )

# Fixed-point settings
INPUT_BITS = 16
COEFF_BITS = 16
FRACTIONAL_BITS = 15
ACCUMULATOR_BITS = 40

SCALE = 2 ** FRACTIONAL_BITS

# Convert seismic samples to signed integers
input_fixed = np.rint(noisy).astype(np.int64)

# Convert FIR coefficients to signed Q1.15
coeff_fixed = np.rint(
    coefficients * SCALE
).astype(np.int64)

# Verify that values fit signed 16-bit format
def fits_signed(values, bits):
    minimum = -(2 ** (bits - 1))
    maximum = 2 ** (bits - 1) - 1
    return bool(
        np.all(values >= minimum) and
        np.all(values <= maximum)
    )

assert np.all(np.isfinite(noisy))
assert np.all(np.isfinite(coefficients))

assert fits_signed(input_fixed, INPUT_BITS), \
    "Input overflow!"

assert fits_signed(coeff_fixed, COEFF_BITS), \
    "Coefficient overflow!"

# Integer FIR reference calculation
# Uses exact integer multiplication and accumulation
accumulator = np.convolve(
    input_fixed,
    coeff_fixed,
    mode="full"
)[:len(input_fixed)]

# Verify that the accumulator fits 40-bit signed
assert fits_signed(
    accumulator, ACCUMULATOR_BITS
), "Accumulator overflow!"

# Q1.15 scaling:
# Arithmetic right shift by 15 bits
# Negative values round toward negative infinity
output_fixed = np.right_shift(
    accumulator, FRACTIONAL_BITS
)

assert fits_signed(output_fixed, INPUT_BITS), \
    "Output overflow!"

# Save 16-bit hexadecimal memory files
# Negative values use two's complement
def save_hex(filename, values, bits=16):
    mask = (1 << bits) - 1
    digits = (bits + 3) // 4

    lines = [
        f"{int(value) & mask:0{digits}X}"
        for value in values
    ]

    (output_folder / filename).write_text(
        "\n".join(lines) + "\n",
        encoding="ascii"
    )

save_hex(
    "M05_Input_Seismic.mem",
    input_fixed
)

save_hex(
    "M05_FIR_Coefficients.mem",
    coeff_fixed
)

save_hex(
    "M05_Expected_Output.mem",
    output_fixed
)

# Compare integer reference with floating-point FIR
difference = (
    output_fixed.astype(np.float64)
    - floating_reference
)

rmse = np.sqrt(np.mean(difference ** 2))
max_error = np.max(np.abs(difference))

# Save numerical summary
summary = (
    "MISSION 05 - FIXED-POINT TEST VECTORS\n"
    f"Input samples: {len(input_fixed)}\n"
    f"FIR taps: {len(coeff_fixed)}\n"
    f"Input bits: {INPUT_BITS}\n"
    f"Coefficient bits: {COEFF_BITS}\n"
    f"Fractional bits: {FRACTIONAL_BITS}\n"
    f"Accumulator bits: {ACCUMULATOR_BITS}\n"
    f"Max accumulator magnitude: "
    f"{np.max(np.abs(accumulator))}\n"
    f"Fixed-point vs floating RMSE: {rmse:.6f}\n"
    f"Maximum output difference: {max_error:.6f}\n"
)

(output_folder / "M05_Vector_Summary.txt").write_text(
    summary,
    encoding="utf-8"
)

# Display verification information
print("=== FPGA TEST VECTOR GENERATION ===")
print("Input samples:", len(input_fixed))
print("FIR coefficients:", len(coeff_fixed))

print("Input format: Signed 16-bit")
print("Coefficient format: Signed Q1.15")
print("Accumulator format: Signed 40-bit")

print("Input range valid:",
      fits_signed(input_fixed, INPUT_BITS))

print("Coefficient range valid:",
      fits_signed(coeff_fixed, COEFF_BITS))

print("Accumulator range valid:",
      fits_signed(accumulator, ACCUMULATOR_BITS))

print("Output range valid:",
      fits_signed(output_fixed, INPUT_BITS))

print("Maximum accumulator magnitude:",
      np.max(np.abs(accumulator)))

print("Fixed-point vs floating RMSE:",
      round(rmse, 4))

print("Maximum output difference:",
      round(max_error, 4))

print("All test vectors generated successfully!")
