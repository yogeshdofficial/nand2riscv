// [ch7.3.5 core] Store unit (SB SH SW)
module store_unit (
    input  logic [2:0]  f3,
    input  logic [1:0]  off,
    input  logic [31:0] data,
    output logic [3:0]  be,
    output logic [31:0] wd
);
    always_comb case (f3[1:0])
        2'b00: begin
            be = 4'b0001 << off;
            wd = {4 {data[7:0]}};
        end
        2'b01: begin
            be = off[1] ? 4'b1100 : 4'b0011;
            wd = {2 {data[15:0]}};
        end
        default: begin
            be = 4'b1111;
            wd = data;
        end
    endcase
endmodule
