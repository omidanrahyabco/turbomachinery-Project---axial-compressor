import csv,json,math
from pathlib import Path
from PIL import Image

def section(mesh):
    # Intersect each CAD triangle with the mean-radius cylinder.
    vertices=mesh['v']
    points=[vertices[i:i+3] for i in range(0,len(vertices),3)]
    radius=1080.9
    delta=[math.hypot(y,z)-radius for x,y,z in points]
    segments=[]
    faces=mesh['f']
    for i in range(0,len(faces),3):
        triangle=faces[i:i+3]
        cuts=[]
        for a,b in zip(triangle,triangle[1:]+triangle[:1]):
            if (delta[a]<0)==(delta[b]<0): continue
            t=delta[a]/(delta[a]-delta[b])
            x,y,z=[u+t*(v-u) for u,v in zip(points[a],points[b])]
            cuts.append([x,radius*math.atan2(z,y)])
        if len(cuts)==2:segments.append(cuts)
    return segments

meshes=json.loads(Path('blades.json').read_text())
data={p.stem:list(csv.DictReader(p.open(encoding='utf-8-sig'))) for p in Path('data').glob('*.csv')}
data['sections']=[section(m) for m in meshes[:2]]
Path('model.json').write_text(json.dumps(data))
for p in Path('frames').glob('*.rgba'):
    size=(1500,1000) if p.stem.startswith('flow') else (2400,1600)
    im=Image.frombytes('RGBA',size,p.read_bytes())
    bg=Image.new('RGB',im.size,'#081421')
    bg.paste(im,mask=im.getchannel('A'))
    bg.resize((1500,1000),Image.Resampling.LANCZOS).save(p.with_suffix('.jpg'),quality=96,subsampling=0)
