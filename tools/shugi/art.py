import numpy as np,cv2
from PIL import Image
def load(k):
    im=Image.open(f'cut/{k}.png'); a=np.asarray(im.resize((im.width*2,im.height*2),3)).astype(np.float32).copy()
    al=a[...,3]; al[al<18]=0; return a
def pm(a): b=a.copy(); b[...,:3]*=b[...,3:]/255; return b
def un(b): b=b.copy(); m=b[...,3:]/255; b[...,:3]=np.where(m>0.01,b[...,:3]/np.maximum(m,.01),0); return np.clip(b,0,255)
def remap(a,mx,my): return un(cv2.remap(pm(a),mx.astype(np.float32),my.astype(np.float32),cv2.INTER_CUBIC,borderValue=0))
def XY(a): h,w=a.shape[:2]; return np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
sm=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1))
def bulge(a,cx,cy,rx,ry,k):   # k>0 magnify, <0 pinch
    X,Y=XY(a); dx=(X-cx)/rx; dy=(Y-cy)/ry; r=np.sqrt(dx*dx+dy*dy); f=1-k*(1-sm(r)); f=np.where(r<1,f,1)
    return remap(a,cx+(X-cx)*f,cy+(Y-cy)*f)
def jaw(a,cx,hw,src,shift):   # per column vertical stretch
    h,w=a.shape[:2]; X,Y=XY(a); my=Y.copy()
    for x in range(max(0,int(cx-hw)),min(w,int(cx+hw))):
        t=1-abs(x-cx)/hw; wt=float(sm(np.array(t*1.5))); out=np.array(src,float)+np.array(shift,float)*wt
        my[:,x]=np.interp(np.arange(h),np.r_[0,out,h],np.r_[0,src,h])
    return remap(a,X,my)
def lid(a,cx,cy,rx,ry,patch,ang=0,part=1.0,smile=True):
    """cover the eye with skin taken from patch=(x,y,w,h), Poisson-blended, then draw the lash line"""
    x,y,w,h=patch; rx2,ry2=rx+7,ry+7
    p=cv2.resize(a[y:y+h,x:x+w,:3],(2*rx2,2*ry2),interpolation=cv2.INTER_CUBIC)
    if part<1:
        mask=np.zeros((2*ry2,2*rx2),np.uint8); cv2.ellipse(mask,(rx2,ry2),(rx2-1,ry2-1),0,0,360,255,-1)
        yy,xx=np.mgrid[0:2*ry2,0:2*rx2]; mask[(yy-2*ry2*part)-(xx-rx2)*np.tan(np.radians(ang))>0]=0
    else:
        mask=np.zeros((2*ry2,2*rx2),np.uint8); cv2.ellipse(mask,(rx2,ry2),(rx2-1,ry2-1),0,0,360,255,-1)
    base=a[...,:3].astype(np.uint8).copy(); X0,Y0=int(cx-rx2),int(cy-ry2); H,W=base.shape[:2]
    # shaded lid: ring colour around the eye + scaled detail
    ring=np.zeros((H,W),np.uint8); cv2.ellipse(ring,(int(cx),int(cy)),(rx+14,ry+14),0,0,360,255,-1); cv2.ellipse(ring,(int(cx),int(cy)),(rx+7,ry+7),0,0,360,0,-1); ring[a[...,3]<250]=0
    col=np.median(base[ring>0],0); det=p-cv2.GaussianBlur(p,(0,0),9)
    yy=np.linspace(-1,1,2*ry2)[:,None,None]; xx=np.linspace(-1,1,2*rx2)[None,:,None]
    fill=np.clip(col*(1.02-.16*yy*np.abs(yy)-.12*xx*xx)+det*.9,0,255)
    m=cv2.GaussianBlur(mask.astype(np.float32)/255,(0,0),1.6)[...,None]
    o=a.copy(); x1=max(0,-X0); x2=min(2*rx2,W-X0); sl=(slice(Y0,Y0+2*ry2),slice(X0+x1,X0+x2))
    o[sl][...,:3]=o[sl][...,:3]*(1-m[:,x1:x2])+fill[:,x1:x2]*m[:,x1:x2]
    # lash
    L=np.zeros((H,W),np.uint8)
    if part>=1:
        pts=[(int(cx+t*rx*1.02),int(cy+ry*.18+(-1 if smile else 1)*ry*.42*(1-t*t)+(0 if not smile else ry*.2))) for t in np.linspace(-1,1,24)]
    else:
        pts=[(int(cx+t*rx*.98),int(Y0+2*ry2*part+t*rx*np.tan(np.radians(ang)))) for t in np.linspace(-1,1,24)]
    cv2.polylines(L,[np.array(pts)],False,255,7 if part>=1 else 6,cv2.LINE_AA); l=cv2.GaussianBlur(L.astype(np.float32)/255,(0,0),1)[...,None]
    o[...,:3]=o[...,:3]*(1-l)+np.array([38,48,22])*l
    return o
def mouth(a,cx,hw,top,bot,yc,tilt=0,teeth=1):
    """paint a round, friendly mouth: upper edge top(x), lower edge bot(x) given at centre, corners at yc"""
    h,w=a.shape[:2]; K=3
    x0,x1=int(cx-hw),int(cx+hw); t=np.linspace(-1,1,60); xs=cx+t*hw
    up=yc+(top-yc)*(1-np.abs(t)**2.2)+tilt*t; lo=yc+(bot-yc)*np.sqrt(np.clip(1-t*t,0,1))**.9+tilt*t
    poly=np.r_[np.c_[xs,up],np.c_[xs[::-1],lo[::-1]]]
    M=np.zeros((h*K,w*K),np.uint8); cv2.fillPoly(M,[np.round(poly*K).astype(np.int32)],255); m=cv2.resize(M,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    X,Y=XY(a); v=np.clip((Y-top)/(bot-top),0,1)[...,None]
    col=np.array([58,14,20.])*(1-v)+np.array([112,34,42.])*v
    T=np.zeros((h*K,w*K),np.uint8); cv2.ellipse(T,(int(cx*K),int((bot+(bot-top)*.06)*K)),(int(hw*.62*K),int((bot-top)*.5*K)),0,0,360,255,-1)
    tm=cv2.GaussianBlur(cv2.resize(T,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),1.5)
    sh=np.clip(1.12-.35*np.abs((X-cx)/(hw*.62))**2-.5*np.exp(-((X-cx)/4)**2)*.35,0,1.2)[...,None]
    col=col*(1-tm[...,None])+np.array([206,112,120.])*sh*tm[...,None]
    if teeth:
        D=np.zeros((h*K,w*K),np.uint8)
        for q in (-.72,-.5,-.27,.27,.5,.72):
            x=cx+q*hw; y=yc+(top-yc)*(1-abs(q)**2.2)+tilt*q; cv2.ellipse(D,(int(x*K),int(y*K)),(int(hw*.075*K),int(hw*.13*K)),0,0,360,255,-1)
        d=cv2.resize(D,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)[...,None]/255; col=col*(1-d)+np.array([246,238,214.])*d
    E=np.zeros((h*K,w*K),np.uint8); cv2.polylines(E,[np.round(poly*K).astype(np.int32)],True,255,5*K,cv2.LINE_AA)
    e=cv2.GaussianBlur(cv2.resize(E,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),1.2)[...,None]*.85
    o=a.copy(); m=m[...,None]; o[...,:3]=o[...,:3]*(1-m)+col*m; o[...,:3]=o[...,:3]*(1-e)+np.array([74,62,30.])*e; return o
S={}
def save(n,a,scale=1.0,q=86):
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA')
    if scale!=1: im=im.resize((round(im.width*scale),round(im.height*scale)),3)
    im.save(f'out/{n}.webp',quality=q,alpha_quality=90,method=5); S[n]=im
# ---- sitting (kitchen)
s=load('sit'); s=np.pad(s,((40,0),(0,0),(0,0))); O=40     # headroom
eL=(351,192+O,36,48); eR=(581,198+O,40,52); P=(330,100+O,70,60); MY=357+O
op=jaw(s,455,170,[300+O,335+O,376+O,408+O,600+O],[0,-14,66,72,0])
wd=jaw(s,455,185,[230+O,330+O,378+O,412+O,700+O],[0,-34,112,120,0])
op=mouth(op,455,112,328+O,446+O,346+O); wd=mouth(wd,455,124,302+O,500+O,340+O)
both=lambda a,**k: lid(lid(a,*eL,P,**k),*eR,P,**{**k,'ang':-k.get('ang',0)})
puff=bulge(bulge(bulge(s,455,MY,150,60,-.55),300,300+O,120,120,.42),628,300+O,120,120,.42)
X,Y=XY(s); w=np.exp(-((X-455)/95)**2*.5)*0; 
def frown(a):
    X,Y=XY(a); t=(X-455)/150; wt=(1-sm(np.abs(t)))*0+1; reg=(1-sm(np.abs(Y-(345+O))/95))*(1-sm((np.abs(t)-.75)/.6))
    d=(-34*(1-t*t)+22)*reg   # centre up, corners down
    return remap(a,X,Y-d)
fr=frown(bulge(bulge(bulge(s,455,MY,165,75,-.62),300,300+O,110,110,.35),628,300+O,110,110,.35))
big=bulge(bulge(s,351,192+O,80,90,.42),581,198+O,80,90,.42)
for n,a in dict(sit=s,sit_open=op,sit_wide=wd,sit_blink=both(s),sit_puff=both(puff,smile=False),sit_hurt=both(fr,part=.40,ang=-20),sit_big=mouth(jaw(big,455,140,[300+O,335+O,376+O,408+O,560+O],[0,-8,44,48,0]),455,62,336+O,420+O,362+O,teeth=0),sit_laugh=both(op),sit_roar=both(wd)).items(): save(n,a,.8)
# ---- running (fair)
r=load('run'); candy=r.copy(); X,Y=XY(r)
cand=(X>800)&(Y<548)&~((X<806)&(Y>420)); candy[~cand]=0
r0=r.copy(); r0[(X>800)&(Y<526)]=0; r0[(X>795)&(X<852)&(Y>622)]=0; r0[(X>842)&(Y<548)]=0
ys,xs=np.where(candy[...,3]>10); save('candy',candy[ys.min():ys.max()+1,xs.min():xs.max()+1],.6)
r0=r0[60:,:930]; r=r[60:]
e=(563,200,42,42); PR=(600,170,60,50)
save('run',r0,.7); save('run_blink',lid(r0,*e,PR),.7); save('run_big',bulge(r0,563,200,95,95,.42),.7)
save('run_wide',jaw(r0,680,130,[215,250,300,340,520],[0,-14,40,46,0]),.7)
# ---- backpack
b=load('bag'); X,Y=XY(b); H,W=b.shape[:2]
edge=np.interp(np.arange(H),[0,150,370,600,800,930,1000,1016],[832,832,808,818,826,812,770,740])[:,None]
handm=(X>786)&(Y>362)&(Y<625); skin=(b[...,0]>b[...,1]*1.12)&(b[...,0]>70)
b2=b.copy()
navy=np.array([52,62,96.]); pink=np.array([186,52,98.])
# rebuild the strip the hand covered
hs=handm&(X>793-(Y>560)*-60)
rim=np.interp(np.arange(H),[340,370,600,660],[796,798,806,812])[:,None]
pw=(X>740)&(Y>552)&(Y<624)
strip=(X>rim-7)&(Y>355)&(Y<645)&~pw
for c in range(3): b2[...,c]=np.where(strip,np.where(np.abs(X-rim)<6,pink[c],navy[c]*(1-.02*(X-rim))),b2[...,c])
b2[...,3]=np.where(strip,255,b2[...,3]); 
b2[...,3]*=np.clip(edge-X,0,1)
shade=1-.45*np.exp(-np.clip(edge-X,0,999)/16)*(Y>640); b2[...,:3]*=shade[...,None]
# Shugi alone
pk=np.asarray(Image.open('cut/peek.png').resize((552,500),3)).astype(np.float32); full=np.zeros_like(b); full[170:670,280:832]=pk
full[...,3][full[...,3]<40]=0
bad=(X>793)&(Y<556); full[bad]=0
# empty bag: paint a dark inside behind him
m=(cv2.dilate((full[...,3]>8).astype(np.uint8),np.ones((13,13)))>0)|((Y>355)&(Y<610)&(X>770)&(X<rim-6))
op_=np.zeros((H,W),np.uint8); cv2.fillPoly(op_,[np.array([(318,632),(314,520),(328,420),(352,332),(402,262),(462,217),(560,193),(660,198),(728,236),(773,300),(792,380),(800,500),(804,612),(640,618),(430,630)])],1); m=m|(op_>0)
emp=b2.copy(); t=np.clip((Y-200)/420,0,1); ins=np.stack([44-16*t,46-17*t,58-20*t],-1)+np.random.default_rng(1).normal(0,2.2,(H,W,1))
lidc=np.stack([150+0*X,154+0*X,172+0*X],-1)
ledge=np.interp(np.arange(W),[300,360,430,500,560,640,740,832],[640,626,622,622,618,612,608,606])[None,:]
fillc=np.where((Y>ledge)[...,None],lidc*(1-.25*np.exp(-(Y-ledge)/9))[...,None],ins)
mm=cv2.GaussianBlur(m.astype(np.float32),(0,0),2.5)[...,None]*(b2[...,3:]>0); mm=np.where(((X>rim-6)&(Y>300))[...,None],0,mm)
emp[...,:3]=emp[...,:3]*(1-mm)+fillc*mm
def hue(a,d,sat=1):
    h=cv2.cvtColor(np.clip(a[...,:3],0,255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(np.float32); h[...,0]=(h[...,0]+d)%180; h[...,1]=np.clip(h[...,1]*sat,0,255)
    o=a.copy(); o[...,:3]=cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2RGB); return o
for i,(d,q) in enumerate([(0,1.15),(35,1.2),(95,1.2),(140,1.15)]): save(f'bag{i}',hue(emp,d,q),.5)
pe=(602,445,38,38); fe=(766,438,15,24); PP=(640,400,60,44)
sv=lambda n,a: save(n,a[170:670,280:],.6)
sv('peek',full); sv('peek_blink',lid(lid(full,*pe,PP),*fe,PP)); sv('peek_big',bulge(bulge(full,602,445,85,85,.42),766,438,34,45,.35))
sv('peek_open',lid(lid(jaw(full,660,130,[500,545,572,592,625],[0,-34,-6,8,0]),*pe,PP),*fe,PP))
# ---- backdrops
two=np.asarray(Image.open('img/two.webp').convert('RGB'))
def plate(name,x0,x1,y0,y1,cut,cx,cy,blur,W=1400,extra=None):
    im=two[y0:y1,x0:x1].copy(); al=np.asarray(Image.open(f'cut/{cut}.png'))[...,3]; mk=np.zeros(im.shape[:2],np.uint8)
    oy,ox=cy-y0,cx-x0; mk[oy:oy+al.shape[0],ox:ox+al.shape[1]]=(al[:mk.shape[0]-oy,:mk.shape[1]-ox]>8)*255
    if extra is not None: extra(mk)
    mk=cv2.dilate(mk,np.ones((17,17))); im=cv2.inpaint(im,mk,9,cv2.INPAINT_TELEA)
    soft=cv2.GaussianBlur(im,(0,0),14); g=cv2.GaussianBlur(mk.astype(np.float32)/255,(0,0),6)[...,None]; im=im*(1-g)+soft*g
    im=cv2.resize(im.astype(np.float32),(W,round(W*im.shape[0]/im.shape[1])),interpolation=cv2.INTER_CUBIC); im=cv2.GaussianBlur(im,(0,0),blur)
    im=np.clip((im-128)*1.02+138,0,255); p=Image.fromarray(im.astype(np.uint8)); p.save(f'out/{name}.webp',quality=80,method=5); S[name]=p.convert('RGBA')
def ex(mk): mk[330:,330:800]=np.maximum(mk[330:,330:800],0)
plate('kitchen',1014,1982,17,547,'sit',1280,60,3.2); plate('fair',14,981,17,547,'run',185,20,3)
cl=np.zeros((900,1400,3),np.float32); yy=np.linspace(0,1,900)[:,None,None]; cl[:]=np.array([238,232,220.])-yy*22
def R(x,y,w,h,c): cv2.rectangle(cl,(x,y),(x+w,y+h),c,-1)
R(40,60,250,300,(66,112,108)); R(62,82,206,256,(238,200,84))
for i,c in enumerate([(236,120,120),(120,180,220),(255,255,255),(150,200,140)]): R(82+(i%2)*92,102+(i//2)*116,78,96,c)
for i,c in enumerate([(246,190,200),(180,214,236),(250,226,160),(190,222,180)]): R(420+i*150,90+(i%2)*26,118,160,c); R(440+i*150,112+(i%2)*26,78,70,tuple(int(v*.86) for v in c))
cv2.circle(cl,(1230,330),105,(120,184,220),-1); cv2.ellipse(cl,(1200,300),(46,34),20,0,360,(140,190,120),-1); cv2.ellipse(cl,(1265,370),(34,44),0,0,360,(140,190,120),-1); R(1222,430,16,60,(150,110,70))
R(0,480,1400,30,(196,150,104)); 
for i in range(16): R(20+i*62,392+(i*37)%30,44,90-(i*37)%30,[(222,96,96),(96,160,200),(240,190,80),(120,180,120),(170,120,190)][i%5])
R(0,510,1400,110,(226,206,178))
g=np.linspace(0,1,280)[:,None,None]; cl[620:]=np.array([204,158,110.])*(1-g*.22)+np.random.default_rng(3).normal(0,5,(280,1,1))
cl=np.clip(cv2.GaussianBlur(cl,(0,0),9),0,255).astype(np.uint8); Image.fromarray(cl).save('out/class.webp',quality=80,method=5); S['class']=Image.fromarray(cl).convert('RGBA')
z=Image.new('RGB',(1500,1000),(255,150,220))
for i,n in enumerate(['sit_open','sit_wide','sit_big','sit_hurt','sit_laugh','sit_puff']):
    t=S[n].crop((190,0,570,400)); z.paste(t,((i%3)*500,(i//3)*500),t)
z.save('cut/zoom.png')
# contact sheet
names=[n for n in S]; W=6; T=260; sh=Image.new('RGB',(W*T,((len(names)+W-1)//W)*T),(255,150,220))
for i,n in enumerate(names):
    t=S[n].copy(); t.thumbnail((T-6,T-6)); sh.paste(t,((i%W)*T,(i//W)*T),t)
sh.save('cut/art.png'); print(names)
