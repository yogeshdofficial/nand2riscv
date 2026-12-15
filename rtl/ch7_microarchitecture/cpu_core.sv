// [ch7.3.8 core] Single-cycle RV32IM core
module cpu_core (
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
    // TODO: implement Single-cycle RV32IM core

endmodule
