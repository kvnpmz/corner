import re
import time
import json
from datetime import date, timedelta

from common import download, native, now, table
from firefox import browser, focus, Unavailable

HOME = 'https://studio.youtube.com'
CHANNEL = '/channel/UCNJtSIil87dAAlN8y-nOYKw'
ADV = "document.querySelector('yta-explore-app')"
PICKERS = "[...document.querySelectorAll('yta-explore-app #column-picker-trigger')].filter(e=>e.offsetWidth)"
METRICS = """(()=>{const wanted=['Average view duration','Average percentage viewed','Subscribers gained','Subscribers lost','Likes','Comments added','Shares','Unique viewers','Returning viewers','New viewers','Engaged views','Stayed to watch','Views','Watch time (hours)','Subscribers','Thumbnail impressions','Thumbnail click-through rate'];let all=[...document.querySelectorAll('form [role=checkbox][aria-label]')].filter(e=>e.offsetWidth);for(let name of wanted){const e=all.find(v=>v.ariaLabel===name);if(e?.getAttribute('aria-checked')==='false'&&e.getAttribute('aria-disabled')!=='true')e.click()}return all.filter(e=>e.getAttribute('aria-checked')==='true').map(e=>e.ariaLabel)})()"""


def text(p, label):
    expression = """(()=>{if(!location.pathname.startsWith('/channel/UCNJtSIil87dAAlN8y-nOYKw/analytics/'))return false;
        const e=[...document.querySelectorAll('body *')].findLast(e=>e.innerText?.trim()===%s&&e.offsetWidth);
        if(!e)return false;e.click();return true})()""" % json.dumps(label)
    p.wait(expression, 10, 'Missing YouTube control: '+label)
    time.sleep(.7)
    return True


def front(p, seconds=1.5):
    focus(p.main)
    time.sleep(seconds)


def trigger(p, selector):
    if not p.read("(()=>{let t="+selector+";if(!t?.offsetWidth)return false;"
                  "(t.querySelector('.dropdown-trigger-text')||t).click();return true})()"):
        raise Unavailable('YouTube picker not visible')
    front(p,1)


def select_range(p, name):
    trigger(p, "document.querySelector('yta-explore-app #picker-trigger')")
    text(p,name)
    front(p,2)
    p.wait(f"{ADV}?.innerText.includes({json.dumps(name)})",message='Wrong Studio date range')


def export(p, folder, filename, member='Table data.csv'):
    def start():
        ok = p.read("""(()=>{const app=document.querySelector('yta-explore-app');
            const e=app?.querySelector('#export-button[aria-label="Export current view"]');
            if(!app?.innerText.includes('realkevbase')||!e?.offsetWidth)return false;
            setTimeout(()=>e.querySelector('yt-icon')?.click(),950);return true})()""")
        if not ok:
            raise Unavailable('Cannot verify YouTube export or channel')
        front(p,2)
        return text(p,'Comma-separated values (.csv)')
    return download(folder/(filename+'.zip'),member,start)


def setup(p, folder):
    subs = p.wait(r"""location.pathname==='/channel/UCNJtSIil87dAAlN8y-nOYKw' &&
            document.body.innerText.includes('realkevbase') &&
            document.body.innerText.match(/Current subscribers\s+([0-9,]+)/)?.[1] || false""",
            message='Select @realkevbase in YouTube Studio and retry.')
    table(folder/'profile.csv',[dict(account='@realkevbase',subscribers=subs.replace(',',''),observed_chicago=now().isoformat())])
    p.go(CHANNEL+'/analytics/hub_overview')
    text(p,'Advanced mode')
    front(p,4)
    p.wait(ADV+"?.innerText.includes('realkevbase') || false",message='Expected @realkevbase Advanced mode')
    select_range(p,'Last 90 days')
    trigger(p,PICKERS+'[1]')
    p.wait("!!document.querySelector('form [role=checkbox][aria-label=\"Average percentage viewed\"]')")
    p.read(METRICS)
    time.sleep(.8)
    text(p,'Apply')
    front(p,3)
    export(p,folder,'content_90d')


def breakdown(p,folder,label,filename):
    trigger(p,PICKERS+'[0]')
    text(p,label)
    front(p,2.5)
    p.wait(PICKERS+"[0]?.innerText.trim()==="+json.dumps(label),message='Wrong YouTube breakdown')
    export(p,folder,filename)


def accounts(folder):
    rows=[]
    for name, period in [('content_90d','90d'),('content_lifetime','lifetime')]:
        path=folder/(name+'.zip')
        if not path.exists():
            continue
        dates=sorted(date.fromisoformat(d['Date']) for d in native(path,'Totals.csv'))
        if (period=='90d' and len(dates)!=90) or any(a+timedelta(days=1)!=b for a,b in zip(dates,dates[1:])):
            raise Unavailable('Check YouTube export dates')
        total=native(path)[0]
        required=['Views','Subscribers','Watch time (hours)']
        if period=='90d':
            required.extend(['Engaged views','Subscribers gained','Subscribers lost','Average percentage viewed (%)'])
        if total.get('Content')!='Total' or any(k not in total for k in required):
            raise Unavailable('Missing YouTube metrics in '+path.name)
        rows.append(dict(period=period,start_date=dates[0],end_date=dates[-1],
                         **{k:v for k,v in total.items() if k not in ['Content','Video title','Duration','Video publish time']}))
    table(folder/'account.csv',rows,list(dict.fromkeys(k for r in rows for k in r)))
    return rows[0]


def recent(folder, posts):
    full=native(folder/'content_90d.zip')
    by_id={r['Content'].strip():r for r in full[1:] if r.get('Video title')}
    table(folder/'all_video_analytics_90d.csv',list(by_id.values()))
    if not posts or len({r['video_id'] for r in posts})!=len(posts):
        raise Unavailable('Missing or duplicate YouTube inventory')
    table(folder/'posts_90d.csv',posts)
    rows=[]
    for p in posts:
        item=by_id.get(p['video_id'])
        if item:
            rows.append(dict(url=p['url'],format=p['format'],content_list_date=p['date'],**item))
    if not rows:
        raise Unavailable('No recent YouTube IDs in the report')
    table(folder/'recent_video_analytics.csv',rows)
    return len(rows)


def other_reports(p, folder):
    breakdown(p,folder,'Date','daily_90d')
    breakdown(p,folder,'Traffic source','traffic_sources_90d')
    breakdown(p,folder,'New and Returning Viewers','audience_90d')


ROWS=r"""(()=>{const rows=[...document.querySelectorAll('ytcp-video-row')];
if(!rows.length || !document.body.innerText.includes('realkevbase'))return false;
return [rows.map(e=>[e.querySelector('a[href*="/video/"]')?.pathname.split('/')[2],
e.querySelector('#video-title')?.innerText.trim(),e.innerText.split('\n')]),
document.querySelector('#navigate-after')?.getAttribute('aria-disabled')==='false']})()"""


def listing(p,fmt,first,opened=False):
    from datetime import datetime
    path=CHANNEL+('/videos/short' if fmt=='Short' else '/videos/upload')
    if not opened:
        p.go(path)
    result=[]
    seen=set()
    for page in range(50):
        p.wait('location.pathname==='+json.dumps(path)+" && !!document.querySelector('ytcp-video-row')",40)
        rows,more=p.wait(ROWS,35)
        front(p,1)
        confirmation,more=p.wait(ROWS,35)
        if {r[0] for r in confirmation}!={r[0] for r in rows}:
            front(p,2)
            rows,more=p.wait(ROWS,35)
        else:
            rows=confirmation
        if rows[0][0] in seen:
            raise Unavailable('YouTube did not advance the list')
        crossed=False
        for key,title,parts in rows:
            parts=[part.strip() for part in parts if part.strip()]
            if 'Published' not in parts:
                continue
            idx=parts.index('Published')
            published=datetime.strptime(parts[idx-1],'%b %d, %Y').date()
            if published<first:
                crossed=True
                continue
            if not key or not title or not re.fullmatch('[A-Za-z0-9_-]{11}',key):
                raise Unavailable('YouTube row missing a video ID or title')
            if key in seen:
                raise Unavailable('Duplicate YouTube post')
            seen.add(key)
            url='https://www.youtube.com/'+('shorts/' if fmt=='Short' else 'watch?v=')+key
            result.append(dict(url=url,date=published.isoformat(),title=title,format=fmt,
                views=int(parts[idx+1].replace(',','')),video_id=key,comments=parts[idx+2].replace(',',''),
                duration=parts[0],visibility=parts[idx-2]))
        if not more or crossed:
            return result
        if not p.read("""(()=>{let b=document.querySelector('#navigate-after[aria-disabled=false]');
               if(!b)return false;(b.querySelector('yt-icon')||b).click();return true})()"""):
            raise Unavailable('No next YouTube page')
        front(p,2)
        p.wait("""document.querySelector('ytcp-video-row a[href*="/video/"]')?.pathname.split('/')[2]!=="""
               + json.dumps(rows[0][0]),message='YouTube pagination stalled')
    raise Unavailable('YouTube inventory exceeded 50 pages')


def collect(folder,day):
    with browser(HOME) as p:
        setup(p,folder)
        accounts(folder)
        other_reports(p,folder)
        trigger(p,PICKERS+'[0]')
        text(p,'Content')
        front(p,3)
        select_range(p,'Lifetime')
        export(p,folder,'content_lifetime')
        start=accounts(folder)['start_date']
        posts=listing(p,'Short',start)+listing(p,'Video',start)
        count=recent(folder,posts)
        return f'{count} of {len(posts)} displayed uploads have period analytics. Live counts can update sooner.'
