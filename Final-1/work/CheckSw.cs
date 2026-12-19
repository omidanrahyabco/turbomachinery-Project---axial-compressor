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
 if(!doc.GetPathName().EndsWith("M701JAC_15.SLDASM",StringComparison.OrdinalIgnoreCase))return;
 Dictionary<string,HashSet<string>> group=new Dictionary<string,HashSet<string>>();
 IComponent2 outer=null;
 foreach(IComponent2 c in (object[])ass.GetComponents(true)){
 string file=c.GetPathName();
 if(!File.Exists(file))throw new Exception("Missing "+file);
 var k=Path.GetFileNameWithoutExtension(file);
 if(!group.ContainsKey(k))group[k]=new HashSet<string>();
 double[] t=(double[])c.Transform2.ArrayData;
 group[k].Add(t[4].ToString("F6")+"/"+t[5].ToString("F6"));
 if(k=="M701_Casing")outer=c;
 }
 int total=0;foreach(var e in group){Console.WriteLine(e.Key+" "+e.Value.Count);total+=e.Value.Count;}
 Console.WriteLine("Unique "+total);
 if(total!=4216||outer==null)return;
 outer.Visible=0;
 doc.ShowNamedView2("",7);doc.ViewZoomtofit2();doc.GraphicsRedraw2();
 int er=0,wr=0;
 Console.WriteLine("Saved "+doc.Save3(1,ref er,ref wr)+" "+er+" "+wr);
 Console.WriteLine("Preview "+doc.SaveBMP(Path.GetFullPath("work/assembly.bmp"),1400,900));
 }
}
