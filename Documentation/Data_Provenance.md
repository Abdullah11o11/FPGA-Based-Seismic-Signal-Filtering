# Recording and generated files

The experiment uses the ObsPy tutorial example `RJOB_061005_072159.ehz.new`, station RJOB, recorded on 6 October 2005 at 07:21:59.850 UTC, with 36,000 samples at 200 Hz.

- Original download: https://examples.obspy.org/RJOB_061005_072159.ehz.new
- Source repository: https://github.com/obspy/examples
- ObsPy documentation: https://docs.obspy.org/

The original recording is a reference recording, not certified noise-free ground truth. A seeded Gaussian noise component and 55 Hz sinusoidal interference are added in the project. The original download script retrieves the recording directly from ObsPy. No separate dataset redistribution license has been confirmed, so the raw recording, full processed data arrays, data-derived input/expected memory vectors, and full exported seismic output are not redistributed in this repository package. They are preserved in the original academic supplementary archive and can be regenerated using the documented workflow. The filter coefficients are project-generated and included. Original project plots and aggregate results are included as experimental evidence.

## SHA-256 fingerprints from the archived experiment

The hashes below identify the exact original files. Text-file hashes can differ after newline conversion, and regenerated NPZ container bytes can differ even when their numerical arrays are identical. Numerical equality should be checked independently of a binary archive hash.

| Original path | SHA-256 |
|---|---|
| `Python_Project/01_Data/Raw/RJOB_061005_072159.ehz.new` | `91e4b97427170d41a47e4fd47faf0782091517cbfacd24d5baab718495cf4615` |
| `Python_Project/01_Data/Processed/M03_Seismic_With_Noise.npz` | `ad8563160bd5d011016dba1a27a904b36159d0e78c7fc3a3acc1f08dbeddfd56` |
| `Python_Project/01_Data/Processed/M04_Filtered_Seismic.npz` | `2bad851f918a541acec83b8deeaecfdd8962e642d540abf75b40a5b0baae7fe2` |
| `Python_Project/03_Verilog/Test_Vectors/M05_Input_Seismic.mem` | `1ae47be6d8db958f143178b108848aa24be4d4f367687df39aa7f3df523c3636` |
| `Python_Project/03_Verilog/Test_Vectors/M05_Expected_Output.mem` | `a1e3b6b6e99decd14de5ac385eb4e334e754473530f90f17772e8a2bd5ac6ffe` |
| `Python_Project/03_Verilog/Test_Vectors/M05_FIR_Coefficients.mem` | `214173ca4d9ecb00f487a948c5a3b31e015c3391978d0f58bb6fd01bd5bce3ac` |
| `Results/M08_Verilog_Output.txt (original saved output, not uploaded)` | `1dd680d90b793b6529dc75699be8fe81adfec01b7b0f8dc24baa5961524fbec3` |
