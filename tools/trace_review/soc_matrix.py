"""Measure the 16 archived functional traces. No simulation or coverage database."""
from collections import Counter
import json
import re
import check_soc_evidence as archive

CH = archive.CHANNELS
require = archive.require
RESET = {'reset_aw_only': 'aw', 'reset_w_only': 'w', 'reset_ar_pending': 'ar',
         'reset_b_held': 'aw+w', 'reset_r_held': 'ar',
         'reset_before_cpu_completion': 'aw+w+b'}


def inspect(path):
    header, body = path.read_text('ascii').split('$enddefinitions $end')
    scope, ids = [], {}
    for line in header.splitlines():
        f = line.split()
        if f[:1] == ['$scope']:
            scope.append(f[2])
        elif f[:1] == ['$upscope']:
            scope.pop()
        elif f[:1] == ['$var'] and f[2] == '1':
            ids['.'.join(scope+[f[4]])] = f[3]
    state = {}
    def bit(key):
        value = state.get(ids['rv32_soc_uvm.'+key])
        require(value in ('0','1'), f'{key} unknown at {tick}')
        return value == '1'

    counts, pending, resets = Counter(), set(), []
    prior, active, write, stalled = -1, False, False, set()
    for block in re.split(r'(?m)^#',body)[1:]:
        head, *rows = block.splitlines()
        tick = int(head)
        require(tick > prior, 'timestamp order')
        prior = tick
        updates = {x[1:]:x[0] for x in rows if x and x[0] in '01xz'}
        clk = ids['rv32_soc_uvm.clk']
        if state.get(clk)=='0' and updates.get(clk)=='1' and bit('v.reset_n'):
            if bit('req') and bit('ready'):
                require(not active, f'duplicate request at {tick}')
                active, write = True, bit('wr')
                counts['accepted'] += 1
            fired, stalled = set(), set()
            for c in CH:
                pin = ('s.' if c in ('b','r') else 'm.') + c
                if not bit(pin+'valid'):
                    continue
                require(active and write == (c in ('aw','w','b')), f'unowned {c} at {tick}')
                require(c not in pending, f'duplicate {c} at {tick}')
                if c == 'b':
                    require({'aw','w'} <= pending, f'early B at {tick}')
                if c == 'r':
                    require('ar' in pending, f'early R at {tick}')
                if bit(pin+'ready'):
                    counts[c] += 1
                    fired.add(c)
                else:
                    stalled.add(c)
            if not pending and fired & {'aw','w'}:
                key = 'together' if {'aw','w'} <= fired else 'aw_first' if 'aw' in fired else 'w_first'
                counts[key] += 1
            pending.update(fired)
            if bit('done'):
                require(active and ('b' if write else 'r') in pending, f'incomplete at {tick}')
                counts['terminals'] += 1
                pending.clear()
                active = False
        rst = ids['rv32_soc_uvm.v.reset_n']
        if state.get(rst)=='1' and updates.get(rst)=='0':
            resets.append(dict(tick=tick, accepted='+'.join(c for c in CH if c in pending),
                               last_stalls=sorted(stalled)))
            counts['cancelled'] += int(active)
            for c in pending:
                counts['cancelled_'+c] += 1
            active = False
            pending.clear()
            stalled.clear()
        state.update(updates)
    require(not active and not pending, 'undrained trace')
    return counts, resets


def evaluate():
    base = archive.FINAL
    blobs = archive.tree(archive.REPORT+':reports/rv32i-uvm-merged-2026-12-05/raw/inventory-merged')
    archive.match_blob(base/'results.json',blobs['results.json'])
    run = archive.read(base/'results.json')
    require(run['amba_revision']==archive.ENV and run['source_lock']==archive.DUT and
            run['status']=='PASS' and run['complete_inventory'], 'source or result')
    cases = [r for r in run['suites'] if r['kind']=='functional']
    require(len(cases)==len({r['name'] for r in cases})==16, 'inventory')
    results, totals = [], Counter()
    for case in cases:
        name = case['name']
        vcd, log = base/(name+'.vcd'), base/(name+'.log')
        for p in (vcd,log):
            archive.match_blob(p,blobs[p.name])
        lines = log.read_text().splitlines()
        fields = {}
        for tag in ['COUNTS','ACCOUNTING','PASS']:
            records = [l for l in lines if l.startswith('# SOC_UVM_'+tag+' ')]
            require(len(records)==1, name+' '+tag)
            for key,val in re.findall(r'\b(\w+)=(\d+)\b',records[0]):
                require(key not in fields or fields[key]==int(val), key)
                fields[key]=int(val)
        wave = archive.measure(vcd)
        counts, resets = inspect(vcd)
        require(fields['observations']==wave['edges'] and case['status']=='PASS', name)
        for c in CH:
            require(wave['transfers'][c]==fields[c]==counts[c],name+' transfer '+c)
            counts['stall_'+c]=wave['stalls'][c]
        keys = ['accepted','cancelled','aw_first','w_first','together']
        keys += ['cancelled_'+c for c in CH] + ['stall_'+c for c in CH]
        for k in keys:
            require(counts[k]==fields[k], f'{name} {k} {counts[k]} vs {fields[k]}')
        require(counts['terminals']==fields['completed']+fields['faulted'] and
                counts['accepted']==counts['terminals']+counts['cancelled'],name+' completion')
        require(len(resets)==fields['resets']==int(name in RESET),name+' resets')
        if resets:
            require(resets[0]['accepted']==RESET[name],name+' reset phase')
            if name in ('reset_b_held','reset_r_held'):
                require(name.split('_')[1] in resets[0]['last_stalls'],name+' backpressure')
        totals.update(counts)
        results.append(dict(name=name,scenario=fields['scenario'],reset=resets,
                            vcd_sha256=wave['sha256'],log_sha256=archive.sha(log),
                            counts={k:counts[k] for k in [*CH,'terminals',*keys]}))
    require(sorted(r['scenario'] for r in results)==list(range(16)), 'scenario IDs')
    return dict(environment=archive.ENV,dut=archive.DUT,evidence=archive.REPORT,seed=run['seed'],
                method='offline public-pin trace accounting',native_coverage='NOT RUN',
                totals=totals,cases=results)


if __name__=='__main__':
    print(json.dumps(evaluate(),indent=2))
