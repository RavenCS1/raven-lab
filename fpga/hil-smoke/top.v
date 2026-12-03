// raven-lab hil-smoke for the Sipeed Tang Nano 20K (GW2AR-18).
//
// Once a second: toggles LED0 and prints
//     raven-lab hil-smoke board=tangnano20k tick=00042\r\n
// on the USB-C UART (BL616 bridge, 115200 8N1), the same banner the Zephyr hil-smoke prints,
// so hil/tests/test_smoke.py checks both.
// SPDX-License-Identifier: MIT
module top #(
    parameter integer CLK_HZ  = 27_000_000,
    parameter integer BAUD    = 115_200,
    parameter integer TICK_HZ = 1
) (
    input  wire       clk,                      // 27 MHz crystal, pin 4
    output wire       uart_tx,                  // pin 69 -> BL616
    output wire [5:0] led                       // pins 15..20, active low
);
    localparam integer TICK_CYCLES = CLK_HZ / TICK_HZ;
    localparam [8*43-1:0] PREFIX = "raven-lab hil-smoke board=tangnano20k tick=";
    localparam integer PLEN = 43;
    localparam integer MLEN = PLEN + 5 + 2;     // prefix, 5 BCD digits, CR LF

    // 1 Hz tick
    reg [31:0] div = 32'd0;
    reg        tick = 1'b0;
    always @(posedge clk) begin
        tick <= (div == TICK_CYCLES - 1);
        div  <= (div == TICK_CYCLES - 1) ? 32'd0 : div + 32'd1;
    end

    // 5-digit BCD tick counter, digit 0 (most significant) in bits [19:16]
    reg [19:0] bcd = 20'd0;

    function [19:0] bcd_inc(input [19:0] v);
        integer d;
        reg carry;
        begin
            bcd_inc = v;
            carry = 1'b1;
            for (d = 0; d < 5; d = d + 1) begin
                if (carry) begin
                    if (v[4*d +: 4] == 4'd9) bcd_inc[4*d +: 4] = 4'd0;
                    else begin
                        bcd_inc[4*d +: 4] = v[4*d +: 4] + 4'd1;
                        carry = 1'b0;
                    end
                end
            end
        end
    endfunction

    // message sequencer
    reg        sending = 1'b0;
    reg [5:0]  idx     = 6'd0;
    reg        start   = 1'b0;
    wire       busy;
    reg        led0    = 1'b0;

    // byte number `i` of the banner (a continuous assignment, so it is valid from time 0 in simulation)
    function [7:0] msg_byte(input [5:0] i, input [19:0] digits);
        begin
            if (i < PLEN)
                msg_byte = PREFIX[8*(PLEN - 1 - i) +: 8];
            else if (i < PLEN + 5)
                msg_byte = 8'h30 + digits[4*(PLEN + 4 - i) +: 4];
            else if (i == PLEN + 5)
                msg_byte = 8'h0d;
            else
                msg_byte = 8'h0a;
        end
    endfunction

    wire [7:0] ch = msg_byte(idx, bcd);

    always @(posedge clk) begin
        start <= 1'b0;
        if (tick) begin
            led0 <= ~led0;
            if (!sending) begin
                sending <= 1'b1;
                idx     <= 6'd0;
            end
        end
        if (sending && !busy && !start) begin
            if (idx == MLEN) begin
                sending <= 1'b0;
                bcd     <= bcd_inc(bcd);
            end else begin
                start <= 1'b1;
                idx   <= idx + 6'd1;
            end
        end
    end

    // the byte for `start` is the one *before* idx was incremented
    reg [7:0] ch_q;
    always @(posedge clk) if (sending && !busy && !start) ch_q <= ch;

    uart_tx #(.CLKS_PER_BIT(CLK_HZ / BAUD)) u_tx (
        .clk(clk), .start(start), .data(ch_q), .tx(uart_tx), .busy(busy)
    );

    assign led = ~{5'b00000, led0};            // active low: only LED0 blinks
endmodule
