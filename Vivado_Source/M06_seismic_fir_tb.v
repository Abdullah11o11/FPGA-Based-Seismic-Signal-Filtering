
`timescale 1ns / 1ps

module M06_seismic_fir_tb;

    parameter TEST_SAMPLES = 36000;

    // Testbench clock: 10 ns period
    reg clk = 0;
    always #5 clk = ~clk;

    reg rst;
    reg in_valid;
    reg signed [15:0] sample_in;

    wire out_valid;
    wire signed [15:0] sample_out;

    // Python-generated reference files
    reg [15:0] input_mem [0:35999];
    reg [15:0] expected_mem [0:35999];

    integer i;
    integer errors;

    // NEW: File handle for exporting Verilog output
    integer output_file;

    // Device Under Test (DUT)
    seismic_fir DUT (
        .clk(clk),
        .rst(rst),
        .in_valid(in_valid),
        .sample_in(sample_in),
        .out_valid(out_valid),
        .sample_out(sample_out)
    );

    initial begin

        rst = 1;
        in_valid = 0;
        sample_in = 0;
        errors = 0;

        // NEW: Create output file for Mission 08
        output_file = $fopen(
            "E:/Vivado_Projects/M06_Seismic_FIR/M08_Verilog_Output.txt",
            "w"
        );

        // Verify that the output file was created
        if (output_file == 0) begin
            $fatal(1, "Cannot create output file");
        end

        // Load Mission 05 test vectors
        $readmemh(
            "M05_Input_Seismic.mem",
            input_mem
        );

        $readmemh(
            "M05_Expected_Output.mem",
            expected_mem
        );

        // Reset the FIR delay registers
        repeat (3) @(negedge clk);
        rst = 0;

        $display("===================================");
        $display("MISSION 08: FULL VERILOG FIR TEST");
        $display("===================================");

        // Test all 36,000 seismic samples
        for (i = 0; i < TEST_SAMPLES; i = i + 1) begin

            // Apply next input before rising edge
            sample_in = $signed(input_mem[i]);
            in_valid = 1;

            @(posedge clk);
            #1; // Wait for registered output update

            // NEW: Save the actual Verilog output
            // One signed decimal sample per line
            $fdisplay(
                output_file,
                "%0d",
                $signed(sample_out)
            );

            // Verify output validity
            if (out_valid !== 1'b1) begin

                $display(
                    "FAIL: Output not valid at sample %0d",
                    i
                );

                errors = errors + 1;

            end else if (sample_out !== expected_mem[i]) begin

                // Compare against Python reference
                $display(
                    "FAIL: Sample %0d Expected=%0d Actual=%0d",
                    i,
                    $signed(expected_mem[i]),
                    sample_out
                );

                errors = errors + 1;
            end

            // Stop if too many errors are found
            if (errors >= 10) begin
                $fatal(1, "Too many mismatches.");
            end

            @(negedge clk);
        end

        in_valid = 0;
        sample_in = 0;

        // Display final verification results
        if (errors == 0) begin

            $display("===================================");
            $display("TEST PASSED!");
            $display(
                "Samples verified: %0d",
                TEST_SAMPLES
            );
            $display("Mismatches: 0");
            $display("===================================");

        end else begin

            $fatal(
                1,
                "TEST FAILED: %0d mismatches",
                errors
            );

        end

        // NEW: Close output file after verification
        $fclose(output_file);

        $display("Verilog output file saved successfully!");
        $display("Output samples exported: %0d", TEST_SAMPLES);

        $finish;

    end

endmodule
