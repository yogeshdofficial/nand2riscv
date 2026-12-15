// [ch5.5.2 core] RAM / data memory with byte enables
module data_mem #(
    parameter DEPTH = 1024
) (
    input  logic        clk, we,
    input  logic [31:0] addr,
    input  logic [3:0]  be,
    input  logic [31:0] wd,
    output logic [31:0] rd
);

    // Core tests read the array directly: keep the memory array named `mem`.
    // TODO: implement RAM / data memory with byte enables

endmodule
