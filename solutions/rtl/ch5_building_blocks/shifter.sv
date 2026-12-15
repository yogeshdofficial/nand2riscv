// [ch5.2.10 core] Barrel shifter: 5 mux levels (shift by 1,2,4,8,16).  op: 0 SLL  1 SRL  2 SRA  (3 = SRL)
// Left shift = reverse, shift right, reverse back.
module shifter (
    input  logic [31:0] a,
    input  logic [4:0]  sh,
    input  logic [1:0]  op,
    output logic [31:0] y
);
    logic        fill;
    logic [31:0] x[0:5];
    assign fill = (op == 2'd2) & a[31];

    function automatic logic [31:0] rev(input logic [31:0] v);
        for (int i = 0; i < 32; i++)
            rev[i] = v[31-i];
    endfunction

    assign x[0] = (op == 2'd0) ? rev(a) : a;
    for (genvar k = 0; k < 5; k++) begin : lvl
        mux2 #(
            32,
            0
        ) u_m (
            .d0 (x[k]),
            .d1 ({{(1 << k) {fill}}, x[k][31:(1<<k)]}),
            .s  (sh[k]),
            .y  (x[k+1])
        );
    end
    assign y = (op == 2'd0) ? rev(x[5]) : x[5];
endmodule
