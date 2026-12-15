// [ch2.8.4 optional] N:2^N decoder with enable (one-hot output); regfile write-enable idea
module decoder #(
    parameter N = 3
) (
    input  logic [N-1:0]    a,
    input  logic            en,
    output logic [2**N-1:0] y
);

    // TODO: implement N:2^N decoder with enable (one-hot output); regfile write-enable idea

endmodule
