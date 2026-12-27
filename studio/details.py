# A few removable still-life accents, outside all measured furniture bounds.
g='生活細節'
ceram=mat('白砂陶','#eae5d5',.52,0,'stone')
coffee=mat('咖啡釉','#69473b',.34,0,'stone')
soil=mat('土壤','#382d26',.99,0,'stone')
sprig=mat('枝條','#494530',.86)
leaves=[mat('葉面 '+str(i),hex,.42,0,'stone') for i,hex in enumerate(['#637142','#85904c','#475934','#354e27','#536428','#94a364'])]
def pot(x,y,z,r,h):
    u,t=net(72,22,0,2*pi,0,1)
    radius=r*(.75+.25*t+.05*sn(t*pi)+.025*gauss((t-.94)/.042))
    grid('霧陶花器',stack(x+radius*sn(u),y+t*h,z+radius*cs(u)),stack(u*r,t*h),ceram,g)
    cylinder('土',x,y+h-.008,z,r*.98,.01,soil,g)
    tube('器皿口沿',[(x+r*sin(a),y+h,z+r*cos(a)) for a in np.arange(72)*2*pi/72],.004,ceram,g,True)
    base=np.array([x,y+h,z])
    for j in range(13):
        phase=rand.uniform(0,6.28)
        span=rand.uniform(.063,.196)
        height=rand.uniform(.22,.43)
        a=np.linspace(0,1,16)
        xyz=base+stack(span*(.22+.78*a**1.6)*sn(phase+.28*a),height*a-.01,span*(.21+.8*a**1.25)*cs(phase+.28*a))
        tube('小枝',xyz,.00145,sprig,g,sides=5)
        for k in range(4,16,2):
            p=xyz[k]
            angle=phase+rand.uniform(-1.3,1.3)+(k%4-1)*1.2
            length=rand.uniform(.048,.099)
            wid=length*rand.uniform(.18,.32)
            rise=rand.uniform(-.4,1.28)
            u,v=net(10,5,0,1,-1,1)
            wing=wid*(np.maximum(0,sn(u*pi))**.83)*v
            pts=p+stack(length*u*cs(angle)-wing*sn(angle),length*(u*rise-.63*u*u)+.006*sn(pi*u)*v**2+.004*v*u,length*u*sn(angle)+wing*cs(angle))
            grid('小葉',pts,stack(u,v),rand.choice(leaves),g)
pot(-1.853,.961,-1.173,.085,.138)
# Small reading light, with a spun shade, fabric cable and brass collar.
brass=mat('霧黃銅','#c09c60',.31,.79)
lamp=mat('琥珀燈罩','#fff0de',.36,glow=.41)
def reading(x,y,z):
    cylinder('燈座',x,y+.012,z,.093,.024,ceram,g,edge=.006)
    cylinder('燈桿',x,y+.119,z,.009,.218,brass,g,edge=.001)
    cylinder('開關',x-.045,y+.032,z+.034,.011,.017,brass,g,edge=.0015)
    u,t=net(92,36,0,2*pi,0,pi/2)
    a=.126*cs(t)
    dome=grid('蘑菇閱讀燈',stack(x+a*sn(u),y+.219+.114*sn(t),z+a*cs(u)),stack(u,t),lamp,g)
    thick(dome,.003)
    tube('黃銅包邊',[(x+.126*sin(a),y+.219,z+.126*cos(a)) for a in np.arange(86)*2*pi/86],.0015,brass,g,True)
    tube('編織線',[(x+.12*t,y+.004,z+.13*t+.02*sin(6*t)) for t in np.linspace(0,1,29)],.002,oakdark,g)
reading(1.596,.789,1.099)
papers=mat('紙張','#eeebdd',.81)
linen=mat('精裝書脊','#616a58',.82,0,'fabric',.13,4.0)
red=mat('陶土書脊','#b06b4c',.69)
def book(x,y,z,w,h,d,m,angle):
    for v in [-1,1]:
        o=box('書封',x,y+h/2+v*h*.5,z,w,.0025,d,m,.001,g);o.rotation_euler.z=angle
    o=box('書頁',x,y+h/2,z,w-.006,h-.001,d-.007,papers,.001,g);o.rotation_euler.z=angle
    o=box('書脊',x-w*.49*cos(angle),y+h/2,z+w*.49*sin(angle),.004,h,d,m,.0015,g);o.rotation_euler.z=angle
    for i in range(4):
        off=d*(.26-.034*i)
        o=box('燙金',x-w*.505*cos(angle)+off*sin(angle),y+h/2,z+w*.505*sin(angle)+off*cos(angle),.001,h*.52,.002,brass,0,g);o.rotation_euler.z=angle
book(1.508,.792,1.534,.167,.026,.233,linen,.14)
book(1.502,.822,1.535,.146,.021,.217,coffee,-.071)
book(-1.89,.547,-1.105,.232,.037,.293,red,.068)
book(-1.895,.588,-1.105,.214,.028,.282,linen,-.12)
# Gasket lip along the open refrigerator and front shelf stops.
for y in [.27,.60,.94]:box('擱板收口',-1.61,y,-2.075,.516,.021,.013,white,.003,g)
for x in [-1.868,-1.352]:box('冰箱膠條',x,.62,-2.045,.013,1.20,.009,gray,.003,g)
for y in [.026,1.213]:box('冰箱膠條',-1.61,y,-2.045,.517,.012,.009,gray,.003,g)
