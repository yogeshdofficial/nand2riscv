# Style guide

Follows the spirit of the lowRISC / ChipsAlliance SystemVerilog guides, trimmed for a teaching repo.
`python rv.py --style` enforces the mechanical rules (use `--solutions` for the reference designs).

**Files**
- One module per file; the file name is the module name (`alu.sv` -> `module alu`).
- First line is the catalogue tag: `// [ch5.2.12 core] RV32I ALU` (`core` = needed by the final CPU).
- 4-space indent, no tabs, no trailing whitespace, lines <= 110 columns, file ends with a newline.

**Naming**
- `snake_case` for modules, signals, instances, labels. Name modules by function (`reg_file`, `alu`, `cpu_core`);
  gates end in `_gate` (`and_gate`) because plain `and`/`or`/`not` are Verilog primitives.
- Parameters are `UPPER_CASE` (`W`, `N`, `DEPTH`). Instances start with `u_`. Generate blocks are labelled.
- Active-high signals; `n_`-free: write the inverted value as `~sig`. Clock `clk`, synchronous reset `rst`.
- Buses are `[W-1:0]`, little-endian, declared with `logic`.

**Code**
- `logic` only (no `reg`/`wire`/`integer`). `always_ff` (non-blocking `<=`), `always_comb`, `always_latch`.
- Connect ports by name (`.a(x)` or `.a` when the names match). No positional connections to your own modules.
- Every `generate for` has a `begin : label`.
- No magic numbers where a named parameter or the book's encoding table fits; document encodings next to the module.
- Combinational blocks assign every output on every path (no accidental latches); verilator `--lint` must be clean.

**Tests (Python)**
- `tests/test_<module>.py`, starts with `# [chC.S.N core|optional] title`, declares `TOP = "alu"` and optional `PARAMS = {...}`.
- Check against a Python model, use `rvt.Check` / `rvt.comb`, no sleeps other than `Timer(1, "ns")` for settling.
