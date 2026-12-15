// [ch2.8.1 core] 2:1 mux, W bits wide.  s selects d1.
// GATES=1 (default): built from gates, y = (d0 & ~s) | (d1 & s).  GATES=0: plain `?:` (fast to simulate;
// the CPU datapath uses it).  Same behaviour, the test grades both.
module mux2 #(
    parameter W     = 32,
    parameter GATES = 1
) (
    input  logic [W-1:0] d0, d1,
    input  logic         s,
    output logic [W-1:0] y
);

    // TODO: implement 2:1 mux, W bits wide.  s selects d1.

endmodule
