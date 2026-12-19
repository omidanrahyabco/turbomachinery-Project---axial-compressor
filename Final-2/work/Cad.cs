using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading;
using SolidWorks.Interop.sldworks;
class Cad {
 [STAThread] static void Main(string[] args){
 ISldWorks sw;
 try {sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");}
 catch {sw=(ISldWorks)Activator.CreateInstance(Type.GetTypeFromProgID("SldWorks.Application")); }
 sw.Visible=true; sw.UserControl=true;
 Console.WriteLine("SOLIDWORKS "+sw.RevisionNumber());
 if(args.Length==0)return;
 int err=0,warn=0;
 string path=Path.GetFullPath(args[0]);
 object data=sw.GetImportFileData(path);
 IModelDoc2 doc=(IModelDoc2)sw.LoadFile4(path,"r",data,ref err);
 Console.WriteLine("Import error "+err);
 if(doc==null)return;
 doc.ShowNamedView2("",7);doc.ViewZoomtofit2();
 Console.WriteLine(doc.GetTitle());
 try{Console.WriteLine("Bodies "+((Array)((IPartDoc)doc).GetBodies2(0,false)).Length);}catch{}
 string output=Path.GetFullPath(args[1]);
 bool ok=doc.Extension.SaveAs(output,0,1,null,ref err,ref warn);
 Console.WriteLine("Save "+ok+" error "+err+" warning "+warn);
 }
}
