import sys; sys.path.insert(0,'D:/Media/.claude/kitlib')
import numpy as np, tempfile, pathlib
from PIL import Image
import manga
d=pathlib.Path(tempfile.mkdtemp())
print('flat greys through manga.screened: wanted share of black after steps, got, got as 1-bit, and moire after shrinking to 1/2.5 (std of 0-255)')
for grey in (230,204,153,102):
    Image.new('L',(600,600),grey).save(d/'g.png')
    for dot,scale in ((7,2),(3.7,2),(3.7,3),(3.3333,3),(5,2)):
        f=manga.screened(d/'g.png',d/'o.png',600,600,[.5,.5],{'dot':dot,'steps':5,'angle':45},scale)
        a=np.asarray(Image.open(f).convert('L'),float); want=round((1-grey/255)*5)/5
        s=np.asarray(Image.fromarray(a.astype('uint8')).resize((240*scale//1,240*scale//1) if 0 else (int(a.shape[1]/2.5),)*2,Image.LANCZOS),float)[20:-20,20:-20]
        print(grey,dot,scale,'want %.2f got %.3f bit %.3f soft-pixels %.2f shrink-std %.1f'%(want,1-a.mean()/255,(a<128).mean(),((a>8)&(a<247)).mean(),s.std()))
print('line of w px at 1600 wide shown at 1080 and 720: darkest value')
for w in (1,1.5,2,3,4,5):
    im=np.full((64,1600*4),255,'uint8')
    for k in range(100,6300,137): im[:,k:k+int(w*4)]=0
    base=Image.fromarray(im).resize((1600,64),Image.BOX)
    print(w,[int(np.median([np.asarray(base.resize((W,64),Image.LANCZOS))[30][int((k+w*2)/4*W/1600)-2:int((k+w*2)/4*W/1600)+3].min() for k in range(100,6300,137)])) for W in (1080,720)])
print('black, middle, white share of panels')
for p in sorted(pathlib.Path('D:/Media/projects').glob('*manga/panels/001-*-v1.png'))[:14]:
    a=np.asarray(Image.open(p).convert('L').resize((400,400)),float)/255
    print(p.parent.parent.name,p.stem,'black %.2f middle %.2f white %.2f'%((a<.3).mean(),((a>=.3)&(a<=.8)).mean(),(a>.8).mean()))
