from newfea import *
with open('outputs/Refinement.csv','w',newline='') as f:
 writer=None
 for j,t in [(21,'tehran_hot'),(21,'iso'),(12,'iso'),(4,'tehran_hot'),(6,'iso'),(15,'iso')]:
  z=solve(j,20,16,2,t)
  if not writer:writer=csv.DictWriter(f,z);writer.writeheader()
  writer.writerow(z);f.flush();print(z['row'],z['peak_MPa'],z['f7'],flush=True)
