# nand-to-riscv

Build a **RISC-V (RV32IM) CPU starting from a single NAND gate**, one small, tested component at a time,
in the order of *Digital Design and Computer Architecture: RISC-V Edition*. 79 components: gates, muxes, latches,
adders, ALU, register file, decoder, a single-cycle CPU and an optional 5-stage pipeline.

```
rtl/        YOUR files: empty stubs with the right ports (fill them in)
solutions/  reference designs, same layout (peek only when stuck)
tests/      one test per component, checked against Python models
tools/      assembler, golden RV32IM model, program harness, hints
```

## Start in 60 seconds
```
pip install "cocotb>=2"            # + a simulator:  sudo apt install iverilog | brew install icarus-verilog | Windows: bleyer.org/icarus (tick "add to PATH")
python rv.py --doctor              # checks the setup and runs one real simulation
python rv.py                       # shows your progress and ends with the NEXT STEP
```
Use the same `python` for both commands (`python -m pip install -U "cocotb>=2"` is the safe form inside a venv).
The runner always ends with a panel that tells you what to do, for example:
```
  ┌─ NEXT STEP  ·  25 core components to a working CPU
  │ nand_gate  1.5.0  core: needed by the final CPU
  │ idea     NAND is the only primitive; everything is built from it.
  │ how      Use the Verilog gate primitive per bit: `nand (y[i], a[i], b[i]);` ...
  │ edit     rtl/ch1_gates/nand_gate.sv
  │ test     python rv.py nand_gate
```
When something fails the panel becomes **FIX THIS FIRST**; when everything passes, the next component appears.

## The loop
1. `python rv.py` (or `python rv.py -n`) -> read the **NEXT STEP** panel. `python rv.py --path` shows the whole road.
2. Edit the file named after `edit`, then `python rv.py <module>` (or leave `python rv.py -w` running: it re-tests on save).
3. Green? The next step appears. Red? Read what the test wanted (`want`) against what you got (`got`).
4. Higher modules say `WAIT needs not_gate ...` until what they use is done, so the order is always bottom-up.
5. Stuck? `--hint <module>`, then `--show <module>` for the reference. Broke a file? `--new <module> --force`.
6. All **25 core** components green = a working RV32IM CPU. The rest is optional book material.

### Reading a failure
```
 [FAIL ] nand_gate  1.5.0 core  rtl/ch1_gates/nand_gate.sv  0.4s
  |  truth_table   4 of 4 checks wrong
  |    a=1 b=1  -> y   got 1   want 0          (got = red, want = green)
  |  test: tests/test_nand_gate.py:10    log: logs/rv.log
```
Compile errors show the offending source line and, for a missing `;`, the likely cause. Wrong port names show your ports next to the
expected ones. VS Code: `Terminal > Run Task > RV: test current file's module` tests the file you have open (`.vscode/tasks.json`).

## Errors and the log file
Every failure is printed in colour **and** written to `logs/rv.log` (newest run at the bottom, rotates at 1 MB): the check
that failed, the file and line in the test, the full Python traceback and the simulator/compiler output.
`python rv.py --log` prints the last run. Tooling problems (missing cocotb, no simulator) are reported as
`Setup problem` or `ERROR`, never as a design failure. If `rv.py` itself ever crashes, the trace goes to the same file.

## Commands
| command | does |
|---|---|
| `python rv.py` | run everything (parallel, cached), progress, failures, NEXT STEP |
| `python rv.py -n` | only the next step (creates the stub file if it is missing) |
| `python rv.py alu` / `ch5` / `core` / `optional` | filter by module, chapter, final-CPU path or book extras. One module shows every check |
| `--path` | the core components in build order with their status |
| `-l` / `-v` | one row per component / full failure output |
| `-w` / `-f` / `-x` | watch and re-run on save / only last failures / stop at first failure |
| `--hint M` / `--show M` / `--new M --force` | guidance / reference design / restore the empty stub |
| `-j N` / `--timeout S` | parallel jobs (default: all cores) / per-test timeout |
| `--fresh` / `--clean` | ignore the cache / delete `sim_build/` and `.rv_cache/`. Results are cached per module, keyed by its whole dependency tree, its test and the tools, so a rerun only simulates what changed; slow modules start first |
| `--log` / `--doctor` | print the last error log / check the setup |
| `--solutions` | run the same tests on `solutions/` (CI does this: 79/79) |
| `--style` / `--lint` / `--md` | style guide (`STYLE.md`) / verilator -Wall / roadmap table |

Statuses: `PASS` `FAIL` `BUILD-FAIL` (compile error) `PIN-ERROR` (port or parameter names differ from the stub)
`TIMEOUT` `ERROR` (tooling problem) `WIP` (empty module) `WAIT` (needs an unfinished module) `TODO` (file missing).
WIP/WAIT/TODO never fail a run. Common mistakes get a `hint`, e.g. an undriven output reports "an output is X/Z".
Colours: set `NO_COLOR=1` to switch them off.

## Notes
- Gates are built from `nand_gate` only (`and_gate`, `or_gate`, ... end in `_gate` because `and`/`or`/`not` are Verilog primitives).
- `mux2`/`mux4` have `GATES=1` (from gates, the default and tested) and `GATES=0` (plain operator, used in the CPU datapath
  so simulation stays fast). The program tests look inside `soc`/`cpu_core`: keep the instance names `u_core`, `u_rf`,
  `u_imem`, `u_dmem` and the arrays `mem` / `regs` (the stubs remind you).
- Wide chips are the same modules with a parameter (`and_gate` with `W=16` is And16; `ripple_adder` with `N=16` is Add16).
- Tests compare against `tools/rvref.py`, a RV32IM model written from the spec, and the CPU runs real programs
  written with `tools/rvasm.py`.

| nand2tetris | here |
|---|---|
| Not, And, Or, Xor, Nand | `not_gate`, `and_gate`, `or_gate`, `xor_gate`, `nand_gate` |
| Mux, Mux16, Mux4Way16, Mux8Way16 | `mux2` (W), `mux4`, `mux8` |
| DMux, DMux4Way, DMux8Way, Or8Way | `dmux2`, `dmux4`, `dmux8`, `or8_gate` |
| HalfAdder, FullAdder, Add16, Inc16 | `half_adder`, `full_adder`, `ripple_adder`, `incrementer` |
| Hack ALU / CPU / Computer | replaced by `alu`, `cpu_core`, `soc` (RISC-V) |

## Roadmap
(section numbers follow the book's layout; check them against your copy)

| Ch | # | Component | Final CPU | What |
|---|---|---|---|---|
| 1 | 1.5.0 | `nand_gate` | **core** | NAND, the primitive everything else is built from |
| 1 | 1.5.1 | `buf_gate` | optional | Buffer gate |
| 1 | 1.5.2 | `not_gate` | **core** | NOT (inverter) gate |
| 1 | 1.5.2 | `not_gate` | optional | 16-bit NOT (Not16) |
| 1 | 1.5.3 | `and_gate` | **core** | AND gate |
| 1 | 1.5.3 | `and_gate` | optional | 16-bit AND (And16) |
| 1 | 1.5.4 | `or_gate` | **core** | OR gate |
| 1 | 1.5.4 | `or_gate` | optional | 16-bit OR (Or16) |
| 1 | 1.5.5 | `xor_gate` | **core** | XOR gate |
| 1 | 1.5.5 | `xor_gate` | optional | 16-bit XOR |
| 1 | 1.5.7 | `nor_gate` | optional | NOR gate |
| 1 | 1.5.8 | `xnor_gate` | optional | XNOR gate |
| 1 | 1.5.9 | `and3_gate` | optional | 3-input AND gate |
| 1 | 1.5.10 | `or3_gate` | optional | 3-input OR gate |
| 1 | 1.5.11 | `nand3_gate` | optional | 3-input NAND gate |
| 1 | 1.5.12 | `nor3_gate` | optional | 3-input NOR gate |
| 1 | 1.5.13 | `and4_gate` | optional | 4-input AND gate |
| 1 | 1.5.14 | `or4_gate` | optional | 4-input OR gate |
| 1 | 1.5.15 | `nand4_gate` | optional | 4-input NAND gate |
| 1 | 1.5.16 | `nor4_gate` | optional | 4-input NOR gate |
| 1 | 1.5.17 | `or8_gate` | optional | 8-input OR |
| 2 | 2.6.1 | `tristate_buf` | optional | Tristate buffer |
| 2 | 2.8.1 | `mux2` | **core** | 2:1 multiplexer |
| 2 | 2.8.1 | `mux2` | optional | 16-bit 2:1 mux (Mux16) |
| 2 | 2.8.1 | `mux2` | **core** | 2:1 mux, plain-operator variant (GATES=0) must behave identically |
| 2 | 2.8.2 | `mux4` | **core** | 4:1 multiplexer |
| 2 | 2.8.2 | `mux4` | optional | 16-bit 4:1 mux (Mux4Way16) |
| 2 | 2.8.3 | `mux8` | optional | 8:1 multiplexer |
| 2 | 2.8.4 | `decoder` | optional | N:2^N decoder |
| 2 | 2.8.5 | `priority_circuit` | optional | Priority circuit |
| 2 | 2.8.6 | `seg7_decoder` | optional | Seven-segment decoder |
| 2 | 2.8.7 | `dmux2` | optional | 1:2 demultiplexer |
| 2 | 2.8.8 | `dmux4` | optional | 1:4 demultiplexer |
| 2 | 2.8.9 | `dmux8` | optional | 1:8 demultiplexer |
| 3 | 3.2.1 | `sr_latch` | optional | SR latch |
| 3 | 3.2.2 | `d_latch` | optional | D latch |
| 3 | 3.2.3 | `dff` | optional | D flip-flop |
| 3 | 3.2.4 | `dff_en_rst` | **core** | D flip-flop, enable + synchronous reset (PC register) |
| 3 | 3.2.5 | `dff_rst` | **core** | D flip-flop, synchronous reset |
| 3 | 3.2.6 | `dff_arst` | optional | Flip-flop with asynchronous reset |
| 3 | 3.4.1 | `seq_detect_moore` | optional | Moore FSM (1101 detector) |
| 3 | 3.4.2 | `seq_detect_mealy` | optional | Mealy FSM (1101 detector) |
| 3 | 3.5.1 | `synchronizer` | optional | Two-flop synchronizer |
| 4 | 4.1.1 | `bitwise_ops` | optional | Bitwise operators on W-bit buses (all gates at once) |
| 4 | 4.1.2 | `reduce_ops` | optional | Reduction operators |
| 4 | 4.1.3 | `sign_extend` | optional | Sign extension |
| 4 | 4.1.4 | `zero_extend` | optional | Zero extension |
| 5 | 5.2.1 | `half_adder` | optional | Half adder |
| 5 | 5.2.2 | `full_adder` | optional | Full adder |
| 5 | 5.2.3 | `ripple_adder` | optional | Ripple-carry adder |
| 5 | 5.2.3 | `ripple_adder` | optional | 16-bit ripple adder (Add16) |
| 5 | 5.2.4 | `adder` | **core** | Adder with carry in/out (behavioural, fast) |
| 5 | 5.2.5 | `cla_adder` | optional | Carry-lookahead adder |
| 5 | 5.2.6 | `prefix_adder` | optional | Prefix (Kogge-Stone) adder |
| 5 | 5.2.7 | `add_sub` | **core** | Adder/subtractor |
| 5 | 5.2.8 | `comparator` | **core** | Comparator: eq / signed lt / unsigned ltu |
| 5 | 5.2.9 | `alu_flags` | optional | Book ALU with N Z C V flags |
| 5 | 5.2.10 | `shifter` | **core** | Barrel shifter |
| 5 | 5.2.11 | `rotator` | optional | Rotator |
| 5 | 5.2.12 | `alu` | **core** | RV32I ALU |
| 5 | 5.2.13 | `mul_array` | optional | Array multiplier (8x8) |
| 5 | 5.2.14 | `mul_seq` | optional | Sequential shift-and-add multiplier |
| 5 | 5.2.15 | `div_seq` | optional | Sequential restoring divider |
| 5 | 5.2.18 | `incrementer` | optional | Incrementer |
| 5 | 5.2.19 | `mul_div_seq` | optional | RV32M on the sequential units |
| 5 | 5.2.20 | `mul_div` | **core** | RV32M multiply/divide (behavioural) |
| 5 | 5.4.1 | `counter` | optional | Counter |
| 5 | 5.4.2 | `shift_reg` | optional | Shift register |
| 5 | 5.5.1 | `instr_mem` | **core** | ROM / instruction memory |
| 5 | 5.5.2 | `data_mem` | **core** | RAM / data memory with byte enables |
| 5 | 5.5.3 | `reg_file` | **core** | Register file 32x32, x0 = 0 |
| 7 | 7.3.1 | `imm_gen` | **core** | Immediate extender (I S B J U) |
| 7 | 7.3.2 | `branch_unit` | **core** | Branch condition |
| 7 | 7.3.3 | `control_unit` | **core** | Main decoder + ALU decoder |
| 7 | 7.3.4 | `load_unit` | **core** | Load unit (LB LH LW LBU LHU) |
| 7 | 7.3.5 | `store_unit` | **core** | Store unit (SB SH SW) |
| 7 | 7.3.9 | `soc` | **core** | Single-cycle core + memories: programs vs the golden ISA model |
| 7 | 7.5.1 | `hazard_unit` | optional | Hazard unit: forwarding + load-use stall |
| 7 | 7.5.3 | `soc_pipe` | optional | 5-stage pipelined core + memories: same programs, same golden model |

Next ideas: CSRs and traps, a divider that stalls the core, HaDes-V peripherals (UART, timer, Wishbone), an FPGA top.
