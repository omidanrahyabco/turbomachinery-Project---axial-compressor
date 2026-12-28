import sys,csv,pathlib
p=pathlib.Path(sys.argv[1]);a=(p/'mon').read_text().splitlines();end=a.index('@END@')
fields=[x.split(',[')[0] for x in a[7:a.index('@GROUP START@ Wall Scale')] if not x.startswith('@')]
idx=[i for i,k in enumerate(fields) if k.startswith(('FLOW,BOUNDARY,INLET,P-Mass','FLOW,BOUNDARY,OUTLET,P-Mass','COMBINED,RESIDUAL,RMS,'))]
data=[x.split(',') for x in a[end+1:] if len(x.split(','))==len(fields)]
with open(p.stem+'_track.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['iter']+[fields[i] for i in idx])
 for r in data:w.writerow([r[0]]+[r[i] for i in idx])
print(len(data),len(fields),len(a[-1].split(',')),[fields[i].split(',')[2:4] for i in idx])
for r in data[-3:]:print(r[0],*[float('%.4g'%float(r[i].replace('N.A.','nan'))) for i in idx])


