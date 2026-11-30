#!/usr/bin/env python3
"""SIMULATED powercap tree for tests: /<root>/intel-rapl:0 ("package-0") and a
'core' sub-zone. Package power = idle_w + k * (CPU busy fraction from /proc/stat),
so stages that use more CPU really do get more (simulated) energy. A deliberately
small counter range forces wrap-arounds. Usage: fake_rapl.py ROOT [idle_w] [k]"""
import os
import sys
import time

root = sys.argv[1]
idle_w = float(sys.argv[2]) if len(sys.argv) > 2 else 4.0
k = float(sys.argv[3]) if len(sys.argv) > 3 else 12.0
MAX = 2_000_000_000  # 2 kJ -> several wraps in a self-test
pkg = os.path.join(root, "intel-rapl:0")
core = os.path.join(pkg, "intel-rapl:0:0")
os.makedirs(core, exist_ok=True)
for d, n in ((pkg, "package-0"), (core, "core")):
    open(os.path.join(d, "name"), "w").write(n + "\n")
    open(os.path.join(d, "max_energy_range_uj"), "w").write(str(MAX) + "\n")


def cpu():
    v = list(map(int, open("/proc/stat").readline().split()[1:]))
    idle = v[3] + v[4]
    return sum(v), idle


e = {pkg: 0.0, core: 0.0}
t_prev = time.time()
tot_prev, idle_prev = cpu()
ncpu = os.cpu_count() or 1
while True:
    time.sleep(0.002)
    tot, idl = cpu()
    if tot == tot_prev:          # /proc/stat advances once per tick (~4-10 ms)
        continue
    now = time.time()
    dt = now - t_prev
    busy = (1 - (idl - idle_prev) / (tot - tot_prev)) * ncpu   # number of busy cores
    p = idle_w + k * busy
    e[pkg] = (e[pkg] + p * dt * 1e6) % MAX
    e[core] = (e[core] + 0.05 * p * dt * 1e6) % MAX
    for d, v in e.items():
        tmp = os.path.join(d, "energy_uj.tmp")
        with open(tmp, "w") as f:
            f.write(str(int(v)))
        os.replace(tmp, os.path.join(d, "energy_uj"))
    t_prev, tot_prev, idle_prev = now, tot, idl
