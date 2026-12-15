// [ch3.2.6 optional] D flip-flop with ASYNCHRONOUS reset (acts immediately, no clock needed)
module dff_arst #(
    parameter W = 32
) (
    input  logic         clk, rst,
    input  logic [W-1:0] d,
    output logic [W-1:0] q
);
    always_ff @(posedge clk or posedge rst)
        if (rst)
            q <= '0;
        else
            q <= d;
endmodule
