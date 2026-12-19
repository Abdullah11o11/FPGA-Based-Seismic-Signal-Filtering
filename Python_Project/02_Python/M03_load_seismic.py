
from pathlib import Path
from urllib.request import urlretrieve

import matplotlib.pyplot as plt
from obspy import read

# Find our project folder
project = Path(__file__).resolve().parents[1]

# Create output folders
raw_folder = project / "01_Data" / "Raw"
figure_folder = project / "06_Analysis" / "Figures"

raw_folder.mkdir(parents=True, exist_ok=True)
figure_folder.mkdir(parents=True, exist_ok=True)

# Download a public example seismic recording
url = "https://examples.obspy.org/RJOB_061005_072159.ehz.new"
file_path = raw_folder / "RJOB_061005_072159.ehz.new"

urlretrieve(url, file_path)

# Read the seismic data
stream = read(str(file_path))
trace = stream[0]

# Display important information
print("Station:", trace.stats.station)
print("Sampling frequency:", trace.stats.sampling_rate, "Hz")
print("Number of samples:", trace.stats.npts)
print("Start time:", trace.stats.starttime)
print("Duration:", trace.stats.npts / trace.stats.sampling_rate, "seconds")

# Plot the original seismic signal
plt.figure(figsize=(11, 4))
plt.plot(trace.times(), trace.data, linewidth=0.7)

plt.title("Original Seismic Recording")
plt.xlabel("Time (seconds)")
plt.ylabel("Recorded Amplitude (counts)")
plt.grid(True)
plt.tight_layout()

plt.savefig(figure_folder / "M03_Original_Seismic_Signal.png", dpi=200)
plt.show()

print("Seismic data loaded successfully!")
