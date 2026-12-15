// [ch5.4.2 optional] Shift register with serial in/out and parallel load/read
module shift_reg #(
    parameter N = 8
) (
    input  logic         clk, rst, load,
    input  logic [N-1:0] d,
    input  logic         sin,
    output logic [N-1:0] q,
    output logic         sout
);
    always_ff @(posedge clk)
        if (rst)
            q <= '0;
        else if (load)
            q <= d;
        else
            q <= {q[N-2:0], sin};
    assign sout = q[N-1];
endmodule
