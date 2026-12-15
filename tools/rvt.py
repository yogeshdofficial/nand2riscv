"""Shared helpers for the cocotb tests."""
import random

M = 0xFFFFFFFF
RNG = random.Random(0xC0FFEE)


class Check:
    """Collect mismatches; fail once at the end with the first few."""
    def __init__(self, limit=6):
        self.bad, self.n, self.limit = [], 0, limit

    def eq(self, got, want, what):
        self.n += 1
        if got != want:
            self.bad.append(f"{what}: got {got:#x} want {want:#x}" if isinstance(got, int) and isinstance(want, int)
                            else f"{what}: got {got} want {want}")

    def done(self):
        assert not self.bad, f"{len(self.bad)}/{self.n} mismatches\n  " + "\n  ".join(self.bad[: self.limit])


def interesting(w=32, n=40):
    """Corner values plus random ones."""
    top = 1 << w
    base = [0, 1, 2, 3, top - 1, top - 2, top >> 1, (top >> 1) - 1, (top >> 1) + 1, 0x55555555 % top, 0xAAAAAAAA % top]
    return sorted({x % top for x in base}) + [RNG.getrandbits(w) for _ in range(n)]


# --------------------------------------------------------------------------- combinational helper
import itertools
from cocotb.triggers import Timer


async def comb(dut, ins, model, samples=400):
    """Drive every input combination (or corners + random when > 12 input bits) and compare ALL
    outputs returned by model(**inputs) -> {pin: int}.   ins = {pin: width}"""
    ck = Check()
    names = list(ins)
    if sum(ins.values()) <= 12:
        vecs = itertools.product(*[range(1 << ins[n]) for n in names])
    else:
        pool = {n: interesting(ins[n], 8) for n in names}
        vecs = [tuple(RNG.choice(pool[n]) if RNG.random() < .5 else RNG.getrandbits(ins[n]) for n in names)
                for _ in range(samples)]
        vecs += [tuple(p[i % len(p)] for p in pool.values()) for i in range(12)]
    for v in vecs:
        args = dict(zip(names, v))
        for n, x in args.items():
            getattr(dut, n).value = x
        await Timer(1, unit="ns")
        for pin, want in model(**args).items():
            ck.eq(int(getattr(dut, pin).value), want, f"{pin} for " + " ".join(f"{k}={x:#x}" for k, x in args.items()))
    ck.done()
