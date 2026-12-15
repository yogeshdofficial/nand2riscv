// [ch7.3.4 core] Load unit (LB LH LW LBU LHU)
module load_unit (
    input  logic [2:0]  f3,
    input  logic [1:0]  off,
    input  logic [31:0] word,
    output logic [31:0] y
);
    logic [7:0]  b;
    logic [15:0] h;
    assign b = 8'(word >> (8 * off));
    assign h = off[1] ? word[31:16] : word[15:0];

    always_comb case (f3)
        3'b000:  y = {{24 {b[7]}}, b};
        3'b001:  y = {{16 {h[15]}}, h};
        3'b100:  y = {24'b0, b};
        3'b101:  y = {16'b0, h};
        default: y = word;
    endcase
endmodule
