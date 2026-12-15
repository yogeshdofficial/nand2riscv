// [ch5.2.14 optional] Sequential shift-and-add multiplier, unsigned NxN -> 2N, N cycles.
// start (1 cycle) loads a,b; done pulses for one cycle when p is valid.
module mul_seq #(
    parameter N = 32
) (
    input  logic           clk, rst, start,
    input  logic [N-1:0]   a, b,
    output logic           busy, done,
    output logic [2*N-1:0] p
);

    // TODO: implement Sequential shift-and-add multiplier, unsigned NxN -> 2N, N cycles.

endmodule
