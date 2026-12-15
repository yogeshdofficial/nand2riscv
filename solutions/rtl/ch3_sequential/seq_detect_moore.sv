// [ch3.4.1 optional] Moore FSM: y = 1 after the input stream has just delivered ...1101 (overlapping)
module seq_detect_moore (
    input  logic clk, rst, a,
    output logic y
);
    typedef enum logic [2:0] {
        S0,
        S1,
        S11,
        S110,
        S1101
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
        S110:    if (a)
            next = S1101;
        else
            next = S0;
        default: if (a)
            next = S11;
        else
            next = S0;  // S1101: the trailing 1 can start 11
    endcase

    assign y = (state == S1101);
endmodule
