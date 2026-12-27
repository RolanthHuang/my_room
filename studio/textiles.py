# Cut-and-sewn surfaces parameterised in metres. No photo planes.
from numpy import sin as sn, cos as cs, exp as ex, abs as ab
def sat(u):return np.clip(u,0,1)
def step(u):
    q=sat(u)
    return q*q*(3-2*q)
def gauss(q):return ex(-q*q)
def stack(*a):return np.stack(np.broadcast_arrays(*a),axis=-1)
def net(n,m,a=0,b=1,c=0,d=1):return np.meshgrid(np.linspace(a,b,n),np.linspace(c,d,m),indexing='ij')
def thick(o,depth):
    md=o.modifiers.new('布厚','SOLIDIFY');md.thickness=depth;md.offset=-1
    return o
curtain=mat('煙灰褐遮光簾','#999083',.77,0,'fabric',.26,3.1)
thread=mat('窗簾縫線','#988877',.79)
def drapes():
    g='窗簾'
    box('天花滑軌',-.12,2.222,-2.568,2.76,.022,.028,trim,.004,g)
    for s in [-1,1]:
        u,t=net(184,78)
        # compressed upper pinch pleats, variable amplitude and phase down the drop
        end=step((t-.59)*2.45)
        top=gauss((t-.041)*15)
        v=u*2*pi*8+1.1*(s+1)+.36*sn(u*13)+.21*sn(8*t+u*7)+.11*sn(t*14+u*24)
        amp=.039+.009*sn(14*u+2*t)+.005*sn(27*u-1)-.013*top
        inner=(.782-.06*end if s>0 else .787-.005*end)
        width=.55-.065*t if s<0 else .57-.232*end-.056*t
        x=-.12+s*(inner+width*u+.009*sn(v-.4)+.012*sn(t*4+u*5)+.007*sn(u*27)*t)
        y=2.212-(2.198+.006*cs(28*u)+.004*sn(v-.3))*t-.005*sn(v)**2
        z=-2.558+amp*(sn(v)+.19*sn(2*v-.53))+.009*sn(u*23+t*4)+.01*top*cs(v*3)
        if s>0:z-=.052*end+.008
        else:z-=.058*step((t-.28)*6)*step((u-.53)*6)
        xyz=stack(x,y,z)
        o=grid('三摺落地遮光簾',xyz,stack(u*1.48,t*2.20),curtain,g,s>0)
        thick(o,.0025)
        for p in [0,1,-2,-1]:tube('縱向捲邊',xyz[p],.0012,thread,g)
        for p in [4,5,-3,-2]:tube('鎖邊線',xyz[:,p,:]+[0,0,.0013],.00075,thread,g,sides=5)
        for p in range(8):
            xx=-.12+s*(.785+(p+.45)*.069)
            box('簾鉤',xx,2.208,-2.563,.008,.029,.009,white,.001,g)
    # Lacquered returns seal the photographed opening at the corners.
    for x in [-1.04,.795]:box('窗洞內緣',x,1.13,-2.726,.068,2.181,.09,frame,.001,'窗框')
    box('窗楣側框',-.12,2.174,-2.747,1.84,.07,.052,frame,.002,'窗框')
    for x in [-2.123,2.108]:box('牆角封口',x,1.325,-2.696,.076,2.65,.04,wall,0,'原室')
drapes()
# Shallow wooden shelving headboard behind the original 1.88 m mattress.
g='床頭'
for z in [-.765,.835]:
    box('床頭側柱',2.075,.525,z,.075,1.05,.065,oak,.006,g)
for z in [-.545,.613]:
    box('床頭分格',2.064,.838,z,.073,.397,.019,oak,.002,g)
for y in [.70,.89,1.035]:
    o=box('床頭橫板',2.06,y,.035,.048,.13,1.63,oak,.005,g);o.rotation_euler.y=-.10
box('床頭層板',2.054,1.106,.035,.123,.023,1.65,oak,.003,g)
box('床頭收納層板',2.036,.815,.035,.128,.018,1.62,oak,.002,g)
pillowmat=mat('暖白棉枕','#ece7dc',.78,0,'fabric',.23,4.25)
gingham=mat('煙灰格子枕套','#a6a7a3',.81,0,'plaid',.18,4.0)
sage=mat('鼠尾草水洗棉','#848974',.82,0,'pique',.25,3.6)
duvet=mat('米白羽絨被套','#e5ded0',.82,0,'fabric',.21,3.45)
edging=mat('本白滾邊','#d6ccbb',.83,0,'',.17)
olive=mat('苔綠薄毯','#73775b',.89,0,'twill',.30,2.8)
fringe=mat('棉線流蘇','#969778',.95,0,'',.25)
def crumple(x,z,seed,N=36,extent=1):
    # Short asymmetrical pinches; paired valleys and ridges, shallow thread-scale creases.
    rng=np.random.default_rng(seed)
    a=np.zeros_like(x)
    for i in range(N):
        u,v=rng.uniform(-1,1,2)*extent;theta=rng.uniform(0,pi)
        dx=x-u;dz=z-v
        q=cos(theta)*dx+sin(theta)*dz
        width=rng.uniform(.008,.031)
        d=(-sin(theta)*dx+cos(theta)*dz+q*q*rng.uniform(-.52,.52)+.0035*sn(q*24+i))/width
        a+=rng.uniform(.24,.91)*width*(gauss(d)-.52*gauss((d-1.43)*1.11))*gauss(q/rng.uniform(.084,.36))
    return a
def pillow(xc,yc,zc,L,W,H,ang,pitch,twist,seed,material):
    # Shape a pair of convex panels from a pinched seam, with protruding fabric ears.
    u,v=net(78,110,-1,1,-1,1)
    rnd=np.random.default_rng(seed)
    h=(np.maximum(0,(1-u*u)*(1-v*v)))**.53
    x=(L*.5*u)*(1+.060*v**6)+.008*sn(8*v+seed)*u**8
    z=(W*.5*v)*(1+.044*u**8)+.008*sn(u*5+seed)*v**8
    pinch=np.zeros_like(x)
    for i in range(44):
        a,b=(u,v) if i%2 else (v,u)
        b=b*(1 if i%4<2 else -1)
        start=rnd.uniform(-.995,.995)
        dist=(a-start+(1-b)*rnd.uniform(-1,1)+.021*sn(b*11+start*5))/rnd.uniform(.018,.067)
        pinch+=(gauss(dist)-.67*gauss(dist-1.4))*gauss((1-b)/rnd.uniform(.15,.51))*rnd.uniform(.003,.011)
    for side in [1,-1]:
        y=side*H*.5*h+(.011*sn(5*v+seed)+.008*sn(8*u+seed)+.007*sn(v*10+3*u))*((1-h)**2)
        y+=side*pinch*step(h*7)+.005*sn(5*u+2*v)*h
        y+=side*.003*sn(11*u+7*v)*h
        xx=x*cos(pitch)-y*sin(pitch);yy=x*sin(pitch)+y*cos(pitch)
        zz=z*cos(twist)-yy*sin(twist);yy=yy*cos(twist)+z*sin(twist)
        yy=np.maximum(.592,yc+yy)
        xyz=stack(xc+xx*cos(ang)+zz*sin(ang),yy,zc+zz*cos(ang)-xx*sin(ang))
        grid('枕套 '+str(seed),xyz,stack(u*L*.5,v*W*.5),material,'寢具',side==1)
        if side==1:
            pts=np.concatenate([xyz[0,:-1],xyz[:-1,-1],xyz[-1,:0:-1],xyz[:0:-1,0]])
            tube('枕套嵌繩',pts,.002,material,'寢具',True)
pillow(1.776,.694,-.325,.423,.658,.208,.015,.21,-.046,31,pillowmat)
pillow(1.78,.695,.392,.429,.647,.231,-.022,.24,.049,34,pillowmat)
pillow(1.755,.891,.402,.475,.64,.178,.041,.75,.015,43,gingham)
pillow(1.724,.883,-.342,.469,.65,.168,-.015,.78,.04,94,pillowmat)
pillow(1.49,.772,.243,.362,.459,.184,-.205,.891,-.181,37,sage)
def linens():
    # Slightly rumpled fitted sheet, with shallow tension wrinkles at the foot.
    u,v=net(164,125,-1,1,-1,1)
    x=1.105+.906*u;z=.035+.726*v
    y=.5935+.0014*sn(63*x+15*z)*sn(42*z+5*x)+.45*crumple(x-1,z,897,62)
    y+=.0028*sn(x*17+z*32)*cs(x*6-z*4)
    y=np.maximum(.5901,y)-.009*(u**32+v**32)
    grid('床包表面',stack(x,y,z),stack(x,z),sheet,'寢具',True)
    for side in [1,-1]:
        u,v=net(148,65,0,1,0,1)
        x=.2+u*1.813;z=.035+side*(.761+.009*sn(16*u+v*12)*v+.005*cs(13*v+3*u)+.004*sn(32*u+8*v))
        y=.556-v*.28+.004*sn(4*u+6*v)
        z+=side*gauss((u-.21)/.32)*(.011*gauss((v-.76+.46*u)/.052)-.008*gauss((v-.80+.48*u)/.041))
        z-=side*.014*(u**21+(1-u)**21+v**11+(1-v)**9)
        grid('床包拉摺',stack(x,y,z),stack(x,y),sheet,'寢具',side==1)
    # Roll the duvet around measured mattress edges using an arc-length bend.
    def bend(t,r):
        pos=np.minimum(t,0)+r*sn(np.clip(t/r,0,pi/2))
        drop=r*(1-cs(np.clip(t/r,0,pi/2)))+np.maximum(t-r*pi/2,0)
        return pos,drop
    u,v=net(191,210)
    a=-.214+1.49*u+.027*sn(7*v-2)+.011*cs(19*v+1.8*u)+.038*sn(14*v+2*u)*u**5
    b=-.686+1.71*v+.014*sn(a*5+1.2)+.012*sn(a*9+v*14)
    fx,dy=bend(-a,.118)
    fz,dz=bend(b-.705,.127)
    x=.245-fx;z=.740+fz
    y=.658-np.hypot(dy,dz)+.48*np.minimum(dy,dz)
    rip=crumple(a-.6,b,677,124)*.84
    rip+=.009*sn(21*a+9*b+2*cs(b*6))*cs(5*b-4*a)+.006*sn(13*b-6*a)*cs(29*a+8*b)
    rip+=.014*sn(a*8+2*b)*cs(11*b+2*sn(a*5))
    # Rollback at the head and a raised stitched lip at the perimeter.
    rip+=.045*gauss((u-.914+.021*sn(6*b))/.046)+.014*gauss((u-.82+.018*cs(b*9))/.041)
    rip-=.011*gauss((u-.872+.012*sn(b*7))/.016)
    dist=np.minimum.reduce([u*1.52,(1-u)*1.52,1.8*v,1.8*(1-v)])
    rip-=.018*gauss(dist/.021)+.009*gauss((dist-.045)/.009)
    y+=(rip*(1-step(dy*8))*(1-step(dz*8)))
    x-=step(dy*12)*(.014*sn(b*29+3*a)+.006*sn(54*b+2.4*cs(a*8))+.58*rip)
    z+=step(dz*9)*(.017*sn(21*a+2*b)+.011*sn(34*a-4*b)+rip)
    z+=.014*step(dy*11)*step(dz*9);x-=.022*step(dy*11)*step(dz*9)
    xyz=stack(x,y,z)
    duvet_xyz=xyz.copy()
    obj=grid('羽絨被',xyz,stack(a,b),duvet,'寢具',True)
    thick(obj,.031)
    for p in [xyz[:,0],xyz[:,-1],xyz[-1],xyz[0]]:tube('被沿',p,.0032,edging,'寢具')
    # A loosely folded moss coverlet across the foot, with individual twisted ends.
    u,v=net(105,202)
    a=.024+.477*u+.021*sn(5*v+1.45)+.012*cs(14*v+1.8*u)-.071*v
    b=-.58+1.818*v+.029*sn(7*u+1.2)+.018*cs(4*u+v*12)
    folds=crumple(a-.3,b,254,67)*.64
    folds+=.013*cs(24*a+cs(7*b*1.3))+.009*sn(57*a+2.1*sn(8*b)+3*b)+.007*sn(32*b+5*a)*sn(a*14+b)
    folds+=.012*gauss((u-.84+.045*sn(11*b))/.078)+.004*sn(120*a+sn(18*b))*cs(b*8)
    # Use the duvet as the support surface. Sweep a rounded continuous section over the return.
    # The coverlet follows the duvet until the last section, then falls under gravity.
    def lookup(arr,tx,tz):
        tx=np.clip(tx,0,len(arr)-1.001);tz=np.clip(tz,0,arr.shape[1]-1.001)
        i=tx.astype(np.int32);j=tz.astype(np.int32)
        return (arr[i,j]*(1-tx+i)+arr[i+1,j]*(tx-i))*(1-tz+j)+(arr[i,j+1]*(1-tx+i)+arr[i+1,j+1]*(tx-i))*(tz-j)
    # Parameterise by the same cloth coordinates, permitting a continuous bend and a free end.
    iu=30+60*u+2.6*cs(4*v+3*u)+1.6*sn(13*v+u)-4*v
    jv=9+237*v+2.1*cs(7*u+14*v)+2.8*sn(4*u+3*v)
    x,y,z=[lookup(duvet_xyz[:,:,i],iu,np.minimum(jv,201.)) for i in range(3)]
    delta=.030+.77*folds+.007*sn(v*8+u*7)
    delta=np.maximum(delta,.014)+.004
    # The skirt curves outward around the convex part of the duvet.
    angle=step((jv-158)/34)*pi*.5
    y+=delta*cs(angle)
    z+=(delta+.020)*sn(angle)
    t=np.maximum(0,jv-201)*.00705
    x+=t*(.042*cs(u*17)-.081)
    y-=t*(.82+.046*cs(u*12))
    z+=.018*sn(t*13+u*18)*step(t*6)
    xyz=stack(x,y,z)
    obj=grid('針織薄毯',xyz,stack(a,b),olive,'寢具',True)
    thick(obj,.016)
    for p in [xyz[:,0],xyz[:,-1],xyz[-1],xyz[0]]:tube('羅紋滾邊',p,.0038,olive,'寢具')
    for i,p in enumerate(xyz[:,-1]):
        length=.03+rand.random()*.022
        q=rand.uniform(-.007,.007)
        pts=[p+[q*t+.001*sn(8*t+i),-t*length,.004*sn(3*t+i)+.002*t] for t in np.linspace(0,1,9)]
        tube('棉紗流蘇',pts,.0015,fringe,'寢具',sides=5)
linens()
