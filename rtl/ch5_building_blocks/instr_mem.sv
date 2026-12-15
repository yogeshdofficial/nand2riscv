// [ch5.5.1 core] ROM / instruction memory
module instr_mem #(
    parameter DEPTH = 1024,
    parameter INIT  = ""
) (
    input  logic [31:0] addr,
    output logic [31:0] rd
);

    // The test writes the array directly: keep the memory array named `mem`.
    // TODO: implement ROM / instruction memory

endmodule
