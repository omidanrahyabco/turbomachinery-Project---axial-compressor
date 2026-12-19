from proto633 import *
parts=[];meta=[];prev=None
for n,r in enumerate(data):
    sh=one(read('Blades/'+r['row']));N=int(r['count'])
    lo,hi=box(sh)
    parts.append(comp([move(sh,2*pi*i/N) for i in range(N)]))
    if n:
        gap=centers[n]-centers[n-1]-(float(data[n-1]['axial_chord_mm'])+float(r['axial_chord_mm']))/2
        target=float(gaps[n-1]['trial_mid_gap_mm'])
        assert abs(gap-target)<1.e-8 and lo>prev
        meta.append([gaps[n-1]['pair'],target,gap,lo-prev,centers[n],min(1.5,.008*min(t[n]-h[n],t[n+1]-h[n+1]))])
    prev=hi
with open(out/'SpacingCheck.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('pair target_mm mid_gap_mm STEP_envelope_mm downstream_center_mm downstream_free_end_gap_mm'.split());w.writerows(meta)
print('gaps',len(meta),min(i[3] for i in meta),flush=True)
write('Assembly633',comp([read('Hub'),*parts,read('Casing')]),False)
print(len(list(solids(read('Assembly633')))),flush=True)
