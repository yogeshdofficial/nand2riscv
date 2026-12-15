// [ch5.4.1 optional] N-bit up counter with enable and synchronous reset
module counter #(
    parameter N = 8
) (
    input  logic         clk, rst, en,
    output logic [N-1:0] q
);
    always_ff @(posedge clk)
        if (rst)
            q <= '0;
        else if (en)
            q <= q + 1'b1;
endmodule
