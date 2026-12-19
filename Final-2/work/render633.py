import sys,csv,math
sys.path.insert(0,'work/renderlib')
import vtkmodules.vtkRenderingOpenGL2
from vtkmodules.vtkRenderingCore import vtkRenderer,vtkRenderWindow,vtkActor,vtkPolyDataMapper,vtkWindowToImageFilter,vtkLight
from vtkmodules.vtkIOGeometry import vtkSTLReader
from vtkmodules.vtkIOImage import vtkPNGWriter
from vtkmodules.vtkFiltersCore import vtkPolyDataNormals
from PIL import Image
out='outputs/Gap633/'
ren=vtkRenderer();win=vtkRenderWindow();win.SetOffScreenRendering(True);win.AddRenderer(ren);win.SetSize(2400,1600);win.SetMultiSamples(4)
ren.SetBackground(.055,.085,.13);ren.SetBackground2(.26,.32,.4);ren.GradientBackgroundOn()
def add(name,N,color):
    rd=vtkSTLReader();rd.SetFileName('work/'+name+'.stl');rd.Update()
    no=vtkPolyDataNormals();no.SetInputConnection(rd.GetOutputPort());no.SetFeatureAngle(38);no.Update()
    mp=vtkPolyDataMapper();mp.SetInputData(no.GetOutput())
    for i in range(N):
        a=vtkActor();a.SetMapper(mp);a.RotateX(360*i/N+(35 if name=='Cut' else 0))
        p=a.GetProperty();p.SetColor(color);p.SetAmbient(.18);p.SetDiffuse(.75);p.SetSpecular(.46);p.SetSpecularPower(34)
        ren.AddActor(a)
    return a
for row in csv.DictReader(open(out+'zones.csv')):
    k=row['row'];add(k,int(row['count']),(.60,.78,.9) if k[0]=='R' else (.92,.57,.235))
add('Hub',1,(.37,.47,.59));c=add('Cut',1,(.22,.39,.48))
for pos,intensity in [((-1800,3900,5400),.9),((3500,-2600,3400),.75),((1900,2000,-2800),.48)]:
    lt=vtkLight();lt.SetPosition(*pos);lt.SetFocalPoint(1500,0,0);lt.SetIntensity(intensity);ren.AddLight(lt)
cam=ren.GetActiveCamera();cam.ParallelProjectionOn()
def snap(name,pos,focus,scale):
    cam.SetPosition(*pos);cam.SetFocalPoint(*focus);cam.SetViewUp(0,0,1);cam.SetParallelScale(scale);ren.ResetCameraClippingRange();win.Render()
    w=vtkWindowToImageFilter();w.SetInput(win);w.ReadFrontBufferOff();w.Update()
    p=vtkPNGWriter();p.SetFileName(out+name+'.png');p.SetInputConnection(w.GetOutputPort());p.Write()
    im=Image.open(out+name+'.png');im.thumbnail((600,400));im.save('work/'+name+'.png')
snap('Cutaway',(-1350,-5900,2350),(1320,0,0),1660)
c.VisibilityOff()
snap('Blading',(4250,-6300,2300),(1610,0,0),1610)
snap('Detail',(2450,-4200,1600),(670,-878,430),625)
print('Rendered')
