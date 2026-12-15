// [ch7.3.9 core] Core + instruction memory + data memory
module soc #(
    parameter IDEPTH = 1024,
    parameter DDEPTH = 1024,
    parameter INIT   = ""
) (
    input  logic clk, rst,
    output logic halt, illegal
);

    // Keep instance names u_core, u_imem, u_dmem - the program tests drive them directly.
    // TODO: implement Core + instruction memory + data memory

endmodule
