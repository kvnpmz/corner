"""Collect or read @realkevbase's daily review."""
import argparse
import fcntl
import json
import os
import sys
from datetime import date
from pathlib import Path

from common import ROOT, PLATFORMS, load, now, write
import instagram
import report
import tiktok
import youtube
from firefox import SignIn, Unavailable


def runs(root):
    return sorted((root/'snapshots').glob('*/*/status.json'),reverse=True)


def read_state(path):
    return json.loads(path.read_text())


def save(root, out, state):
    rendered=report.review(root,out,state)
    write(out/'status.json',json.dumps(state,indent=2)+'\n')
    if any(state.get(s,{}).get('status')=='ok' for s in PLATFORMS):
        write(root/'LATEST.md',rendered)
    return rendered


def verify(folder):
    views,followers,end=report.account(folder)
    posts=report.posts(folder)
    if views is None or followers is None or not posts:
        raise Unavailable('Missing totals or posts')
    date.fromisoformat(end)
    missing=sum(r['views'] is None for r in posts.values())
    if missing:
        raise Unavailable(f'Missing snapshot views on {missing} posts')
    profile=folder/'profile.csv'
    stamp=load(profile)[0].get('observed_chicago') if profile.is_file() else None
    state=dict(status='ok',reported_through=end,profile_observed=stamp,verified=now().isoformat(),posts=len(posts))
    if folder.name=='instagram':
        state['missing_saves']=sum(r.get('saves') is None for r in posts.values())
        state['account_days']=90 if (folder/'account_90d.csv').exists() else 30
    return state


def collect(root, force=False, only=None):
    day=now().date()
    today=(root/'snapshots'/str(day))
    attempts=sorted(today.glob('*/status.json'),reverse=True)
    latest=attempts[0] if attempts else None
    previous=read_state(latest) if latest else {}
    if not force and not only and all(previous.get(s,{}).get('status')=='ok' for s in PLATFORMS):
        print('Already captured today. Use pull to refresh again.')
        saved=latest.parent/'REPORT.md'
        print(saved.read_text() if saved.exists() else save(root,latest.parent,previous))
        return 0
    out=today/now().strftime('%H%M%S')
    out.mkdir(parents=True,exist_ok=False)
    print('Using signed-in Firefox, keyboard focus and clipboard. Keep this workspace free until finished.',flush=True)
    print(out,flush=True)
    state={}
    jobs={'youtube':youtube.collect,'instagram':instagram.collect,'tiktok':tiktok.collect}
    # Keep verified channels through a failed single-platform retry or interruption.
    for site in PLATFORMS:
        if site==only or force and not only:
            continue
        for attempt in attempts:
            item=read_state(attempt).get(site,{})
            if not item:
                continue
            if item.get('status')=='ok':
                target=(attempt.parent/site).resolve()
                if target.parent.parent!=today.resolve() or target.name!=site or not target.is_dir():
                    raise Unavailable('Invalid same-day capture path')
                (out/site).symlink_to(Path('..')/target.parent.name/site,target_is_directory=True)
                state[site]=item
            break
    for site,fn in jobs.items():
        if site in state or (only and site!=only):
            continue
        if now().date()!=day:
            print('Date changed. Re-run to start a new day.',file=sys.stderr)
            break
        print('Collecting',site,flush=True)
        folder=out/site
        folder.mkdir()
        state[site]=dict(status='running')
        write(out/'status.json',json.dumps(state,indent=2))
        try:
            notes=fn(folder,day)
            state[site]=verify(folder)
            if notes:
                state[site]['notes']=notes
        except (Exception,KeyboardInterrupt) as exc:
            why=str(exc) if isinstance(exc,Unavailable) else type(exc).__name__
            state[site]=dict(status='incomplete',reason=why,observed=now().isoformat())
            print(site,why,file=sys.stderr)
            if isinstance(exc,(SignIn,KeyboardInterrupt)) or 'focus' in why.lower() or 'clipboard' in why.lower():
                break
        finally:
            write(out/'status.json',json.dumps(state,indent=2))
    result=save(root,out,state)
    print(result)
    return 0 if all(state.get(s,{}).get('status')=='ok' for s in ([only] if only else PLATFORMS)) else 1


def main():
    os.umask(0o077)
    parser=argparse.ArgumentParser(prog='reel-analytics',description=__doc__)
    parser.add_argument('action',nargs='?',default='daily',choices=['daily','pull','report','history','path'],
        help='daily collects missing channels once per Chicago day. pull forces a new capture. Others are offline.')
    parser.add_argument('--platform',choices=PLATFORMS,help='refresh just this platform with pull')
    parser.add_argument('--date',type=date.fromisoformat,help='read the report for YYYY-MM-DD')
    args=parser.parse_args()
    if args.platform and args.action!='pull':
        parser.error('--platform is for pull')
    if args.date and args.action not in ('report','path'):
        parser.error('--date is for report or path')
    if args.action in ('report','history','path'):
        found=[p for p in runs(ROOT) if not args.date or p.parents[1].name==str(args.date)]
        if args.action=='history':
            for p in found:
                st=read_state(p)
                ig=st.get('instagram',{})
                coverage=''
                if ig.get('account_days'):
                    coverage=f" (Instagram {ig['account_days']}d, {ig['missing_saves']} saves missing)"
                print(p.parent.relative_to(ROOT),' '.join(s+'='+st.get(s,{}).get('status','—') for s in PLATFORMS)+coverage)
            if (ROOT/'ANALYSIS.md').is_file():
                print(report.BASELINE,'original baseline')
            return 0
        if args.date and str(args.date)==report.BASELINE and (ROOT/'ANALYSIS.md').exists():
            print(ROOT if args.action=='path' else (ROOT/'ANALYSIS.md').read_text())
            return 0
        if not found:
            parser.error('No capture for this date.')
        if args.action=='path':
            print(found[0].parent)
            return 0
        path=found[0].parent/'REPORT.md'
        if not path.exists():
            parser.error('Last capture interrupted. Run reel-analytics to retry.')
        print(path.read_text())
        return 0
    ROOT.mkdir(parents=True,exist_ok=True)
    with (ROOT/'.lock').open('a') as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            parser.error('Another collection is running.')
        return collect(ROOT,args.action=='pull',args.platform)


if __name__=='__main__':
    sys.exit(main())
