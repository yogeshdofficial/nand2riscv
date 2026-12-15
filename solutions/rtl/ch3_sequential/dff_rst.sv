// [ch3.2.5 core] D flip-flop, synchronous reset
module dff_rst #(
    parameter W = 32
) (
    input  logic         clk, rst,
    input  logic [W-1:0] d,
    output logic [W-1:0] q
);
    always_ff @(posedge clk)
        if (rst)
            q <= '0;
        else
            q <= d;
endmodule
