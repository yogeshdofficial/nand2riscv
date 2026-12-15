// [ch3.2.2 optional] D latch: transparent while en = 1, holds while en = 0
module d_latch (
    input  logic en, d,
    output logic q
);
    always_latch
        if (en)
            q = d;
endmodule
