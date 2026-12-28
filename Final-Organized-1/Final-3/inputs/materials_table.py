"""Builds materials.csv: temperature-dependent properties of the candidate materials.

The values are REPRESENTATIVE handbook-type figures compiled for preliminary design
(rounded, typical not minimum). Before any result is reported, replace or confirm each
property with a citable table (MMPDS for Ti-6Al-4V, 17-4PH, A-286, 718; ASM Handbook Vol. 1;
producer datasheets; ASTM/ASME minimums for castings and forgings) and record it in the
'reference' column. Columns: CTE is the mean coefficient from 20 C to T.
"""
import csv
from pathlib import Path

M = {
 'Ti64':   dict(name='Ti-6Al-4V', condition='annealed (AMS 4928 type)', family='titanium alloy',
               rho=4430, nu=0.34, tmax=350, fat=510,
               T=[20,100,200,300,400], E=[114,110,104,98,92], Y=[880,780,680,620,570],
               U=[950,870,780,720,680], a=[8.6,8.6,9.0,9.3,9.5], k=[6.7,7.4,8.7,10.0,11.4]),
 '17-4PH': dict(name='17-4PH (GTD-450-type surrogate)', condition='H1025', family='PH martensitic stainless',
               rho=7780, nu=0.27, tmax=315, fat=550,
               T=[20,100,200,300], E=[197,193,187,181], Y=[1000,960,920,880],
               U=[1070,1030,990,950], a=[10.8,10.8,11.2,11.6], k=[17.0,18.0,19.5,21.0]),
 'AISI403':dict(name='AISI 403 / 410 (12Cr)', condition='quenched + tempered ~650 C', family='12Cr martensitic stainless',
               rho=7750, nu=0.28, tmax=450, fat=380,
               T=[20,100,200,300,400,500], E=[200,195,190,184,177,168], Y=[550,525,500,475,440,370],
               U=[725,700,670,640,590,490], a=[9.9,9.9,10.4,10.9,11.3,11.6], k=[24.9,24.9,26.0,27.0,27.8,28.5]),
 'AISI422':dict(name='AISI 422 (12Cr-Mo-V-W)', condition='quenched + tempered', family='12Cr martensitic stainless',
               rho=7830, nu=0.28, tmax=480, fat=450,
               T=[20,100,200,300,400,500,550], E=[200,196,190,184,177,169,164], Y=[860,820,780,740,690,610,550],
               U=[1000,960,920,880,820,720,650], a=[10.3,10.3,10.8,11.2,11.5,11.8,11.9], k=[23.9,23.9,25.0,26.0,26.8,27.5,27.8]),
 'A286':   dict(name='A-286', condition='solution treated + aged (AMS 5732 type)', family='Fe-Ni superalloy',
               rho=7940, nu=0.31, tmax=650, fat=420,
               T=[20,100,200,300,400,500,600,650], E=[201,197,192,186,180,174,167,163], Y=[720,700,680,665,655,645,625,600],
               U=[1000,980,955,940,925,910,870,830], a=[16.4,16.4,16.8,17.1,17.4,17.7,18.0,18.1], k=[12.7,14.0,15.5,17.0,18.5,20.0,21.5,22.3]),
 'IN718':  dict(name='Inconel 718', condition='solution treated + aged (AMS 5662/5663 type)', family='Ni superalloy',
               rho=8190, nu=0.29, tmax=650, fat=600,
               T=[20,100,200,300,400,500,600,650], E=[200,196,191,185,179,172,165,161], Y=[1100,1070,1050,1030,1010,990,960,940],
               U=[1360,1320,1300,1280,1260,1240,1200,1160], a=[13.0,13.0,13.5,13.8,14.1,14.4,14.8,15.0], k=[11.4,12.5,14.0,15.5,17.0,18.5,20.0,20.8]),
 'NiCrMoV':dict(name='3.5NiCrMoV rotor forging', condition='quenched + tempered, bainitic', family='low-alloy rotor steel',
               rho=7850, nu=0.29, tmax=380, fat=400,
               T=[20,100,200,300,400], E=[206,202,196,189,181], Y=[760,730,700,670,630],
               U=[860,830,800,780,740], a=[11.5,11.5,12.1,12.7,13.2], k=[38,38,37,36,34]),
 '12CrDisk':dict(name='Modified 12Cr forging (disc)', condition='quenched + tempered', family='12Cr martensitic forging',
               rho=7750, nu=0.29, tmax=550, fat=380,
               T=[20,100,200,300,400,500,550], E=[210,206,199,192,185,177,172], Y=[690,660,630,600,570,520,480],
               U=[850,820,790,760,720,650,600], a=[10.2,10.2,10.8,11.2,11.6,11.9,12.0], k=[26,26,27,27.5,28,28.5,28.7]),
 'GJS400': dict(name='EN-GJS-400-18 ductile iron', condition='as cast / ferritic', family='nodular cast iron',
               rho=7100, nu=0.275, tmax=350, fat=200,
               T=[20,100,200,300], E=[169,167,163,158], Y=[250,240,230,215],
               U=[400,390,375,350], a=[11.5,11.5,12.0,12.5], k=[36,36,35,34]),
 'WC9':    dict(name='ASTM A217 WC9 (2.25Cr-1Mo cast steel)', condition='normalised + tempered', family='Cr-Mo cast steel',
               rho=7860, nu=0.29, tmax=565, fat=220,
               T=[20,100,200,300,400,500,550], E=[210,205,199,193,185,177,172], Y=[300,285,270,255,240,220,200],
               U=[520,505,490,480,465,430,400], a=[12.0,12.0,12.6,13.0,13.4,13.7,13.9], k=[36,36,36,35,33,31,30]),
}

if __name__ == '__main__':
    out = Path(__file__).resolve().parent / 'materials.csv'
    cols = ['material_id','name','condition','family','T_C','density_kg_m3','E_GPa','poisson','yield_MPa','UTS_MPa',
            'CTE_mean_20C_to_T_1e-6_per_K','k_W_mK','max_service_C','fatigue_limit_RT_1e7_MPa','data_quality','reference']
    with open(out, 'w', newline='', encoding='utf-8') as fp:
        w = csv.writer(fp); w.writerow(cols)
        for mid, m in M.items():
            n = len(m['T'])
            assert all(len(m[k]) == n for k in 'EYUak'), mid
            for i in range(n):
                w.writerow([mid, m['name'], m['condition'], m['family'], m['T'][i], m['rho'], m['E'][i], m['nu'],
                            m['Y'][i], m['U'][i], m['a'][i], m['k'][i], m['tmax'], m['fat'],
                            'representative typical value - verify', 'TO CONFIRM: MMPDS / ASM Handbook Vol.1 / producer datasheet'])
    print(out, sum(len(m['T']) for m in M.values()), 'rows')
