"""Make Vortex 2.x from the 7.4.4 base. usage (from this repo root, with the Vortex-Releases clone beside it): build2.py keystore password version"""
import sys,os,re,glob,json,struct,hashlib,subprocess,tempfile,colorsys
from PIL import Image
NEW=sys.argv[3];t=tempfile.mkdtemp();dec=t+'/d';run=lambda *c:subprocess.run(c,check=True,capture_output=True)
run('apktool','d','-r','-f','-o',dec,'../Vortex-Releases/android/7.4.4/Vortex.apk')
h=open('source/android.html').read();h,n=re.subn(r'Vortex \d+(\.\d+)+(?=</div>)','Vortex '+NEW,h);assert n==1
open(dec+'/assets/index.html','w').write(h)
def sub(f,a,b):
    s=open(f).read();assert a in s,(f,a);open(f,'w').write(s.replace(a,b))
S=dec+'/smali/lk/vortex/app/'
for f in glob.glob(S+'*.smali'):
    s=open(f).read().replace('"7.4.4"',f'"{NEW}"').replace('"lk.vortex.app.files"','"lk.vortex.two.files"');open(f,'w').write(s)
sub(S+'Update.smali','"android/versions.json"','"android/versions.json"');sub(S+'Update.smali','Cypher8426/Vortex-Releases/main/','Cypher8426/vortex-2.0-release/main/');sub(S+'Update.smali','"6.9.2"', '"2.0.0"')
for f in glob.glob(dec+'/res/mipmap*/icon.png'):
    im=Image.open(f).convert('RGBA');px=im.load()
    for x in range(im.width):
        for y in range(im.height):
            r,g,b,a=px[x,y];l=(r*3+g*6+b)/10/255
            px[x,y]=(int(120+135*l),int(8+220*max(0,l-.4)),int(16+220*max(0,l-.4)),a)
    im.save(f)
m=dec+'/AndroidManifest.xml';d=bytearray(open(m,'rb').read())
size,n,_,flags,ss=struct.unpack_from('<IIIII',d,12);S_=[]
for off in struct.unpack_from('<%dI'%n,d,36):
    q=8+ss+off;l=struct.unpack_from('<H',d,q)[0];S_.append(d[q+2:q+2+2*l].decode('utf-16le'))
for a,b in {'lk.vortex.app':'lk.vortex.two','lk.vortex.app.files':'lk.vortex.two.files','.MainActivity':'lk.vortex.app.MainActivity','.Files':'lk.vortex.app.Files','Vortex':'Vortex 2.0','7.4.4':NEW}.items():
    S_[S_.index(a)]=b
blob=bytearray();offs=[]
for s in S_:offs.append(len(blob));blob+=struct.pack('<H',len(s))+s.encode('utf-16le')+b'\0\0'
blob+=bytes(-len(blob)%4)
pool=struct.pack('<HHIIIIII',1,28,28+4*n+len(blob),n,0,flags,28+4*n,0)+struct.pack('<%dI'%n,*offs)+blob
rest=bytes(d[8+size:]);c=struct.pack('<HBBI',8,0,0x10,10924);assert rest.count(c)==1;rest=rest.replace(c,struct.pack('<HBBI',8,0,0x10,20000+int(NEW.replace('.',''))))
out=bytearray(d[:8]+pool+rest);struct.pack_into('<I',out,4,len(out));open(m,'wb').write(out)
run('apktool','b','-o',t+'/u.apk',dec);run('zipalign','-f','4',t+'/u.apk',t+'/a.apk')
path=f'android/{NEW}/Vortex.apk'
run('apksigner','sign','--ks',sys.argv[1],'--ks-pass','pass:'+sys.argv[2],'--v4-signing-enabled','false','--out',path,t+'/a.apk')
b=open(path,'rb').read()
j=json.load(open('android/versions.json'))['versions'] if os.path.exists('android/versions.json') else []
json.dump({'versions':[{'version':NEW,'file':path,'sha256':hashlib.sha256(b).hexdigest(),'size':len(b)}]+[v for v in j if v['version']!=NEW]},open('android/versions.json','w'),indent=1)
