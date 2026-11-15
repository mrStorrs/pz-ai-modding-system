"""Create an unlinked model project from audited native source geometry."""
from pathlib import Path
import argparse,collections,hashlib,json,math,re,shutil,subprocess,tempfile
from validate_pack import validate
from model_geometry import Atlas,Mesh
from source_assets import texturepack
from PIL import Image
from furniture_templates import make as furniture_template
from furniture_templates import sampled_material
from authored_models import make as authored_model
from inspected_furniture import make as inspected_furniture
from plants import make as plant_model
from extra_furniture import make as extra_furniture
from figures import make as figure_model

WORKSPACE=Path(__file__).resolve().parents[2]
AUDIT=WORKSPACE/'.runtime/model-map-audit'

def mesh_from_native(data,name,values,image=None,solid_images=None,fill_backs=False):
    _,_,width,height,ox,oy,ow,oh=values
    scale=1 if (ow,oh)==(64,128) else 2
    mesh=Mesh();discarded=0
    # A volumetric prop needs solid backs where single-view art has no pixels.
    first=data[:3];normal=(0,0,0)
    for start in range(0,len(data),24):
        a=[data[start+8+j]-data[start+j] for j in range(3)];b=[data[start+16+j]-data[start+j] for j in range(3)]
        normal=(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]);length=math.sqrt(sum(n*n for n in normal))
        if length>1e-9:
            first=data[start:start+3];normal=tuple(n/length for n in normal);break
    volumetric=any(abs(sum((data[i+j]-first[j])*normal[j] for j in range(3)))>1e-4 for i in range(0,len(data),8))
    front_texture=name
    if fill_backs and volumetric and image is not None:
        body=sampled_material(image,solid_images,.8);opaque=solid_images[body].resize(image.size);opaque.alpha_composite(image)
        front_texture=name+'_opaque';solid_images[front_texture]=opaque

    for start in range(0,len(data),24):
        raw=[data[i:i+8] for i in (start,start+8,start+16)]
        points=[(p[0],p[2],p[1]) for p in raw]
        uv=[(max(0,min(1,(p[3]*scale-ox)/width)),max(0,min(1,(p[4]*scale-oy)/height))) for p in raw]
        u=[points[1][i]-points[0][i] for i in range(3)];v=[points[2][i]-points[0][i] for i in range(3)]
        cross=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
        if sum(n*n for n in cross)<=1e-18:
            discarded+=1;continue
        normal=(raw[0][5],raw[0][7],raw[0][6])
        if sum(a*b for a,b in zip(cross,normal))<0:
            points.reverse();uv.reverse()
        material=front_texture
        if fill_backs and volumetric and image is not None and sum(raw[0][i+5]*direction for i,direction in enumerate((1,.8164966,1)))<0:
            material=sampled_material(image,solid_images,.8)
            uv=[(.1,.1),(.9,.1),(.5,.9)]
        mesh.face(points,material,uv)
        if not volumetric:mesh.face(points[::-1],material,uv[::-1])
    return mesh,discarded

def family(name,props):
    return name.rsplit('_',1)[0],props.get('GroupName',''),props.get('CustomName','')

def build(owner,update=False):
    report=json.loads((AUDIT/'audit.json').read_text())
    for entry in report['tilefiles']:
        if entry['mod']==owner and hashlib.sha256(Path(entry['path']).read_bytes()).hexdigest()!=entry['sha256']:
            raise ValueError('Source tile definitions changed; rerun source audit: '+entry['path'])
    display,modid=json.loads((Path(__file__).parent/'owners.json').read_text())[owner]
    root=WORKSPACE/modid
    if root.exists():
        if not update:raise ValueError('Refusing to overwrite existing project: '+str(root))
        live=Path('/home/cjstorrs/games/Project Zomboid Linux 42.20.0/user-data/Zomboid/mods')/modid
        if live.exists() or live.is_symlink():raise ValueError('Update only an unlinked source project or isolated worktree')
        prior=json.loads((root/'coverage.json').read_text())
        if prior['source_owner']!=owner or any('native_source' not in entry for entry in prior['sprites'].values()):raise ValueError('Preserve hand-authored source models')
    root.mkdir(exist_ok=True)
    if not (root/'.git').exists():subprocess.run(['git','init','-q','-b','main'],cwd=root,check=True)
    census=json.loads((AUDIT/'geometry/census.json').read_text())
    needed={name for name,value in census.items() if value['owner']==owner}
    if update:needed.update(prior['requested_candidates'])
    wanted_families={family(name,report['custom_moveables'][name]['properties']) for name in needed}
    # Include source rotation/grid partners within the same named tileset family.
    needed|={name for name,value in report['custom_moveables'].items() if value['owner']==owner
             and family(name,value['properties']) in wanted_families and any(family(name,value['properties'])[1:])}
    geometry={};aliases={}
    for entry in json.loads((AUDIT/'geometry/index.json').read_text()):
        if entry['ok'] and 'source_sha256' in entry and hashlib.sha256(Path(entry['source']).read_bytes()).hexdigest()!=entry['source_sha256']:
            raise ValueError('Native geometry changed; rerun export: '+entry['source'])
        if entry['ok']:geometry.setdefault(entry['owner'],{}).update(json.loads(Path(entry['output']).read_text())['meshes'])
    roots={key:value['roots'] for key,value in report['active_mods'].items()}
    roots['game']=['/home/cjstorrs/games/Project Zomboid Linux 42.20.0/game/projectzomboid']
    for key,paths in roots.items():
        for path in paths:
            p=Path(path)/'media/tileDepthTextureAssignments.txt'
            if p.exists():aliases.setdefault(key,{}).update(re.findall(r'^\s*([\w.-]+)\s*=\s*([\w.-]+)\s*,',p.read_text(errors='replace'),re.M))
    def resolve(key,name,seen=None):
        seen=set() if seen is None else set(seen)
        if (key,name) in seen:return None
        seen.add((key,name))
        if name in geometry.get(key,{}):return key,name
        target=aliases.get(key,{}).get(name)
        if target:
            result=resolve(key,target,seen) or resolve('game',target,seen)
            if result:return result
        if key!='game' and name in geometry.get('game',{}):return 'game',name
        return None
    matches=json.loads((AUDIT/'geometry/silhouette-matches.json').read_text()) if (AUDIT/'geometry/silhouette-matches.json').exists() else {}
    resolved={name:resolve(owner,name) for name in needed}
    for name,source in resolved.items():
        if source is None and name in matches and matches[name]['owner']==owner:
            resolved[name]=tuple(matches[name]['source'])
    unresolved={n:'No authored geometry or resolved depth alias' for n,v in resolved.items() if v is None}
    art={};sources=[]
    for path in roots[owner]:
        media=Path(path)/'media'
        for stem in dict.fromkeys(report['active_mods'][owner]['meta'].get('pack',[])):
            pack=media/'texturepacks'/(stem+'.pack')
            if pack.exists():
                entries=texturepack(pack,needed)
                art.update({n:entries[n] for n in needed if n in entries})
                sources.append({'path':str(pack),'sha256':hashlib.sha256(pack.read_bytes()).hexdigest()})
    grid_groups=collections.defaultdict(list)
    for n in needed:
        p=report['custom_moveables'][n]['properties']
        if 'SpriteGridPos' in p:grid_groups[(*family(n,p),p.get('Facing'))].append(tuple(map(int,p['SpriteGridPos'].split(','))))
    def with_grid(name,props):
        grid=grid_groups.get((*family(name,props),props.get('Facing')),[(0,0)])
        return dict(props,_GridBounds=(min(x for x,y in grid),max(x for x,y in grid),min(y for x,y in grid),max(y for x,y in grid)))
    meshes={};conversion={};records={};solid_images={};supported={}
    for name,source in sorted(resolved.items()):
        props=report['custom_moveables'][name]['properties']
        if 'solidfloor' in props:
            supported[name]='Viewpoint native floor rendering';unresolved.pop(name,None);continue
        if name not in art:unresolved[name]='Missing packed source artwork';continue
        if art[name][1].getbbox() is None:unresolved[name]='Fully transparent source artwork';continue
        authored=authored_model(owner,name,with_grid(name,props),art[name][0],art[name][1],solid_images)
        if authored is None:authored=figure_model(owner,name,props,art[name][0],art[name][1],solid_images)
        if authored is None:authored=extra_furniture(owner,name,props,art[name][0],art[name][1],solid_images)
        if authored is None:authored=plant_model(name,props,art[name][0],art[name][1],solid_images)
        if authored is None and props.get('CustomName','').lower() in ('bath','bathtub'):
            authored=inspected_furniture(owner,name,with_grid(name,props),art[name][0],art[name][1],solid_images)
        if authored is not None:
            mesh,kind=authored;meshes[name]=mesh
            records[name]={'properties':props,'triangles':mesh.triangles(),'native_source':None,'authored_shape':kind}
            unresolved.pop(name,None);continue
        if source is None:
            replacement=inspected_furniture(owner,name,with_grid(name,props),art[name][0],art[name][1],solid_images)
            if replacement:
                mesh,kind=replacement;meshes[name]=mesh
                records[name]={'properties':props,'triangles':mesh.triangles(),'native_source':None,'authored_shape':kind}
                unresolved.pop(name,None)
            continue
        closed=any(word in props.get('CustomName','').lower() for word in ('counter','cabinet','locker','fridge','refriger','vending','drawer','crate','box','barrel','drum','safe','bin','dumpster','container','oven','stove','washing','dryer','microwave','dishwasher','photocopier','desk','table','chair','couch','sofa','bed','shelves')) or props.get('GroupName') in ('Body Bag','Containment Bag','Wrapped Corpse')
        mesh,discarded=mesh_from_native(geometry[source[0]][source[1]],name,art[name][0],art[name][1],solid_images,closed)
        if not mesh.faces:unresolved[name]='Native geometry contains no non-degenerate faces';continue
        data=geometry[source[0]][source[1]]
        replacement=furniture_template(data,name,art[name][0],art[name][1],with_grid(name,props),solid_images) if len(data)//24<=36 else None
        if replacement is not None:mesh,template_kind=replacement
        else:template_kind=None
        meshes[name]=mesh;conversion[name]={'namespace':source[0],'geometry_name':source[1],'discarded_degenerate_triangles':discarded}
        if name in matches:conversion[name]['shape_match_evidence']=matches[name]['evidence']
        records[name]={'properties':props,'triangles':mesh.triangles(),'native_source':conversion[name],'solid_furniture_template':template_kind}
    builds=AUDIT/'builds';builds.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=modid+'-',dir=builds) as temp:
        staged=Path(temp)
        assets=staged/'42.22/media/models';assets.mkdir(parents=True,exist_ok=True)
        (staged/'common').mkdir(exist_ok=True);(staged/'common/.gitkeep').touch()
        manifest=['id='+modid,'name=CJS '+display+' 3D Models','format=1']
        items=list(meshes.items());atlas_bytes=0;start=0;page=0
        while start<len(items):
            count=min(96,len(items)-start)
            while True:
                group=items[start:start+count];materials={key for n,m in group for ps,key,uv in m.faces}
                textures={n:art[n][1] for n,m in group if n in materials};textures.update({key:solid_images[key] for key in materials if key in solid_images})
                options=[]
                for width in (256,512,1024):
                    try:options.append(Atlas(textures,width))
                    except ValueError as error:
                        if not str(error).startswith('art exceeds the shared atlas'):raise
                if options:break
                if count==1:raise ValueError('One model exceeds the shared atlas budget: '+group[0][0])
                count=max(1,count//2)
            atlas=min(options,key=lambda a:(a.image.width*a.image.height,max(a.image.size)));atlas.image.save(assets/f'page-{page}.png')
            atlas_bytes+=sum(max(1,atlas.image.width>>level)*max(1,atlas.image.height>>level)*4 for level in range(4))
            (assets/f'page-{page}.mtl').write_text(f'newmtl atlas\nKd 1 1 1\nmap_Kd page-{page}.png\n')
            for name,mesh in group:
                path=assets/(name+'.obj');mesh.write(path,atlas);path.write_text(path.read_text().replace('mtllib placeables.mtl',f'mtllib page-{page}.mtl'))
                manifest.extend([f'model.{name}={name}.obj',f'bind.{name}={name},0,0,0,0,1'])
            start+=count;page+=1
        (assets/'package.properties').write_text('\n'.join(manifest)+'\n')
        definitions=[{'path':e['path'],'sha256':e['sha256']} for e in report['tilefiles'] if e['mod']==owner]
        source_geometry=[{'path':e['source'],'sha256':hashlib.sha256(Path(e['source']).read_bytes()).hexdigest()} for e in json.loads((AUDIT/'geometry/index.json').read_text()) if e['owner']==owner]
        budget={'models':len(meshes),'total_triangles':sum(m.triangles() for m in meshes.values()),'max_triangles':max((m.triangles() for m in meshes.values()),default=0),'atlas_pages':page,'atlas_unpadded_rgba_bytes_4mips':atlas_bytes}
        metadata={'source_owner':owner,'source_packs':sources,'source_tiledefs':definitions,'source_geometry':source_geometry,'budget':budget,'sprites':records,'already_supported':supported,'unresolved':unresolved,'requested_candidates':sorted(needed)}
        (staged/'coverage.json').write_text(json.dumps(metadata,indent=2)+'\n')
        (staged/'42.22/mod.info').write_text(f'name=CJS {display} 3D Models\nid={modid}\ndescription=Viewpoint models using authored {display} furniture geometry.\nposter=poster.png\nauthor=CJ Storrs\nmodversion=0.1.0\nversionMin=42.22.0\nrequire=\\{owner},\\Viewpoint\n')
        if meshes:art[next(iter(meshes))][1].save(staged/'42.22/poster.png')
        lua=staged/'42.22/media/lua/client';lua.mkdir(parents=True,exist_ok=True)
        (lua/(modid+'.lua')).write_text(f'Events.OnGameStart.Add(function()\n    if not Viewpoint.ModelPacks.register("{modid}", "media/models/package.properties") then\n        error("[{modid}] Model registration failed")\n    end\nend)\n')
        (staged/'.gitignore').write_text('__pycache__/\n*.pyc\n')
        (staged/'README.md').write_text(f'# CJS {display} 3D Models\n\nUnlinked work-in-progress model pack. Uses original authored geometry exported\nwith the installed game parser and Viewpoint MeshBuilder, preserving each\nsource sprite and its geometry/depth alias. Volumetric rear faces use sampled\nsolid colors where single-view source art would otherwise leave holes. Original artwork and geometry remain\nthe work of their source creators.\n\nCurrent models: {len(meshes)}. Unresolved variants: {len(unresolved)}. See coverage.json.\nDo not describe this pack as complete or install until unresolved items are\nmodeled/reviewed and all native loaders and previews pass. No map or save data\nis modified.\n')
        families=collections.defaultdict(list)
        for name,entry in records.items():
            p=entry['properties'];families[(p.get('GroupName','')+' '+p.get('CustomName','')).strip()].append(name)
        spawn=['# Inventory spawn reference','','Use the furniture placement tool after spawning. Assemble matching grid sections for multi-square objects.','','```lua','local i = instanceItem("Moveables.Moveable"); assert(i:ReadFromWorldSprite("'+next(iter(records))+'")); getPlayer():getInventory():AddItem(i)','```','','| Family | Sprite variants |','|---|---|'] if records else ['# No modeled inventory sprites yet']
        for label,names in sorted(families.items()):spawn.append('| '+label.replace('|','/')+' | '+', '.join('`'+n+'`' for n in names)+' |')
        (staged/'SPAWN.md').write_text('\n'.join(spawn)+'\n')
        (staged/'tests').mkdir()
        for filename in ('ModelPackAudit.java','validate_pack.py'):
            shutil.copyfile(Path(__file__).parent/filename,staged/'tests'/filename)
        validate(staged)
        if (root/'42.22').exists():(root/'42.22').replace(staged/'previous-version')
        (staged/'42.22').replace(root/'42.22')
        for filename in ('coverage.json','.gitignore','README.md','SPAWN.md'):(staged/filename).replace(root/filename)
        for folder in ('common','tests'):shutil.copytree(staged/folder,root/folder,dirs_exist_ok=True)
    print(modid,len(meshes),'models,',len(unresolved),'unresolved; source triangles',sum(m.triangles() for m in meshes.values()))
    return root

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--owner',required=True);parser.add_argument('--update-unlinked',action='store_true');args=parser.parse_args();build(args.owner,args.update_unlinked)
