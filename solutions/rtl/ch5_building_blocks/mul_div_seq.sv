// [ch5.2.19 optional] Full RV32M unit on the sequential multiplier/divider (drop-in for mul_div
// when you need a small, synthesizable design).  start pulses for 1 cycle; wait for done; y valid then.
module mul_div_seq (
    input  logic        clk, rst, start,
    input  logic [31:0] a, b,
    input  logic [2:0]  f3,
    output logic        busy, done,
    output logic [31:0] y
);
    // operand preparation (live while start is high)
    logic        sa, sb, is_div;
    logic [31:0] ua, ub;
    assign is_div = f3[2];
    assign sa = (f3 == 3'd1) | (f3 == 3'd2) | (f3 == 3'd4) | (f3 == 3'd6);  // a treated as signed
    assign sb = (f3 == 3'd1) | (f3 == 3'd4) | (f3 == 3'd6);  // b treated as signed
    assign ua = (sa & a[31]) ? -a : a;
    assign ub = (sb & b[31]) ? -b : b;

    // latched at start
    logic [2:0]  f3_q;
    logic        neg, bz;
    logic [31:0] a_q;
    logic        ok;
    assign ok = start & ~busy;

    always_ff @(posedge clk)
        if (ok) begin
            f3_q <= f3;
            a_q  <= a;
            bz   <= (b == 32'b0);
            case (f3)
                3'd1,
                3'd4:
                    neg <= a[31] ^ b[31];
                3'd2,
                3'd6:
                    neg <= a[31];
                default:
                    neg <= 1'b0;
            endcase
        end

    logic [63:0] p;
    logic [31:0] q, r;
    logic        mul_busy, mul_done, div_busy, div_done;
    mul_seq #(
        32
    ) u_mul (
        .clk,
        .rst,
        .start (ok & ~is_div),
        .a     (ua),
        .b     (ub),
        .busy  (mul_busy),
        .done  (mul_done),
        .p
    );
    div_seq #(
        32
    ) u_div (
        .clk,
        .rst,
        .start (ok & is_div),
        .a     (ua),
        .b     (ub),
        .busy  (div_busy),
        .done  (div_done),
        .q,
        .r
    );

    logic [63:0] p_fix;
    logic [31:0] res;
    assign p_fix = neg ? -p : p;
    always_comb case (f3_q)
        3'd0:
            res = p_fix[31:0];
        3'd1,
        3'd2,
        3'd3:
            res = p_fix[63:32];
        3'd4:
            res = bz ? 32'hFFFF_FFFF : neg ? -q : q;
        3'd5:
            res = q;
        3'd6:
            res = bz ? a_q : neg ? -r : r;
        default:
            res = r;
    endcase

    logic fin;
    assign fin = mul_done | div_done;
    assign busy = mul_busy | div_busy;
    always_ff @(posedge clk) begin
        done <= 1'b0;
        if (rst)
            done <= 1'b0;
        else if (fin) begin
            y    <= res;
            done <= 1'b1;
        end
    end
endmodule
