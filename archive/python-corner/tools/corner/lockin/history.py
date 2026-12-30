"""Catalog historical evidence without running archived code."""
import csv
import json
import re
from pathlib import Path

LAYOUTS = (['early-shared']*4 + ['nested-wrapper']*2 + ['copied-core']*3
           + ['frozen-runtime']*3 + ['frozen-local']*4 + ['flat-local','directed-unstamped'])


def coupe(root, rows):
    versions = {}
    for n in (17,18):
        prefix = f'archive/corner/part{n}/media/'
        actual = {k[len(prefix):]:v['sha256'] for k,v in rows.items()
                  if k.startswith(prefix) and v['type']=='file'}
        recorded = json.loads((root/prefix/'checks/validation.json').read_text())['files']
        stale = sorted(k for k,v in recorded.items() if actual.get(k)!=v)
        if set(actual) != set(recorded)|{'checks/validation.json'} or len(recorded)!=28:
            raise ValueError(f'Part {n} media list differs')
        if stale != (['README.md','bake.py','run'] if n==17 else []):
            raise ValueError(f'Part {n} unexpected stale inputs {stale}')
        versions[n] = actual
    versions[17].pop('checks/validation.json')
    versions[18].pop('checks/validation.json')
    if versions[17]!=versions[18]:
        raise ValueError('coupe bytes diverge')
    return versions[18]


def catalog(root, rows, tags, git):
    moves = []
    for table in sorted((root/'archive/moves').glob('phase*.tsv')):
        with table.open() as stream:
            for i,r in enumerate(csv.DictReader(stream,delimiter='\t'),2):
                if r.get('action')=='move' and 'corner' in r['old']:
                    moves.append((r['old'],r['new'],table.name,i))
    coupe(root,rows)
    parts = []
    series = (root/'corner/films/series-state.md').read_text()
    for n,layout in enumerate(LAYOUTS,1):
        key = f'part{n}'
        a = 'archive/corner/'+key
        start = 'corner/films/'+key
        flat = layout in {'flat-local','directed-unstamped'}
        code = a if flat else a+'/'+key
        early = 'archive/corner/early'
        dest = f'{a}/out/{key}'
        issues = {}
        def lookup(field, name, reason='not found in the historical inventory'):
            if name in rows and rows[name]['type'] != 'link':
                return dict(path=name,sha256=rows[name]['sha256']) if rows[name]['type']=='file' else dict(path=name)
            issues[field] = reason
            return None
        card = (root/(start+'.md')).read_text()
        row = dict(part=n, layout=layout, archive=a, missing=issues,
                   master=lookup('master',start+'.mp4'),card=lookup('card',start+'.md'),
                   checks=lookup('checks',start+'.checks.json','no tracked delivery record'),
                   script=lookup('script',{1:None,2:early+'/storyboard/STORYBOARD.md',
                      3:code+'/storyboard/STORYBOARD.md',4:code+'/storyboard/STORYBOARD.md'}.get(n,code+'/SCRIPT.md'),
                      'shared blocking and dialogue without standalone screenplay'),
                   mixer=lookup('mixer',early+'/audio/mix.py' if n==1 else
                                a+'/mix.py' if flat else f'{a}/audio/mix_{key}.py'),
                   captions=lookup('captions',a+'/candidate.srt' if flat else dest+'/captions.srt'),
                   wrapper=lookup('wrapper',a+'/build.sh' if flat else f'{a}/build_{key}.sh'),
                   frozen=lookup('frozen',code+('/core' if layout=='copied-core' else '/frozen')),
                   runtime=lookup('runtime',code+'/runtime'),
                   package=lookup('package',f'{dest}/Part-{n}-production.zip','no retained production ZIP'),
                   delivery_index=lookup('delivery_index',dest+'/delivery/INDEX.md'),
                   benchmark=lookup('benchmark','corner/benchmarks/part15.json' if n==15 else start+'.checks.json',
                                    'no comparable release measurements'),
                   release=tags.get(key),source=None, references=[])
        if row['master']['sha256'] not in card:
            raise ValueError(f'{key} master disagrees with card')
        if not row['release']:
            issues['release']='introduction of the current path alone does not prove release'
        elif row['checks']:
            row['source']=json.loads((root/row['checks']['path']).read_bytes())['approval']['commit']
            git('cat-file','-e',row['source']+'^{commit}',root=root)
        if not row['source']:
            issues['source']='no proven source revision'
        row['restore']={'master_verified':True,'inputs_located':bool(row['source'] and row['script']),
                        'rebuild_tested':False,'confidence':'source plus local files' if flat else 'partial history'}
        if n<=4:
            row['workshop']=early
        if n==17:
            row['stale_validation']=['README.md','bake.py','run']
        for origin,text in [('card',card),('series-state',series)]:
            refs = re.findall(r'[\w./-]+/[\w./-]+|build_part\d+\.sh',text)
            for ref in sorted(set(t.rstrip('.,/') for t in refs)):
                if origin=='series-state' and not re.search(rf'{key}(?!\d)',ref):
                    continue
                found = set()
                evidence = []
                if ref.startswith('../archive/corner/'):
                    found.add(ref[3:])
                elif '..' not in Path(ref).parts:
                    found.update((f'corner/{ref}',f'{a}/{ref}',f'{early}/{ref}'))
                    path='films/ps2/corner/'+ref
                    for old,new,t,i in moves:
                        if path==old or path.startswith(old+'/'):
                            path=new+path[len(old):]
                            evidence.append(f'{t}#{i}')
                        if path.startswith('films/ps2/corner/') and old.startswith('corner/'):
                            path=path[len('films/ps2/'):]
                    found.add(path)
                    if ref in (f'out/{key}.mp4',f'films/{key}.mp4') or (
                            origin=='card' and ref.endswith('.mp4') and 'Master' in
                            next((l for l in card.splitlines() if ref in l),'')):
                        found={row['master']['path']}
                found=sorted(k for k in found if k in rows and rows[k]['type']!='link')
                row['references'].append(dict(origin=origin,old=ref,moves=evidence,
                     path=found[0] if len(found)==1 else None,
                     reason=None if len(found)==1 else 'ambiguous' if found else 'missing'))
        parts.append(row)
    return dict(schema=1,parts=parts)


def guide(data):
    lines = ['# The Corner release history','',
             'This map resolves historical paths in the cards and series state. '
             'The [catalog](index.json) lists workspace-relative paths, digests, move records and gaps. '
             'A verified master matches its card. Located inputs still require local data. '
             'No entry certifies a complete rebuild from Git.','',
             '| Part | Layout | Source material | Missing evidence |','|---|---|---|---|']
    for row in data['parts']:
        n=row['part']
        source=f"[archive](../../{row['archive']}/)"
        if row.get('workshop'):
            source+=' and [early workshop](../../archive/corner/early/)'
        missing=', '.join(k.replace('_',' ') for k in row['missing'] if k in
                          ('script','wrapper','delivery_index','package','source')) or 'None listed'
        lines.append(f"| [{n}](../films/part{n}.md) | {row['layout']} | {source} | {missing} |")
    lines.extend(['','Part 1 retains only a card in its own folder. Use the workshop for blocking. '
                  'Part 5 has local code and Part 6 uses shared dependencies. '
                  'Alternate cuts are excluded from master selection.','',
                  'Part 17 has stale validation hashes for README.md, bake.py and run. '
                  'All 28 listed files match the Part 18 copies. Part 18 predates contract stamps.'])
    return '\n'.join(lines)+'\n'
