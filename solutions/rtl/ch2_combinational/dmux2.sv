// [ch2.8.7 optional] 1:2 demultiplexer: routes d to y0 (s=0) or y1 (s=1), the other output is 0
module dmux2 #(
    parameter W = 1
) (
    input  logic [W-1:0] d,
    input  logic         s,
    output logic [W-1:0] y0, y1
);
    logic ns;
    not_gate #(1)
      u_ns (.a(s), .y(ns));
    and_gate #(
        W
    ) u_y0 (
        .a (d),
        .b ({W {ns}}),
        .y (y0)
    );
    and_gate #(
        W
    ) u_y1 (
        .a (d),
        .b ({W {s}}),
        .y (y1)
    );
endmodule
