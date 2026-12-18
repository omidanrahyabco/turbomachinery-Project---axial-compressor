"""Python + numpy. Preliminary 15-stage redesign at mean radius.
SI. NASA7 N2 from Cantera nasa_gas.yaml, O2/H2O gri30.yaml.
Model gas path and losses are scenarios, not OEM data.
"""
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

import numpy as np
from numpy import sqrt,log,exp,pi,sin,cos,tan,arctan,deg2rad as rad,rad2deg as deg
def temp(H):
    t=T+H/1050.
    for _ in range(4):t-=(h(t)-H)/cp(t)
    return t
def write(name,rows):
    with (out/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
rng=np.random.default_rng(701)
N=4096
def sample(lo,hi):return rng.uniform(lo,hi,(N,1))
r=sample(.99,1.15);v=sample(165,210);u=omega*r
j=np.arange(15)[None,:]/14
sw=sample(.29,.39)*u*(1-sample(.4,.8)*j**4)
sw3=np.column_stack([sw[:,1:],np.zeros(N)])
front=sample(.1,.34);back=sample(.15,.55)
shape=1-front*(1-j)**4-back*j**4
# Initial metal angles. Zero incidence and signed 3 deg deviation, except axial final discharge designed for 3 deg deviation.
b1=deg(arctan((sw-u)/v))
b2base=deg(arctan((sw-u+90*shape)/v))+3
a2s=deg(arctan(sw3/v))-3
def aero(offset,eta=.86,dev=3):
    ct=u+v*tan(rad(b2base+offset-dev))
    w=u*(ct-sw)
    H=w.sum(axis=1,keepdims=True)
    return ct,w,H,exp(eta*s(temp(H))/R)
def cycle(H,pr,air,fuel,et=.91,comb=1.):
    # Effective, fully mixed expansion. Reference enthalpy at T, constant gas cp.
    gas=air+fuel
    tin=T+(air*H+comb*fuel*50e6)/(gas*1148)
    tex=tin*(pr*.96/1.02)**(-et*287/1148)
    power=.985*(gas*1148*(tin-tex)-air*H)/1e6
    return gas,power,tex-273.15,180000*fuel/power,tin-273.15
ts=temp(-.5*(v*v+sw[:,:1]**2))
rho=P*exp(s(ts)/R)/(R*ts)
def flow(height):return 2*pi*r*height*rho*v
# Nested solves for angle, then fuel with annulus area adjusted by continuity.
def fit(eta=.86,et=.91,record=False):
    L=np.full((N,1),-4.);B=L+14
    hist=[]
    for step in range(33):
        offset=(L+B)/2
        ct,w,H,pr=aero(offset,eta)
        if record:
            X=np.hstack([offset,L*0+.675,L*0+21])
            gas,mw,*_=cycle(H,pr,flow(.675),21,et)
            hist.append(np.hstack([X,pr,gas,mw]))
        B=np.where(pr>25,offset,B);L=np.where(pr<=25,offset,L)
    L=np.full((N,1),12.);B=L+18
    for step in range(33):
        fuel=(L+B)/2
        height=(765-fuel)/flow(1.)
        air=flow(height)
        gas,mw,te,hr,tit=cycle(H,pr,air,fuel,et)
        X=np.hstack([offset,height,fuel])
        if record:hist.append(np.hstack([X,pr,gas,mw]))
        B=np.where(mw>448,fuel,B);L=np.where(mw<=448,fuel,L)
    err=np.hstack([pr-25,gas-765,mw-448])
    return X,w,ct,pr,air,te,hr,tit,hist,err
X,w,ct,pr,air,te,hr,tit,hist,err=fit(record=True)
H=np.cumsum(w,axis=1);H1=H-w
def height(H,c):
    t=temp(H-(v*v+c*c)/2)
    p=P*exp((s(t)-.14*s(temp(H)))/R)
    return air*R*t/(p*v*2*pi*r)
b=height(H1,sw);bend=height(H,sw3)
def mag(c):return sqrt(v*v+c*c)
W1=mag(sw-u);W2=mag(ct-u);C2=mag(ct);C3=mag(sw3)
dhR=W2/W1;dhS=C3/C2
reaction=(w+(sw**2-ct**2)/2)/(w+(sw**2-sw3**2)/2)
def sound(t):return sqrt(R*t*cp(t)/(cp(t)-R))
tipM=mag(sw-omega*(r+b/2))/sound(temp(H1-mag(sw)**2/2))
def geom(height,AR,sol):
    chord=np.maximum(.048,height/AR)
    count=np.rint(2*pi*r*sol/chord)
    return chord,count,chord*count/(2*pi*r)
cr,nr,sr=geom(b,2.4,1.35);cs,ns,ss=geom((b+bend)/2,2.1,1.45)
dr=1-dhR+(ct-sw)/(2*sr*W1)
ds=1-dhS+(ct-sw3)/(2*ss*C2)
mn=lambda x:x.min(axis=1)
mx=lambda x:x.max(axis=1)
dh=mn(np.minimum(dhR,dhS));df=mx(np.maximum(dr,ds))
valid=(np.abs(err).max(axis=1)<1e-4)&(dh>.72)&(df<.55)&(mx(tipM)<1.25)&(mn(reaction)>.3)&(mx(reaction)<.77)&(mn(w)>0)&(mn(np.diff(-b,axis=1))>0)
# Explicit compromise, no claim of optimizing measured efficiency.
score=df+1.5*np.maximum(0,.76-dh)+.35*np.maximum(0,mx(tipM)-1.12)+.15*mx(w/u**2)+.08*((v[:,0]-185)/25)**2+.08*((r[:,0]-1.06)/.09)**2
print('valid',valid.sum(),'converged',(np.abs(err).max(axis=1)<1e-4).sum(),dh.max(),df.min())
assert valid.any()
idx=np.where(valid)[0];idx=idx[np.argsort(score[idx])]
i=idx[0]
print(i,r[i],v[i],X[i],air[i],pr[i],te[i],hr[i],tit[i],dh[i],df[i],mx(tipM)[i],mn(reaction)[i],mx(reaction)[i])
print('baseline',hist[0][i],hist[-1][i])
def table(name,keys,array):
    write(name,[dict(zip(keys.split(),row)) for row in array])
table('iterations','step offset_deg b1_m fuel_kg_s PR exhaust_kg_s MW',[[n+1,*y[i]] for n,y in enumerate(hist)])
table('candidates','id rm_m Va offset_deg b1_m fuel PR_error flow_error MW_error min_DH max_DF max_tip_proxy pass_screen score',
    [[k,r[k,0],v[k,0],*X[k],*err[k],dh[k],df[k],mx(tipM)[k],int(valid[k]),score[k]] for k in range(N)])
sens=[]
for e,et in [(.84,.91),(.86,.91),(.88,.91),(.90,.91),(.86,.90),(.86,.92)]:
    xx,ww,cc,pp,aa,tt,hh,ti,_,ee=fit(e,et)
    sens.append([e,et,*xx[i],pp[i,0],tt[i,0],hh[i,0],ti[i,0],ww[i].sum()*aa[i,0]/1e6])
print(sens)
table('efficiency_scenarios','eta_c eta_t angle_shift_deg b1_m fuel PR exhaust_C HR effective_TIT_C compressor_MW',sens)
for delta in [-1,0,1]:
    _,_,ht,pred=aero(X[:,:1]+delta)
    print('angle change',delta,pred[i,0],cycle(ht,pred,air,X[:,2:])[1][i,0])
rows=[];points=[];draw=[]
for k in range(15):
    for rotor in [True,False]:
        key=('R' if rotor else 'S')+str(k+1)
        if rotor:
            ain=b1[i,k];aout=b2base[i,k]+X[i,0]
            chord,count,sol,D,F=[z[i,k] for z in [cr,nr,sr,dhR,dr]]
        else:
            ain=deg(arctan(ct[i,k]/v[i,0]));aout=a2s[i,k]
            chord,count,sol,D,F=[z[i,k] for z in [cs,ns,ss,dhS,ds]]
        # Quadratic camber line with specified tangent angles relative to axial.
        # Closed NACA-like thickness normal to camber, assumed t/c = 0.10.
        slope0,slope1=tan(rad(ain)),tan(rad(aout))
        slope=(slope0+slope1)/2
        axial=chord/sqrt(1+slope**2)
        pitch=2*pi*r[i,0]/count
        f=(1-cos(np.linspace(0,pi,101)))/2
        y=axial*(slope0*f+(slope1-slope0)*f*f/2)
        theta=arctan(slope0+f*(slope1-slope0))
        thick=.5*chord*(.2969*sqrt(f)-.126*f-.3516*f**2+.2843*f**3-.1036*f**4)
        xy=[]
        for side in [1,-1]:
            xval=axial*f-side*thick*sin(theta)
            yval=y+side*thick*cos(theta)
            for x1,y1 in zip(xval,yval):points.append([key,side,x1*1000,y1*1000])
            xy.append(np.column_stack([xval,yval]))
        poly=np.vstack([xy[0],xy[1][::-1]])*1000
        # Minimum discrete distance to neighbouring blade; excludes spanwise effects.
        gap=np.min(np.linalg.norm(poly[:,None,:]-poly[None,:,:]-[0,1000*pitch],axis=2))
        assert gap>1
        draw.append([key,poly,pitch*1000])
        rows.append(dict(row=key,metal_in_deg=ain,metal_out_deg=aout,stagger_deg=deg(arctan(slope)),count=int(count),
            chord_mm=chord*1000,axial_chord_mm=axial*1000,pitch_mm=pitch*1000,solidity=sol,gap_sample_mm=gap,
            stage_in_span_mm=b[i,k]*1000,stage_exit_span_mm=bend[i,k]*1000,
            DH=D,DF=F,stage_reaction=reaction[i,k],stage_psi=w[i,k]/u[i,0]**2,
            stage_PR=exp(.86*(s(temp(H[i,k]))-s(temp(H1[i,k])))/R),rotor_tip_M_proxy=tipM[i,k]))
write('blade_rows',rows)
table('profile_coordinates','row side x_axial_mm y_rotation_mm',points)
print('selected',[(z['row'],*[round(z[p],3) for p in ['metal_in_deg','metal_out_deg','chord_mm','count','DH','stage_reaction','stage_psi','stage_exit_span_mm']]) for z in rows if z['row'] in ['R1','S1','R8','S8','R15','S15']])
print('min DH',min(rows,key=lambda a:a['DH'])['row'],'min gap',min(a['gap_sample_mm'] for a in rows),'max psi',max(a['stage_psi'] for a in rows))
# Reconstruct velocity triangles directly from rounded metal angles.
swirl=sw[i,0];work=0.
for rot,sta in zip(rows[::2],rows[1::2]):
    assert abs(swirl-(u[i,0]+v[i,0]*tan(rad(rot['metal_in_deg']))))<1e-8
    outflow=u[i,0]+v[i,0]*tan(rad(round(rot['metal_out_deg'],2)-3))
    work+=u[i,0]*(outflow-swirl)
    swirl=v[i,0]*tan(rad(sta['metal_out_deg']+3))
print('rounded PR',exp(.86*s(temp(work))/R))
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1550" viewBox="0 0 1200 1550" font-family="Arial" fill="#163751"><rect width="100%" height="100%" fill="#f3f6f7"/><text x="44" y="52" font-size="29" font-weight="bold">M701JAC  /  Preliminary mean-radius sections</text><text x="44" y="89" font-size="19">Flow left to right   |   Positive rotation upward   |   Rotor (teal) and stator (orange)   |   Individual panel scales</text>']
for k in range(15):
    x0=35+(k%3)*380;y0=115+(k//3)*280
    svg.append(f'<rect x="{x0}" y="{y0}" width="365" height="265" rx="12" fill="white"/><text x="{x0+15}" y="{y0+27}" font-size="17">Stage {k+1:02d}</text>')
    pair=draw[2*k:2*k+2]
    scale=min(128/max(np.ptp(p[:,0]) for _,p,_ in pair),180/max(np.ptp(p[:,1])+2*t for _,p,t in pair))
    for j2,(key,p,t) in enumerate(pair):
        color=['#04786e','#bc552a'][j2]
        for offset in [-1,0,1]:
            coords=(p-(p.max(0)+p.min(0))/2+[0,offset*t])*[scale,-scale]+[x0+94+175*j2,y0+132]
            pts=' '.join(f'{xx:.2f},{yy:.2f}' for xx,yy in coords)
            svg.append(f'<polygon points="{pts}" fill="{color}"/>')
        line=rows[2*k+j2]
        svg.append(f'<text x="{x0+94+175*j2}" y="{y0+249}" font-size="15" text-anchor="middle">{key}  /  {line["count"]} blades  /  {line["chord_mm"]:.1f} mm</text>')
svg.append('<text x="40" y="1540" font-size="16">Concept only. Row spacing is schematic. Chords in mm. No spanwise twist or CFD validation.</text></svg>')
(out/'sections.svg').write_text(''.join(svg),encoding='utf8')
# Independent forward replay from rounded metal angles and inlet dimensions
rm0=round(float(r[i,0]),4);ca0=round(float(v[i,0]),2);U0=rm0*omega
b0=round(float(X[i,1]),4);fuel0=round(float(X[i,2]),3)
ci=U0+ca0*tan(rad(round(rows[0]['metal_in_deg'],2)))
ti=temp(-.5*(ca0**2+ci**2))
ma=2*pi*rm0*b0*ca0*P*exp(s(ti)/R)/(R*ti)
hh=0.
for rot,sta in zip(rows[::2],rows[1::2]):
    co=U0+ca0*tan(rad(round(rot['metal_out_deg'],2)-3))
    hh+=U0*(co-ci)
    ci=ca0*tan(rad(round(sta['metal_out_deg'],2)+3))
pi0=exp(.86*s(temp(hh))/R)
mg,pw,tc,heat_rate,turb=cycle(hh,pi0,ma,fuel0)
print('replay',rm0,ca0,b0,fuel0,ma,pi0,mg,pw,tc,heat_rate)
write('forward_check',[dict(radius_m=rm0,Va=ca0,b1_m=b0,fuel=fuel0,air=ma,PR=pi0,exhaust=mg,MW=pw,exhaust_C=tc,HR=heat_rate)])
from zipfile import ZipFile,ZIP_DEFLATED
import xml.etree.ElementTree as ET
ET.parse(out/'sections.svg')
assert len(rows)==30 and len(points)==6060 and abs(pi0-25)<.05 and abs(pw-448)<1
with ZipFile(out/'M701JAC-redesign.zip','w',ZIP_DEFLATED) as z:
    for name in ['redesign.py','iterations.csv','candidates.csv','efficiency_scenarios.csv','blade_rows.csv','profile_coordinates.csv','forward_check.csv','sections.svg']:
        z.write(out/name,name)

