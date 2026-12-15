// [ch4.1.3 optional] Sign extension by bit swizzling: replicate the top bit
module sign_extend #(
    parameter IN  = 12,
    parameter OUT = 32
) (
    input  logic [IN-1:0]  a,
    output logic [OUT-1:0] y
);

    // TODO: implement Sign extension by bit swizzling: replicate the top bit

endmodule
