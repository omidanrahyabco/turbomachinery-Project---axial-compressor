using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Collections.Generic;
using SolidWorks.Interop.sldworks;
class BuildSw {
 static ISldWorks sw;
 static void Save(IModelDoc2 doc,string file) {
 int err=0,w=0;
 bool ok=doc.Extension.SaveAs(file,0,1,null,ref err,ref w);
 Console.WriteLine(Path.GetFileName(file)+" saved="+ok+" e="+err+" w="+w);
 if(!ok||err!=0)throw new Exception("Save failure");
 }
 [STAThread] static void Main(string[] args){
 sw=(ISldWorks)Marshal.GetActiveObject("SldWorks.Application");
 sw.Visible=true;sw.UserControl=true;
 string root=Path.GetFullPath("outputs/Gap633");
 string dir=Path.Combine(root,"Native");
 Directory.CreateDirectory(dir);
 var names=new List<string>();var mat=new List<double>();var frames=new List<string>();
 var lines=new List<string>(File.ReadAllLines(Path.Combine(root,"zones.csv")));
 lines.RemoveAt(0);lines.Insert(0,"Hub,1");lines.Add("Casing,1");
 foreach(string line in lines){
 string key=line.Split(',')[0];int count=int.Parse(line.Split(',')[1]);
 string file=Path.Combine(dir,"G633_"+key+".SLDPRT");

 if(!File.Exists(file)){
 string path=Path.GetFullPath(Path.Combine(root,(count==1?"":"Blades/")+key+".stp"));
 int err=0;
 object data=sw.GetImportFileData(path);
 IModelDoc2 part=(IModelDoc2)sw.LoadFile4(path,"r",data,ref err);
 if(part==null)throw new Exception("Import "+key+" "+err);
 Array bodies=(Array)((IPartDoc)part).GetBodies2(0,false);
 if(bodies==null||bodies.Length!=1)throw new Exception("Unexpected solids "+key);
 double[] color=(key=="Casing"?new double[]{.24,.34,.45,1,.75,.45,.45,.7,0}:key=="Hub"?new double[]{.32,.37,.45,1,.75,.55,.5,0,0}:key.StartsWith("R")?new double[]{.65,.78,.85,1,.75,.6,.5,0,0}:new double[]{.9,.61,.27,1,.75,.5,.5,0,0});
 part.MaterialPropertyValues=color;
 Save(part,file);
 sw.CloseDoc(part.GetTitle());
 }
 if(args.Length>0 && args[0]=="rot" && (key.StartsWith("S")||key=="Casing"))continue;
 if(args.Length>0 && args[0]=="stat" && (key.StartsWith("R")||key=="Hub"))continue;
 for(int j=0;j<count;j++){
 double a=j*2*Math.PI/count,c=Math.Cos(a),s=Math.Sin(a);
 names.Add(file);frames.Add("");mat.AddRange(new double[]{1,0,0,0,c,s,0,-s,c,0,0,0,1,0,0,0});
 }
 }
 if(args.Length>0 && args[0]=="parts")return;
 string label=args[0];
 if(label=="Full"){
 names.Clear();frames.Clear();mat.Clear();
 foreach(string k in new string[]{"rot","stat"}){
 names.Add(Path.Combine(dir,"G633_"+k+".SLDASM"));frames.Add("");mat.AddRange(new double[]{1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0});}
 }
 IModelDoc2 doc=(IModelDoc2)sw.NewDocument(@"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2025\templates\Assembly.ASMDOT",0,0,0);
 IAssemblyDoc ass=(IAssemblyDoc)doc;
 Console.WriteLine("Adding "+names.Count+" components");
 Array results=(Array)ass.AddComponents3(names.ToArray(),mat.ToArray(),frames.ToArray());
 Console.WriteLine("Inserted "+results.Length+" actual "+ass.GetComponentCount(true));
 if(ass.GetComponentCount(true)!=names.Count)throw new Exception("Incomplete assembly");
 int selected=doc.Extension.MultiSelect2((object[])results,false,null);
 Console.WriteLine("Selected "+selected);
 if(selected==names.Count)ass.FixComponent();
 doc.ClearSelection2(true);
 Console.WriteLine("fixed "+((IComponent2)results.GetValue(0)).IsFixed()+" total "+ass.GetComponentCount(false));
 doc.ShowNamedView2("",7);doc.ViewZoomtofit2();
 Save(doc,Path.Combine(dir,"G633_"+label+".SLDASM"));
 if(label=="Full"){doc.GraphicsRedraw2();Console.WriteLine(doc.SaveBMP(Path.GetFullPath("work/G633.bmp"),1800,1200));}
 }}
