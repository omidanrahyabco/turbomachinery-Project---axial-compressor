import re,mmap,collections,pathlib
p=pathlib.Path('outputs/Gap633/Locked633.stp')
with p.open('rb') as f:
 s=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
 data={}
 for a in re.finditer(rb'#(\d+) = (MANIFOLD_SOLID_BREP|CLOSED_SHELL|ADVANCED_FACE|FACE_BOUND|FACE_OUTER_BOUND|EDGE_LOOP|ORIENTED_EDGE|EDGE_CURVE)\(([^;]*?)\);',s):
    i,k,b=a.groups();data[int(i)]=(k,[int(x) for x in re.findall(rb'#(\d+)',b)],b.replace(b' ',b'').endswith(b'.T.'))
 cnt=collections.Counter(a[0] for a in data.values())
 print(cnt)
 assert cnt[b'MANIFOLD_SOLID_BREP']==cnt[b'CLOSED_SHELL']==1
 faces=data[data[15][1][0]][1]
 assert len(set(faces))==cnt[b'ADVANCED_FACE']==17025
 edges=collections.defaultdict(list)
 for face in faces:
    for bound in data[face][1][:-1]:
        loop=data[bound][1][0]
        for oe in data[loop][1]:
            edge=data[oe][1][0];edges[edge].append((face,data[oe][2]==data[bound][2]))
 assert len(edges)==cnt[b'EDGE_CURVE']
 adj=collections.defaultdict(set)
 for e,l in edges.items():
    assert len(l)==2 and l[0][1]!=l[1][1],(e,l)
    a,b=l[0][0],l[1][0];adj[a].add(b);adj[b].add(a)
 stack=[faces[0]];seen=set()
 while stack:
    a=stack.pop()
    if a not in seen:seen.add(a);stack.extend(adj[a]-seen)
 print(len(seen),'connected faces',len(edges),'paired edges')
 assert len(seen)==len(faces)
