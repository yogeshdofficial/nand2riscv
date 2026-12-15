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
    localparam NOP = 32'h0000_0013;

    // ============================ IF ============================
    logic [31:0] pc, pc_next, pc_plus4, redirect_pc;
    logic        stall, redirect, ex_stop;
    assign pc_plus4 = pc + 32'd4;
    assign pc_next = redirect ? redirect_pc : pc_plus4;
    dff_en_rst #(
        32
    ) u_pc (
        .clk,
        .rst,
        .en (~stall & ~ex_stop),
        .d  (pc_next),
        .q  (pc)
    );
    assign imem_addr = pc;

    logic [31:0] id_pc, id_instr;
    always_ff @(posedge clk)
        if (rst || redirect || ex_stop) begin
            id_pc    <= 32'b0;
            id_instr <= NOP;
        end else if (!stall) begin
            id_pc    <= pc;
            id_instr <= imem_data;
        end

    // ============================ ID ============================
    logic       c_rw, c_mw, c_br, c_jmp, c_jalr, c_apc, c_bimm, c_md, c_halt, c_ill;
    logic [2:0] c_imm;
    logic [3:0] c_aop;
    logic [1:0] c_wb;
    control_unit
      u_ctl (
        .opcode    (id_instr[6:0]),
        .funct3    (id_instr[14:12]),
        .funct7    (id_instr[31:25]),
        .reg_write (c_rw),
        .mem_write (c_mw),
        .branch    (c_br),
        .jump      (c_jmp),
        .jalr      (c_jalr),
        .alu_a_pc  (c_apc),
        .alu_b_imm (c_bimm),
        .is_muldiv (c_md),
        .imm_src   (c_imm),
        .alu_op    (c_aop),
        .wb        (c_wb),
        .halt      (c_halt),
        .illegal   (c_ill)
    );

    logic [31:0] rd1, rd2, id_imm, wb_data, id_a, id_b;
    logic [4:0]  w_rd;
    logic        w_rw;
    reg_file
      u_rf (
        .clk,
        .we  (w_rw),
        .ra1 (id_instr[19:15]),
        .ra2 (id_instr[24:20]),
        .wa  (w_rd),
        .wd  (wb_data),
        .rd1,
        .rd2
    );
    imm_gen
      u_ext (
        .instr (id_instr[31:7]),
        .src   (c_imm),
        .imm   (id_imm)
    );
    // write-back -> decode bypass (the register file writes at the clock edge)
    assign id_a = (w_rw && w_rd != 5'd0 && w_rd == id_instr[19:15]) ? wb_data : rd1;
    assign id_b = (w_rw && w_rd != 5'd0 && w_rd == id_instr[24:20]) ? wb_data : rd2;

    // ---------------------------- ID/EX ----------------------------
    logic [31:0] ex_pc, ex_a, ex_b, ex_imm;
    logic [4:0]  ex_rs1, ex_rs2, ex_rd;
    logic [2:0]  ex_f3;
    logic [3:0]  ex_aop;
    logic [1:0]  ex_wb;
    logic        ex_rw, ex_mw, ex_br, ex_jmp, ex_jalr, ex_apc, ex_bimm, ex_md, ex_halt, ex_ill;
    always_ff @(posedge clk)
        if (rst || stall || redirect || ex_stop) begin  // insert a bubble
            {ex_rw, ex_mw, ex_br, ex_jmp, ex_jalr, ex_apc, ex_bimm, ex_md, ex_halt, ex_ill} <= '0;
            ex_wb                                                                           <= 2'd0;
            ex_aop                                                                          <= 4'd0;
            ex_rd                                                                           <= 5'd0;
        end else begin
            ex_pc   <= id_pc;
            ex_a    <= id_a;
            ex_b    <= id_b;
            ex_imm  <= id_imm;
            ex_rs1  <= id_instr[19:15];
            ex_rs2  <= id_instr[24:20];
            ex_rd   <= id_instr[11:7];
            ex_f3   <= id_instr[14:12];
            ex_aop  <= c_aop;
            ex_wb   <= c_wb;
            ex_rw   <= c_rw;
            ex_mw   <= c_mw;
            ex_br   <= c_br;
            ex_jmp  <= c_jmp;
            ex_jalr <= c_jalr;
            ex_apc  <= c_apc;
            ex_bimm <= c_bimm;
            ex_md   <= c_md;
            ex_halt <= c_halt;
            ex_ill  <= c_ill;
        end

    // ============================ EX ============================
    logic [1:0]  fwd_a, fwd_b;
    logic [31:0] mem_val, fa, fb, opa, opb, alu_y, md_y, result, ex_val;
    logic [4:0]  m_rd;
    logic        m_rw, ex_load;
    assign ex_load = (ex_wb == 2'd1);
    hazard_unit
      u_hz (
        .id_rs1 (id_instr[19:15]),
        .id_rs2 (id_instr[24:20]),
        .ex_rs1,
        .ex_rs2,
        .ex_rd,
        .ex_load,
        .mem_rd (m_rd),
        .wb_rd  (w_rd),
        .mem_rw (m_rw),
        .wb_rw  (w_rw),
        .fwd_a,
        .fwd_b,
        .stall
    );
    mux4 #(
        32,
        0
    ) u_fa (
        .d0 (ex_a),
        .d1 (wb_data),
        .d2 (mem_val),
        .d3 (mem_val),
        .s  (fwd_a),
        .y  (fa)
    );
    mux4 #(
        32,
        0
    ) u_fb (
        .d0 (ex_b),
        .d1 (wb_data),
        .d2 (mem_val),
        .d3 (mem_val),
        .s  (fwd_b),
        .y  (fb)
    );
    mux2 #(
        32,
        0
    ) u_oa (
        .d0 (fa),
        .d1 (ex_pc),
        .s  (ex_apc),
        .y  (opa)
    );
    mux2 #(
        32,
        0
    ) u_ob (
        .d0 (fb),
        .d1 (ex_imm),
        .s  (ex_bimm),
        .y  (opb)
    );
    alu
      u_alu (
        .a    (opa),
        .b    (opb),
        .op   (ex_aop),
        .y    (alu_y),
        .zero ()
    );
    mul_div
      u_md (
        .a  (fa),
        .b  (fb),
        .f3 (ex_f3),
        .y  (md_y)
    );
    assign result = ex_md ? md_y : alu_y;

    logic taken;
    branch_unit
      u_br (
        .a  (fa),
        .b  (fb),
        .f3 (ex_f3),
        .taken
    );
    assign redirect = ex_jmp | ex_jalr | (ex_br & taken);
    assign redirect_pc = ex_jalr ? {alu_y[31:1], 1'b0} : alu_y;
    assign ex_stop = ex_halt | ex_ill;
    mux4 #(
        32,
        0
    ) u_val (
        .d0 (result),
        .d1 (alu_y),
        .d2 (ex_pc + 32'd4),
        .d3 (ex_imm),
        .s  (ex_wb),
        .y  (ex_val)
    );

    // ---------------------------- EX/MEM ----------------------------
    logic [31:0] m_val, m_addr, m_wdata;
    logic [2:0]  m_f3;
    logic        m_mw, m_load, m_halt, m_ill;
    always_ff @(posedge clk)
        if (rst)
            {m_rw, m_mw, m_load, m_halt, m_ill} <= '0;
        else begin
            m_val   <= ex_val;
            m_addr  <= alu_y;
            m_wdata <= fb;
            m_rd    <= ex_rd;
            m_f3    <= ex_f3;
            m_rw    <= ex_rw;
            m_mw    <= ex_mw;
            m_load  <= ex_load;
            m_halt  <= ex_halt;
            m_ill   <= ex_ill;
        end

    // ============================ MEM ============================
    logic [31:0] load_y;
    assign dmem_addr = m_addr;
    assign dmem_we = m_mw;
    store_unit
      u_st (
        .f3   (m_f3),
        .off  (m_addr[1:0]),
        .data (m_wdata),
        .be   (dmem_be),
        .wd   (dmem_wdata)
    );
    load_unit
      u_ld (
        .f3   (m_f3),
        .off  (m_addr[1:0]),
        .word (dmem_rdata),
        .y    (load_y)
    );
    assign mem_val = m_load ? load_y : m_val;

    // ---------------------------- MEM/WB ----------------------------
    logic [31:0] w_val;
    logic        w_halt, w_ill;
    always_ff @(posedge clk)
        if (rst)
            {w_rw, w_halt, w_ill} <= '0;
        else begin
            w_val  <= mem_val;
            w_rd   <= m_rd;
            w_rw   <= m_rw;
            w_halt <= m_halt;
            w_ill  <= m_ill;
        end

    // ============================ WB ============================
    assign wb_data = w_val;
    assign halt = w_halt;
    assign illegal = w_ill;
endmodule
