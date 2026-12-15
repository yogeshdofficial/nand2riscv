// [ch3.5.1 optional] Two-flop synchronizer for asynchronous inputs (buttons, UART rx)
module synchronizer #(
    parameter W = 1
) (
    input  logic         clk,
    input  logic [W-1:0] d,
    output logic [W-1:0] q
);
    logic [W-1:0] mid;
    always_ff @(posedge clk) begin
        mid <= d;
        q   <= mid;
    end
endmodule
