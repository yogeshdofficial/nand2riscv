// [ch2.8.5 optional] Priority circuit: grants only the highest-numbered request
module priority_circuit #(
    parameter N = 8
) (
    input  logic [N-1:0] req,
    output logic [N-1:0] grant,
    output logic         valid
);

    // TODO: implement Priority circuit: grants only the highest-numbered request

endmodule
