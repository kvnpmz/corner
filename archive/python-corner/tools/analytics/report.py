"""Daily comparisons. Keep post snapshots separate from rolling reports."""
import json
import re
from collections import Counter
from datetime import date,datetime,timedelta
from statistics import median
from common import load, native, table, write, PLATFORMS, TZ

LABELS={'youtube':'YouTube','instagram':'Instagram','tiktok':'TikTok'}
BASELINE='2026-12-27'


def num(v):
    try:
        return int(str(v).replace(',',''))
    except ValueError:
        return None


def fmt(v,delta=False):
    if v is None:
        return '—'
    if isinstance(v,float) and not v.is_integer():
        return f'{v:+,.1f}' if delta else f'{v:,.1f}'
    return f'{int(v):+,}' if delta else f'{int(v):,}'


def diff(a,b):
    return a-b if a is not None and b is not None else None


def title(s):
    return ' '.join(s.split('#',1)[0].split())


def safe(s):
    clean=' '.join(s.split())
    return re.sub(r'([\\\[\]<>|*_])',r'\\\1',''.join(c for c in clean if c.isprintable()))


def account(folder):
    if folder.name=='youtube':
        row=next(r for r in load(folder/'account.csv') if r['period']=='90d')
        profile=folder/'profile.csv'
        followers=load(profile)[0]['subscribers'] if profile.exists() else ('464' if (folder.parent/'ANALYSIS.md').exists() else None)
        return num(row['Views']),num(followers),row['end_date']
    row=load(account_file(folder))[0]
    if folder.name=='tiktok':
        return num(row['video_views']),num(row['followers_current']),row['end']
    end=datetime.fromisoformat(row['end_utc'].replace('Z','+00:00')).astimezone(TZ)
    return num(row['views']),num(row['total_followers']),end.date().isoformat()


def account_file(folder):
    path=folder/'account_90d.csv'
    if folder.name=='instagram' and not path.exists():
        return folder/'account_30d.csv'
    return path


def posts(folder):
    site=folder.name
    name={'youtube':'posts_90d','instagram':'reels_90d','tiktok':'video_metrics_90d'}[site]
    raw=load(folder/(name+'.csv'))
    part={'youtube':'recent_video_analytics.csv','tiktok':'video_insights.csv'}.get(site)
    panels={r['url']:r for r in load(folder/part)} if part and (folder/part).exists() else {}
    result={}
    for row in raw:
        url=row['url']
        if url in result or not re.fullmatch(r'https://www\.'+site+r'\.com/[@a-zA-Z0-9_/?=\-]+',url):
            raise ValueError('Unexpected URL or duplicate in '+name)
        d=panels.get(url,{})
        if site=='youtube':
            seconds=num(d.get('Duration'))
            if seconds is None and row.get('duration'):
                seconds=sum(int(n)*60**i for i,n in enumerate(reversed(row['duration'].split(':'))))
            extra=dict(duration=seconds,period_views=num(d.get('Views')),
                     viewed=d.get('Average percentage viewed (%)'),stayed=d.get('Stayed to watch (%)'),
                     follows=num(d.get('Subscribers gained')),likes=num(d.get('Likes')),shares=num(d.get('Shares')))
        elif site=='tiktok':
            extra=dict(duration=num(row.get('duration_seconds')),studio_views=num(d.get('video_views')),
                     completion=d.get('watched_full_video_pct'),watch=d.get('average_watch_time_seconds'),
                     follows=num(d.get('new_followers')),likes=num(row['likes']),shares=num(row['shares']),saves=num(row['saves']))
        else:
            extra={k:num(row.get(k)) for k in ['likes','shares','saves','follows']}
        result[url]=dict(url=url,date=row['date'],title=title(row.get('title',row.get('caption',''))),
                         views=num(row['views']),**extra)
    return result


def matches(data,end):
    indexes=[]
    for site in PLATFORMS:
        rows=list(data.get(site,{}).values())
        freq=Counter(r['title'].casefold() for r in rows)
        indexes.append({r['title'].casefold():r for r in rows if len(r['title'])>=10
                        and freq[r['title'].casefold()]==1 and r['date']<=end})
    result=[]
    for key in set.intersection(*(set(d) for d in indexes)):
        y,i,t=[d[key] for d in indexes]
        if (not y['date']==i['date']==t['date'] or not y['duration'] or not t['duration']
                or abs(y['duration']-t['duration'])>1):
            continue
        result.append(dict(post_date=y['date'],title_before_hashtags=y['title'],youtube_url=y['url'],
                youtube_views_90d=y['period_views'],youtube_rank_among_matches=None,youtube_duration_sec=y['duration'],
                youtube_avg_pct_viewed=y['viewed'],youtube_subscribers_gained=y['follows'],
                instagram_url=i['url'],instagram_plays_snapshot=i['views'],instagram_rank_among_matches=None,
                instagram_likes=i['likes'],instagram_shares=i['shares'],instagram_saves=i['saves'],
                tiktok_url=t['url'],tiktok_studio_views=t['studio_views'],tiktok_rank_among_matches=None,
                tiktok_duration_sec=t['duration'],tiktok_avg_watch_sec=t['watch'],
                tiktok_full_video_pct=t['completion'],tiktok_new_followers=t['follows']))
    for site,key in zip(PLATFORMS,('youtube_views_90d','instagram_plays_snapshot','tiktok_studio_views')):
        values=sorted((r[key] for r in result if r[key] is not None),reverse=True)
        for r in result:
            if r[key] is not None:
                r[site+'_rank_among_matches']=values.index(r[key])+1
    return sorted(result,key=lambda r:(r['youtube_rank_among_matches'] or 999999,r['title_before_hashtags']))


def changed(before,after):
    rows=[]
    for url,r in after.items():
        old=before.get(url,{})
        rows.append(dict(**r,first_seen=url not in before,prior_views=old.get('views'),change=diff(r['views'],old.get('views'))))
    return sorted(rows,key=lambda r:(r['change'] is not None,r['change'] or 0,r['views'] or 0),reverse=True)



def per_k(r):
    if r.get('shares') is None or not r['views']:
        return None
    return r['shares']*1000/r['views']


def indicator(r,site):
    def pct(v):
        return str(v)+'%' if v not in ('',None) else '—'
    if site=='youtube':
        return f"{pct(r['viewed'])} viewed · {pct(r['stayed'])} stayed · {fmt(r['follows'])} subs gained"
    if site=='tiktok':
        return f"{pct(r['completion'])} finished · {r['watch'] or '—'} s watched · {fmt(r['follows'])} follows"
    return f"{fmt(per_k(r))} shares per 1k · {fmt(r['saves'])} saves"


def daily(folder):
    if folder.name=='youtube':
        path=folder/'daily_90d.zip'
        if not path.exists():
            return ''
        rows=[r for r in native(path) if re.fullmatch(r'\d{4}-\d\d-\d\d',r['Date']) and r['Views']]
        key='Views'
    elif folder.name=='tiktok':
        rows=native(folder/'overview_90d.zip','Overview.csv')
        last=date.fromisoformat(account(folder)[2])
        rows=[dict(r,Date=(last-timedelta(days=len(rows)-i-1)).isoformat()) for i,r in enumerate(rows)]
        key='Video Views'
    else:
        return ''
    rows.sort(key=lambda r:r['Date'])
    if len(rows)<2:
        return ''
    base=median(num(r[key]) for r in rows[-8:-1])
    return (f"{rows[-1]['Date']} had **{fmt(num(rows[-1][key]))} views**. "
            f"The preceding {len(rows[-8:-1])} reported days had a median of {fmt(base)}.")


def cross_platform(rows):
    """Favor posts that rank well even on their weakest platform."""
    def ranks(r):
        return [r[s+'_rank_among_matches'] for s in PLATFORMS]
    complete=[r for r in rows if all(ranks(r))]
    if len(complete)<3:
        return []
    leaders=sorted(complete,key=lambda r:(max(ranks(r)),sum(ranks(r)),r['title_before_hashtags']))[:3]
    lines=['','## Sketches to revisit','',
        'Sorted by the lowest placement each post earned across all three channels. '
        'Each cell shows views or plays and the rank within that platform’s matched posts.',
        '','| Post | YouTube | Instagram | TikTok |','|---|---:|---:|---:|']
    for r in leaders:
        counts=[r[k] for k in ('youtube_views_90d','instagram_plays_snapshot','tiktok_studio_views')]
        cells=[f"[{fmt(count)} (#{rank})]({r[site+'_url']})"
               for site,count,rank in zip(PLATFORMS,counts,ranks(r))]
        lines.append('| '+safe(r['title_before_hashtags'][:86])+' | '+' | '.join(cells)+' |')
    return lines


def learning(rows,site,end):
    pool=[r for r in rows if end-timedelta(days=13)<=date.fromisoformat(r['date'])<=end
          and (r['views'] or 0)>=100]
    if site=='instagram':
        metric=per_k
        what='shares per 1,000 plays'
        unit=''
    else:
        pool=[r for r in pool if 50<=(r['duration'] or 0)<=61]
        key='viewed' if site=='youtube' else 'completion'
        def metric(r):
            return float(r[key]) if r.get(key) else None
        what='average percentage viewed' if site=='youtube' else 'completion'
        unit='%'
    pool=[r for r in pool if metric(r) is not None]
    if len(pool)<3:
        return ''
    winner=max(pool,key=metric)
    sample='Reels' if site=='instagram' else '50–61 second videos'
    return (f"Review [{safe(winner['title'][:80]) or 'untitled'}]({winner['url']}) for {what}. "
            f"It reached **{fmt(metric(winner))}{unit}** against a median of {fmt(median(map(metric,pool)))}{unit} "
            f"across {len(pool)} {sample} with at least 100 snapshot views in the last 14 publication days.")


def prior(root,day,site):
    for path in sorted((root/'snapshots').glob('*/*/status.json'),reverse=True):
        if path.parents[1].name>=day:
            continue
        if json.loads(path.read_text()).get(site,{}).get('status')=='ok':
            return path.parents[1].name,path.parent/site
    if (root/site/'posts_90d.csv').exists() and day>BASELINE:
        return BASELINE,root/site
    return None,None


def review(root,out,status):
    day=out.parent.name
    end=date.fromisoformat(day)-timedelta(days=1)
    lines=[f'# @realkevbase · {day}', '', 'Chicago time. Post changes compare snapshots taken at different times. '
           'First observations have no change. Each account has its own rolling window.', '',
           '| Channel | Window | Views | Through | Followers or subs | Change | Posts | Prior snapshot |',
           '|---|---|---:|---|---:|---:|---:|---|']
    details=[]
    all_posts={}
    for site in PLATFORMS:
        state=status.get(site,{})
        folder=out/site
        label=LABELS[site]
        if state.get('status')!='ok':
            details.extend(['',f'## {label} · incomplete','',safe(state.get('reason','No new capture.'))])
            continue
        views,followers,through=account(folder)
        dt,prev=prior(root,day,site)
        old=posts(prev) if prev else {}
        prior_count=account(prev)[1] if prev else None
        all_posts[site]=posts(folder)
        rows=changed(old,all_posts[site])
        # Reusing a same-day capture must leave the earlier files unchanged.
        if not folder.is_symlink():
            table(folder/'changes.csv',rows)
        days=30 if account_file(folder).name=='account_30d.csv' else 90
        lines.append(f"| {label} | {days} days | {fmt(views)} | {through} | {fmt(followers)} | {fmt(diff(followers,prior_count),True)} | {len(rows)} | {dt or '—'} |")
        overlap=[r for r in rows if r['change'] is not None]
        new=[r for r in rows if r['first_seen']]
        details.extend(['',f'## {label}'])
        recent=daily(folder)
        if recent:
            details.extend(['',recent])
        details.extend(['',f"{len(overlap)} comparable posts · {len(new)} first seen · "
            f"{len(old.keys()-all_posts[site].keys())} previous posts outside this capture."])
        if state.get('notes'):
            details.extend(['',safe(state['notes'])])
        for heading,group in [('Largest gains',[r for r in overlap if r['change']>0][:5]),('First seen',new[:10])]:
            if not group:
                continue
            details.extend(['',f'### {heading}','','| Post | Published | Snapshot views | Change | Owner metrics |',
                            '|---|---|---:|---:|---|'])
            for r in group:
                details.append(f"| [{safe(r['title'][:76]) or 'untitled'}]({r['url']}) | {r['date']} | {fmt(r['views'])} | "
                               f"{fmt(r['change'],True)} | {indicator(r,site)} |")
        details.extend(['',learning(rows,site,end)])
    matched=matches(all_posts,end.isoformat())
    if matched:
        table(out/'matched_posts.csv',matched)
        lines.extend(['',f"**{len(matched)} likely cross-posts** through {end}. Same day, unique caption before hashtags, "
                      "YouTube and TikTok durations within one second. Edits may differ."])
        lines.extend(cross_platform(matched))
    lines+=details+['','## Next shoot','',
        'Watch the first three seconds of each highlighted post and note when the audience learns what is at stake. '
        'Test one change on two comparable sketches. Check the same post ages before deciding which version to repeat.',
        '', 'YouTube shows period metrics beside live counts. TikTok completion comes from Studio panels. '
        'Instagram share rates use shares per 1,000 snapshot plays. A dash means unavailable.']
    report='\n'.join(lines)+'\n'
    write(out/'REPORT.md',report)
    return report
