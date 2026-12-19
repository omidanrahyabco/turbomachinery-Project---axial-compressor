using System;
using System.IO;
using System.Runtime.InteropServices;
using SolidWorks.Interop.sldworks;
class Fix633 {
[STAThread] static void Main(string[] args){
ISldWorks sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");
foreach(string k in args){
int er=0,wr=0;
string name="G633_"+k+".SLDASM";
string path=Path.GetFullPath("outputs/Gap633/Native/"+name);
if(!File.Exists(path))return;
IModelDoc2 doc=(IModelDoc2)sw.ActivateDoc3(name,false,0,ref er);
if(doc==null){doc=(IModelDoc2)sw.OpenDoc6(path,2,1,"",ref er,ref wr);doc=(IModelDoc2)sw.ActivateDoc3(name,false,0,ref er);}
if(doc==null||!String.Equals(doc.GetPathName(),path,StringComparison.OrdinalIgnoreCase))throw new Exception("Path");
IAssemblyDoc ass=(IAssemblyDoc)doc;
object[] objs=(object[])ass.GetComponents(true);
Console.WriteLine(name+" count "+objs.Length+" all "+ass.GetComponentCount(false));
DispatchWrapper[] refs=Array.ConvertAll(objs,o=>new DispatchWrapper(o));
doc.ClearSelection2(true);
int n=doc.Extension.MultiSelect2(refs,false,null);
Console.WriteLine("selected "+n);
if(n==objs.Length){ass.FixComponent();}
else{
doc.ClearSelection2(true);
doc.Extension.SelectAll();
ISelectionMgr sel=(ISelectionMgr)doc.SelectionManager;
Console.WriteLine("all selected "+sel.GetSelectedObjectCount2(-1));
if(sel.GetSelectedObjectCount2(-1)==objs.Length)ass.FixComponent();
}
doc.ClearSelection2(true);
Console.WriteLine("fixed "+((IComponent2)objs[0]).IsFixed()+" "+((IComponent2)objs[objs.Length-1]).IsFixed());
Console.WriteLine(doc.Save3(1,ref er,ref wr)+" "+er+" "+wr);
}}}
