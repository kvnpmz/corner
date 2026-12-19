"""Render and compare only in independent copies."""
import json
from pathlib import Path
import tempfile
from ..contract import Result
from ..contracts import insist, between, read, sha
from ..errors import RefusedError

NAME='reference'
HELP='render and compare the accepted shots privately'
EXAMPLES=[('corner reference render','render two independent copies of Part 18'),
          ('corner reference compare --run PATH','inspect a pair of renders'),
          ('corner reference accept --style N','require a separate named owner decision')]


def add_arguments(parser):
    parser.add_argument('action',choices=('render','compare','accept'))
    parser.add_argument('--run')
    parser.add_argument('--style')
    return parser


def run(args,ctx):
    from .. import reference
    root=ctx.project_root
    between(root)
    if args.action=='accept':
        raise RefusedError('No explicit owner acceptance bound to this comparison and style. Keep the current version.')
    if args.action=='render':
        import lock_in
        from lockin.lab import cli,adapt
        insist(root==lock_in.ROOT/'corner','use a dedicated workspace checkout for reference rendering')
        lock_in.quiet()
        insist(reference.seed(root)==json.loads(read(root/'reference/manifest.json')),'reference source changed')
        folder=Path(tempfile.mkdtemp(dir='/tmp',prefix='corner-reference-'))
        results=[]
        revision=lock_in.git('rev-parse','HEAD')
        for i in (1,2):
            instance=folder/str(i)
            instance.mkdir()
            repo,env=lock_in.private(instance,True,{},revision)
            cli(repo,env,'fork 19 --from 18')
            slot=repo/'corner/episodes/part19'
            adapt(repo,env,slot)
            for mode in ('workprint','candidate'):
                while True:
                    check=cli(repo,env,f'build 19 {mode} --wait 270')
                    if ' running ' not in check['summary'][0]:
                        break
            results.append(dict(sha=lock_in.digest(slot/'candidate.mp4'),inputs=lock_in.digest(slot/'direction.json')))
        report=dict(revision=revision,results=results)
        (folder/'pair.json').write_text(json.dumps(report,sort_keys=True))
        return Result(NAME,summary=[f'corner reference compare --run {folder}'],data=report)
    insist(args.run,'supply --run PATH')
    folder=Path(args.run)
    insist(folder.resolve()==folder and folder.parent==Path('/tmp') and
           folder.name.startswith('corner-reference-') and folder.stat().st_mode&0o077==0,'invalid render directory')
    pair=json.loads(read(folder/'pair.json'))
    paths=[]
    for i in (1,2):
        slot=folder/str(i)/'repo/corner/episodes/part19'
        movie=slot/'candidate.mp4'
        row=pair['results'][i-1]
        insist(sha(read(movie))==row['sha'] and sha(read(slot/'direction.json'))==row['inputs'],'changed pair')
        paths.append(movie)
    output=Path(tempfile.mkdtemp(dir=folder,prefix='comparison-'))
    metrics=reference.compare(root,*paths,output)
    return Result(NAME,summary=['Review the largest changes in '+str(output/'comparison.png'),
                  'No release or style decision has been made.'],data=metrics)
