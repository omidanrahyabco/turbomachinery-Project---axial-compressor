from math import log,exp,sqrt,hypot,pi,atan2,degrees
from pathlib import Path
import csv,json
out=Path(__file__).resolve().parent
T=288.15
P=101325.
omega=3000*pi/30
x=.60*1705/P
mix=[(.78084*(1-x),28.0134,[3.53100528,-1.23660987e-4,-5.02999437e-7,2.43530612e-9,-1.40881235e-12]),
(.20946*(1-x),31.9988,[3.78245636,-2.99673416e-3,9.84730201e-6,-9.68129509e-9,3.24372837e-12]),
(.00970*(1-x),39.948,[2.5,0,0,0,0]),
(x,18.01528,[4.19864056,-2.0364341e-3,6.52040211e-6,-5.48797062e-9,1.77197817e-12])]
R=8314.462618/sum(y*mw for y,mw,a in mix)
a=[R*sum(y*c[k] for y,mw,c in mix) for k in range(5)]
def cp(t):return sum(c*t**k for k,c in enumerate(a))
def h(t):return sum(c*(t**(k+1)-T**(k+1))/(k+1) for k,c in enumerate(a))
def s(t):return a[0]*log(t/T)+sum(a[k]*(t**k-T**k)/k for k in range(1,5))

from math import tan,radians
def inv(f,y):
    lo,hi=200,1000
    for _ in range(60):
        t=(lo+hi)/2
        if f(t)>y:hi=t
        else:lo=t
    return (lo+hi)/2
rows=list(csv.DictReader(open(out/'blade_rows.csv',encoding='utf-8-sig')))
zones=list(csv.DictReader(open(out/'CAD/zones.csv')))
u=omega*1.08092795
v=196.43754024
ma=744.52837393
pt=P;t0=T;table=[]
for j in range(0,30,2):
    b=rows[j];d=rows[j+1]
    c1=u+v*tan(radians(float(b['metal_in_deg'])))
    c2=u+v*tan(radians(float(b['metal_out_deg'])-3))
    c3=v*tan(radians(float(d['metal_out_deg'])+3))
    pt3=pt*float(b['stage_PR'])
    t3=inv(s,R*log(pt3/P)/.86)
    pt2=pt3*exp(.5*((s(t3)-s(t0))/R-log(pt3/pt)))
    for k,ct,ce,tin,tout,pin,pout in [(j,c1,c2,t0,t3,pt,pt2),(j+1,c2,c3,t3,t3,pt2,pt3)]:
        tex=inv(h,h(tout)-.5*(v*v+ce*ce))
        pex=pout*exp((s(tex)-s(tout))/R)
        table.append(dict(row=rows[k]['row'],frame_rpm=3000 if k==j else 0,sector_deg=zones[k]['pitch_deg'],target_kg_s_sector=ma/int(rows[k]['count']),Pt_in_Pa_abs=pin,Tt_in_K=tin,Cx_in_m_s=v,Ctheta_in_m_s=ct,alpha_abs_deg=degrees(atan2(ct,v)),p_out_Pa_abs=pex,T_out_K=tex,Pt_out_Pa_abs=pout,Tt_out_K=tout))
    pt=pt3;t0=t3
print(table[0],table[-1])
with open(out/'CAD/BC_reference.csv','w',newline='') as fp:
    w=csv.DictWriter(fp,list(table[0]));w.writeheader();w.writerows(table)
