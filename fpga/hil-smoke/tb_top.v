// Simulation check for hil-smoke: decode the UART and expect 12 banners, ticks 00000..00011 (BCD carry).
//   iverilog -g2012 -o tb.vvp tb_top.v top.v uart_tx.v && vvp -n tb.vvp
// SPDX-License-Identifier: MIT
`timescale 1ns/1ps
module tb_top;
    localparam integer BAUD = 115_200;
    localparam integer CPB  = 4;                    // clocks per bit in simulation
    localparam integer CLK_HZ = BAUD * CPB;
    localparam integer TICK_HZ = 50;                // 9216 clocks per tick, a banner needs ~2000

    reg clk = 1'b0;
    always #5 clk = ~clk;

    wire tx;
    wire [5:0] led;
    top #(.CLK_HZ(CLK_HZ), .BAUD(BAUD), .TICK_HZ(TICK_HZ)) dut (.clk(clk), .uart_tx(tx), .led(led));

    // UART receiver: wait for the start bit, sample in the middle of each bit
    reg [8*80-1:0] line = 0;
    integer n = 0, lines = 0, b;
    reg [7:0] byte_;
    reg [8*80-1:0] expect_;

    task check_line;
        begin
            $sformat(expect_, "raven-lab hil-smoke board=tangnano20k tick=%05d", lines);
            if (line[8*48-1:0] !== expect_[8*48-1:0] || n != 48) begin
                $display("FAIL line %0d: got \"%0s\" (%0d chars), expected \"%0s\"", lines, line, n, expect_);
                $fatal(1);
            end
            $display("ok   %0s", line);
            lines = lines + 1;
        end
    endtask

    initial begin
        forever begin
            @(negedge tx);
            repeat (CPB / 2) @(posedge clk);
            if (tx !== 1'b0) begin $display("FAIL: glitch instead of start bit"); $fatal(1); end
            for (b = 0; b < 8; b = b + 1) begin
                repeat (CPB) @(posedge clk);
                byte_[b] = tx;
            end
            repeat (CPB) @(posedge clk);
            if (tx !== 1'b1) begin $display("FAIL: missing stop bit"); $fatal(1); end
            if (byte_ == 8'h0a) begin
                check_line;
                line = 0; n = 0;
                if (lines == 12) begin
                    if (led[5:1] !== 5'b11111) begin $display("FAIL: LEDs 1-5 should stay off"); $fatal(1); end
                    $display("PASS");
                    $finish;
                end
            end else if (byte_ != 8'h0d) begin
                line = {line[8*79-1:0], byte_};
                n = n + 1;
            end
        end
    end

    initial begin
        #(10 * CLK_HZ / TICK_HZ * 15);
        $display("FAIL: timeout, %0d banner(s) seen", lines);
        $fatal(1);
    end
endmodule
