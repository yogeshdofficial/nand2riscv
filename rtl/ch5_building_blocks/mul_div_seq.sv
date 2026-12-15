// [ch5.2.19 optional] Full RV32M unit on the sequential multiplier/divider (drop-in for mul_div
// when you need a small, synthesizable design).  start pulses for 1 cycle; wait for done; y valid then.
module mul_div_seq (
    input  logic        clk, rst, start,
    input  logic [31:0] a, b,
    input  logic [2:0]  f3,
    output logic        busy, done,
    output logic [31:0] y
);

    // TODO: implement Full RV32M unit on the sequential multiplier/divider (drop-in for mul_

endmodule
