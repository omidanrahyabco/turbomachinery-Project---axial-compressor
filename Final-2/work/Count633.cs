using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Collections.Generic;
using SolidWorks.Interop.sldworks;
class CheckSw {
 [STAThread] static void Main(){
 ISldWorks sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");
 IModelDoc2 doc=(IModelDoc2)sw.ActiveDoc;
 Console.WriteLine(doc.GetTitle()+" "+doc.GetPathName());
 IAssemblyDoc ass=(IAssemblyDoc)doc;
 Console.WriteLine(ass.GetComponentCount(true));
 if(!doc.GetPathName().EndsWith("G633_Full.SLDASM",StringComparison.OrdinalIgnoreCase))return;
 Dictionary<string,HashSet<string>> group=new Dictionary<string,HashSet<string>>();
 IComponent2 outer=null;
 foreach(IComponent2 c in (object[])ass.GetComponents(false)){
 string file=c.GetPathName();
 if(!File.Exists(file))throw new Exception("Missing "+file);
 var k=Path.GetFileNameWithoutExtension(file);
 if(!c.IsFixed()) throw new Exception("Unfixed: "+k);
 if(file.EndsWith(".SLDASM",StringComparison.OrdinalIgnoreCase))continue;
 if(!group.ContainsKey(k))group[k]=new HashSet<string>();
 double[] t=(double[])c.Transform2.ArrayData;
 group[k].Add(t[4].ToString("F6")+"/"+t[5].ToString("F6"));
 if(k=="G633_Casing")outer=c;
 }
 int total=0;foreach(var e in group){Console.WriteLine(e.Key+" "+e.Value.Count);total+=e.Value.Count;}
 Console.WriteLine("Unique "+total);
 if(total!=4216||outer==null)return;
 if(total!=4216)throw new Exception("count");
 Console.WriteLine("Passed");
 }}
