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
    logic [31:0] mem[0:DEPTH-1];
    initial for (int i = 0; i < DEPTH; i++)
        mem[i] = 32'b0;

    logic [$clog2(DEPTH)-1:0] idx;
    assign idx = addr[$clog2(DEPTH)+1:2];

    always_ff @(posedge clk)
        if (we) begin
            if (be[0])
                mem[idx][7:0] <= wd[7:0];
            if (be[1])
                mem[idx][15:8] <= wd[15:8];
            if (be[2])
                mem[idx][23:16] <= wd[23:16];
            if (be[3])
                mem[idx][31:24] <= wd[31:24];
        end
    assign rd = mem[idx];
endmodule
