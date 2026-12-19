
from pathlib import Path
import numpy as np

project = Path(__file__).resolve().parents[1]

data_file = (
    project / "01_Data" / "Processed"
    / "M04_Filtered_Seismic.npz"
)

with np.load(data_file) as data:
    noisy = np.asarray(data["noisy"], dtype=np.float64)
    coefficients = np.asarray(
        data["coefficients"], dtype=np.float64
    )

# Proposed signed 16-bit input format
input_bits = 16
input_min = -(2 ** (input_bits - 1))
input_max = 2 ** (input_bits - 1) - 1

# Round input samples to integers
input_integer = np.rint(noisy)

input_valid = np.all(
    (input_integer >= input_min) &
    (input_integer <= input_max)
)

# Proposed signed 16-bit Q1.15 coefficients
fractional_bits = 15
scale = 2 ** fractional_bits

coeff_integer = np.rint(coefficients * scale)

coeff_valid = np.all(
    (coeff_integer >= -32768) &
    (coeff_integer <= 32767)
)

# Check coefficient quantization error
coeff_reconstructed = coeff_integer / scale

max_error = np.max(
    np.abs(coefficients - coeff_reconstructed)
)

print("=== FIXED-POINT RANGE CHECK ===")
print("Number of samples:", len(noisy))
print("Number of FIR taps:", len(coefficients))

print("Input minimum:", np.min(input_integer))
print("Input maximum:", np.max(input_integer))

print("Input fits signed 16-bit:", input_valid)
print("Coefficients fit Q1.15:", coeff_valid)

print("Maximum coefficient error:", max_error)

if input_valid and coeff_valid:
    print("Fixed-point range check PASSED!")
else:
    print("Fixed-point range check FAILED!")
