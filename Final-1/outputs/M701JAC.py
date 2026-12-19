"""M701JAC 448 MW. Conditional mean-line study, not OEM geometry.
Run with Python 3.9+ (standard library). SI except column labels.
Inputs: Mitsubishi Power M701J/JAC and GTCC catalogue, previous team
report2 table 7 for work shape, tip diameter and Va. NASA7 coefficients:
https://raw.githubusercontent.com/Cantera/cantera/main/data/nasa_gas.yaml (N2)
https://raw.githubusercontent.com/Cantera/cantera/main/data/gri30.yaml (O2,H2O)
Dry mole fractions rounded, Ar balance. RH=60%, psat=1.705 kPa at 15 C.
"""
from math import log,exp,sqrt,hypot,pi,atan2,degrees
from pathlib import Path
import csv,json
out=Path(__file__).resolve().parent
T=288.15
P=101325.
PR=25
omega=3000*pi/30
heat=448*8182/3600
m=765-heat/50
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
def inv(f,z):
    lo,hi=200.,1000.
    assert f(lo)<=z<=f(hi)
    for _ in range(46):
        t=(lo+hi)/2
        if f(t)>z:hi=t
        else:lo=t
    return (lo+hi)/2
ts=inv(s,R*log(PR))
def cycle(e):
    t=inv(s,R*log(PR)/e)
    w=h(t)
    return dict(eta_p=e,T_out_K=t,delta_K=t-T,h_kJkg=w/1000,eta_s=h(ts)/w,
                power_MW=m*w/1e6,torque_MNm=m*w/1e6/omega,ds_JkgK=s(t)-R*log(PR))
def save(name,rows):
    with (out/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as file:
        writer=csv.DictWriter(file,list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
sweep=[cycle(e) for e in [.84,.86,.875,.88,.885,.90,.91]]
save('thermal',sweep)
# Grid of 100000 trial temperatures, recovering efficiency bounds by inversion.
# Every point can match the SAME pressure ratio; count is not validation.
grid=[]
for i in range(100000):
    t=740+120*i/99999
    e=R*log(PR)/s(t)
    if .84<=e<=.91:grid.append(t)
print('heat, air, R, cp in, Ts, isentropic kJ/kg, #grid, range',heat,m,R,cp(T),ts,h(ts)/1000,len(grid),min(grid),max(grid))
for r in sweep:print(*[round(v,5) for v in r.values()])
shape=[.855,.970,1.005,1.024,1.041,1.054,1.063,1.066,1.063,1.054,1.041,1.024,1.005,.930,.804]
def weight(z):
    p=z*14
    j=min(13,int(p))
    return shape[j]+(p-j)*(shape[j+1]-shape[j])
def design(n,e=.86,va=170.,tip=2.626,exit_swirl=0.,last_R=.5):
    # Constant axial velocity, zero blockage/bleed, constant mean radius
    # inside each rotor, variable between rotors, R_static=0.5 except last-row sensitivity.
    weights=[weight(j/(n-1)) for j in range(n)]
    total=cycle(e)['h_kJkg']*1000
    H=[total*sum(weights[:i])/sum(weights) for i in range(n+1)]
    temps=[inv(h,v) for v in H]
    ps=[P*exp(e*s(t)/R) for t in temps]
    def state(j,c):
        t=inv(h,H[j]-(va**2+c*c)/2)
        p=ps[j]*exp((s(t)-s(temps[j]))/R)
        area=m*R*t/(p*va)
        hub=sqrt(tip**2-4*area/pi)
        return t,p,(tip-hub)/2,sqrt(cp(t)/(cp(t)-R)*R*t)
    rows=[]
    c3=exit_swirl
    end=state(n,c3)[2]
    for j in reversed(range(n)):
        w=H[j+1]-H[j]
        c1=0.
        for _ in range(30):
            t,p,b,sound=state(j,c1)
            u=omega*(tip-b)/2
            d=w/u
            rr=last_R if j==n-1 else .5
            new=(sqrt(d*d+rr*(2*w*(1-rr)-d*d+rr*c3*c3))-d)/rr
            if abs(new-c1)<1e-9:break
            c1=new
        c2=c1+d
        C1,C2,C3=[hypot(va,c) for c in (c1,c2,c3)]
        W1,W2=[hypot(va,c-u) for c in (c1,c2)]
        reaction=(w+(C1**2-C2**2)/2)/(w+(C1**2-C3**2)/2)
        assert abs(reaction-rr)<1e-8 and abs(u*(c2-c1)-w)<1e-7
        assert abs(pi*(tip-b)*b*va*p/(R*t)-m)<1e-6
        angle=lambda c:degrees(atan2(c,va))
        rows.append(dict(stage=j+1,T0in_K=temps[j],T0out_K=temps[j+1],dT_K=temps[j+1]-temps[j],p0out_kPa=ps[j+1]/1000,
            PR=ps[j+1]/ps[j],w_kJkg=w/1000,Ds_mean_m=tip-b,b_in_mm=b*1000,b_out_mm=state(j+1,c3)[2]*1000,
            U=u,phi=va/u,psi=w/u**2,reaction=reaction,Ctheta1=c1,Ctheta2=c2,Ctheta3=c3,
            alpha1=angle(c1),alpha2=angle(c2),alpha3=angle(c3),beta1=angle(c1-u),beta2=angle(c2-u),
            C1=C1,C2=C2,C3=C3,W1=W1,W2=W2,Mrel_mean=W1/sound,DHR=W2/W1,DHS=C3/C2,
            s0out_JkgK=s(temps[j+1])-R*log(ps[j+1]/P),h0out_kJkg=H[j+1]/1000))
        c3=c1
    assert abs(ps[-1]/P-PR)<1e-8
    return rows[::-1]
cases=[]
for n,e,v,sw in [(n,.86,170,0) for n in range(14,18)]+[(15,.86,170,60),(15,.86,170,100),(15,.90,170,0),(15,.86,160,0),(15,.86,180,0)]:
    rows=design(n,e,v,exit_swirl=sw)
    r=min(rows,key=lambda a:a['DHR'])
    st=min(rows,key=lambda a:a['DHS'])
    cases.append(dict(N=n,eta_p=e,Va=v,Ctheta_exit=sw,geom_PR=PR**(1/n),max_psi=max(a['psi'] for a in rows),
                min_DHR=r['DHR'],R_stage=r['stage'],min_DHS=st['DHS'],S_stage=st['stage'],min_internal_DHS=min(a['DHS'] for a in rows[:-1])))
    print([round(k,4) for k in cases[-1].values()])
    if (n,e,v,sw)==(15,.86,170,0):
        save('stages',rows)
        for row in rows:print(*[round(row[k],4) for k in ('stage','dT_K','PR','b_in_mm','psi','DHR','DHS','Mrel_mean')])
        print('exit mm',rows[-1]['b_out_mm'],'entry',rows[0]['alpha1'],rows[0]['beta1'],rows[0]['U'],rows[0]['Ctheta1'])
save('sensitivity',cases)

for rr in [.5,.55,.60,.65,.70]:
    trial=design(15,last_R=rr)
    print('R15',rr,'last R,S, prior S, min all',trial[-1]['DHR'],trial[-1]['DHS'],trial[-2]['DHS'],min(min(z['DHR'],z['DHS']) for z in trial))
    save('R15_'+str(round(rr*100)),trial)
# Plot and package the reproducible tables.
from zipfile import ZipFile, ZIP_DEFLATED
z=design(15)
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="470" viewBox="0 0 1000 470" font-family="Arial" fill="#163751"><rect width="1000" height="470" fill="white"/><text x="54" y="40" font-size="24" font-weight="bold">M701JAC   /   Mean-line de Haller ratios</text><text x="54" y="71" font-size="16">Conditional model   |   15 stages   |   50% reaction   |   Axial discharge   |   No bleed</text>']
def X(i):return 90+60*i
def Y(v):return 400-(v-.64)*1450
for v in [.64,.68,.72,.76,.80,.84]:
    svg.append(f'<path d="M75 {Y(v)} H955" stroke="{("#bb503a" if v==.72 else "#ccd8df")}" stroke-dasharray="6 4"/><text x="25" y="{Y(v)+5}">{v:.2f}</text>')
for i in range(15):svg.append(f'<text x="{X(i)}" y="425" text-anchor="middle">{i+1}</text>')
for k,col,label,tx in [('DHR','#0b678b','Rotor W2/W1',95),('DHS','#c45123','Stator C3/C2',315)]:
    pts=' '.join(f'{X(i)},{Y(row[k])}' for i,row in enumerate(z))
    svg.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="3"/><text x="{tx}" y="456" fill="{col}" font-weight="bold">{label}</text>')
    for i,row in enumerate(z):svg.append(f'<circle cx="{X(i)}" cy="{Y(row[k])}" r="5" fill="{col}"/>')
svg.append('<text x="550" y="456">0.72 screening reference only</text><text x="855" y="376" fill="#c45123">S15  0.665</text></svg>')
(out/'deHaller.svg').write_text(''.join(svg),encoding='utf8')
with ZipFile(out/'M701JAC-calculations.zip','w',ZIP_DEFLATED) as bundle:
    for name in ['thermal.csv','sensitivity.csv','stages.csv','deHaller.svg',Path(__file__).name]+['R15_'+str(i)+'.csv' for i in range(50,71,5)]:
        bundle.write(out/name,name)

