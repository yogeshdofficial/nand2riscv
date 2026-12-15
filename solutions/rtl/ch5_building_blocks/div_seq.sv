// [ch5.2.15 optional] Sequential restoring divider, unsigned, N cycles.
// Divide by zero gives q = all ones, r = a (exactly what RISC-V DIVU/REMU require).
module div_seq #(
    parameter N = 32
) (
    input  logic         clk, rst, start,
    input  logic [N-1:0] a, b,  // a / b
    output logic         busy, done,
    output logic [N-1:0] q, r
);
    logic [N-1:0]       divisor, quot, rem;
    logic [$clog2(N):0] cnt;
    logic [N:0]         trial;  // {rem, next dividend bit}
    assign trial = {rem, quot[N-1]};

    always_ff @(posedge clk) begin
        done <= 1'b0;
        if (rst) begin
            busy <= 1'b0;
        end else if (start && !busy) begin
            busy    <= 1'b1;
            cnt     <= '0;
            rem     <= '0;
            quot    <= a;
            divisor <= b;
        end else if (busy) begin
            if (trial >= {1'b0, divisor}) begin
                rem  <= N'(trial - {1'b0, divisor});
                quot <= {quot[N-2:0], 1'b1};
            end else begin
                rem  <= trial[N-1:0];
                quot <= {quot[N-2:0], 1'b0};
            end
            cnt <= cnt + 1'b1;
            if (cnt == N - 1) begin
                busy <= 1'b0;
                done <= 1'b1;
            end
        end
    end
    assign q = quot;
    assign r = rem;
endmodule
