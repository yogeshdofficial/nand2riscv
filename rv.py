#!/usr/bin/env python3
"""nand-to-riscv: build a RISC-V CPU from one NAND gate, one tested component at a time.

  python rv.py                 test everything, show progress, end with the NEXT STEP
  python rv.py -n              only tell me what to do next (creates the file if it is missing)
  python rv.py nand_gate       test one module (also: ch5, core, optional) and show every check
  python rv.py -w              watch: re-test whenever you save a file
  python rv.py --path          the road to the CPU: the core components in build order
  python rv.py --hint alu      idea, approach, ports and dependencies of a module
  python rv.py --show alu      print the reference design (peek only when stuck)
  python rv.py --new alu --force   restore the empty stub
  python rv.py --log           print the error log of the last run  (file: logs/rv.log)
  python rv.py --doctor        check the setup, including a real end-to-end simulation

  -l list   -v more detail   -f only last failures   -x stop at first failure   -j N parallel jobs
  --core only the final-CPU path   --fresh ignore the cache   --solutions test the reference designs
  --lint verilator -Wall   --style style guide check   --md roadmap table   --clean delete build files

Your files live in rtl/ (empty stubs: fill them in). Reference designs live in solutions/rtl/.
Statuses: PASS FAIL BUILD-FAIL PIN-ERROR TIMEOUT ERROR (tooling problem) WIP (empty module)
          WAIT (needs an unfinished module) TODO (file missing).
Every failure is printed AND written to logs/rv.log with the full traceback and simulator output."""
import argparse, ast, atexit, concurrent.futures as cf, difflib, functools, hashlib, json, os, platform, re
import shutil, signal, subprocess, sys, threading, time, traceback
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

ENGINE = 4                                              # bump to invalidate every cached result
HERE = Path(__file__).resolve().parent
USER_RTL, SOL_RTL, TESTS, TOOLS = HERE / "rtl", HERE / "solutions" / "rtl", HERE / "tests", HERE / "tools"
BUILD, CACHE, LOGS = HERE / "sim_build", HERE / ".rv_cache", HERE / "logs"
LOG = LOGS / "rv.log"
CHAPTERS = {1: "Logic gates", 2: "Combinational logic", 3: "Sequential logic", 4: "HDL idioms",
            5: "Digital building blocks", 7: "Microarchitecture"}
TAG = re.compile(r"^(?:#|//)\s*\[ch(\d+)\.(\d+)(?:\.(\d+))?\s+(core|optional)\]\s*(.*)", re.M)
FAILS = ("FAIL", "BUILD-FAIL", "PIN-ERROR", "TIMEOUT", "ERROR")
HINTS = {  # extra stub comments for modules whose tests look inside
    "instr_mem": "// The test writes the array directly: keep the memory array named `mem`.",
    "data_mem": "// Core tests read the array directly: keep the memory array named `mem`.",
    "reg_file": "// Core tests read the array directly: keep the register array named `regs` (x0 = regs[0]).",
    "cpu_core": "// Keep instance names u_rf (register file) - the program tests read u_core.u_rf.regs.",
    "cpu_pipe": "// Keep instance names u_rf (register file) - the program tests read u_core.u_rf.regs.",
    "soc": "// Keep instance names u_core, u_imem, u_dmem - the program tests drive them directly.",
    "soc_pipe": "// Keep instance names u_core, u_imem, u_dmem - the program tests drive them directly.",
}
TIPS = [  # (pattern in the output, what it usually means)
    (r"Unresolvable bit|non-0/1|Cannot convert Logic|contains X|resolve", "an output is X/Z: some path leaves it undriven or uninitialised"),
    (r"has no attribute", "the test expects a port or signal your module does not have: compare with the ports in the stub"),
    (r"Unknown module type|Unable to bind|Unknown module", "a module you instantiate has no definition: check its name and that its file is filled in"),
    (r"syntax error", "syntax error: look at the reported line AND the line before it (missing ; ) end endcase ?)"),
    (r"not a valid l-value|not a valid lvalue", "you assign a net inside always_*: declare it `logic`, or use `assign`"),
    (r"port .* not found|is not a port|Port .* not found", "a port name differs from the stub: connect ports by name exactly as in the stub"),
    (r"multiple drivers|more than one driver|driven by multiple", "two statements drive the same signal"),
    (r"no result after|infinite loop", "combinational loop or a wait that never ends?"),
    (r"No module named", "a Python package is missing for THIS python: run  python rv.py --doctor"),
]

# ----------------------------------------------------------------------------- terminal
tty, UNI, LOGBUF = False, True, []
PAL = {"ok": "38;5;78", "bad": "1;38;5;203", "warn": "38;5;179", "dim": "38;5;244", "acc": "38;5;80",
       "ch": "38;5;141", "b": "1", "hi": "1;38;5;255", "star": "1;38;5;221"}
UNICODE_SYM = dict(ok="✔", bad="✖", wip="◌", wait="·", arrow="▶", dot="●", off="○", full="█", empty="░", tl="┌─", bl="└─",
                   v="│", h="─", to="→", sep="·", star="★")
ASCII_SYM = dict(ok="+", bad="x", wip="o", wait=".", arrow=">", dot="*", off="-", full="#", empty="-", tl="+-", bl="+-",
                 v="|", h="-", to="->", sep="-", star="*")
S = UNICODE_SYM
ICON = {"PASS": ("ok", "ok"), "FAIL": ("bad", "bad"), "BUILD-FAIL": ("bad", "bad"), "PIN-ERROR": ("bad", "bad"),
        "TIMEOUT": ("bad", "bad"), "ERROR": ("bad", "bad"), "WIP": ("warn", "wip"), "WAIT": ("dim", "wait"),
        "TODO": ("dim", "wait"), "?": ("dim", "wait")}
ANSI = re.compile(r"\033\[[0-9;]*m")


def setup_terminal(no_color=False):
    global tty, UNI, S
    for s in (sys.stdout, sys.stderr):
        try: s.reconfigure(encoding="utf-8", errors="replace")
        except Exception: pass
    UNI = (getattr(sys.stdout, "encoding", "") or "").lower().replace("-", "") == "utf8"
    S = UNICODE_SYM if UNI else ASCII_SYM
    tty = (sys.stdout.isatty() or bool(os.environ.get("FORCE_COLOR"))) and "NO_COLOR" not in os.environ and not no_color
    if tty and os.name == "nt": os.system("")             # switch legacy Windows consoles to ANSI mode


def c(k, s): return f"\033[{PAL[k]}m{s}\033[0m" if tty and str(s) else str(s)
def vlen(s): return len(ANSI.sub("", s))
def pad(s, n): return s + " " * max(0, n - vlen(s))
def width(): return max(72, min(shutil.get_terminal_size((100, 24)).columns, 112))
def clip(s, n): return s if len(s) <= n else s[: max(1, n - 1)] + ("…" if UNI else "~")
def rel(p):
    try: return Path(p).resolve().relative_to(HERE).as_posix()
    except Exception: return str(p)


def icon(st):
    col, name = ICON.get(st, ("dim", "wait"))
    return c(col, S[name])


def bar(done, total, w=16, bad=0):
    if not total: return c("dim", S["empty"] * w)
    k = round(w * done / total)
    b = min(w - k, max(1 if bad else 0, round(w * bad / total)))
    return c("ok", S["full"] * k) + c("bad", S["full"] * b) + c("dim", S["empty"] * (w - k - b))


BADGE = {"PASS": "30;48;5;78", "WIP": "30;48;5;179", "WAIT": "97;48;5;240", "TODO": "97;48;5;240", "?": "97;48;5;240"}
BADGE_TXT = {"BUILD-FAIL": "BUILD", "PIN-ERROR": "PINS", "TIMEOUT": "TIME"}


def badge(st):
    """fixed-width status label; no glyph, so it can never collide with the text next to it"""
    txt = f" {BADGE_TXT.get(st, st):^5} " if tty else f"[{BADGE_TXT.get(st, st):^5}]"
    return f"\033[{BADGE.get(st, '1;97;48;5;160')}m{txt}\033[0m" if tty else txt


def rule(title=""):
    w = width() - 2
    if not title: return "  " + c("dim", S["h"] * w)
    return "  " + c("dim", S["h"] * 2 + " ") + c("b", title) + " " + c("dim", S["h"] * max(2, w - len(title) - 4))


def secs_col(dt):
    return "dim" if not dt else "ok" if dt < 3 else "warn" if dt < 15 else "bad"


def wrap_text(text, indent, first=0):
    import textwrap
    room = max(30, width() - indent - 4)
    return textwrap.wrap(text, room, subsequent_indent="  ", break_long_words=True, break_on_hyphens=False) or [""]


def shorthex(tok):
    try: v = int(tok, 16) if tok.lower().startswith("0x") else None
    except ValueError: v = None
    return str(v) if v is not None and v < 10 else tok


CHK = re.compile(r"^(.*?):\s*got (\S+)\s+want (\S+)\s*$")


def check_rows(lines):
    """'y for a=0x0 b=0x1: got 0x0 want 0x1' -> aligned rows  a=0 b=1  ->  y   got 0   want 1"""
    rows, other = [], []
    for ln in lines:
        m = CHK.match(ln.strip())
        if not m: other.append(ln.strip()); continue
        what, g, w = m[1], shorthex(m[2]), shorthex(m[3])
        out, _, ins = what.partition(" for ")
        if not ins: ins, out = what, ""
        ins = " ".join(re.sub(r"=(0x[0-9a-fA-F]+)", lambda k: "=" + shorthex(k[1]), ins).split())
        rows.append((ins, out, g, w))
    wi = min(34, max((len(r[0]) for r in rows), default=0))
    wo = max((len(r[1]) for r in rows), default=0)
    out = []
    for ins, o, g, w in rows:
        left = c("acc", pad(ins, wi)) + ("  " + c("dim", S["to"]) + " " + c("b", pad(o, wo)) if o else "")
        out.append(f"{left}   got {c('bad', g)}   want {c('ok', w)}")
    return out, other


def panel(title, color, lines):
    out = [f"  {c(color, S['tl'] + ' ' + title)}"]
    out += [f"  {c(color, S['v'])} {ln}" for ln in lines]
    out.append(f"  {c(color, S['bl'] + S['h'] * 3)}")
    return out


def label(k, text, w=8): return c("dim", pad(k, w)) + " " + text


# ----------------------------------------------------------------------------- log file
def log_add(text): LOGBUF.append(text)


def env_info():
    try: from importlib.metadata import version; cv = version("cocotb")
    except Exception: cv = "not installed"
    try: iv = subprocess.run(["iverilog", "-V"], capture_output=True, text=True, timeout=5).stdout.splitlines()[0]
    except Exception: iv = "iverilog not found"
    return f"{platform.platform()} | python {platform.python_version()} ({sys.executable}) | cocotb {cv} | {iv}"


def flush_log():
    if not LOGBUF: return
    try:
        LOGS.mkdir(exist_ok=True)
        if LOG.exists() and LOG.stat().st_size > 1_000_000: LOG.replace(LOGS / "rv.log.1")
        head = f"\n{'=' * 100}\n== {datetime.now():%Y-%m-%d %H:%M:%S}   python rv.py {' '.join(sys.argv[1:])}\n"
        if any("---" in b for b in LOGBUF): head += f"== {env_info()}\n"
        with open(LOG, "a", encoding="utf-8", errors="replace") as f:
            f.write(head + "\n".join(LOGBUF) + "\n")
    except Exception:
        pass
    LOGBUF.clear()


def show_log():
    if not LOG.exists(): print("  no log yet - it is written whenever something fails"); return
    runs = LOG.read_text(encoding="utf-8", errors="replace").split("=" * 100)
    print(c("dim", f"  {rel(LOG)}  (newest run at the bottom)\n"))
    print(runs[-1].rstrip())


def crash_hook(et, ev, tb):
    if et is KeyboardInterrupt: print("\n  stopped"); return
    log_add("--- rv.py itself crashed ---\n" + "".join(traceback.format_exception(et, ev, tb)))
    sys.__excepthook__(et, ev, tb)
    flush_log()
    print(f"\n  {c('bad', 'rv.py crashed')} - the full trace is in {rel(LOG)}. Send that file to get it fixed.")


# ----------------------------------------------------------------------------- source scanning
_TXT, _EMPTY, _REFS, _RX = {}, {}, {}, {}


def txt(p):
    p = Path(p)
    k = (p, p.stat().st_mtime_ns)
    if k not in _TXT:
        if len(_TXT) > 3000: _TXT.clear()
        _TXT[k] = p.read_text(encoding="utf-8", errors="replace")
    return _TXT[k]


def strip_comments(t): return re.sub(r"/\*.*?\*/", "", re.sub(r"//.*", "", t), flags=re.S)


def scan(root):
    """module name -> file for every .sv under root"""
    out = {}
    for f in sorted(root.rglob("*.sv")):
        for m in re.finditer(r"^\s*module\s+(\w+)", strip_comments(txt(f)), re.M):
            out[m.group(1)] = f
    return out


def balanced(s, i):
    d = 0
    for j in range(i, len(s)):
        d += (s[j] == "(") - (s[j] == ")")
        if d == 0:
            return j
    return -1


def header(text, name):
    """-> (param names, port names, index just after the port list) or None"""
    t = strip_comments(text)
    m = re.search(rf"\bmodule\s+{name}\b", t)
    if not m:
        return None
    i, params = m.end(), []
    while t[i].isspace(): i += 1
    if t[i] == "#":
        j = balanced(t, t.index("(", i))
        params = re.findall(r"parameter\s+(?:\w+\s+)?(\w+)\s*=", t[i:j + 1])
        i = j + 1
    ports = []
    if "(" in t[i:i + 5]:
        s = t.index("(", i)
        j = balanced(t, s)
        depth, cur, items = 0, "", []
        for ch in t[s + 1:j]:
            depth += ch in "([{"; depth -= ch in ")]}"
            if ch == "," and depth == 0: items.append(cur); cur = ""
            else: cur += ch
        items.append(cur)
        for it in items:
            it = re.sub(r"\[[^\]]*\]", " ", it.split("=")[0]).split()
            if it: ports.append(it[-1])
        i = j + 1
    return params, ports, i


def is_empty(text, name):
    """True for a stub: nothing between the port list and endmodule (or an `rv: wip` marker)"""
    k = (hash(text), name)
    if k not in _EMPTY:
        body = strip_comments(text)
        m = re.search(rf"\bmodule\s+{name}\b", body)
        if not m:
            _EMPTY[k] = False
        else:
            rest = body[m.start():]
            q = rest.find(");")
            inner = rest[q + 2: rest.rfind("endmodule")] if q >= 0 else ""
            _EMPTY[k] = not inner.strip() or "rv: wip" in text.lower()
    return _EMPTY[k]


def refs(text, names):
    k = (hash(text), len(names))
    if k not in _REFS:
        if names not in _RX:
            _RX[names] = re.compile(r"\b(?:%s)\b" % "|".join(sorted(map(re.escape, names), key=len, reverse=True)))
        _REFS[k] = set(_RX[names].findall(strip_comments(text)))
    return _REFS[k]


def deps(top, user, sol):
    """modules reachable from top (by name); text comes from the user's file when it has content"""
    seen, todo, names = {}, [top], frozenset(sol)
    while todo:
        n = todo.pop()
        if n in seen: continue
        f = user.get(n)
        src = txt(f) if f else None
        if src is None or is_empty(src, n):
            src = txt(sol[n]) if n in sol else ""
        seen[n] = f
        todo += [m for m in refs(src, names) if m != n]
    return seen


def unfinished(top, user, sol, order):
    """modules the top needs that are still empty/missing, in build order"""
    tree = deps(top, user, sol)
    bad = [n for n, f in tree.items() if n != top and (f is None or is_empty(txt(f), n))]
    return sorted(bad, key=lambda n: (order.get(n, 999), n))


# ----------------------------------------------------------------------------- tests
def discover():
    out = []
    for f in sorted(TESTS.glob("test_*.py")):
        src = f.read_text(encoding="utf-8", errors="replace")
        m = re.search(r'^TOP\s*=\s*"(\w+)"', src, re.M)
        if not m: continue
        tg = TAG.search(src)
        ch, sec, n, kind, title = (int(tg[1]), int(tg[2]), int(tg[3] or 0), tg[4], tg[5].strip()) if tg else (9, 0, 0, "optional", "")
        pm = re.search(r"^PARAMS\s*=\s*(\{.*\})", src, re.M)
        try: params = ast.literal_eval(pm.group(1)) if pm else {}
        except Exception: params = eval(pm.group(1))
        out.append(dict(mod=f.stem, file=f, top=m.group(1), ch=ch, key=(ch, sec, n, m.group(1), f.stem),
                        sec=f"{ch}.{sec}.{n}", kind=kind, title=title, params=params))
    return sorted(out, key=lambda t: t["key"])


def select(all_tests, pats, core_only):
    sel = all_tests
    if pats:
        chosen, seen = [], set()
        for p in pats:
            p = p.lower()
            hit = [t for t in all_tests if p in (t["kind"], f"ch{t['ch']}", t["top"].lower(), t["mod"].lower())]
            hit = hit or [t for t in all_tests if p in t["top"].lower()]
            if not hit:
                near = difflib.get_close_matches(p, sorted({t["top"] for t in all_tests}), 3, 0.5)
                sys.exit(f"  nothing matches '{p}'" + (f" - did you mean: {', '.join(near)}?" if near else "  (python rv.py -l lists everything)"))
            for t in hit:
                if t["mod"] not in seen: seen.add(t["mod"]); chosen.append(t)
        sel = chosen
    return [t for t in sel if not core_only or t["kind"] == "core"]


def tip_for(text):
    for pat, tip in TIPS:
        if re.search(pat, text, re.I): return tip
    return None


# ----------------------------------------------------------------------------- one job (own process)
def clean_msg(msg):
    out = []
    for ln in (msg or "").splitlines():
        if ln.startswith(("assert ", " +  where", "+  where")): break
        out.append(ln.rstrip())
    while out and not out[-1].strip(): out.pop()
    return out


def where(tb):
    frames = re.findall(r'File "([^"]+)", line (\d+)', tb or "")
    mine = [(f, l) for f, l in frames if Path(f).parent.name == "tests"] or frames
    return f"{rel(mine[-1][0])}:{mine[-1][1]}" if mine else None


def read_lines(p):
    try: return Path(p).read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception: return []


def interesting(lines, n=40):
    keys = ("error", "fatal", "assert", "traceback", "exception", "mismatch", "fail")
    hit = [l for l in lines if l.strip() and any(k in l.lower() for k in keys)]
    return (hit or [l for l in lines if l.strip()])[-n:]


def job(spec):
    try:
        return _job(spec)
    except Exception:
        tb = traceback.format_exc()
        return dict(st="ERROR", p=0, n=0, msg="\n".join(tb.strip().splitlines()[-8:]), extra=tb[-6000:], dt=0)


def _job(spec):
    sys.path[:0] = [str(TOOLS), str(TESTS)]
    os.environ["COCOTB_LOG_LEVEL"] = "ERROR"
    from cocotb_tools.runner import get_runner
    d = Path(spec["dir"])
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    r = get_runner(spec["sim"])
    bargs = ["-g2012"] if spec["sim"] == "icarus" else ["--public-flat-rw", "--timing", "-Wno-fatal", "-Wno-lint", "-Wno-style"]
    t0 = time.time()
    try:
        r.build(sources=spec["files"], hdl_toplevel=spec["top"], build_dir=d, always=True, build_args=bargs,
                parameters=spec["params"], timescale=("1ns", "1ps"), log_file=d / "build.log")
    except Exception:
        exc = traceback.format_exc()
        bl = read_lines(d / "build.log")
        log = [l for l in bl if l.strip() and "sorry: constant selects" not in l]
        msg = "\n".join(log[:14]) or "build failed without compiler output:\n" + "\n".join(exc.strip().splitlines()[-4:])
        return dict(st="BUILD-FAIL", p=0, n=0, msg=msg, extra=("\n".join(bl[-120:]) + "\n" + exc)[-6000:], dt=time.time() - t0)
    exc = ""
    try:
        r.test(test_module=spec["mod"], hdl_toplevel=spec["top"], build_dir=d, test_dir=TESTS,
               results_xml=str(d / "results.xml"), log_file=d / "sim.log", timescale=("1ns", "1ps"), parameters=spec["params"])
    except Exception:
        exc = traceback.format_exc()
    dt = time.time() - t0
    try:
        cases = list(ET.parse(d / "results.xml").getroot().iter("testcase"))
    except Exception:
        sl = interesting(read_lines(d / "sim.log"), 12)
        return dict(st="FAIL", p=0, n=0, msg="simulation did not finish\n" + "\n".join(sl), dt=dt,
                    extra=("\n".join(read_lines(d / "sim.log")[-80:]) + "\n" + exc)[-6000:])
    p, names, fails, at, tbs = 0, [], [], None, []
    for tc in cases:
        bad = tc.find("failure") if tc.find("failure") is not None else tc.find("error")
        name = tc.get("name")
        if bad is None:
            p += 1; names.append([name, True]); continue
        names.append([name, False])
        body = (bad.text or "").strip()
        lines = clean_msg(bad.get("message") or "") or clean_msg(body.splitlines()[-1] if body else "") or ["failed"]
        etype = bad.get("type") or ""
        if etype and etype != "AssertionError": lines[0] = f"{etype}: {lines[0]}"
        fails.append(dict(name=name, lines=lines, at=where(body)))
        tbs.append(f"[{name}]\n{body}")
    extra = ""
    if fails: extra = ("\n\n".join(tbs) + "\n--- sim.log (tail) ---\n" + "\n".join(interesting(read_lines(d / "sim.log"), 30)))[-8000:]
    return dict(st="PASS" if cases and p == len(cases) else "FAIL", p=p, n=len(cases), fails=fails, cases=names, dt=dt, extra=extra)


PROCS, PLOCK = set(), threading.Lock()


def kill_tree(p):
    try:
        if os.name == "nt": subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        else: os.killpg(p.pid, signal.SIGKILL)
    except Exception: pass
    try: p.kill()
    except Exception: pass


def kill_all():
    with PLOCK:
        for p in list(PROCS): kill_tree(p)


def run_spec(spec, timeout):
    BUILD.mkdir(exist_ok=True)
    sp = BUILD / f"{spec['mod']}.job.json"
    sp.write_text(json.dumps(spec), encoding="utf-8")
    kw = {} if os.name == "nt" else {"start_new_session": True}
    p = subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--job", str(sp)], stdout=subprocess.PIPE,
                         stderr=subprocess.PIPE, text=True, encoding="utf-8", errors="replace", **kw)
    with PLOCK: PROCS.add(p)
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        kill_tree(p)
        try: p.communicate(timeout=5)
        except Exception: pass
        return dict(st="TIMEOUT", p=0, n=0, msg=f"no result after {timeout}s - infinite loop or combinational loop?", dt=timeout)
    finally:
        with PLOCK: PROCS.discard(p)
    for ln in reversed(out.splitlines()):
        if ln.startswith("@@"):
            return json.loads(ln[2:])
    lines = [l for l in (err or out).splitlines() if l.strip()]
    return dict(st="ERROR", p=0, n=0, msg="\n".join(lines[-10:]) or "the test process produced no output",
                extra=((err or "") + (out or ""))[-6000:], dt=0)


# ----------------------------------------------------------------------------- planning + cache
@functools.lru_cache(maxsize=1)
def tools_sig():
    h = hashlib.sha1(str(ENGINE).encode())
    for p in sorted(TOOLS.glob("*.py")): h.update(p.name.encode()); h.update(p.read_bytes())
    return h.hexdigest()


def plan(t, user, sol, sim, order):
    """-> (status, detail, spec|None, cache_key|None)"""
    top = t["top"]
    if top not in user:
        return "TODO", f"rtl/ has no {top} yet:  python rv.py --new {top}", None, None
    text = txt(user[top])
    if is_empty(text, top):
        return "WIP", "empty module - fill it in", None, None
    mine, ref = header(text, top), header(txt(sol[top]), top)
    if mine and ref:
        miss = [p for p in ref[1] if p not in mine[1]]
        bad_par = [p for p in t["params"] if p not in mine[0]]
        if miss or bad_par:
            lines = []
            if miss: lines.append(f"missing port(s): {', '.join(miss)}")
            if bad_par: lines.append(f"missing parameter(s): {', '.join(bad_par)}")
            for m_ in miss:
                near = difflib.get_close_matches(m_, mine[1], 1, 0.4) or [p for p in mine[1] if p.lower() == m_.lower()]
                if near: lines.append(f"did you mean to rename '{near[0]}' to '{m_}'?")
            lines += [f"your ports:  {', '.join(mine[1])}", f"expected:    {', '.join(ref[1])}",
                      "keep the port list of the stub exactly (names and parameters)"]
            return "PIN-ERROR", "\n".join(lines), None, None
    blocked = unfinished(top, user, sol, order)
    if blocked:
        return "WAIT", f"needs {', '.join(blocked[:3])}{' ...' if len(blocked) > 3 else ''}", None, None
    files = sorted({f for f in deps(top, user, sol).values()})
    h = hashlib.sha1((tools_sig() + sim + json.dumps(t["params"], sort_keys=True)).encode())
    for f in [*files, t["file"]]: h.update(f.name.encode()); h.update(f.read_bytes())
    spec = dict(dir=str(BUILD / t["mod"]), sim=sim, files=[str(f) for f in files], top=top, mod=t["mod"], params=t["params"])
    return "RUN", "", spec, h.hexdigest()


def load_json(path, default):
    try: return json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception: return default


def save_json(path, obj):
    CACHE.mkdir(exist_ok=True)
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(obj), encoding="utf-8")
    tmp.replace(path)


# ----------------------------------------------------------------------------- setup checks
def pip_fix(): return f'"{sys.executable}" -m pip install -U "cocotb>=2"'


def check_setup(sim):
    """-> list of (name, ok, detail, fix)"""
    rows = [("python", sys.version_info >= (3, 9), f"{platform.python_version()}  {sys.executable}", "install Python 3.9 or newer")]
    try:
        from importlib.metadata import version
        v = version("cocotb")
        rows.append(("cocotb", int(v.split(".")[0]) >= 2, v, f"cocotb {v} is too old: {pip_fix()}"))
    except Exception:
        rows.append(("cocotb", False, "not installed for this python", pip_fix()))
    try:
        sys.path[:0] = [str(TOOLS)]
        from cocotb_tools.runner import get_runner  # noqa: F401
        rows.append(("runner", True, "cocotb_tools.runner imports", ""))
    except Exception as e:
        rows.append(("runner", False, f"{type(e).__name__}: {e}", pip_fix()))
    exes = ["iverilog", "vvp"] if sim == "icarus" else ["verilator"]
    for x in exes:
        w = shutil.which(x)
        rows.append((x, bool(w), w or "not on PATH", "Windows: install Icarus Verilog (bleyer.org/icarus) and tick 'add to PATH'; "
                     "Linux: sudo apt install iverilog; macOS: brew install icarus-verilog"))
    return rows


def preflight(sim):
    bad = [r for r in check_setup(sim) if not r[1]]
    if not bad: return True
    out = ["", f"  {c('bad', S['bad'] + ' Setup problem')} {c('dim', '- nothing could be simulated, this is not a bug in your design')}", ""]
    for name, _, detail, fix in bad:
        out += [f"    {c('bad', pad(name, 9))} {detail}", f"    {c('dim', pad('fix', 9))} {c('warn', fix)}"]
    out += ["", f"  {c('dim', 'then run')} python rv.py --doctor", ""]
    print("\n".join(out))
    log_add("--- SETUP PROBLEM ---\n" + "\n".join(f"{n}: {d}   fix: {f}" for n, _, d, f in bad))
    return False


def doctor(sim):
    print(f"\n {c('b', 'rv doctor')}  {c('dim', 'setup check')}\n")
    ok = True
    for name, good, detail, fix in check_setup(sim):
        ok &= good
        print(f"  {icon('PASS' if good else 'FAIL')} {pad(name, 9)} {detail}")
        if not good: print(f"    {c('dim', pad('fix', 9))} {c('warn', fix)}")
    sol = scan(SOL_RTL)
    print(f"  {icon('PASS' if sol else 'FAIL')} {pad('solutions', 9)} {len(sol)} reference modules")
    print(f"  {c('dim', S['wait'])} {pad('cores', 9)} {os.cpu_count()}" + c("dim", f"   verilator: {shutil.which('verilator') or 'not installed (optional, for --lint)'}"))
    if ok and "nand_gate" in sol:
        res = run_spec(dict(dir=str(BUILD / "doctor"), sim=sim, files=[str(sol["nand_gate"])], top="nand_gate",
                            mod="test_nand_gate", params={}), 90)
        good = res["st"] == "PASS"
        ok &= good
        print(f"  {icon(res['st'])} {pad('simulate', 9)} " + (f"reference nand_gate passes ({res['dt']:.1f}s): the whole toolchain works"
              if good else f"reference nand_gate -> {res['st']}"))
        if not good:
            print("\n".join(c("bad", "      " + l) for l in (res.get("msg") or "").splitlines()[-10:]))
            log_add("--- DOCTOR simulation failed ---\n" + res.get("msg", "") + "\n" + res.get("extra", ""))
    print()
    return ok


# ----------------------------------------------------------------------------- stubs / show / hint / style
def make_stub(name, sol, force=False):
    """Write rtl/<same path> with the module header and ports of the reference, and an empty body."""
    dst = USER_RTL / sol[name].relative_to(SOL_RTL)
    if dst.exists() and not force:
        return f"{rel(dst)} exists (use --force to overwrite)"
    src = txt(sol[name])
    tagline = TAG.search(src)
    i = re.search(rf"\bmodule\s+{name}\b", src).end()
    if re.match(r"\s*#", src[i:]):                       # skip the #(parameter ...) list
        i = balanced(src, src.index("(", i)) + 1
    head = src[:balanced(src, src.index("(", i)) + 1]
    body = [f"    // TODO: implement {(tagline[5].strip() if tagline else name)[:70].rstrip()}"]
    if name in HINTS: body.insert(0, "    " + HINTS[name])
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(head + ";\n\n" + "\n".join(body) + "\n\nendmodule\n", encoding="utf-8", newline="\n")
    return None


def style_check(root):
    bad = []
    known = "|".join(sorted(scan(SOL_RTL), key=len, reverse=True))
    for f in sorted(root.rglob("*.sv")):
        text = txt(f)
        r = rel(f)
        names = re.findall(r"^\s*module\s+(\w+)", strip_comments(text), re.M)
        if len(names) != 1: bad.append(f"{r}: {len(names)} modules in file (want exactly one)")
        elif names[0] != f.stem: bad.append(f"{r}: module {names[0]} must match the file name")
        if not TAG.match(text.splitlines()[0] if text else ""): bad.append(f"{r}:1 first line must be `// [chC.S.N core|optional] title`")
        for n, ln in enumerate(text.splitlines(), 1):
            code = ln.split("//")[0]
            if "\t" in ln: bad.append(f"{r}:{n}: tab")
            if ln != ln.rstrip(): bad.append(f"{r}:{n}: trailing whitespace")
            if len(ln) > 110: bad.append(f"{r}:{n}: line longer than 110")
            if re.search(r"\b(reg|wire|integer)\b", code): bad.append(f"{r}:{n}: use `logic`, not reg/wire/integer")
            if re.search(r"\balways\s*(@|\b(?!_))", code) and not re.search(r"always_(ff|comb|latch)", code):
                bad.append(f"{r}:{n}: use always_ff / always_comb / always_latch")
            if re.search(r"\bfor\s*\(\s*genvar", code) and "begin" in code and not re.search(r"begin\s*:\s*\w+", code):
                bad.append(f"{r}:{n}: label generate blocks (`begin : name`)")
            if known and re.match(rf"\s*({known})\s*(#\(.*?\))?\s+u_\w+\s*\(\s*[^.\s)]", code):
                bad.append(f"{r}:{n}: connect ports by name (.port(sig))")
        if text and not text.endswith("\n"): bad.append(f"{r}: no newline at end of file")
    return bad


def lint(tests, sol, use_sol):
    if not shutil.which("verilator"): sys.exit("verilator not found")
    user = scan(SOL_RTL if use_sol else USER_RTL)
    bad = 0
    for t in tests:
        if t["top"] not in user or is_empty(txt(user[t["top"]]), t["top"]): continue
        files = sorted({f for f in deps(t["top"], user, sol).values() if f})
        r = subprocess.run(["verilator", "--lint-only", "-Wall", "-Wno-DECLFILENAME", "-Wno-UNUSEDSIGNAL", "-Wno-UNUSEDPARAM",
                            "-Wno-UNOPTFLAT", "-Wno-PINCONNECTEMPTY", "-Wno-GENUNNAMED", "--top-module", t["top"], *map(str, files)],
                           capture_output=True, text=True)
        w = [l for l in r.stderr.splitlines() if l.startswith("%")]
        if w:
            bad += 1; print(f"  {c('warn', 'LINT')} {t['top']}"); [print(c("bad", "      " + l[:150])) for l in w[:3]]
    print(c("ok", "  lint clean") if not bad else f"  {bad} module(s) with warnings")
    return 1 if bad else 0


def used_by(name, sol):
    return sorted(n for n in sol if n != name and name in refs(txt(sol[n]), frozenset(sol)))


def get_hints():
    sys.path.insert(0, str(TOOLS))
    try:
        from hints import HINTS as H
        return H
    except Exception:
        return {}


def card(t, sol, color, title, extra=(), compact=False):
    """the guidance panel for one component"""
    name = t["top"]
    H = get_hints()
    what, how = H.get(name, ("", ""))
    h = header(txt(sol[name]), name)
    uses = sorted(n for n in sol if n != name and n in refs(txt(sol[name]), frozenset(sol)))
    users = used_by(name, sol)
    ed = rel(USER_RTL / sol[name].relative_to(SOL_RTL))
    L = [f"{c('hi', name)}  {c('dim', t['sec'])}  {c('acc', 'core: needed by the final CPU') if t['kind'] == 'core' else c('dim', 'optional')}",
         t["title"], ""]
    if what and not compact: L.append(label("idea", what))
    if how: L.append(label("how", how))
    if h and not compact: L.append(label("ports", ", ".join(h[1]) + (f"   {c('dim', '(parameters: ' + ', '.join(h[0]) + ')')}" if h[0] else "")))
    if uses and not compact: L.append(label("uses", ", ".join(uses)))
    if users and not compact: L.append(label("used by", ", ".join(users[:5]) + (f" +{len(users) - 5} more" if len(users) > 5 else "")))
    L += [*extra, "", label("edit", c("warn", ed)), label("test", f"python rv.py {name}   {c('dim', 'or keep  python rv.py -w  running')}"),
          label("stuck?", c("dim", f"python rv.py --hint {name}   |   --show {name} (reference)"))]
    return panel(title, color, L)


# ----------------------------------------------------------------------------- rendering a run
def source_context(file, line):
    p = Path(file)
    if not p.is_absolute(): p = HERE / p
    if not p.exists():
        hit = [f for f in USER_RTL.rglob(p.name)] if USER_RTL.exists() else []
        if not hit: return []
        p = hit[0]
    src = p.read_text(encoding="utf-8", errors="replace").splitlines()
    out = []
    for n in (line - 1, line):
        if 1 <= n <= len(src):
            mark = c("bad", S["arrow"]) if n == line else " "
            body = src[n - 1].rstrip().replace("\t", "    ")
            vb = S["v"]
            out.append(f"{mark} {c('dim', f'{n:>4} {vb}')} " + (c("hi", body) if n == line else c("dim", body)))
    return out


def build_lines(msg):
    """compiler output -> [(file, line, [messages])] plus other lines; duplicates merged, noise dropped"""
    items, other = {}, []
    for ln in (msg or "").splitlines():
        ln = ln.strip()
        if not ln or ln == "I give up." or "error(s) during" in ln: continue
        m = re.match(r"^(.*?\.sv):(\d+):\s*(.*)$", ln)
        if m:
            text = re.sub(r"^error:\s*", "", m[3])
            lst = items.setdefault((m[1], int(m[2])), [])
            if text not in lst: lst.append(text)
        else: other.append(ln)
    return [(f, n, ms) for (f, n), ms in items.items()], other


def render_fail(t, r, verbose, user, sol):
    """one failing component as a red-barred block: what is wrong, where, and what to try"""
    bar = "  " + c("bad", S["v"]) + "  "
    f = user.get(t["top"])
    out = [f" {badge(r['st'])} {c('hi', pad(t['top'], 16))} {c('dim', t['sec'] + ' ' + t['kind'])}  {c('dim', rel(f) if f else '')}"
           f"  {c(secs_col(r.get('dt')), '%.1fs' % r['dt']) if r.get('dt') else ''}".rstrip()]
    limit = 40 if verbose else 6
    tipsrc, where_ = "", None
    if r["st"] == "ERROR":
        out.append(bar + c("warn", "tooling problem - this is not a bug in your design"))
    if r.get("fails"):
        for fl in r["fails"][:99 if verbose else 3]:
            first, rest = fl["lines"][0], fl["lines"][1:]
            rows, other = check_rows(rest)
            mism = re.match(r"^(\d+)/(\d+) mismatches$", first)
            head = c("dim", f"{mism[1]} of {mism[2]} checks wrong") if mism else c("bad", first)
            out.append(bar + c("b", fl["name"]) + "   " + head)
            for ln in rows[:limit]: out.append(bar + "  " + ln)
            if len(rows) > limit: out.append(bar + "  " + c("dim", f"... {len(rows) - limit} more (-v)"))
            for ln in other[:limit]:
                for w in wrap_text(ln, 6): out.append(bar + "  " + c("bad", w))
            where_ = where_ or fl.get("at")
            tipsrc += " ".join(fl["lines"])
        if len(r["fails"]) > 3 and not verbose: out.append(bar + c("dim", f"... and {len(r['fails']) - 3} more failing checks (-v)"))
    elif r["st"] == "BUILD-FAIL":
        items, other = build_lines(r.get("msg"))
        for fl, n, ms in items[: 99 if verbose else 3]:
            out.append(bar + f"{c('acc', rel(fl if Path(fl).is_absolute() else HERE / fl) + ':' + str(n))}  {c('bad', '; '.join(ms))}")
            out += [bar + "  " + x for x in source_context(fl, n)]
            tipsrc += " ".join(ms)
            if any("syntax error" in m_ for m_ in ms):
                p_ = Path(fl) if Path(fl).is_absolute() else HERE / fl
                try:
                    src_ = p_.read_text(encoding="utf-8", errors="replace").splitlines()
                    prev_ = next((i for i in range(n - 2, -1, -1) if src_[i].split("//")[0].strip()), None)
                    st_ = src_[prev_].split("//")[0].strip() if prev_ is not None else ""
                    stmt = re.match(r"^(assign|logic|localparam|parameter)\b|^[\w\[\]\.]+\s*(<=|=)", st_)
                    if stmt and not re.search(r"(;|,|\(|:|\bbegin|\bend)\s*$", st_):
                        out.append(bar + c("warn", f"likely cause: line {prev_ + 1} does not end with ';'"))
                except Exception: pass
        if len(items) > 3 and not verbose: out.append(bar + c("dim", f"... {len(items) - 3} more errors (-v)"))
        for ln in other[:limit]:
            for w in wrap_text(ln, 6): out.append(bar + c("bad", w))
            tipsrc += ln
    else:
        lines = (r.get("msg") or "").splitlines()
        tipsrc = r.get("msg") or ""
        for ln in lines[:limit]:
            for w in wrap_text(ln.rstrip(), 6): out.append(bar + (c("warn", w) if re.match(r"^(missing|expected|your|did you)", ln) else c("bad", w)))
        if len(lines) > limit: out.append(bar + c("dim", f"... {len(lines) - limit} more lines (-v, or see {rel(LOG)})"))
    tip = tip_for(tipsrc)
    if tip: out.append(bar + c("warn", "hint  ") + tip)
    foot = []
    if where_: foot.append(f"test: {where_}")
    foot.append(f"log: {rel(LOG)}")
    out.append(bar + c("dim", "    ".join(foot)))
    return out


def run_all(a, tests, all_tests, sol):
    _TXT.clear()
    root = SOL_RTL if a.solutions else USER_RTL
    user = scan(root)
    order = {}
    for i, t in enumerate(all_tests): order.setdefault(t["top"], i)
    t_all = time.time()
    cache = {} if a.fresh else load_json(CACHE / "results.json", {})
    timing = load_json(CACHE / "timing.json", {})
    prev = load_json(CACHE / "progress.json", None)
    if a.failed:
        last = set(load_json(CACHE / "last.json", []))
        tests = [t for t in tests if t["mod"] in last] or tests
    sel = {t["mod"] for t in tests}
    plans = {t["mod"]: plan(t, user, sol, a.sim, order) for t in all_tests}
    results, todo = {}, []
    for t in all_tests:
        st, det, spec, key = plans[t["mod"]]
        if st != "RUN": results[t["mod"]] = dict(st=st, p=0, n=0, msg=det, dt=0)
        elif key in cache: results[t["mod"]] = dict(cache[key], cached=True)
        elif t["mod"] in sel: todo.append((t, spec, key))
        else: results[t["mod"]] = dict(st="?", p=0, n=0, msg="not tested in this run", dt=0)

    if todo and not preflight(a.sim):
        flush_log(); sys.exit(2)
    W = width()
    sep = S["sep"]
    what = "solutions/" if a.solutions else "your rtl/"
    print(f"\n {c('star', S['star'])} {c('b', 'nand-to-riscv')}  {c('dim', 'build a RISC-V CPU from one NAND gate')}")
    print("   " + c("dim", f"{a.sim} {sep} {a.jobs} jobs {sep} {len(tests)} components {sep} testing {what}") + "\n")

    stop, lock, done, running, finished = threading.Event(), threading.Lock(), [0], [], threading.Event()
    todo.sort(key=lambda x: -timing.get(x[0]["mod"], 3.0))          # slowest first: best packing on all cores
    spin = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏" if UNI else "|/-\\"

    def draw():
        i = 0
        while not finished.wait(0.1):
            i += 1
            with lock: names = " ".join(running[:6]); d = done[0]
            line = f"  {c('acc', spin[i % len(spin)])} testing {d}/{len(todo)}  {bar(d, len(todo), 12)}  {c('dim', clip(names, W - 40))}"
            sys.stdout.write("\r\033[K" + line); sys.stdout.flush()

    def work(item):
        t, spec, key = item
        if stop.is_set(): return t, None, key
        with lock: running.append(t["top"])
        res = run_spec(spec, a.timeout)
        with lock:
            running.remove(t["top"]); done[0] += 1
            if a.stop and res["st"] != "PASS": stop.set()
        return t, res, key

    if todo:
        tick = threading.Thread(target=draw, daemon=True)
        if tty: tick.start()
        ex = cf.ThreadPoolExecutor(max(1, a.jobs))
        try:
            futs = [ex.submit(work, it) for it in todo]
            for fu in cf.as_completed(futs):
                t, res, key = fu.result()
                if res is None:
                    results[t["mod"]] = dict(st="?", p=0, n=0, msg="skipped (-x)", dt=0); continue
                results[t["mod"]] = dict(res, cached=False)
                timing[t["mod"]] = round(res.get("dt", 1), 2)
                if res["st"] in ("PASS", "FAIL"): cache[key] = {k: v for k, v in res.items() if k != "cached"}
        except KeyboardInterrupt:
            stop.set(); kill_all(); finished.set(); ex.shutdown(wait=False, cancel_futures=True)
            if tty: sys.stdout.write("\r\033[K")
            print(f"  {c('warn', 'stopped')}\n"); flush_log(); sys.exit(130)
        ex.shutdown()
        finished.set()
        if tty: sys.stdout.write("\r\033[K")
        if len(cache) > 1500: cache = dict(list(cache.items())[-1000:])
        save_json(CACHE / "results.json", cache); save_json(CACHE / "timing.json", timing)

    rows = [(t, results[t["mod"]]) for t in tests if results[t["mod"]]["st"] != "?"]
    world = [(t, results[t["mod"]]) for t in all_tests]
    bad = [(t, r) for t, r in rows if r["st"] in FAILS]
    CACHE.mkdir(exist_ok=True)
    save_json(CACHE / "last.json", [t["mod"] for t, r in rows if r["st"] not in ("PASS", "WIP", "WAIT", "TODO")])
    passed_now = {t["mod"] for t, r in world if r["st"] == "PASS"}
    newly = sorted(passed_now - set(prev)) if prev is not None else []
    save_json(CACHE / "progress.json", sorted(passed_now | (set(prev or []) - sel)))

    # ---- chapter table / list
    if a.list:
        for t, r in rows:
            note = (c("dim", f"{r['p']}/{r['n']} ") + (c("dim", "cached") if r.get("cached") else c(secs_col(r["dt"]), f"{r['dt']:.1f}s"))) if r["st"] in ("PASS", "FAIL") else c("dim", r["msg"][:46] if r["st"] == "WAIT" else "")
            tg = c("acc", "core") if t["kind"] == "core" else c("dim", "opt ")
            print(f"  {badge(r['st'])} {c('dim', pad(t['sec'], 8))} {pad(t['top'], 18)} {tg}  {pad(clip(t['title'], 44), 44)}  {note}")
        print()
    elif not a.next:
        for ch in sorted({t["ch"] for t, _ in rows}):
            rs = [(t, r) for t, r in rows if t["ch"] == ch]
            cnt = lambda *s: sum(r["st"] in s for _, r in rs)
            ok = cnt("PASS")
            core = [r["st"] for t, r in rs if t["kind"] == "core"]
            bits = []
            if cnt(*FAILS): bits.append(c("bad", f"{S['bad']} {cnt(*FAILS)} failing"))
            if cnt("WIP"): bits.append(c("warn", f"{S['wip']} {cnt('WIP')} wip"))
            if cnt("WAIT"): bits.append(c("dim", f"{cnt('WAIT')} waiting"))
            if cnt("TODO"): bits.append(c("dim", f"{cnt('TODO')} todo"))
            if ok == len(rs): bits = [c("ok", f"{S['ok']} chapter complete")]
            elif core and core.count("PASS") == len(core): bits.insert(0, c("ok", f"{S['ok']} core done"))
            name = CHAPTERS.get(ch, "Other")
            print(f"  {c('ch', f'CH{ch}')}  {pad(c('b', name), 25)} {bar(ok, len(rs), 16, cnt(*FAILS))} {ok:>2}/{len(rs):<2} "
                  f"{c('dim', 'core %d/%d' % (core.count('PASS'), len(core)))}   {'   '.join(bits)}")
        print()

    # ---- focus mode: show each check of the one or two modules asked for
    if len(rows) <= 3 and not a.list and not a.next and a.pats:
        for t, r in rows:
            if r["st"] == "PASS":
                took1 = "cached" if r.get("cached") else f"{r['dt']:.1f}s"
                print(f" {badge('PASS')} {c('b', t['top'])}  {c('dim', t['sec'])}  {r['p']}/{r['n']} checks  {c('dim', took1) if r.get('cached') else c(secs_col(r['dt']), took1)}")
                for name, good in r.get("cases", []): print(f"      {icon('PASS' if good else 'FAIL')} {name}")
                print()

    # ---- failures
    if bad: print(rule(f"Problems ({len(bad)})"))
    shown = bad if a.verbose else bad[:3]
    for t, r in shown:
        print("\n".join(render_fail(t, r, a.verbose or len(rows) <= 2, user, sol)) + "\n")
    if len(bad) > len(shown): print(c("dim", f"  ... {len(bad) - len(shown)} more failing (python rv.py -v shows all)\n"))
    for t, r in bad:
        txtx = [f"--- {r['st']} {t['top']}  (ch{t['sec']} {t['kind']})  {rel(user[t['top']]) if t['top'] in user else ''}"]
        for f in r.get("fails", []): txtx.append(f"[{f['name']}] " + "\n  ".join(f["lines"]) + (f"\n  at {f['at']}" if f.get("at") else ""))
        if r.get("msg"): txtx.append(r["msg"])
        if r.get("extra"): txtx.append("--- details ---\n" + r["extra"])
        log_add("\n".join(txtx))
    if not bad:
        log_add(f"all selected tests ok: {sum(r['st'] == 'PASS' for _, r in rows)} pass")

    # ---- summary
    ok_n = sum(r["st"] == "PASS" for _, r in rows)
    core_all = [(t, r["st"]) for t, r in world if t["kind"] == "core"]
    hit = sum(bool(r.get("cached")) for _, r in rows)
    took = f"{time.time() - t_all:.1f}s" + (f"  ({hit} cached)" if hit else "")
    print(rule("Status"))
    if not a.next:
        print(f"  {c('b', pad('This run', 10))}{bar(ok_n, len(rows), 28, len(bad))} {ok_n}/{len(rows)}   {c('dim', took)}")
    cp = sum(s == "PASS" for _, s in core_all)
    print(f"  {c('b', pad('Final CPU', 10))}{bar(cp, len(core_all), 28)} {cp}/{len(core_all)} core components")
    cores_by_top, strip = {}, []
    for t, s_ in core_all: cores_by_top.setdefault(t["top"], []).append(s_)
    fails_w = [(t, r) for t, r in world if r["st"] in FAILS]
    open_w = [(t, r) for t, r in world if r["st"] in ("WIP", "TODO")]
    nxt = None
    if fails_w:
        nxt = next(((t, r) for t, r in fails_w if t["kind"] == "core"), fails_w[0])
    elif open_w and not a.solutions:
        cand = [x for x in open_w if x[0]["kind"] == "core"] or open_w
        nxt = next((x for x in cand if not unfinished(x[0]["top"], user, sol, order)), cand[0])
    nxt_top = nxt[0]["top"] if nxt else None
    for top, sts in cores_by_top.items():
        col = "ok" if all(s_ == "PASS" for s_ in sts) else "bad" if any(s_ in FAILS for s_ in sts) else "dim"
        sym = S["dot"] if col in ("ok", "bad") else S["off"]
        if top == nxt_top and col != "ok": sym, col = S["arrow"], ("bad" if col == "bad" else "warn")
        strip.append(c(col, sym))
    print(f"  {c('b', pad('The road', 10))}{''.join(strip)}  {c('dim', 'one mark per core component (python rv.py --path)')}")
    npass = sum(r["st"] == "PASS" for _, r in rows); nwip = sum(r["st"] == "WIP" for _, r in rows)
    parts = ([c("bad", f"{len(bad)} failing")] if bad else []) + [c("ok", f"{npass} passing")] + ([c("warn", f"{nwip} wip")] if nwip else [])
    print(f"\n {badge('FAIL' if bad else 'PASS')}  " + c("dim", f" {S['sep']} ").join(parts) + c("dim", f"   {took}")
          + (c("dim", "   re-run only the failures: python rv.py -f") if bad else ""))
    print()

    if newly:
        names = ", ".join(sorted({next(t["top"] for t in all_tests if t["mod"] == m) for m in newly}))
        print(f"  {c('ok', S['ok'] + ' just passed:')} {c('b', names)}\n")
        for ch in sorted({t["ch"] for t in all_tests}):
            cm = {t["mod"] for t in all_tests if t["ch"] == ch and t["kind"] == "core"}
            if cm and cm <= passed_now and not (cm <= set(prev or [])):
                print(f"  {c('star', S['star'] + ' Chapter ' + str(ch) + ' core is complete: ' + CHAPTERS.get(ch, ''))}\n")

    if not a.solutions: guide(a, nxt, fails_w, open_w, world, user, sol, order, cp, len(core_all))
    flush_log()
    return 1 if bad else 0


def guide(a, nxt, fails_w, open_w, world, user, sol, order, cp, ncore):
    """the NEXT STEP panel: what to do right now"""
    left = ncore - cp
    if fails_w and nxt:
        t, r = nxt
        then = next(((x, y) for x, y in open_w if x["kind"] == "core"), None)
        extra = [label("fix", c("warn", "compare 'got' (red) with 'want' (green) above, then edit and re-test")),
                 label("detail", c("dim", f"python rv.py {t['top']} -v      full log: {rel(LOG)}"))]
        if then: extra.append(label("then", c("dim", f"{then[0]['top']} is next once this is green")))
        print(rule("Next"))
        print("\n".join(card(t, sol, "bad", f"FIX THIS FIRST  {S['sep']}  {left} core components left", extra, compact=True)) + "\n")
        return
    if not open_w:
        everything = all(r["st"] in ("PASS", "?") for _, r in world)
        if cp == ncore:
            print("\n".join(panel(f"{S['star']} DONE", "star", [c("hi", "Every core component passes: you have built a working RV32IM CPU from a NAND gate."),
                  c("dim", "The program tests in tests/test_soc.py run real RISC-V programs on it."),
                  c("dim", "Optional extras left: python rv.py optional      reference designs: python rv.py --solutions")])) + "\n")
        elif everything:
            print(c("ok", "  everything selected passes") + "\n")
        return
    t, r = nxt
    cand = [x for x in open_w if x[0]["kind"] == "core"] or open_w
    seen, then = {t["top"]}, []
    for x, _ in cand:
        if x["top"] not in seen: seen.add(x["top"]); then.append(x["top"])
    extra = [label("then", c("dim", f" {S['to']} ".join(then[:3])))] if then else []
    kind = "" if t["kind"] == "core" else "  (core path is done: this one is a book extra)"
    if t["kind"] == "core" and unfinished(t["top"], user, sol, order):
        extra.insert(0, label("first", c("warn", "build " + ", ".join(unfinished(t["top"], user, sol, order)[:3]) + " first")))
    if r["st"] == "TODO":
        extra.insert(0, label("create", c("warn", f"python rv.py --new {t['top']}")))
        if a.next: make_stub(t["top"], sol); print(f"  {c('ok', S['ok'])} created {rel(USER_RTL / sol[t['top']].relative_to(SOL_RTL))}\n")
    title = f"NEXT STEP  {S['sep']}  {left} core components to a working CPU{kind}"
    print(rule("Next"))
    print("\n".join(card(t, sol, "warn", title, extra)) + "\n")
    if not any(r["st"] == "PASS" for _, r in world) and not a.next:
        print(c("dim", "  How it works:  1) read the NEXT STEP   2) fill in the file   3) run the test command   "
                       "4) green? the next step appears.\n  Everything you run also lands in logs/rv.log.\n"))


def show_path(all_tests, sol, a):
    user = scan(SOL_RTL if a.solutions else USER_RTL)
    order = {}
    for i, t in enumerate(all_tests): order.setdefault(t["top"], i)
    cache = load_json(CACHE / "results.json", {})
    print(f"\n {c('star', S['star'])} {c('b', 'The road to the CPU')}  {c('dim', 'core components in build order')}\n")
    seen, n, first_open = set(), 0, True
    for t in all_tests:
        if t["kind"] != "core" or t["top"] in seen: continue
        seen.add(t["top"]); n += 1
        st, det, spec, key = plan(t, user, sol, a.sim, order)
        if st == "RUN": st = cache.get(key, {}).get("st", "?")
        mark = icon(st)
        if st in ("WIP", "TODO") and first_open: mark, first_open = c("warn", S["arrow"]), False
        print(f"  {c('dim', f'{n:>2}')}  {mark}  {pad(t['top'], 14)} {c('dim', pad('ch' + t['sec'], 10))} {clip(t['title'], 62)}")
    print(f"\n  {c('dim', 'python rv.py --hint <name> explains a step; python rv.py -n says what to do now')}\n")


def watch_stamp():
    return {p: p.stat().st_mtime for p in [*USER_RTL.rglob("*.sv"), *TESTS.glob("*.py"), *TOOLS.glob("*.py")] if p.exists()}


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pats", nargs="*", help="module name, chapter (ch5), core or optional")
    for s, l, h in [("-l", "list", "one row per component"), ("-v", "verbose", "more detail"), ("-w", "watch", "re-run on save"),
                    ("-f", "failed", "only last failures"), ("-x", "stop", "stop at first failure"), ("-n", "next", "only the next step")]:
        ap.add_argument(s, "--" + l, action="store_true", help=h)
    for f in ("core", "fresh", "solutions", "lint", "style", "doctor", "md", "force", "stubs", "path", "log", "clean", "no-color"):
        ap.add_argument("--" + f, action="store_true")
    ap.add_argument("-j", "--jobs", type=int, default=os.cpu_count() or 2)
    ap.add_argument("--timeout", type=int, default=120)
    ap.add_argument("--sim", default="icarus", choices=["icarus", "verilator"])
    ap.add_argument("--new"); ap.add_argument("--show"); ap.add_argument("--hint"); ap.add_argument("--job")
    a = ap.parse_args()
    if a.job:
        print("@@" + json.dumps(job(json.loads(Path(a.job).read_text(encoding="utf-8")))))
        return
    setup_terminal(a.no_color)
    sys.excepthook = crash_hook
    atexit.register(flush_log)
    a.no_color = None
    if a.clean:
        for p in (BUILD, CACHE): shutil.rmtree(p, ignore_errors=True)
        print("  removed sim_build/ and .rv_cache/"); return
    if a.log: return show_log()
    sol = scan(SOL_RTL)
    if a.doctor: sys.exit(0 if doctor(a.sim) else 1)
    if a.show:
        if a.show not in sol: sys.exit(f"no module {a.show}")
        print(txt(sol[a.show])); return
    all_tests = discover()
    if a.hint:
        ts = [t for t in all_tests if t["top"] == a.hint]
        if a.hint not in sol or not ts:
            near = difflib.get_close_matches(a.hint, sorted(sol), 3, 0.5)
            sys.exit(f"unknown module {a.hint}" + (f"  - did you mean: {', '.join(near)}?" if near else "  (python rv.py -l lists them)"))
        print("\n" + "\n".join(card(ts[0], sol, "acc", "HINT")) + "\n"); return
    if a.new or a.stubs:
        for n in ([a.new] if a.new else sorted(sol)):
            if n not in sol: sys.exit(f"no reference module {n}")
            err = make_stub(n, sol, a.force)
            print(err or f"  wrote {rel(USER_RTL / sol[n].relative_to(SOL_RTL))}")
        return
    if a.style:
        bad = style_check(SOL_RTL if a.solutions else USER_RTL)
        print("\n".join(bad) or "style: clean"); sys.exit(1 if bad else 0)
    if a.path: return show_path(all_tests, sol, a)
    tests = select(all_tests, a.pats, a.core)
    if a.md:
        print("| Ch | # | Component | Final CPU | What |\n|---|---|---|---|---|")
        for t in tests:
            print(f"| {t['ch']} | {t['sec']} | `{t['top']}` | {'**core**' if t['kind'] == 'core' else 'optional'} | {t['title']} |")
        return
    if a.lint: sys.exit(lint(tests, sol, a.solutions))
    while True:
        rc = run_all(a, tests, all_tests, sol)
        if not a.watch: sys.exit(rc)
        snap = watch_stamp()
        print(c("dim", "  watching... save a file to re-test (ctrl-c to stop)"))
        try:
            while watch_stamp() == snap: time.sleep(0.4)
        except KeyboardInterrupt:
            print(); return
        if tty: sys.stdout.write("\033[2J\033[H")
        all_tests = discover(); tests = select(all_tests, a.pats, a.core)


if __name__ == "__main__":
    main()
