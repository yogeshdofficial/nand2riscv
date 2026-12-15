// [ch3.2.3 optional] D flip-flop (positive edge, no reset)
module dff #(
    parameter W = 1
) (
    input  logic         clk,
    input  logic [W-1:0] d,
    output logic [W-1:0] q
);
    always_ff @(posedge clk) q <= d;
endmodule
