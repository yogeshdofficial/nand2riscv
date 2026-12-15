// [ch4.1.4 optional] Zero extension: pad with zeros
module zero_extend #(
    parameter IN  = 8,
    parameter OUT = 32
) (
    input  logic [IN-1:0]  a,
    output logic [OUT-1:0] y
);
    assign y = {{(OUT - IN) {1'b0}}, a};
endmodule
