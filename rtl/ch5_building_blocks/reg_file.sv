// [ch5.5.3 core] Register file 32x32, x0 = 0
module reg_file (
    input  logic        clk, we,
    input  logic [4:0]  ra1, ra2, wa,
    input  logic [31:0] wd,
    output logic [31:0] rd1, rd2
);

    // Core tests read the array directly: keep the register array named `regs` (x0 = regs[0]).
    // TODO: implement Register file 32x32, x0 = 0

endmodule
