"""Collect reproducibility evidence. Run in a clean checkout on the reviewing machine."""
import argparse, datetime, hashlib, http.client, json, os, platform, subprocess, sys, threading, time
from pathlib import Path
from http.server import HTTPServer
from importlib.metadata import version

ROOT=Path(__file__).resolve().parent

def run_command(args):
    p=subprocess.run(args,cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,encoding='utf-8',errors='replace')
    return {'command':subprocess.list2cmdline(args),'exit_code':p.returncode,'output':p.stdout}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--operator',required=True);parser.add_argument('--setup-log',required=True,help='Text file recording fresh clone, install commands, timing and any setup failures');parser.add_argument('--output',default='outputs/cold-run-evidence.json');a=parser.parse_args()
    start=time.monotonic(); setup=Path(a.setup_log); output=ROOT/a.output
    if output.exists():raise SystemExit('Evidence already exists; choose a new output path')
    if not setup.is_file():raise SystemExit('Provide the real setup log')
    record={'time_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'operator':a.operator,'os':platform.platform(),'python':sys.version,'python_executable':sys.executable,'virtual_environment':sys.prefix!=sys.base_prefix,'packages':{k:version(k) for k in ('numpy','pandas')},'git_revision':run_command(['git','rev-parse','HEAD']),'git_status_before':run_command(['git','status','--porcelain']),'setup_log':setup.read_text(encoding='utf-8-sig'),'commands':[]}
    if record['git_revision']['exit_code'] or record['git_status_before']['exit_code'] or record['git_status_before']['output'].strip():raise SystemExit('Use a clean Git checkout. Save setup log outside the repository.')
    for args in ([sys.executable,'-X','utf8','-m','unittest','-v','test_capstone','test_risk_simulator','test_forward_policy'],[sys.executable,'-X','utf8','capstone.py'],[sys.executable,'-X','utf8','-c','from forward_policy import evaluate; import json; print(json.dumps(evaluate(),allow_nan=False))']):
        result=run_command(args);record['commands'].append(result)
    from app import Handler
    with HTTPServer(('127.0.0.1',0),Handler) as server:
        t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
        try:
            c=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=120);c.request('GET','/');p=c.getresponse();body=p.read().decode('utf-8');c.close();record['http']={'status':p.status,'dashboard_markers':{v:v in body for v in ('Portfolio Risk Lens','Forward-looking allocation challenge','DEFER')}}
        finally:server.shutdown();t.join(timeout=5)
    record['verification_seconds']=time.monotonic()-start;record['all_checks_passed']=all(x['exit_code']==0 for x in record['commands']) and record['http']['status']==200 and all(record['http']['dashboard_markers'].values());record['scope']='Automated checks after setup, not proof of independent operator or visual rendering. Operator must separately confirm fresh installation, browser display and total elapsed time.'
    output.parent.mkdir(parents=True,exist_ok=True);output.write_text(json.dumps(record,indent=2,allow_nan=False)+'\n',encoding='utf-8');print(output);print('PASS' if record['all_checks_passed'] else 'FAIL');sys.exit(0 if record['all_checks_passed'] else 1)
if __name__=='__main__':main()
