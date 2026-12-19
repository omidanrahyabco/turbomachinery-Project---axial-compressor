"""Station model, SI units. Run next to M701JAC.py with Python 3.9+.
No CFD or OEM profiles. Each radial plane is an independent equilibrium
reconstruction with uniform total h,s, no radial velocity or blockage.
"""
from pathlib import Path
import math,csv,json
from math import hypot,log,exp,pi,sqrt
out=Path(__file__).resolve().parent
from M701JAC import R,m,h,s,cp,inv,omega,design,T,P,save
tip=1.313
def state(t0,p0,ca,ct,r):
    c=hypot(ca,ct)
    w=hypot(ca,ct-omega*r)
    t=t0-c*c/(2*cp(t0))
    for _ in range(4):t-=(h(t)-h(t0)+c*c/2)/cp(t)
    assert 200<t<1000 and abs(h(t0)-h(t)-c*c/2)<1e-4
    p=p0*exp((s(t)-s(t0))/R)
    g=cp(t)/(cp(t)-R)
    sound=sqrt(g*R*t)
    return dict(T0_K=t0,P0_kPa=p0/1000,T_K=t,p_kPa=p/1000,rho=p/R/t,a=sound,
        Ca=ca,Ctheta=ct,U=omega*r,C=c,W=w,Mx=ca/sound,Mabs=c/sound,Mrel=w/sound)
def shock(M):
    g=1.4
    assert M>1
    pr=1+2*g/(g+1)*(M*M-1)
    rho=(g+1)*M*M/(2+(g-1)*M*M)
    return dict(M1=M,M2=sqrt((1+.2*M*M)/(g*M*M-.2)),p_ratio=pr,T_ratio=pr/rho,
        p0_ratio=rho**(g/(g-1))/pr**(1/(g-1)))
def profile(t0,p0,ct,hub,k,N=80):
    mid=(tip+hub)/2
    dr=(tip-hub)/N
    def point(r,V):
        f=r/mid
        c=ct*f**k
        # dp/dr=rho*Ctheta^2/r; d(h0)/dr=ds/dr=0
        drop=2*ct**2*log(f) if k==0 else (1+1/k)*(c*c-ct*ct)
        return state(t0,p0,sqrt(V*V-drop),c,r)
    V=170.
    for _ in range(10):
        mass=der=0
        for j in range(N):
            r=hub+(j+.5)*dr
            z=point(r,V)
            dm=2*pi*r*dr*z['rho']*z['Ca']
            mass+=dm
            der+=dm*V*(1/z['Ca']**2-1/z['a']**2)
        if abs(mass-m)<1e-7:break
        V+=(m-mass)/der
    assert abs(mass-m)<1e-6
    return [dict(span=j/20,r_m=hub+(tip-hub)*j/20,**point(hub+(tip-hub)*j/20,V)) for j in range(21)]
planes=[];mean=[];rad=[];diff=[];shocks=[]
for row in design(15):
    i=row['stage']
    t1=row['T0in_K']; t2=row['T0out_K']
    p3=row['p0out_kPa']*1000
    p1=p3/row['PR']
    ds=s(t2)-s(t1)-R*log(p3/p1)
    # 50% entropy production in rotor only for intermediate static pressure.
    p2=p3*exp(.5*ds/R)
    group=[]
    for j,(t0,p0) in enumerate([(t1,p1),(t2,p2),(t2,p3)],1):
        ct=row['Ctheta'+str(j)]
        z=state(t0,p0,170,ct,row['U']/omega)
        area=m/z['rho']/170
        hub=sqrt(tip*tip-area/pi)
        group.append(z)
        mean.append(dict(stage=i,station=j,annulus_m2=area,**z))
        for k in [0,-.5,-.8]:
            prof=profile(t0,p0,ct,hub,k)
            rad.extend(dict(stage=i,station=j,exponent=k,**pt) for pt in prof)
            if j==1 and prof[-1]['Mrel']>1:
                shocks.append(dict(stage=i,exponent=k,**shock(prof[-1]['Mrel'])))
            if k==-.5:
                planes.append(dict(stage=i,station=j,hub=hub,Mabs_hub=prof[0]['Mabs'],Mabs_tip=prof[-1]['Mabs'],
                    Mrel_hub=prof[0]['Mrel'],Mrel_tip=prof[-1]['Mrel']))
    b,c,d=group
    diff.append(dict(stage=i,p2_p1=c['p_kPa']/b['p_kPa'],p3_p2=d['p_kPa']/c['p_kPa'],
        rotor_Aeff_ratio=b['rho']*b['W']/(c['rho']*c['W']),stator_Aeff_ratio=c['rho']*c['C']/(d['rho']*d['C']),
        rotor_T_K=c['T_K']-b['T_K'],stator_T_K=d['T_K']-c['T_K']))
save('mean_Mach',mean);save('span_Mach',rad);save('diffusion',diff)
save('normal_shock',shocks+[dict(stage='example',exponent='',**shock(M)) for M in [1.05,1.1,1.15,1.2,1.3,1.5]])
for j in range(0,45,3):
    print(j//3+1,*[round(x,3) for x in [mean[j]['Mx'],mean[j]['Mabs'],mean[j]['Mrel'],mean[j+1]['Mabs'],mean[j+1]['Mrel'],mean[j+2]['Mabs'],planes[j]['Mrel_hub'],planes[j]['Mrel_tip'],planes[j+1]['Mrel_tip']]])
print('shocks',shocks)
print('diff',diff[0],diff[-1])
print('max abs',max(a['Mabs'] for a in rad),'area',mean[0]['annulus_m2'],mean[-1]['annulus_m2'])
for i in [0,1,2,44]:print(mean[i])
from zipfile import ZipFile,ZIP_DEFLATED
# Illustrative two-branch ideal diffuser, relative frame, constant radius.
def area(M):return ((5+M*M)/6)**3/M
def mach(A,supercritical):
    l,u=(1.,4.) if supercritical else (.01,1.)
    for _ in range(60):
        mid=(l+u)/2
        if (area(mid)<A)==supercritical:l=mid
        else:u=mid
    return (l+u)/2
q=planes[0]['Mrel_tip']
tgt=planes[1]['Mrel_tip']
before=mach(1+(area(q)-1)*.5,True)
sh=shock(before)
ar=area(before)/area(sh['M2'])
assert abs(ar*sh['p0_ratio']-1)<1e-8
path=[]
for title,M,scale in [('in',q,1),('pre',before,1),('post',sh['M2'],ar),('throat',mach(area(sh['M2'])*.5+.5,False),ar),('out',tgt,ar)]:
    path.append(dict(location=title,M=M,area_inlet_ratio=area(M)*scale/area(q),p0rel_ratio=1/scale,p_static_ratio=((1+.2*q*q)/(1+.2*M*M))**3.5/scale))
save('illustrative_diffuser',path)
print('path',path)
print('limits',min(x['rotor_Aeff_ratio'] for x in diff),max(x['rotor_Aeff_ratio'] for x in diff),min(x['stator_Aeff_ratio'] for x in diff),max(x['stator_Aeff_ratio'] for x in diff))
print('swirl',[ (p['stage'],p['Mabs_hub']) for p in planes if p['station']==2 and p['Mabs_hub']>.9])
print('max axial',max(r['Mx'] for r in rad))
data=json.dumps([mean,rad,diff,design(15)],separators=(',',':'))
page=(out/'mach-template.html').read_text(encoding='utf8').replace('DATA_JSON',data)
(out/'Mach.html').write_text(page,encoding='utf8')
with ZipFile(out/'M701JAC-Mach.zip','w',ZIP_DEFLATED) as f:
    for name in ['M701JAC.py','gas_path.py','mach-template.html','Mach.html','mean_Mach.csv','span_Mach.csv','diffusion.csv','normal_shock.csv','illustrative_diffuser.csv']:
        f.write(out/name,name)

