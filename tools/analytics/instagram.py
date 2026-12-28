import json
import re
import time
from datetime import datetime

from common import ROOT, grid, inventory, load, now, script, table, times, write
from firefox import browser, focus, check_focus, run, SignIn, Unavailable

HOME='https://www.instagram.com'
PROFILE='/realkevbase/'


def read_grid(p,folder,name,mode,**kw):
    if not script(p,'instagram',dict(mode=mode,**kw)):
        raise Unavailable('Unexpected Instagram page for '+mode)
    rows=grid(p)
    if mode=='metrics':
        for _ in range(3):
            if p.read('window.__reelRead.more') is False:
                break
            if not script(p,'instagram',dict(mode=mode,resume=True,**kw)):
                raise Unavailable('Instagram changed screens while loading '+name)
            rows=grid(p)
        more=p.read('window.__reelRead.more')
        if more is not False and kw.get('metric')!='saves':
            raise Unavailable('Instagram still has pages for '+name)
    write(folder/(name+'.json'),json.dumps(rows,ensure_ascii=False))
    return rows


def assemble(folder):
    def records(name):
        f=folder/(name+'.json')
        return {r[0]:r for r in json.loads(f.read_text())} if f.exists() else {}
    grid_rows=records('grid')
    plays=records('plays')
    shares=records('shares')
    saves=records('saves')
    summary=load(folder/'inventory_window.csv')[0]
    start,end=[int(summary[k]) for k in ('start','end')]
    posts=[]
    baseline=ROOT/'instagram/reels_90d.csv'
    previous={r['shortcode']:r for r in load(baseline)} if baseline.exists() else {}
    for code in grid_rows.keys()|plays.keys()|shares.keys()|saves.keys():
        if not re.fullmatch(r'[\w-]{8,14}',code):
            raise ValueError('Bad Instagram ID')
        _,pk,epoch,kind,caption,likes,comments=grid_rows.get(code,[None]*7)
        _,views,likes2,comments2,when,pk2,caption2=plays.get(code,[None]*7)
        stat=shares.get(code) or saves.get(code) or [None]*4
        epoch=epoch or when or stat[2]
        meta='profile'
        if not epoch and code in previous and code in plays and code in shares:
            old=previous[code]
            epoch=datetime.fromisoformat(old['published_utc']).timestamp()
            caption=old['caption']
            meta='prior caption and publication time'
        if not epoch or not start<=int(epoch)<=end:
            continue
        stamp=times(epoch)
        posts.append(dict(url=HOME+PROFILE+'reel/'+code+'/',date=stamp.pop('date'),caption=caption or caption2,
            format='Reel' if kind in ('clips',None) else str(kind),views=views,
            likes=likes if likes is not None else likes2,comments=comments if comments is not None else comments2,
            shares=shares.get(code,[None,None])[1],saves=saves.get(code,[None,None])[1],
            **stamp,instagram_media_id=pk or pk2 or stat[3],shortcode=code,metadata_source=meta))
    posts.sort(key=lambda r:r['published_utc'],reverse=True)
    if not posts:
        raise Unavailable('Instagram returned no recent posts')
    leaders=sorted((r for r in posts if r['views'] is not None),key=lambda r:-int(r['views']))[:5]
    for r in posts:
        r['top_5_by_plays']=r in leaders
        r['plays_rank']=leaders.index(r)+1 if r in leaders else None
    table(folder/'reels_90d.csv',posts)
    inventory(folder,posts)
    if leaders:
        table(folder/'top5_by_plays.csv',leaders)
    missing={k:sum(r[k] is None for r in posts) for k in ['views','shares','saves','caption']}
    missing['incomplete']=len((set(shares)|set(saves))-{r['shortcode'] for r in posts})
    return missing


def profile(p,folder):
    header=p.wait("document.querySelector('main')?.innerText.includes('Edit profile') && document.querySelector('main')?.innerText.slice(0,260) || false",
                  message="Open @realkevbase's own Instagram profile in Firefox")
    if not re.search(r'\brealkevbase\b',header) or p.read('location.pathname')!=PROFILE:
        raise Unavailable('Unexpected Instagram account')
    def count(label):
        m=re.search(r'(?:^|\n)([\d,]+) '+label,header)
        return int(m[1].replace(',','')) if m else None
    info=dict(total_followers=count('followers'),profile_post_count=count('posts'),following=count('following'))
    table(folder/'profile.csv',[dict(account='@realkevbase',observed_chicago=now().isoformat(),**info)])
    return info


ACCOUNT="""(()=>{
    const m=document.querySelector("main"), e=m?.querySelector("img");
    let f=e?.[Object.keys(e||{}).find(k=>k.startsWith("__reactFiber"))];
    for(let i=0;i<50&&f;f=f.return,i++){
        for(const q of [f,f.alternate]){
            const p=q?.memoizedProps;
            if(!p?.currentPeriodStart || ![30,90].includes(Number(p.timeframe))
               || !m.innerText.includes("Last "+p.timeframe+" days"))continue;
            for(let h=q.memoizedState;h;h=h.next){
                const d=h.memoizedState?.snapshot?.data?.user?.business_manager;
                if(d?.top_views_media && m.innerText.includes("External link taps")
                   && m.innerText.includes("Accounts engaged"))return [p.currentPeriodStart,p.currentPeriodEnd,
                    Number(p.timeframe),m.innerText.slice(0,1300)];
            }
        }
    }
    return false;
})()"""


def select(p,label,target):
    if label not in ('All','Views','Plays','Shares','Saves','Accounts engaged','Highest') or target not in ('Reels','Shares','Saves','Lowest'):
        raise Unavailable('Unknown Instagram control')
    js="""(()=>{if(location.pathname!=='/accounts/insights/content/')return false;
        const e=[...document.querySelectorAll('main [role=button]')].find(e=>e.innerText===%s);
        if(!e)return false;
        e.click();
        setTimeout(()=>[...document.querySelectorAll('[role=dialog] *')].findLast(e=>e.innerText===%s)?.click(),600);
        return true})()"""%(json.dumps(label),json.dumps(target))
    p.wait(js,8,'Missing Instagram control '+label)
    focus(p.main)
    time.sleep(3)
    p.wait("[...document.querySelectorAll('main [role=button]')].some(e=>e.innerText==="+json.dumps(target)+")",
           message='Instagram selector did not change to '+target)


def save_account(folder, info, data):
    start,end,period,body=data[:4]
    if (int(period) not in (30,90) or abs(end-start-int(period)*86400)>3600
            or f'Last {period} days' not in body.splitlines()):
        raise Unavailable('Unexpected Instagram range')
    lines=body.splitlines()
    def after(label,delta=1):
        if label not in lines:
            return None
        s=lines[lines.index(label)+delta].replace(',','').rstrip('%')
        return s if re.fullmatch(r'[0-9]+(?:\.[0-9]+)?',s) else None
    row=dict(range=f'Last {period} days',start_utc=times(start)['published_utc'],end_utc=times(end)['published_utc'],
        views=after('Views'),views_followers_pct=after('Views',4),views_non_followers_pct=after('Views',6),
        viewers=after('Viewers'),interactions=after('Interactions'),interactions_followers_pct=after('Interactions',4),
        interactions_non_followers_pct=after('Interactions',6),accounts_engaged=after('Accounts engaged'),
        profile_activity=after('Profile activity',-1),profile_visits=after('Profile visits'),
        external_link_taps=after('External link taps'),**info)
    row['total_followers']=after('Total followers',-1) or info['total_followers']
    if not row['views'] or not row['interactions']:
        raise Unavailable('Incomplete Instagram insights')
    write(folder/'account_panel.txt',body)
    table(folder/f'account_{period}d.csv',[row])
    cutoff=start if int(period)==90 else end-90*86400
    table(folder/'inventory_window.csv',[dict(start=cutoff,end=end)])
    return cutoff


def account(p,folder,info):
    p.go('/accounts/insights/')
    fallback=p.wait(ACCOUNT,
                    timeout=38,message='No loaded Instagram account panel')
    if fallback[2]==90:
        return save_account(folder,info,fallback)
    try:
        set_period(p)
        for _ in range(6):
            focus(p.main)
            time.sleep(4)
            data=p.read(ACCOUNT)
            if data and data[2]==90:
                return save_account(folder, info, data)
    except Unavailable as exc:
        if isinstance(exc,SignIn) or str(exc)!='Instagram date option not visible':
            raise
    return save_account(folder,info,fallback)



def date_control(p, label):
    """Use Firefox's actual date menu. Verify its label and hit target first."""
    if label not in ('Last 7 days','Last 14 days','Last 30 days','Last 90 days'):
        raise Unavailable('Unknown Instagram date option')
    rect=p.wait("""(()=>{if(!location.pathname.startsWith('/accounts/insights/'))return false;
        const e=[...document.querySelectorAll('body *')].findLast(e=>e.innerText===%s && e.offsetWidth);
        if(!e)return false;
        const r=e.getBoundingClientRect(),x=r.left+r.width/2,y=r.top+r.height/2,t=document.elementFromPoint(x,y);
        if(!t||(!e.contains(t)&&!t.contains(e)))return false;
        return [Math.round((window.mozInnerScreenX+x)*devicePixelRatio),
          Math.round((window.mozInnerScreenY+y)*devicePixelRatio)]})()"""%json.dumps(label),
          8,'Instagram date option not visible')
    focus(p.main)
    time.sleep(.55)
    run('wlrctl','pointer','move','-3800','-2400')
    time.sleep(.1)
    run('wlrctl','pointer','move',str(rect[0]),str(rect[1]))
    time.sleep(.15)
    check_focus(p.main)
    run('wlrctl','pointer','click','left')
    time.sleep(1)


def set_period(p):
    label=p.wait(r"document.querySelector('main')?.innerText.match(/Last (?:7|14|30|90) days/)?.[0] || false")
    if label!='Last 90 days':
        date_control(p,label)
        date_control(p,'Last 90 days')
        time.sleep(4)


def collect(folder,day):
    with browser(HOME+PROFILE) as p:
        info=profile(p,folder)
        start=account(p,folder,info)
        p.go(PROFILE)
        p.wait("document.querySelectorAll('main a[href*=\"/reel/\"]').length>0")
        posts=read_grid(p,folder,'grid','profile',cutoff=start)
        if not any(r[2]<start for r in posts):
            raise Unavailable('Instagram grid stopped before the date boundary')
        p.go(PROFILE+'reels/')
        p.wait("document.querySelectorAll('main a[href*=\"/reel/\"]').length>0")
        expected=sum(r[2]>=start for r in posts)+5
        plays=read_grid(p,folder,'plays','reels',expected=expected)
        for _ in range(2):
            if not {r[0] for r in posts if r[2]>=start}-{r[0] for r in plays}:
                break
            plays=read_grid(p,folder,'plays','reels',expected=expected,resume=True)
        assemble(folder)
        p.go('/accounts/insights/content/')
        set_period(p)
        if p.read("document.querySelector('main').innerText.split('\\n').includes('All')"):
            select(p,'All','Reels')
        for metric in ('Shares','Saves'):
            p.read('(scrollTo(0,0),true)')
            focus(p.main)
            time.sleep(1)
            active=p.wait(r"document.querySelector('main')?.innerText.match(/\n(Views|Shares|Saves|Plays|Accounts engaged)\n/)?.[1]||false")
            if metric!=active:
                select(p,active,metric)
            time.sleep(3)
            if metric=='Shares':
                read_grid(p,folder,'shares','metrics',metric='shares')
                continue
            try:
                high=read_grid(p,folder,'saves','metrics',metric='saves')
                if p.read('window.__reelRead.more'):
                    p.read('(scrollTo(0,0),true)')
                    focus(p.main)
                    time.sleep(1)
                    select(p,'Highest','Lowest')
                    low=read_grid(p,folder,'saves_lowest','metrics',metric='saves',sort='lowest')
                    combined={r[0]:r for r in high+low if r[1] is not None}
                    write(folder/'saves.json',json.dumps(list(combined.values())))
            except Unavailable as exc:
                if isinstance(exc,SignIn) or str(exc) not in (
                        'No readable posts in the dashboard grid',
                        'Missing Instagram control Highest',
                        'Instagram selector did not change to Lowest'):
                    raise
        missing=assemble(folder)
        if any(missing[k] for k in ('views','shares','incomplete')):
            raise Unavailable('Incomplete Instagram data '+str(missing))
        return coverage(folder,missing)


def coverage(folder,missing):
    notes=['Shares and saves come from 90-day content reports.']
    if not (folder/'account_90d.csv').exists():
        notes.append('Instagram did not confirm its 90-day total. The account row uses the verified 30-day report.')
    if missing['saves']:
        notes.append(str(missing['saves'])+' posts lack saves. Those cells are blank.')
    reused=sum(r['metadata_source'].startswith('prior') for r in load(folder/'reels_90d.csv'))
    if reused:
        notes.append(f'An earlier caption and publication time supplied missing metadata for {reused} of these Reels.')
    return ' '.join(notes)
