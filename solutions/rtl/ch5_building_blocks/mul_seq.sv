// [ch5.2.14 optional] Sequential shift-and-add multiplier, unsigned NxN -> 2N, N cycles.
// start (1 cycle) loads a,b; done pulses for one cycle when p is valid.
module mul_seq #(
    parameter N = 32
) (
    input  logic           clk, rst, start,
    input  logic [N-1:0]   a, b,
    output logic           busy, done,
    output logic [2*N-1:0] p
);
    logic [2*N-1:0]     mcand, acc;
    logic [N-1:0]       mplier;
    logic [$clog2(N):0] cnt;

    always_ff @(posedge clk) begin
        done <= 1'b0;
        if (rst) begin
            busy <= 1'b0;
            acc  <= '0;
        end else if (start && !busy) begin
            busy   <= 1'b1;
            acc    <= '0;
            cnt    <= '0;
            mcand  <= {{N {1'b0}}, a};
            mplier <= b;
        end else if (busy) begin
            if (mplier[0])
                acc <= acc + mcand;
            mcand  <= mcand << 1;
            mplier <= mplier >> 1;
            cnt    <= cnt + 1'b1;
            if (cnt == N - 1) begin
                busy <= 1'b0;
                done <= 1'b1;
            end
        end
    end
    assign p = acc;
endmodule
