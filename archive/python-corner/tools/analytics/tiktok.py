import re
import time
from datetime import datetime, timedelta

from common import TZ, HANDLE, download, grid, inventory, load, now, script, table, times
from firefox import SignIn, Unavailable, browser, focus

HOME = 'https://www.tiktok.com'


def profile(page, folder, day, started=False):
    first = day-timedelta(days=90)
    if not started:
        owner = page.wait("document.body.innerText.includes('Edit profile') && location.pathname==='/@realkevbase'",
                          message="Open the signed-in TikTok @realkevbase profile")
        if not owner:
            raise Unavailable('Wrong TikTok profile')
        for attempt in range(2):
            if not page.read("document.body.innerText.includes('Something went wrong')"):
                break
            if attempt == 1:
                raise Unavailable('TikTok profile did not load')
            page.go('/@realkevbase')
            page.wait("document.body.innerText.includes('Edit profile') && location.pathname==='/@realkevbase'",
                      message="Open the signed-in TikTok @realkevbase profile")
        if not script(page,'tiktok',int(datetime.combine(first,datetime.min.time(),TZ).timestamp())):
            raise Unavailable('Wrong TikTok profile')
    raw = grid(page)
    followers, following, likes = page.read("window.__reelRead.counts")
    table(folder/'profile.csv', [dict(account='@'+HANDLE, observed_chicago=now().isoformat(),
          followers=followers, following=following, likes=likes)])
    rows = []
    for path, vid, epoch, caption, fmt, views, likes, comments, shares, saves, duration in raw:
        stamp = times(epoch)
        if stamp['date'] < first.isoformat():
            continue
        if not re.fullmatch(r'/@realkevbase/(video|photo)/[0-9]+',path) or not path.endswith('/'+vid):
            raise Unavailable('Unexpected TikTok ID')
        rows.append(dict(url=HOME+path, date=stamp.pop('date'), caption=caption, format=fmt, views=views,
                         likes=likes, comments=comments, shares=shares, saves=saves,
                         duration_seconds=duration, **stamp, video_id=vid))
    rows.sort(key=lambda a:a['published_utc'],reverse=True)
    if not rows or len({a['video_id'] for a in rows})!=len(rows):
        raise Unavailable('Incomplete TikTok inventory')
    table(folder/'video_metrics_90d.csv', rows)
    inventory(folder,rows)
    return rows


def click(p, label):
    import json
    if not p.read("""(()=>{if(!location.pathname.startsWith('/tiktokstudio/analytics'))return false;
      const e=[...document.querySelectorAll('body *')].findLast(e=>e.innerText==="""
      + json.dumps(label) + """&&e.offsetWidth);if(!e)return false;e.click();return true})()"""):
        raise Unavailable('TikTok control missing: ' + label)
    time.sleep(.55)
    return True


def collect_zip(page, folder, day, tab, member):
    length = 90 if tab in ('Followers','Overview') else 60
    filename = folder / (tab.lower()+'_'+str(length)+'d.zip')
    if filename.exists():
        return
    if tab != 'Overview':
        click(page,tab)
        time.sleep(1)
    current = page.read("document.body.innerText.split('\\n')[0]")
    if current != 'Last '+str(length)+' days':
        if not re.fullmatch(r'Last \d+ days',current):
            raise Unavailable('Unexpected TikTok range selector')
        click(page,current)
        if length == 60:
            click(page,'Last 60 days')
        else:
            click(page,'Custom')
            dates=[day-timedelta(days=n) for n in (length,1)]
            if not script(page,'calendar',[[d.strftime('%B %Y'),d.day] for d in dates]):
                raise Unavailable('TikTok calendar missing')
            focus(page.main)
            time.sleep(5)
            if page.read('window.__reelCalendar')!='ok':
                raise Unavailable('TikTok did not accept the requested dates')
        time.sleep(1.5)
    def export():
        click(page,'Download data')
        page.wait("document.body.innerText.includes('Download "+tab+" data')",10,
                  'Wrong TikTok download panel')
        click(page, 'CSV')
        return click(page,'Download')
    download(filename,member,export)


def totals(folder,day):
    ov=load_days(folder,'overview_90d.zip','Overview.csv',day,90)
    f=load_days(folder,'followers_90d.zip','FollowerHistory.csv',day,90)
    summary={k.lower().replace(' ','_'):sum(int(row[k]) for row in ov)
             for k in ['Video Views','Profile Views','Likes','Comments','Shares']}
    profile=load(folder/'profile.csv')[0]
    table(folder/'account_90d.csv',[dict(start=(day-timedelta(days=90)).isoformat(),
          end=(day-timedelta(days=1)).isoformat(),**summary,
          net_followers=sum(int(row['Difference in followers from previous day']) for row in f),
          followers_at_end=f[-1]['Followers'],followers_current=profile['followers'],
          current_observed_chicago=profile['observed_chicago'])])


def load_days(folder,filename,member,day,n):
    from common import native
    rows=native(folder/filename,member)
    expected=[(day-timedelta(days=i)).strftime('%B %-d') for i in range(n,0,-1)]
    if [r['Date'] for r in rows] != expected:
        raise Unavailable('Check dates in '+filename)
    return rows


def studio(page, folder, day):
    collect_zip(page,folder,day,'Overview','Overview.csv')
    collect_zip(page,folder,day,'Followers','FollowerHistory.csv')
    totals(folder,day)
    collect_zip(page,folder,day,'Viewers','Viewers.csv')
    collect_zip(page,folder,day,'Content','Content.csv')



def parse_panel(post, detail):
    block, updated, traffic = detail
    lines=[s.strip() for s in block.splitlines() if s.strip()]
    if not lines or not re.fullmatch(r'\d{1,2}/\d{1,2}/\d{4}',lines[0]):
        raise ValueError('Missing post date')
    def metric(name):
        return lines[lines.index(name)+1]
    def count(value):
        return value.replace(',','') if re.fullmatch(r'[\d,]+',value) else ''
    def numeric(s):
        return s if re.fullmatch(r'\d+(?:\.\d+)?',s) else ''
    if lines.index('Video views')!=6:
        raise ValueError('Unexpected panel format')
    sources=re.findall(r'(?m)^([A-Za-z ]+)\n(<?\d+(?:\.\d+)?%)$', traffic or '')
    row=dict(url=post['url'],video_id=post['video_id'],profile_date_chicago=post['date'],
             studio_posted_on=lines[0],studio_updated_on=updated,
             caption=post['caption'],format=post['format'],duration_seconds=post['duration_seconds'],
             video_views=count(metric('Video views')),likes=count(lines[2]),comments=count(lines[3]),
             shares=count(lines[4]),saves=count(lines[5]),total_play_time=metric('Total play time'),
             average_watch_time_seconds=numeric(metric('Average watch time').removesuffix('s')),
             watched_full_video_pct=numeric(metric('Watched full video').removesuffix('%')),
             new_followers=count(metric('New followers')),
             traffic_sources_display=' | '.join(' '.join(pair) for pair in sources))
    return row,[dict(video_id=post['video_id'],url=post['url'],source=k,share_display=v) for k,v in sources]


def save_panels(folder, details):
    posts={r['video_id']:r for r in load(folder/'video_metrics_90d.csv')}
    seen,traffic,skipped=[],[],[]
    for vid,data in details.items():
        try:
            row,sources=parse_panel(posts[vid],data)
        except (IndexError,ValueError,KeyError):
            skipped.append(vid)
            continue
        seen.append(row)
        traffic.extend(sources)
    if seen:
        table(folder/'video_insights.csv',seen)
        table(folder/'traffic_sources.csv',traffic,['video_id','url','source','share_display'])
    return skipped


def panels(page,folder,rows,started=False):
    if not started:
        ids=[r['video_id'] for r in sorted(rows,key=lambda r:-int(r['views'] or 0)) if r['format']=='Video']
        if not ids or not script(page,'panels',ids):
            raise Unavailable('Cannot start watch-time collection')
    focus(page.main)
    start=time.monotonic()
    while True:
        time.sleep(12)
        status=page.read('(()=>{const a=window.__reelPanels;return [a.done,a.error,a.failed,Object.keys(a.rows).length]})()')
        done,error,failed,n=status
        if error=='signin':
            raise SignIn('TikTok needs verification in Firefox.')
        if done or error or n%10<5:
            details=page.read('window.__reelPanels.rows')
            skipped=save_panels(folder,details)
            print('TikTok watch-time panels:',n,flush=True)
        if done or error:
            unavailable=set(skipped)|set(failed)
            if error or any(r['video_id'] in unavailable and int(r['views'] or 0)>0 for r in rows):
                raise Unavailable(f'TikTok could not read {len(skipped)+len(failed)} watch-time panels. Check video_insights.csv.')
            return f'{n-len(skipped)} individual Studio panels. Unavailable watch metrics stay blank.'
        if time.monotonic()-start > max(600,len(rows)*15):
            raise Unavailable('TikTok watch-time collection timed out')
        focus(page.main)


def collect(folder,day):
    for attempt in range(2):
        try:
            with browser(HOME+'/@realkevbase') as p:
                rows=profile(p,folder,day)
                p.go('/tiktokstudio/analytics')
                p.wait("document.body.innerText.includes('Download data')")
                studio(p,folder,day)
                return panels(p,folder,rows)
        except Unavailable as exc:
            if attempt or isinstance(exc,SignIn) or any(folder.iterdir()):
                raise
