from pathlib import Path
import json,re,struct,collections,hashlib,os
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
user=Path('/home/cjstorrs/games/Project Zomboid Linux 42.20.0/user-data/Zomboid');live=user/'mods';out=Path('.runtime/model-map-audit');out.mkdir(parents=True,exist_ok=True)
ids=re.findall(r'^\s*mod\s*=\s*\\?([^,\r\n]+),',(live/'default.txt').read_text(),re.M)
active={};errors=[]
def version(s):return tuple(map(int,s.split('.')))+(0,)*(3-len(s.split('.')))
for folder in live.iterdir():
 if not folder.is_dir() or folder.name.startswith(('_disabled','.')):continue
 versions=sorted([p for p in folder.iterdir() if p.is_dir() and re.fullmatch(r'42(?:\.\d+)*',p.name) and version(p.name)<=(42,22,2)],key=lambda p:version(p.name))
 roots=([folder/'common'] if (folder/'common').is_dir() else [])+versions[-1:]
 descriptors=[r/'mod.info' for r in reversed(roots)]+[folder/'mod.info']
 meta=None
 for desc in descriptors:
  if not desc.exists():continue
  text=desc.read_text(errors='replace');match=re.search(r'^id=(.+)',text,re.M)
  if match and match[1].strip() in ids:meta=(match[1].strip(),text);break
 if not meta:continue
 modid,text=meta
 if not roots:roots=[folder]
 entries={}
 for root in roots:
  if (root/'mod.info').exists():
   for line in (root/'mod.info').read_text(errors='replace').splitlines():
    if '=' in line:
     k,v=line.split('=',1);entries.setdefault(k,[]).append(v.strip())
 active[modid]={'id':modid,'folder':str(folder),'roots':[str(r) for r in roots],'meta':entries}
selected=set()
for line in (user/'viewpoint-live.properties').read_text().splitlines():
 if line.startswith('addons.active='):selected=set(line.split('=',1)[1].split(','))
bindings=set();groups=set();manifests=[]
for mod in active.values():
 if 'legacy.'+mod['id'] not in selected and mod['id'] not in selected:continue
 for root in map(Path,mod['roots']):
  media=root/'media'
  if not media.exists():continue
  for p in media.rglob('*.properties'):
   text=p.read_text(errors='replace')
   if 'model.' not in text:continue
   bs=re.findall(r'^bind\.([^=]+)=',text,re.M);gs=re.findall(r'^group\.([^=]+)=',text,re.M)
   if bs or gs:bindings.update(bs);groups.update(gs);manifests.append(str(p))
# The installed CJS pack is also reported separately if selection needs review.
def read_tiledefs(path):
 data=path.read_bytes()
 if data[:4]!=b'tdef':raise ValueError('not a tdef file')
 pos=8
 def integer():
  nonlocal pos
  v=struct.unpack_from('<i',data,pos)[0];pos+=4;return v
 def line():
  nonlocal pos
  end=data.index(b'\n',pos);raw=data[pos:end];pos=end+1
  try:return raw.decode('utf-8').strip()
  except UnicodeDecodeError:return raw.decode('cp1252').strip()
 result={}
 for _ in range(integer()):
  name,image=line(),line();w,h,num,count=integer(),integer(),integer(),integer()
  for i in range(count):
   props={}
   for _ in range(integer()):
    k,v=line(),line();props[k]=v
   result[f'{name}_{i}']=props
 if pos!=len(data):raise ValueError('trailing data')
 return result

tiledefs=read_tiledefs

custom={};owners=collections.defaultdict(list);tilefiles=[]
for modid in ids:
 if modid not in active:continue
 mod=active[modid]
 registered={v.split()[0] for v in mod['meta'].get('tiledef',[])}
 for root in map(Path,mod['roots']):
  for stem in sorted(registered):
   p=root/'media'/(stem+'.tiles')
   if not p.exists():continue
   try:tiles=tiledefs(p)
   except Exception as e:errors.append({'path':str(p),'error':str(e)});continue
   movable={n:props for n,props in tiles.items() if 'IsMoveAble' in props}
   tilefiles.append({'mod':modid,'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'movables':len(movable)})
   for name,props in movable.items():custom[name]={'owner':modid,'properties':props,'tiledef':str(p)};owners[modid].append(name)
maps=[]
for modid in ids:
 if modid not in active or 'CjsTweaks' in modid:continue
 mod=active[modid];headers=[];names=set();tokens=set()
 for root in map(Path,mod['roots']):
  media=root/'media/maps'
  if media.exists():headers.extend(media.rglob('*.lotheader'))
 for header in headers:
  tokens.add(header.parent.name)
  data=header.read_bytes()
  if data[:4]==b'LOTH':
   count=struct.unpack_from('<i',data,8)[0];pos=12
   for _ in range(count):
    end=data.index(b'\n',pos);names.add(data[pos:end].decode().strip());pos=end+1
  else:errors.append({'path':str(header),'error':'unsupported lotheader header'})
 if not headers:continue
 used=sorted(names&set(custom));missing=[];covered=[]
 for name in used:
  p=custom[name]['properties'];sheet=name.rsplit('_',1)[0];label=(p.get('GroupName','')+' '+p.get('CustomName','')).strip();gridded=p.get('SpriteGridPos','None')!='None'
  if name in bindings or (not gridded and sheet+'/'+label in groups):covered.append(name)
  else:missing.append(name)
 maps.append({'id':modid,'folder':mod['folder'],'roots':mod['roots'],'tokens':sorted(tokens),'cells':len(headers),'custom_moveables_used':len(used),'explicitly_covered':len(covered),'missing':missing,'owners':dict(collections.Counter(custom[n]['owner'] for n in used))})
result={'active_ids':ids,'active_mods':active,'selected_addons':sorted(selected),'manifests':manifests,'direct_bindings':len(bindings),'maps':maps,'custom_moveables':custom,'tilefiles':tilefiles,'errors':errors}
(out/'audit.json').write_text(json.dumps(result,indent=2))
for m in maps:print(m['id'],':',m['custom_moveables_used'],'custom moveable variants;',len(m['missing']),'missing;',m['owners'])
print('Custom sources:',[(t['mod'],t['movables']) for t in tilefiles]);print('Errors',len(errors),errors[:8]);print('Selected addons',selected)
