// [ch3.2.4 core] D flip-flop, enable + synchronous reset (PC register)
module dff_en_rst #(
    parameter W = 32
) (
    input  logic         clk, rst, en,
    input  logic [W-1:0] d,
    output logic [W-1:0] q
);
    always_ff @(posedge clk)
        if (rst)
            q <= '0;
        else if (en)
            q <= d;
endmodule
