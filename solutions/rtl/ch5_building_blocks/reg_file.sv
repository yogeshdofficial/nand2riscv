// [ch5.5.3 core] Register file 32x32, x0 = 0
module reg_file (
    input  logic        clk, we,
    input  logic [4:0]  ra1, ra2, wa,
    input  logic [31:0] wd,
    output logic [31:0] rd1, rd2
);
    logic [31:0] regs[0:31];
    initial for (int i = 0; i < 32; i++)
        regs[i] = 32'b0;

    always_ff @(posedge clk)
        if (we && wa != 5'd0)
            regs[wa] <= wd;

    assign rd1 = (ra1 == 5'd0) ? 32'b0 : regs[ra1];
    assign rd2 = (ra2 == 5'd0) ? 32'b0 : regs[ra2];
endmodule
