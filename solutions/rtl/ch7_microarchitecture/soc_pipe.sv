// [ch7.5.3 optional] Pipelined core + instruction memory + data memory
module soc_pipe #(
    parameter IDEPTH = 1024,
    parameter DDEPTH = 1024,
    parameter INIT   = ""
) (
    input  logic clk, rst,
    output logic halt, illegal
);
    logic [31:0] ia, id, da, dw, dr;
    logic [3:0]  be;
    logic        we;
    cpu_pipe
      u_core (
        .clk,
        .rst,
        .imem_addr  (ia),
        .imem_data  (id),
        .dmem_addr  (da),
        .dmem_wdata (dw),
        .dmem_be    (be),
        .dmem_we    (we),
        .dmem_rdata (dr),
        .halt,
        .illegal
    );
    instr_mem #(
        IDEPTH,
        INIT
    ) u_imem (
        .addr (ia),
        .rd   (id)
    );
    data_mem #(
        DDEPTH
    ) u_dmem (
        .clk,
        .we,
        .addr (da),
        .be,
        .wd   (dw),
        .rd   (dr)
    );
endmodule
