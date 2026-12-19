from pathlib import Path
import numpy as np, csv, math, zipfile
d=Path(__file__).resolve().parent
def read(n):
    with (d/n).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def col(a,k):return np.array([float(i[k]) for i in a])
def save(n,header,rows):
    with (d/n).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
b,z,v,bc=[read(n+'.csv') for n in ('blade_rows','zones','verification','BC_reference')]
names=[r['row'] for r in b]
assert all([r['row'] for r in a]==names for a in (z,v,bc)) and len(b)==30
cx=col(b,'axial_chord_mm')
mid=(col(z,'x_in')+col(z,'x_out'))/2
g=np.diff(mid)-(cx[1:]+cx[:-1])/2
env=col(v,'xmin_mm')[1:]-col(v,'xmax_mm')[:-1]
q=g/cx[:-1]
L=col(z,'x_out')[-1]
r=slice(0,None,2);s=slice(1,None,2)
w=np.log(col(b,'stage_PR')[r])
assert abs(np.exp(sum(w))-25)<1e-5
q0=np.average(q[r],weights=w)
fuel=float(read('iterations.csv')[-1]['fuel_kg_s'])
air=765-fuel
# Reconstruct Euler work at fixed gas-path velocities.
H=math.pi*100*1.08092795*sum(col(bc,'Ctheta_in_m_s')[1::2]-col(bc,'Ctheta_in_m_s')[::2])
tin=288.15+(air*H+fuel*50e6)/(765*1148)
# Differential Darcy wall loss for stator to next rotor. Approximate adiabatic entropy rise / R.
D=2*(col(z,'tip_out')-col(z,'hub_out'))[1:-1:2]
V=col(bc,'Cx_in_m_s')[2::2];C=col(bc,'Ctheta_in_m_s')[2::2]
Ts=col(bc,'T_out_K')[1:-1:2]
A=.015*(V*V+C*C)**1.5/(V*2*287*Ts*D)
B=.005/.83*sum(w)/.86
def cycle(y,et=.91):
    pr=np.exp(y)
    te=tin*(pr*.96/1.02)**(-et*287/1148)
    mw=.985*(765*1148*(tin-te)-air*H)/1e6
    return pr,te-273.15,mw,180000*fuel/mw
def model(x,m=1.,k=1.,et=.91):
    return cycle(sum(w)-k*B*(x-q0)-sum(A*g[s])*(m-1),et)
def length(x,m=1.):return L+sum(cx[:-1][r])*x-sum(g[r])+(m-1)*sum(g[s])
def solve(m=1.,k=1.,et=.91,target=663):
    a,h=.29,1.12
    if not model(a,m,k,et)[1]<=target<=model(h,m,k,et)[1]:return None
    for _ in range(50):
        x=(a+h)/2
        if model(x,m,k,et)[1]<target:a=x
        else:h=x
    return (a+h)/2
grid=np.linspace(.29,1.12,8301)
pr,t,p,hr=model(grid)
ix=np.argmin(abs(t-663));x=solve()
assert abs(x-grid[ix])<.000051 and abs(model(x)[1]-663)<1e-8
save('sweep.csv','RS_gap_over_Cx length_mm PR exhaust_C MW heat_rate_kJ_kWh abs_error_K',zip(grid,length(grid),pr,t,p,hr,abs(t-663)))
new=g.copy();new[r]=x*cx[:-1][r]
shift=np.r_[0,np.cumsum(new-g)]
assert min(env+new-g)>0 and abs(L+shift[-1]-length(x))<1e-7
labels=[a+'-'+b for a,b in zip(names,names[1:])]
save('gaps.csv','pair upstream_Cx_mm CAD_mid_gap_mm CAD_envelope_mm CAD_ratio trial_mid_gap_mm trial_envelope_mm trial_ratio downstream_shift_mm downstream_center_mm',zip(labels,cx,g,env,q,new,env+new-g,new/cx[:-1],shift[1:],mid[1:]+shift[1:]))
cases=[]
for m,k,et in [(1,1,.91),(.75,1,.91),(1.25,1,.91),(1,.5,.91),(1,2,.91),(1,1,.909),(1,1,.911),(1,1,.90),(1,1,.92)]:
    xx=solve(m,k,et)
    cases.append([m,k,et,xx,*([length(xx,m),*model(xx,m,k,et)] if xx else [None]*5)])
save('sensitivity_gap.csv','SR_multiplier RS_slope_multiplier eta_t fitted_ratio length_mm PR exhaust_C MW HR',cases)
# Vary one gap independently, all others at CAD values.
single=[]
for j in range(29):
    slope=B*w[j//2]/sum(w)/cx[j] if j%2==0 else A[j//2]
    single.append([labels[j],slope,*cycle(sum(w)-slope),*cycle(sum(w)-.1*g[j]*slope)])
save('individual.csv','pair minus_dlogPR_per_mm PR_plus1mm T_C_plus1mm MW_plus1mm HR_plus1mm PR_plus10pct T_C_plus10pct MW_plus10pct HR_plus10pct',single)
print(q0,x,min(q[r]),max(q[r]),min(env+new-g),length(x),model(q0),model(x),solve(target=662.5),solve(target=663.5),cases)
print(list(zip(labels,g.round(2),new.round(2))))
print('grid',grid[ix],t[ix],grid[abs(t-663)<=.5][[0,-1]],'SR',sum(A*g[s]))
matrix=[]
for m in np.linspace(.75,1.25,101):
    pg,tg,mg,hg=model(grid,m)
    j=int(np.argmin(abs(tg-663)))
    matrix.append([m,grid[j],length(grid[j],m),pg[j],tg[j],mg[j],hg[j],sum(abs(tg-663)<=.5)])
save('two_dimensional.csv','SR_multiplier RS_best_ratio length_mm PR exhaust_C MW HR matching_rounded_T',matrix)
lo,hi=.70,1.25
for _ in range(50):
    m=(lo+hi)/2
    if length(solve(m),m)<L:lo=m
    else:hi=m
xx=solve(m)
assert abs(length(xx,m)-L)<1e-6
fixed=g.copy();fixed[r]=xx*cx[:-1][r];fixed[s]*=m
margin=env+fixed-g
assert min(margin)>0
offset=np.r_[0,np.cumsum(fixed-g)]
save('fixed_length.csv','pair CAD_gap_mm trial_gap_mm envelope_mm downstream_center_mm shift_mm',zip(labels,g,fixed,margin,mid[1:]+offset[1:],offset[1:]))
print('fixed',m,xx,min(margin),fixed[0],fixed[1],fixed[-1],sum(row[-1] for row in matrix))
def table(head,rows):
    return '<table><tr>'+''.join('<th>'+a+'</th>' for a in head.split('|'))+'</tr>'+''.join('<tr>'+''.join('<td dir="ltr">'+('—' if a is None else str(a) if isinstance(a,str) else f'{a:.3f}')+'</td>' for a in row)+'</tr>' for row in rows)+'</table>'
chart='<svg viewBox="0 0 760 235" dir="ltr" style="width:100%;font:13px Arial"><rect x="60" y="12" width="650" height="180" fill="#eef3f6"/>'
def X(a):return 60+650*(a-.29)/.83
def Y(a):return 192-(a-661)*36
chart+=f'<rect x="60" y="{Y(663.5)}" width="650" height="36" fill="#b7e7d8"/>'
for a0 in range(661,667):
    chart+=f'<text x="20" y="{Y(a0)+4}">{a0}</text><path stroke="#a9baca" d="M60 {Y(a0)}h650"/>'
for a0 in [.29,.4,.5,.6,.7,.8,.9,1,1.12]:
    chart+=f'<text x="{X(a0)}" y="211" text-anchor="middle">{a0}</text>'
chart+='<polyline stroke="#124b74" fill="none" stroke-width="3" points="'+' '.join(f'{X(a0)},{Y(t0)}' for a0,t0 in zip(grid[::50],t[::50]))+'"/>'
for a0,tag,dy in [(q0,'CAD',22),(x,'663 °C',-15)]:
    chart+=f'<circle cx="{X(a0)}" cy="{Y(model(a0)[1])}" r="5" fill="#b44e14"/><text x="{X(a0)}" y="{Y(model(a0)[1])+dy}" text-anchor="middle">{tag}</text>'
chart+='<text x="350" y="231">g / Cx</text></svg>'
html=f"""<!doctype html><html lang="fa" dir="rtl"><meta charset="utf-8"><title>M701JAC | فاصله محوری</title>
<style>body{{margin:3% auto;width:92%;max-width:970px;font:16px/2 Tahoma,Arial;color:#18324a}}h1,h2,a{{color:#006d68}}section{{padding:14px;background:#e8f6f2;border-right:5px solid teal}}table{{width:100%;border-collapse:collapse;font:14px/1.65 Arial;text-align:center}}th{{background:#163854;color:white}}td,th{{padding:5px}}tr:nth-child(even){{background:#eef4f7}}h2{{break-after:avoid}}tr,svg{{break-inside:avoid}}pre{{direction:ltr;white-space:pre-wrap;background:#f2f5f7;padding:12px}}@media print{{body{{font-size:11pt}}table{{font-size:9pt}}}}</style>
<small>M701JAC · FINAL 1 / 15 STAGES · 448 MW</small>
<h1>اثر فاصلهٔ محوری ۳۰ ردیف پره بر عملکرد</h1>
<section>تصمیم پیشنهادی برای مدل پایه، حفظ چیدمان فعلی است. دمای اولیهٔ {model(q0)[1]:.3f} درجه خود به ۶۶۳ گرد می‌شود. برای آزمون حساسیت، فاصلهٔ روتور تا استاتور را {x:.4f} برابر وتر محوری روتور بگیرید و فاصلهٔ بین مراحل را ثابت نگه دارید. این برازش طول را {length(x)-L:.2f} میلی‌متر زیاد می‌کند. اندازه‌های واقعی سازنده از این آزمایش قابل شناسایی نیستند.</section>
<h2>۱ · مقایسه با کاتالوگ</h2>
{table('حالت|طول mm|نسبت فشار|اگزوز °C|توان MW|نرخ حرارتی kJ/kWh',[['MHI',None,25,663,448,8182],['CAD',L,*model(q0)],['Fit A',length(x),*model(x)],['Fit B',L,*model(xx,m)]])}
<p>دمای اگزوز کل توربین گاز را انتخاب کردیم چون در مدل قبلی نسبت فشار، توان و دبی اگزوز از قبل برازش شده بودند. پس از این مرحله دما نیز هدف برازش است. در هر دو طرح، اختلاف توان حدود ۰٫۳۲۳ مگاوات و خطای نرخ حرارتی حدود ۰٫۶ درصد است. ثابت بودن دبی ۷۶۵ نتیجهٔ ثابت گرفتن سوخت و هواست. هدف نسبت فشار ۲۵ از مبنای پروژه گرفته شده است.</p>
<h2>۲ · پاسخ دما به فاصله در طرح A</h2>{chart}
<p>محور قائم دمای اگزوز به درجهٔ سلسیوس است. نوار سبز بازهٔ گرد کردن به نزدیک‌ترین درجه را نشان می‌دهد و تلرانس سازنده نیست. در ۸۳۰۱ نقطه با گام ۰٫۰۰۰۱ نزدیک‌ترین نسبت {grid[ix]:.4f} و دما {t[ix]:.6f} بود. سپس با ۵۰ بار نصف کردن بازه، نسبت {x:.6f} به دست آمد. دقت عددی حل از دقت داده بیشتر است. نسبت‌های حدود {solve(target=662.5):.3f} تا {solve(target=663.5):.3f} نیز همین دمای گرد شده را می‌دهند.</p>
<h2>۳ · تعریف و روش محاسبه</h2>
<p>فاصله در شعاع میانگین بین انتهای خط میانی پرهٔ بالادست و ابتدای خط میانی پرهٔ بعدی سنجیده شد. ستون پوش فاصلهٔ بین دورترین مختصات محوری دو جامد STEP است و کران محافظه‌کارانه می‌دهد. ستون gap در zones لقی نوک پره و gap_sample در blade_rows مربوط به پره‌های مجاور یک ردیف است.</p>
<pre>gᵢ = centerᵢ₊₁ − centerᵢ − (Cxᵢ + Cxᵢ₊₁)/2
qᵢ = gᵢ / Cxᵢ     wᵢ = ln(PRᵢ)     q₀ = Σ(wᵢ qᵢ)/Σwᵢ = {q0:.6f}  [R→S]
Δln(PR) = −Σ wᵢ (0.005/0.83) (qᵢ,new − qᵢ)/0.86 − Σ Aⱼ Δgⱼ  [S→R]
Aⱼ = fD |C|³ / (2 Cx_velocity R Tstatic Dh)     Dh = 2(rtip − rhub)
Tgas = 288.15 + (ṁair H + ṁfuel LHV)/(ṁgas cp,g)
Texh[K] = Tgas (PR × 0.96/1.02)^(−ηt × 287/1148)
MW = 0.985 [ṁgas cp,g (Tgas − Texh) − ṁair H] / 10⁶</pre>
<p>مدل قبلی فاصله را در معادلات عملکرد وارد نمی‌کرد. برای روتور تا استاتور، نتیجهٔ پژوهش <a href="https://ntrs.nasa.gov/citations/20180005240">Hah، ناسا، ۲۰۱۷</a> دربارهٔ تغییر حدود ۰٫۵٪ بازده یک طبقه بین نسبت‌های ۰٫۲۹ و ۱٫۱۲، صرفاً برای تعیین مقیاس شیب استفاده شد. تبدیل آن به تغییر خطی ۰٫۰۰۵ در راندمان پلی‌تروپیک و انتقال به همهٔ مراحل فرض این محاسبه است. تغییر بازیابی دنباله و میدان فشار ناپایا مستقیماً حل نشده است.</p>
<p>برای استاتور تا روتور بعد فقط تغییر اصطکاک دیواره با ضریب دارسی فرضی ۰٫۰۱۵ و سرعت مطلق مارپیچی لحاظ شد. R برابر ۲۸۷، قطر هیدرولیکی و فاصله بر حسب میلی‌متر هستند. تغییرها نسبت به CAD اعمال شدند تا افت پایه دوباره جمع نشود. کار اویلر {H/1000:.2f} کیلوژول بر کیلوگرم، دبی هوا {air:.3f} و سوخت {fuel:.3f} کیلوگرم بر ثانیه، ارزش حرارتی ۵۰ مگاژول بر کیلوگرم، زوایا، دور و مثلث‌های سرعت ثابت‌اند. تغییر زاویه برخورد، دبی، شوک، استال و پاسخ کنترلر محاسبه نشده‌اند.</p>
<h2>۴ · یکتایی و حساسیت</h2>
<p>در جست‌وجوی دوم، ۱۰۱ ضریب فاصله بین مراحل از ۰٫۷۵ تا ۱٫۲۵ با ۸۳۰۱ نسبت ترکیب شد. از ۸۳۸۴۰۱ حالت، {sum(row[-1] for row in matrix)} حالت به ۶۶۳ گرد شدند. برای طرح B به‌طور جداگانه کران پایین را تا ۰٫۷۰ گسترش دادیم تا طول ثابت بماند. حاصل نسبت {xx:.5f} درون مرحله و ضریب {m:.5f} روی فاصله‌های بین مراحل است. کمترین فاصلهٔ پوش پس از جابه‌جایی صلب در B برابر {min(margin):.2f} میلی‌متر است. این آزمون، کنترل انبساط حرارتی و لقی ایمن نیست.</p>
{table('ضریب بین مراحل|ضریب شیب|بازده توربین|نسبت برازش|طول mm|PR',[row[:6] for row in cases])}
<p>خط تیره یعنی هدف در محدودهٔ جست‌وجو حاصل نشد. با تغییر فقط ۰٫۰۰۱ در بازده توربین، نسبت برازش از حدود ۰٫۴۷۹ تا ۰٫۷۸۷ جابه‌جا می‌شود. یک اندازهٔ مستقل از مقطع طولی مقیاس‌دار، طول بخش پره‌دار یا دادهٔ فشار بین مراحل برای محدود کردن جواب‌ها لازم است.</p>
<h2>۵ · جدول فاصله‌ها و اثر مستقل هر ردیف</h2>
<p>همهٔ ابعاد به میلی‌متر هستند. دو ستون آخر تغییر دما و توان نسبت به CAD بر اثر افزایش یک میلی‌متری همان فاصله با ثابت بودن بقیه‌اند. طرح A فاصله‌های بین مراحل را حفظ می‌کند و B طول را حفظ می‌کند.</p>
{table('ردیف|وتر محوری|CAD|پوش CAD|A|B|ΔT mK|ΔP kW',[[labels[j],cx[j],g[j],env[j],new[j],fixed[j],1000*(single[j][3]-model(q0)[1]),1000*(single[j][4]-model(q0)[2])] for j in range(29)])}
<p>برای بررسی با CFD ابتدا چیدمان پایه و دو آرایش پیشنهادی را با شبکه و شرایط ورودی هم‌ارز در محاسبهٔ ناپایای روتور و استاتور مقایسه کنید. پس از تغییر فاصله، مسیر هاب و پوسته و نواحی سیال باید بازسازی شوند. فایل‌های CAD قبلی تغییر نکردند.</p>
<p>منابع عملکردی شامل <a href="https://power.mhi.com/products/gasturbines/lineup/m701j">مشخصات سازنده، ستون ۴۴۸ مگاوات</a> و <a href="https://power.mhi.com/catalogue/pdf/gtcc.pdf">کاتالوگ میتسوبیشی</a> هستند. برای بازتولید، در پوشهٔ استخراج‌شده با Python و NumPy دستور <bdi>python spacing.py</bdi> را اجرا کنید. فایل individual اثر تک‌فاصله و two_dimensional بهترین پاسخ هر ضریب را ثبت می‌کند.</p></html>"""
(d/'report.html').write_text(html,encoding='utf8')
with zipfile.ZipFile(d.parent/'M701JAC-spacing.zip','w',zipfile.ZIP_DEFLATED) as zipout:
    for path in d.iterdir():
        if path.is_file():zipout.write(path,path.name)
with zipfile.ZipFile(d.parent/'M701JAC-spacing.zip') as archive:assert archive.testzip() is None
print('OK',len(labels),len(matrix),len(grid))
