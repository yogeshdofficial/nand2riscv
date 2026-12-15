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
    // fetch
    logic [31:0] pc, pc_next, pc_plus4, target;
    logic        stop, taken, pc_sel;
    assign stop = halt | illegal;
    dff_en_rst #(
        32
    ) u_pc (
        .clk,
        .rst,
        .en (~stop),
        .d  (pc_next),
        .q  (pc)
    );
    adder #(
        32
    ) u_inc (
        .a    (pc),
        .b    (32'd4),
        .cin  (1'b0),
        .y    (pc_plus4),
        .cout ()
    );
    assign imem_addr = pc;

    // decode
    logic [31:0] instr;
    logic [2:0]  f3;
    logic [6:0]  f7;
    assign instr = imem_data;
    assign f3 = instr[14:12];
    assign f7 = instr[31:25];

    logic       reg_write, mem_write, branch, jump, jalr, a_pc, b_imm, is_md;
    logic [2:0] imm_src;
    logic [3:0] alu_op;
    logic [1:0] wb;
    control_unit
      u_ctl (
        .opcode    (instr[6:0]),
        .funct3    (f3),
        .funct7    (f7),
        .reg_write,
        .mem_write,
        .branch,
        .jump,
        .jalr,
        .alu_a_pc  (a_pc),
        .alu_b_imm (b_imm),
        .is_muldiv (is_md),
        .imm_src,
        .alu_op,
        .wb,
        .halt,
        .illegal
    );

    logic [31:0] rd1, rd2, imm, wb_data;
    reg_file
      u_rf (
        .clk,
        .we  (reg_write & ~stop),
        .ra1 (instr[19:15]),
        .ra2 (instr[24:20]),
        .wa  (instr[11:7]),
        .wd  (wb_data),
        .rd1,
        .rd2
    );
    imm_gen
      u_ext (
        .instr (instr[31:7]),
        .src   (imm_src),
        .imm
    );

    // execute
    logic [31:0] opa, opb, alu_y, md_y, result;
    logic        zero;
    mux2 #(
        32,
        0
    ) u_mux_a (
        .d0 (rd1),
        .d1 (pc),
        .s  (a_pc),
        .y  (opa)
    );
    mux2 #(
        32,
        0
    ) u_mux_b (
        .d0 (rd2),
        .d1 (imm),
        .s  (b_imm),
        .y  (opb)
    );
    alu
      u_alu (
        .a  (opa),
        .b  (opb),
        .op (alu_op),
        .y  (alu_y),
        .zero
    );
    mul_div
      u_md (
        .a (rd1),
        .b (rd2),
        .f3,
        .y (md_y)
    );
    mux2 #(
        32,
        0
    ) u_mux_r (
        .d0 (alu_y),
        .d1 (md_y),
        .s  (is_md),
        .y  (result)
    );

    // branch / jump
    branch_unit
      u_br (
        .a (rd1),
        .b (rd2),
        .f3,
        .taken
    );
    assign pc_sel = jump | jalr | (branch & taken);
    assign target = jalr ? {alu_y[31:1], 1'b0} : alu_y;
    mux2 #(
        32,
        0
    ) u_mux_pc (
        .d0 (pc_plus4),
        .d1 (target),
        .s  (pc_sel),
        .y  (pc_next)
    );

    // memory
    logic [31:0] load_y;
    assign dmem_addr = alu_y;
    assign dmem_we = mem_write & ~stop;
    store_unit
      u_st (
        .f3,
        .off  (alu_y[1:0]),
        .data (rd2),
        .be   (dmem_be),
        .wd   (dmem_wdata)
    );
    load_unit
      u_ld (
        .f3,
        .off  (alu_y[1:0]),
        .word (dmem_rdata),
        .y    (load_y)
    );

    // write back
    mux4 #(
        32,
        0
    ) u_mux_wb (
        .d0 (result),
        .d1 (load_y),
        .d2 (pc_plus4),
        .d3 (imm),
        .s  (wb),
        .y  (wb_data)
    );
endmodule
