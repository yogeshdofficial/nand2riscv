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
    if (GATES) begin : g
        logic         ns;
        logic [W-1:0] t0, t1;
        not_gate #(1)
          u_ns (.a(s), .y(ns));
        and_gate #(
            W
        ) u_t0 (
            .a (d0),
            .b ({W {ns}}),
            .y (t0)
        );
        and_gate #(
            W
        ) u_t1 (
            .a (d1),
            .b ({W {s}}),
            .y (t1)
        );
        or_gate #(
            W
        ) u_y (
            .a (t0),
            .b (t1),
            .y
        );
    end else begin : f
        assign y = s ? d1 : d0;
    end
endmodule
