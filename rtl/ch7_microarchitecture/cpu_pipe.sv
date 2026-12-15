// [ch7.5.2 optional] Classic 5-stage pipelined RV32IM core: IF ID EX MEM WB.
// Forwarding (MEM->EX, WB->EX, WB->ID bypass), 1-cycle load-use stall, branches/jumps resolved in EX
// (2-cycle flush).  ECALL/illegal stop fetching, older instructions drain, then halt rises.
// Same ports as cpu_core, so soc_pipe is a drop-in replacement.
module cpu_pipe (
    input  logic        clk, rst,
    output logic [31:0] imem_addr,
    input  logic [31:0] imem_data,
    output logic [31:0] dmem_addr, dmem_wdata,
    output logic [3:0]  dmem_be,
    output logic        dmem_we,
    input  logic [31:0] dmem_rdata,
    output logic        halt, illegal
);

    // Keep instance names u_rf (register file) - the program tests read u_core.u_rf.regs.
    // TODO: implement Classic 5-stage pipelined RV32IM core: IF ID EX MEM WB.

endmodule
