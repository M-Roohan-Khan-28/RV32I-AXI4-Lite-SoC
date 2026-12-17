"""Read-only review of archived RV32I waveforms. No HDL tools, network or writes."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
FINAL = REPO / 'reports/rv32i-uvm-merged-2026-12-05/raw/inventory-merged'
ENV = 'f41d9daf1d7e7260113c3709c7c83ebcdc77102a'
DUT = '5fa85d0db3ec959defdf602d9c614fd145dfcb14'
REPORT = '60401d070c85bf0729f392d038f21de47981d9b3'
CHANNELS = ('aw', 'w', 'b', 'ar', 'r')


def require(condition, why):
    if not condition:
        raise ValueError(why)


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tree(ref):
    raw = subprocess.check_output(['git', '--no-optional-locks', '--no-lazy-fetch',
                                   '-C', str(REPO), 'ls-tree', '-r', ref], timeout=25)
    return {path: meta.split()[-1] for line in raw.decode().splitlines()
            for meta, path in [line.split('\t', 1)]}


def match_blob(path, oid):
    data = path.read_bytes()
    actual = hashlib.sha1(b'blob %d\x00' % len(data) + data).hexdigest()
    require(oid == actual, f'Git bytes differ for {path}')


def measure(path):
    """Sample before each rising edge, independent of VCD order within a timestamp."""
    header, changes = path.read_text(encoding='ascii').split('$enddefinitions $end')
    scope, symbols = [], {}
    for line in header.splitlines():
        fields = line.split()
        if fields[:1] == ['$scope']:
            scope.append(fields[2])
        elif fields[:1] == ['$upscope']:
            scope.pop()
        elif fields[:1] == ['$var'] and fields[2] == '1':
            symbols['.'.join(scope + [fields[4]])] = fields[3]
    def sym(name):
        return symbols['rv32_soc_uvm.' + name]
    clk, reset = sym('clk'), sym('v.reset_n')
    # A request is offered on the master side. A response is offered on the slave side.
    ports = {c: tuple(sym(('s.' if c in ('b', 'r') else 'm.') + c + suffix)
                      for suffix in ('valid', 'ready')) for c in CHANNELS}
    stalls, handshakes = (dict.fromkeys(CHANNELS, 0) for _ in range(2))
    state, last_tick, edges = {}, -1, 0
    for group in re.split(r'(?m)^#', changes)[1:]:
        tick, *lines = group.splitlines()
        require(int(tick) > last_tick, 'VCD time order')
        last_tick = int(tick)
        sample = {s[1:]: s[0] for s in lines if s and s[0] in '01xz'}
        if state.get(clk) == '0' and sample.get(clk) == '1':
            edges += 1
            require(state.get(reset) in ('0', '1'), 'Unknown reset at rising edge')
            if state[reset] == '1':
                for c, (v, ready) in ports.items():
                    require(state.get(v) in ('0', '1'), f'Unknown {c} VALID at {tick}')
                    if state[v] == '1':
                        require(state.get(ready) in ('0', '1'), f'Unknown {c} READY at {tick}')
                        (handshakes if state[ready] == '1' else stalls)[c] += 1
        state.update(sample)
    require(edges > 0, 'No rising edges')
    return {'edges': edges, 'stalls': stalls, 'transfers': handshakes, 'sha256': sha(path)}
