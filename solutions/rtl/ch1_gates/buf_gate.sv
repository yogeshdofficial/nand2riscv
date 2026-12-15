// [ch1.5.1 optional] Buffer = two inverters
module buf_gate #(
    parameter W = 1
) (
    input  logic [W-1:0] a,
    output logic [W-1:0] y
);
    logic [W-1:0] na;
    not_gate #(W)
      u_n1 (.a, .y(na));
    not_gate #(W)
      u_n2 (.a(na), .y);
endmodule
