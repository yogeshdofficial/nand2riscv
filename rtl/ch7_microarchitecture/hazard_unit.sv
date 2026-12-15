// [ch7.5.1 optional] Pipeline hazard unit: operand forwarding + load-use stall
//  fwd_*: 00 register value   01 forward from WB   10 forward from MEM
module hazard_unit (
    input  logic [4:0] id_rs1, id_rs2,  // instruction being decoded
    input  logic [4:0] ex_rs1, ex_rs2, ex_rd,  // instruction executing
    input  logic       ex_load,
    input  logic [4:0] mem_rd, wb_rd,
    input  logic       mem_rw, wb_rw,
    output logic [1:0] fwd_a, fwd_b,
    output logic       stall
);

    // TODO: implement Pipeline hazard unit: operand forwarding + load-use stall

endmodule
