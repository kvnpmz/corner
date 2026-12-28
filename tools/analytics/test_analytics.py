import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timedelta
from pathlib import Path
from unittest.mock import patch

import cli
import instagram
import report
import tiktok
from common import ROOT,PLATFORMS,TZ,load,table
from firefox import Unavailable


class Analytics(unittest.TestCase):
    def test_range_must_agree_with_panel(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)/'instagram'
            body='Last 30 days\nViews\n1,000\nViews\nFollowers\n3%\nOthers\n97%\nInteractions\n12\nInteractions\nFollowers\n33%\nOthers\n67%'
            info={'total_followers':'42'}
            with self.assertRaises(Unavailable):
                instagram.save_account(folder,info,[0,90*86400,90,body])
            with self.assertRaises(Unavailable):
                instagram.save_account(folder,info,[0,90*86400,30,body])
            instagram.save_account(folder,info,[0,30*86400,30,body])
            self.assertEqual(report.account(folder)[:2],(1000,42))
            self.assertFalse((folder/'account_90d.csv').exists())

    def test_daily_retry_and_cache(self):
        calls=[]
        current=datetime(2027,1,5,11,0,tzinfo=TZ)
        def capture(folder,day):
            site=folder.name
            calls.append(site)
            if site=='instagram' and calls.count(site)==1:
                raise Unavailable('No insights')
            row=dict(url='https://www.'+site+'.com/post/1',date='2027-01-03',caption='unique caption',views=10)
            if site=='youtube':
                table(folder/'profile.csv',[dict(subscribers=8)])
                table(folder/'account.csv',[dict(period='90d',Views=40,end_date='2027-01-04')])
                table(folder/'posts_90d.csv',[dict(row,duration='1:00')])
            elif site=='instagram':
                table(folder/'account_30d.csv',[dict(views=20,total_followers=6,end_utc='2027-01-05T17:00:00Z')])
                table(folder/'reels_90d.csv',[dict(row,shares=0)])
            else:
                table(folder/'account_90d.csv',[dict(video_views=10,followers_current=2,end='2027-01-04')])
                table(folder/'video_metrics_90d.csv',[dict(row,likes=1,shares=0,saves=0,duration_seconds=60)])
                from zipfile import ZipFile
                with ZipFile(folder/'overview_90d.zip','w') as z:
                    z.writestr('Overview.csv','Date,Video Views\nJanuary 3,2\nJanuary 4,8\n')
        with (tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()),
              patch('cli.now',side_effect=lambda:current),
              patch('cli.youtube.collect',capture),patch('cli.instagram.collect',capture),patch('cli.tiktok.collect',capture)):
            root=Path(d)
            self.assertEqual(cli.collect(root),1)
            first=cli.runs(root)[0].parent
            earlier=(first/'youtube/changes.csv').stat()
            current+=timedelta(minutes=1)
            self.assertEqual(cli.collect(root),0)
            self.assertEqual(calls,['youtube','instagram','tiktok','instagram'])
            retry=cli.runs(root)[0].parent
            self.assertEqual((retry/'youtube').resolve(),first/'youtube')
            self.assertEqual((first/'youtube/changes.csv').stat().st_ino,earlier.st_ino)
            self.assertEqual(json.loads((retry/'status.json').read_text())['instagram']['missing_saves'],1)
            self.assertTrue((retry/'matched_posts.csv').exists())
            self.assertEqual(cli.collect(root),0)
            self.assertEqual(len(calls),4)
            current+=timedelta(minutes=1)
            self.assertEqual(cli.collect(root,True,'tiktok'),0)
            self.assertEqual(calls[4:],['tiktok'])
            current+=timedelta(days=1)
            self.assertEqual(cli.collect(root),0)
            self.assertEqual(calls[5:],['youtube','instagram','tiktok'])
            self.assertEqual(load(cli.runs(root)[0].parent/'youtube/changes.csv')[0]['change'],'0')

    def test_missing_values_are_not_zero(self):
        before={'a':dict(views=3),'b':dict(views=0),'c':dict(views=None)}
        after={'a':dict(views=0),'b':dict(views=8),'c':dict(views=7),'d':dict(views=777)}
        rows=report.changed(before,after)
        self.assertEqual([8,-3,None,None],[r['change'] for r in rows])
        self.assertTrue(rows[2]['first_seen'])
        self.assertFalse(rows[3]['first_seen'])

    def test_dates(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            from zipfile import ZipFile
            from datetime import date
            with ZipFile(folder/'d.zip','w') as z:
                z.writestr('a.csv','Date\nDecember 31\nJanuary 1\n')
            self.assertEqual(len(tiktok.load_days(folder,'d.zip','a.csv',date(2027,1,2),2)),2)
            with self.assertRaises(Unavailable):
                tiktok.load_days(folder,'d.zip','a.csv',date(2027,1,1),2)

    def test_panel(self):
        post=dict(video_id='1234567890123456789',url='sample',caption='a',format='Video',
                  duration_seconds=55,date='2026-01-02')
        block='1/2/2026\n100\n2\n3\n4\n5\nVideo views\n100\nTotal play time\n0h:10m:00s\nAverage watch time\n6s\nWatched full video\n1.7%\nNew followers\n0\n'
        panel,sources=tiktok.parse_panel(post,[block,None,'For You\n99.9%\nSearch\n<0.1%\n'])
        self.assertEqual(panel['new_followers'],'0')
        self.assertEqual(panel['watched_full_video_pct'],'1.7')
        self.assertEqual(sources[-1]['share_display'],'<0.1%')

    @unittest.skipUnless((ROOT/'matched_posts.csv').exists(),'private baseline not installed')
    def test_against_reference(self):
        data={site:report.posts(ROOT/site) for site in PLATFORMS}
        rows=report.matches(data,'2026-12-26')
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'test.csv'
            table(f,rows)
            self.assertEqual(load(f),load(ROOT/'matched_posts.csv'))
        other=data['tiktok'][rows[0]['tiktok_url']]
        other['duration']+=15
        self.assertEqual(len(report.matches(data,'2026-12-26')),len(rows)-1)
        other['duration']-=15
        data['tiktok']['dupe']=other
        self.assertEqual(len(report.matches(data,'2026-12-26')),len(rows)-1)
