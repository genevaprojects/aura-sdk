"""Serial synthetic AURA / TFHE-rs decision benchmark. Standard library, Python 3.10+."""
import argparse, hashlib, json, math, os, platform, random, re, selectors
import statistics, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUITE = 'a05b643010fa411d588bd09a87784bc89f52342bf141dfd997c156e95efd274f'
PHASES = ['encrypt', 'evaluate', 'decrypt', 'wall']

def require(ok, message):
    if not ok:
        raise ValueError(message)

def load_cases():
    b = (HERE/'cases.json').read_bytes().replace(b'\r\n', b'\n')
    require(hashlib.sha256(b).hexdigest() == SUITE, 'Case file changed')
    rows = json.loads(b)
    require(len(rows)==13 and len({r['id'] for r in rows})==13, 'Incomplete case set')
    for r in rows:
        x,a,b = map(int,r['inputs'])
        require(all(0<=n<2**64 for n in (x,a,b)), 'Input out of range')
        require(r['expected'] is (0 < x <= a and x <= b), 'Oracle disagreement')
    return rows

def digest(path):
    with path.open('rb') as f:
        h=hashlib.sha256()
        for chunk in iter(lambda:f.read(1048576),b''):
            h.update(chunk)
        return h.hexdigest()

def stats(ns):
    v=sorted(x/1e6 for x in ns)
    return dict(mean=statistics.fmean(v),p50=statistics.median(v),p95=v[math.ceil(len(v)*.95)-1])

def check_line(proc, deadline=120):
    # One bounded line per request. Do not echo engine output or diagnostics.
    with selectors.DefaultSelector() as sel:
        sel.register(proc.stdout, selectors.EVENT_READ)
        line=bytearray()
        end=time.monotonic()+deadline
        while len(line)<256:
            remaining=end-time.monotonic()
            require(remaining>0 and sel.select(remaining), 'Engine timeout')
            ch=os.read(proc.stdout.fileno(),1)
            require(ch, 'Engine closed unexpectedly')
            if ch==b'\n':
                return line.decode('ascii').split()
            line+=ch
    raise ValueError('Invalid engine line')

def measure(proc,case):
    start=time.perf_counter_ns()
    proc.stdin.write((' '.join(case['inputs'])+'\n').encode('ascii'))
    proc.stdin.flush()
    fields=check_line(proc)
    wall=time.perf_counter_ns()-start
    require(len(fields)==5 and fields[0]=='RESULT' and fields[1] in ('0','1'), 'Invalid response')
    require((fields[1]=='1') is case['expected'], 'Incorrect decision for '+case['id'])
    require(all(re.fullmatch('[1-9][0-9]{0,14}',x) for x in fields[2:]), 'Invalid phase timing')
    values=list(map(int,fields[2:]))
    require(sum(values)<=wall+100000, 'Inconsistent time boundaries')
    return dict(case=case['id'],decision=case['expected'],ns=dict(zip(PHASES,values+[wall])))

def execute(args,cases):
    path=Path(args.worker).resolve(strict=True)
    sha=digest(path)
    if args.engine=='aura':
        require(args.approved_sha256 and args.approved_sha256==sha,'Require independent approval of the AURA owner executable')
    expected='aura-fhe' if args.engine=='aura' else 'tfhe-rs-1.9.0'
    allowed=['PATH','LANG','RAYON_NUM_THREADS','OMP_NUM_THREADS','HOME','TMPDIR']
    env={n:os.environ[n] for n in allowed if n in os.environ}
    start=time.perf_counter_ns()
    proc=subprocess.Popen([str(path)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env=env,bufsize=0)
    try:
        ready=check_line(proc,300)
        start_ns=time.perf_counter_ns()-start
        require(len(ready)==3 and ready[:2]==['READY',expected] and re.fullmatch('[1-9][0-9]{0,14}',ready[2]),'Wrong engine or missing setup time')
        require(int(ready[2])<=start_ns+100000,'Invalid setup timing')
        warm=measure(proc,cases[0])
        samples=[]
        for repeat in range(args.rounds):
            rows=cases.copy()
            random.Random(413+repeat).shuffle(rows)
            for case in rows:
                samples.append(dict(round=repeat+1,**measure(proc,case)))
            print('Completed round',repeat+1,flush=True)
        proc.stdin.close()
        require(proc.wait(timeout=20)==0 and proc.stdout.read(1)==b'', 'Unexpected worker termination or extra output')
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        if not proc.stdin.closed: proc.stdin.close()
        proc.stdout.close()
    n=len(samples)
    total=sum(r['ns']['wall'] for r in samples)
    hours=total/3.6e12
    per_thousand=hours*1000/n
    return dict(schema=1,suite=SUITE,engine=expected,scope=args.scope,worker_sha256=sha,
                hardware=args.hardware,arch=platform.machine(),threads=env.get('RAYON_NUM_THREADS'),
                setup_ns=int(ready[2]),startup_ns=start_ns,warmup=warm,
                rounds=args.rounds,correct=n,failed=0,concurrency=1,
                latency_ms={k:stats(r['ns'][k] for r in samples) for k in PHASES},
                serial_decisions_per_second=n*1e9/total,
                occupied_hours_per_1000=per_thousand,
                usd_per_hour=args.hourly_usd,
                modeled_compute_usd_per_1000=None if args.hourly_usd is None else per_thousand*args.hourly_usd,
                samples=samples)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('engine',choices=('validate','zama','aura'))
    p.add_argument('--worker',type=Path)
    p.add_argument('--approved-sha256')
    p.add_argument('--rounds',type=int,default=3)
    p.add_argument('--scope',choices=('local-cpu','remote','accelerated'),default='local-cpu')
    p.add_argument('--hardware')
    p.add_argument('--hourly-usd',type=float)
    p.add_argument('--output',type=Path)
    a=p.parse_args()
    cases=load_cases()
    if a.engine=='validate':
        print('13 unsigned 64-bit cases validated. No FHE was run.')
        return
    require(a.worker and a.hardware and a.output,'Supply worker, hardware label and output')
    require(not a.output.exists(),'Use a new private output path')
    require(1<=a.rounds<=100,'Rounds out of range')
    require(a.engine!='zama' or a.scope=='local-cpu','TFHE-rs worker is CPU only')
    require(a.hourly_usd is None or (math.isfinite(a.hourly_usd) and 0<a.hourly_usd<=1000000),'Use a positive verified hourly price')
    report=execute(a,cases)
    with a.output.open('x') as f:json.dump(report,f,indent=2,allow_nan=False)
    print(json.dumps({k:v for k,v in report.items() if k not in ('samples','warmup')},indent=2))
if __name__=='__main__':
    try:main()
    except (ValueError,OSError,subprocess.SubprocessError) as exc:
        sys.exit('Run rejected. '+(str(exc) if type(exc) is ValueError else 'Check private worker, output and dependencies.'))
