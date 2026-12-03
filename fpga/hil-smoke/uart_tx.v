// 8N1 UART transmitter: start bit goes out on the cycle after `start`, every bit lasts CLKS_PER_BIT.
// SPDX-License-Identifier: MIT
module uart_tx #(
    parameter integer CLKS_PER_BIT = 234        // 27 MHz / 115200 baud
) (
    input  wire       clk,
    input  wire       start,                    // one-cycle pulse, ignored while busy
    input  wire [7:0] data,
    output reg        tx   = 1'b1,
    output wire       busy
);
    reg [9:0]  shift = 10'h3ff;                 // {stop, data[7:0], start}, LSB first
    reg [3:0]  bits  = 4'd0;                    // bits left including the one on the line
    reg [15:0] cnt   = 16'd0;

    assign busy = (bits != 4'd0);

    always @(posedge clk) begin
        if (!busy) begin
            if (start) begin
                shift <= {1'b1, data, 1'b0};
                bits  <= 4'd10;
                cnt   <= 16'd0;
                tx    <= 1'b0;                  // start bit
            end else
                tx <= 1'b1;
        end else if (cnt == CLKS_PER_BIT - 1) begin
            cnt <= 16'd0;
            if (bits == 4'd1) begin             // stop bit done
                bits <= 4'd0;
                tx   <= 1'b1;
            end else begin
                shift <= {1'b1, shift[9:1]};
                tx    <= shift[1];
                bits  <= bits - 4'd1;
            end
        end else
            cnt <= cnt + 16'd1;
    end
endmodule
