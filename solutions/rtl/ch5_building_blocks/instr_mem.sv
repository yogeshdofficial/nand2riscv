// [ch5.5.1 core] ROM / instruction memory
module instr_mem #(
    parameter DEPTH = 1024,
    parameter INIT  = ""
) (
    input  logic [31:0] addr,
    output logic [31:0] rd
);
    logic [31:0] mem[0:DEPTH-1];
    initial begin
        for (int i = 0; i < DEPTH; i++)
            mem[i] = 32'h0000_0013;  // nop
        if (INIT != "")
            $readmemh(INIT, mem);
    end
    assign rd = mem[addr[$clog2(DEPTH)+1:2]];
endmodule
