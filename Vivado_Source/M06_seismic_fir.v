
`timescale 1ns / 1ps

module seismic_fir (
    input wire clk,
    input wire rst,
    input wire in_valid,
    input wire signed [15:0] sample_in,

    output reg out_valid,
    output reg signed [15:0] sample_out
);

    // 31 FIR coefficients in signed Q1.15
    reg signed [15:0] coefficients [0:30];

    // Store the previous 30 input samples
    reg signed [15:0] delay_line [0:29];

    // Internal arithmetic
    reg signed [31:0] product;
    reg signed [39:0] accumulator;

    integer k;
    integer i;

    // Load coefficients prepared in Mission 05
    initial begin
        $readmemh(
            "M05_FIR_Coefficients.mem",
            coefficients
        );
    end

    // Calculate FIR convolution
    always @(*) begin
        accumulator = 40'sd0;
        product = 32'sd0;

        for (k = 0; k < 31; k = k + 1) begin

            if (k == 0)
                product = sample_in * coefficients[k];
            else
                product = delay_line[k-1] * coefficients[k];

            // Sign-extend the 32-bit product to 40 bits
            accumulator = accumulator +
                {{8{product[31]}}, product};
        end
    end

    // Register filtered samples and update delay line
    always @(posedge clk) begin

        if (rst) begin
            sample_out <= 16'sd0;
            out_valid <= 1'b0;

            for (i = 0; i < 30; i = i + 1)
                delay_line[i] <= 16'sd0;

        end else begin

            out_valid <= in_valid;

            if (in_valid) begin

                // Convert accumulated Q1.15 result
                // back to signed integer samples
                sample_out <= accumulator >>> 15;

                // Shift previous input samples
                for (i = 29; i > 0; i = i - 1)
                    delay_line[i] <= delay_line[i-1];

                delay_line[0] <= sample_in;
            end
        end
    end

endmodule
