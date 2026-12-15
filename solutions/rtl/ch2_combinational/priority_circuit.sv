// [ch2.8.5 optional] Priority circuit: grants only the highest-numbered request
module priority_circuit #(
    parameter N = 8
) (
    input  logic [N-1:0] req,
    output logic [N-1:0] grant,
    output logic         valid
);
    always_comb begin
        grant = '0;
        for (int i = 0; i < N; i++)
            if (req[i]) begin
                grant    = '0;
                grant[i] = 1'b1;
            end  // later (higher) i overrides
    end
    assign valid = |req;
endmodule
