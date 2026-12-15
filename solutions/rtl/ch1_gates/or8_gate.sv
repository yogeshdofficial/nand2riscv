// [ch1.5.17 optional] 8-input OR: a tree of OR gates ("is any bit of this byte set?")
module or8_gate (
    input  logic [7:0] a,
    output logic       y
);
    logic o01, o23, o45, o67, o0123, o4567;
    or_gate
      u_01 (
        .a (a[0]),
        .b (a[1]),
        .y (o01)
    );
    or_gate
      u_23 (
        .a (a[2]),
        .b (a[3]),
        .y (o23)
    );
    or_gate
      u_45 (
        .a (a[4]),
        .b (a[5]),
        .y (o45)
    );
    or_gate
      u_67 (
        .a (a[6]),
        .b (a[7]),
        .y (o67)
    );
    or_gate
      u_03 (
        .a (o01),
        .b (o23),
        .y (o0123)
    );
    or_gate
      u_47 (
        .a (o45),
        .b (o67),
        .y (o4567)
    );
    or_gate
      u_07 (
        .a (o0123),
        .b (o4567),
        .y
    );
endmodule
