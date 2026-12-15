// [ch3.4.2 optional] Mealy FSM: same 1101 detector, output depends on state AND input (one state fewer)
module seq_detect_mealy (
    input  logic clk, rst, a,
    output logic y
);
    typedef enum logic [1:0] {
        S0,
        S1,
        S11,
        S110
    } state_t;
    state_t state, next;

    always_ff @(posedge clk)
        if (rst)
            state <= S0;
        else
            state <= next;

    always_comb case (state)
        S0:      if (a)
            next = S1;
        else
            next = S0;
        S1:      if (a)
            next = S11;
        else
            next = S0;
        S11:     if (a)
            next = S11;
        else
            next = S110;
        default: if (a)
            next = S1;
        else
            next = S0;  // S110
    endcase

    assign y = (state == S110) & a;
endmodule
