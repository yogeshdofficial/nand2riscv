// [ch5.2.10 core] Barrel shifter: 5 mux levels (shift by 1,2,4,8,16).  op: 0 SLL  1 SRL  2 SRA  (3 = SRL)
// Left shift = reverse, shift right, reverse back.
module shifter (
    input  logic [31:0] a,
    input  logic [4:0]  sh,
    input  logic [1:0]  op,
    output logic [31:0] y
);

    // TODO: implement Barrel shifter: 5 mux levels (shift by 1,2,4,8,16).  op: 0 SLL  1 SRL

endmodule
