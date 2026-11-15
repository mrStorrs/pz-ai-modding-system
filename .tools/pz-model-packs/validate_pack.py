"""Check catalogue accounting, source bytes and native loader behavior."""
from pathlib import Path
import hashlib,json,subprocess,tempfile

def validate(root):
    coverage=json.loads((root/'coverage.json').read_text())
    states=[set(coverage[key]) for key in ('sprites','already_supported','unresolved')]
    if set.union(*states)!=set(coverage['requested_candidates']):raise ValueError('Incomplete catalogue accounting')
    if any(states[i]&states[j] for i in range(3) for j in range(i)):raise ValueError('Duplicate catalogue state')
    for group in ('source_packs','source_tiledefs','source_geometry'):
        for entry in coverage[group]:
            if hashlib.sha256(Path(entry['path']).read_bytes()).hexdigest()!=entry['sha256']:raise ValueError('Source drift: '+entry['path'])
    game=Path('/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid')
    mods=Path('/home/cjstorrs/games/Project Zomboid Linux 42.20.0/user-data/Zomboid/mods')
    with tempfile.TemporaryDirectory(prefix='viewpoint-model-audit-') as temp:
        subprocess.run(['javac','--release','17','-d',temp,str(root/'tests/ModelPackAudit.java')],check=True)
        cp=f'{temp}:{mods}/Viewpoint/42/media/java/client/Viewpoint.jar:{game}/projectzomboid.jar'
        subprocess.run([str(game/'jre64/bin/java'),'-Xmx1024m','-Djava.awt.headless=true','-cp',cp,'ModelPackAudit',str(root/'42.22/media/models'),str(len(coverage['sprites']))],check=True)
    for path in (root/'42.22/media/lua/client').glob('*.lua'):
        subprocess.run(['lua5.1','-e','assert(loadfile('+json.dumps(str(path))+'))'],check=True)
    print('Catalogue/source hashes/Lua syntax passed; unresolved:',len(states[2]))

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('root',type=Path);args=parser.parse_args();validate(args.root.resolve())
