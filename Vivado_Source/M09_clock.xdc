
# Mission 09 - FPGA Clock Constraint
# Revised target after 50 MHz timing analysis
# Clock frequency: 25 MHz
# Clock period: 40 ns

create_clock -name seismic_clk -period 40.000 [get_ports clk]
