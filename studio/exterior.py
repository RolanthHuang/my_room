"""Photo study in metres. Exterior distances are inferred, interior locked separately."""
def build_outside():
    rng=random.Random(317)
    storey=3
    ground=-6.76
    edge=-4.61
    opposite=-24.9
    balcony='三樓生活陽台'
    street='對街與巷口'
    outer=mat('陽台鋁料','#263331',.38,.29)
    satin=mat('陽台銀灰烤漆','#a3b3b4',.27,.38)
    lining=mat('陽台壓條','#152120',.67)
    slab=mat('陽台水泥','#c8c6b9',.79,kind='stone')
    tile=mat('止滑磚','#96998e',.58,kind='stone')
    grout=mat('陽台磚縫','#595e57',.82)
    enamel=mat('洗衣機白漆','#e2ece6',.31,.08)
    fan=mat('通風扇烤漆','#566f66',.52)
    blade=mat('舊扇葉','#979b86',.6)
    panel=mat('陽台霧面夾膠','#b8cbc5',.61,glow=.583)
    milk=mat('側窗反光','#e5dcd9',.59,glow=.67)
    cyan=mat('採光罩','#56c5bc',.39,glow=1.59)
    def near(n,x,y,z,w,h,d,m,r=0):
        return box(n,x,y,z,w,h,d,m,r,balcony)
    def rod(n,a,b,r=.01,m=satin):
        return tube(n,[a,b],r,m,balcony,sides=12)
    def wheel(n,x,y,z,r,h,m,axis='z'):
        return cylinder(n,x,y,z,r,h,m,balcony,36,.0015,axis)
    # The tiled service balcony runs between the two separate sliding window tracks.
    near('陽台樓板',-.055,-.107,-3.665,3.54,.124,2.01,slab)
    near('生活陽台地坪',-.055,-.036,-3.68,3.54,.018,1.92,tile)
    near('左推拉窗中橫料',-.57,.947,-2.687,.885,.047,.034,outer,.002)
    near('門扇貼紙',-.723,1.962,-2.675,.04,.074,.003,mat('標籤紙','#b28e49'))
    for x in np.arange(-1.72,1.68,.3):near('磚縫',x,-.0268,-3.68,.003,.0009,1.82,grout)
    for z in np.arange(-4.592,-2.76,.3):near('磚縫',-.06,-.0268,z,3.35,.0009,.003,grout)
    near('排水格蓋',.493,-.025,-3.35,.114,.003,.114,satin,.001)
    near('地排',.493,-.023,-3.35,.098,.002,.098,lining)
    for i in range(9):
        near('格蓋',.449+.011*i,-.021,-3.35,.004,.003,.1,satin)
        near('格蓋',.493,-.021,-3.394+.011*i,.1,.003,.004,satin)
    for x in [-1.79,1.66]:
        near('陽台側牆',x,1.35,-3.69,.11,2.82,2.02,slab)
        for y in np.arange(.031,2.72,.075):
            near('壁面磚縫',x,y,-3.72,.111,.002,1.82,grout)
        near('門側窗洞補框',-.057+(.922 if x>0 else -.986),1.1,-2.776,.11,2.2,.142,slab)
        near('外側牆面',1.265 if x>0 else -1.409,1.33,-2.827,.843 if x>0 else .805,2.71,.03,slab)
    near('門上牆身',-.069,2.45,-2.831,3.44,.50,.04,slab)
    # Turquoise curved sun canopy with dark metal ribs.
    def profile(x,t):
        return (x,2.136+.604*sin(t),edge+.878*(1-cos(t)))
    for x in np.linspace(-1.748,1.61,6):
        points=[profile(x,t) for t in np.linspace(0,pi/2,33)]+[(x,2.74,-2.794)]
        tube('弧形肋骨',points,.021,outer,balcony,sides=10)
    u,v=np.meshgrid(np.linspace(-1.76,1.621,19),np.linspace(0,pi/2,37),indexing='ij')
    p=np.stack([u,2.15+.604*np.sin(v),edge-.016+.878*(1-np.cos(v))],axis=-1)
    grid('青綠弧形採光罩',p,np.stack([u,v],axis=-1),cyan,balcony)
    near('平頂採光罩',-.07,2.758,-3.268,3.39,.024,.991,cyan)
    near('雨棚橫料',-.07,2.719,-3.743,3.39,.051,.049,outer,.003)
    # Left and right opaque transoms, clear central opening and a frosted bottom sash.
    for x,w in [(-1.316,.833),(1.34,.528)]:
        near('腰牆',x,.446,edge,w,.974,.135,slab)
        for y in np.arange(.03,.8,.076):near('橫磚縫',x,y,edge+.068,w,.002,.002,grout)
        for k in np.arange(-w/2,w/2,.059):near('直磚縫',x+k,.862,edge+.068,.002,.13,.002,grout)
        near('側片霧玻璃',x,1.558,edge,w,1.113,.012,milk)
    for x in [-1.718,-.895,.077,1.064,1.596]:
        near('外窗立料',x,1.541,edge+.007,.054,1.167,.081,outer,.003)
        near('氣密膠條',x-.028,1.537,edge+.022,.007,1.09,.028,lining,.001)
    for x in [-.895,.077,1.064]:
        near('下窗立框',x,.52,edge,.052,.887,.077,outer,.002)
    for x in [-.407,.565]:near('下扇霧玻璃',x,.516,edge,.962,.804,.014,milk)
    near('下扇踢腳',.08,.016,edge,1.984,.084,.138,slab)
    near('下扇鋁料',.08,.078,edge,1.984,.049,.08,outer,.002)
    for y in [.94,1.006,2.116]:
        near('外窗橫料',-.07,y,edge,3.405,.065,.107,outer,.003)
        near('外框亮邊',-.07,y+.024,edge+.055,3.405,.008,.008,lining)
    near('推拉霧面玻璃',.581,1.561,edge+.046,.91,1.041,.014,panel)
    for x in [.123,1.048]:
        near('內軌鋁框',x,1.564,edge+.052,.045,1.086,.042,outer,.002)
    for y in [1.053,2.073]:
        near('推窗橫料',.584,y,edge+.052,.953,.046,.045,outer,.002)
    near('窗閂座',.113,1.573,edge+.085,.038,.114,.025,satin,.006)
    tube('窗閂把手',[(.11,1.579,edge+.091),(.089,1.587,edge+.143),(.064,1.563,edge+.149),(.061,1.474,edge+.15)],.01,enamel,balcony)
    # Square exhaust housing with an open circular throat, guard, pull-cord and three blades.
    fx,fy,fz=-.664,1.846,edge+.128
    for m in range(4):
        a=np.linspace(-pi/4,pi/4,18)+m*pi/2
        radius=.245/np.maximum(abs(np.cos(a)),abs(np.sin(a)))
        r=np.stack([np.full_like(a,.22),radius])
        p=np.stack([fx+r*np.cos(a),fy+r*np.sin(a),r*0+fz],axis=-1)
        grid('扇框角板',p,p[:,:,:2],fan,balcony)
    for k in [-1,1]:
        near('換氣扇邊框',fx+k*.246,fy,fz-.041,.017,.5,.105,fan,.005)
        near('換氣扇橫框',fx,fy+k*.246,fz-.041,.49,.017,.105,fan,.005)
        near('馬達肋架',fx+.079*k,fy,fz+.04,.021,.49,.035,fan,.005)
    for y in np.linspace(fy-.21,fy+.21,17):rod('防護網',(fx-.235,y,fz-.076),(fx+.235,y,fz-.076),.0018,lining)
    for i in range(3):
        u,t=np.meshgrid(np.linspace(-pi,pi,40),np.linspace(0,1,10),indexing='ij')
        phi=i*2*pi/3+.3
        a=.123+.091*t*np.cos(u);b=.087*t*np.sin(u)*(.85+.24*np.cos(u))
        p=np.stack([fx+a*cos(phi)-b*sin(phi),fy+a*sin(phi)+b*cos(phi),fz-.024+b*.294],axis=-1)
        grid('三片扇葉',p,p[:,:,:2],blade,balcony)
    wheel('排風馬達',fx,fy,fz+.046,.069,.085,fan)
    wheel('風扇中心',fx,fy,fz+.091,.049,.006,outer)
    wheel('馬達標',fx,fy,fz+.096,.044,.005,blade)
    for y in [-.016,-.006,.008,.018]:near('馬達型號',fx,fy+y,fz+.099,.047,.003,.001,outer)
    rod('風扇拉繩',(fx+.12,fy-.23,fz+.045),(fx+.119,1.237,fz+.045),.002,lining)
    wheel('拉繩柄',fx+.12,1.214,fz+.045,.012,.054,fan,'y')
    # Washing machine on the left. Lid, buttons, hoses and laundry bottle.
    x=-1.405;z=-4.024
    near('直立洗衣機',x,.44,z,.603,.903,.633,enamel,.027)
    near('底座',x,.0,z,.55,.055,.58,outer,.012)
    near('上蓋',x,.905,z,.592,.078,.592,enamel,.024)
    near('洗衣槽蓋',x,.942,z-.039,.529,.018,.427,outer,.008)
    near('玻璃頂',x,.951,z-.04,.479,.004,.394,fan,.002)
    near('控制面板',x,.942,z+.226,.49,.008,.069,satin,.003)
    for i in range(8):wheel('洗程',x-.18+.052*i,.948,z+.226,.015,.005,outer if i%3 else enamel,'y')
    tube('給水管',[(x-.26,.7,z-.19),(x-.309,1.192,z-.205),(x-.333,1.206,z-.205)],.018,satin,balcony)
    wheel('洗衣精',-.991,.106,-4.295,.057,.24,enamel,'y')
    wheel('瓶蓋',-.991,.247,-4.295,.03,.048,fan,'y')
    # Ceiling pole and loose hangers.
    rod('曬衣桿',(-1.38,2.209,-3.627),(1.211,2.209,-3.627),.016)
    for x in [-1.23,1.14]:rod('桿座',(x,2.212,-3.627),(x,2.733,-3.627),.009)
    def hanger(x,y,z,phi,m):
        def h(a,b):return (x+cos(phi)*a,y+b,z+sin(phi)*a)
        pts=[h(.032*cos(t),.006+.032*sin(t)) for t in np.linspace(.06,pi*1.5,16)]
        pts+=[h(0,-.059),h(-.172,-.142),h(-.179,-.157),h(-.173,-.174),h(.173,-.174),h(.179,-.157),h(.172,-.142),h(0,-.059)]
        tube('衣架',pts,.004,m,balcony)
    for x,a in [(-.41,-.59),(-.123,.31),(.695,-.86)]:hanger(x,2.209,-3.627,a,satin)
    for x,z,a in [(.267,-2.99,.994),(.409,-3.196,-.66)]:
        def slipper(u,v,h):
            return np.stack([x+u*cos(a)+v*sin(a),h,z-u*sin(a)+v*cos(a)],axis=-1)
        u,t=np.meshgrid(np.linspace(0,2*pi,43),np.linspace(0,1,7),indexing='ij')
        p=slipper(.131*np.sin(u)*t,.054*np.cos(u)*t,t*0+.002)
        grid('拖鞋',p,p[:,:,[0,2]],grout,balcony)
        tube('鞋底',p[:,-1]-[0,.014,0],.0145,grout,balcony)
        t,u=np.meshgrid(np.linspace(0,pi,20),np.linspace(.009,.097,10),indexing='ij')
        p=slipper(u,.057*np.cos(t),.055*np.sin(t))
        grid('拖鞋面',p,p[:,:,[0,2]],grout,balcony)
        for path in [p[:,0],p[:,-1]]:tube('鞋口',path,.002,fan,balcony)

    near('排水暗縫',-.049,-.024,-2.829,1.801,.005,.041,grout)
    foot=lining
    # A scissor rack on the right, behind both sliding door leaves.
    for z in [-4.29,-3.67]:
        for sign in [-1,1]:
            x=.595+sign*.372
            rod('曬衣架斜撐',(x,-.003,z),(.595-sign*.372,1.07,z),.012)
            rod('橡膠腳套',(x,-.003,z-.042),(x,-.003,z+.042),.021,foot)
            rod('翼架支桿',(.595+sign*.315,.98,z),(.595+sign*.81,1.28,z),.011)
        rod('剪刀扣',(.595,.52,z-.023),(.595,.52,z+.023),.027,foot)
        rod('橫撐',(.28,.98,z),(.91,.98,z),.012)
    for k in [-1,1]:
        rod('腳架連桿',(.595+k*.372,-.003,-4.29),(.595+k*.372,-.003,-3.67),.012)
        rod('翼架邊桿',(.595+k*.81,1.28,-4.29),(.595+k*.81,1.28,-3.67),.011)
        rod('下層支撐',(.595+k*.172,.319,-4.29),(.595+k*.172,.319,-3.67),.008)
    for k in range(6):rod('下層橫桿',(.423,.319,-4.29+k*.123),(.767,.319,-4.29+k*.123),.005)
    for t in np.linspace(-.78,.78,12):
        x=.595+t;y=.98+.606*max(0,abs(t)-.315)
        rod('曬衣橫桿',(x,y,-4.306),(x,y,-3.654),.007)
    # Soft hems curve around the rods; both cloth panels are continuous over the fold.
    cotton=mat('曬衣棉布','#e5e1d5',.91,0,'fabric',.25,3.7)
    blue=mat('藍灰浴巾','#778e9d',.96,0,'twill',.21,3.9)
    for j,length,fabric in [(2,.61,blue),(3,.74,cotton),(10,.245,blue)]:
        t=-.78+j*1.56/11;x=.595+t;y=.98+.606*max(0,abs(t)-.315)
        u,v=np.meshgrid(np.linspace(-1,1,48),np.linspace(-1,1,36),indexing='ij')
        wrap_u=np.clip(u*12,-1,1)*pi/2
        fold=(.017+.018*u**2)*np.sin(wrap_u)+(.013*np.sin(10*v+.5*u)+.01*np.cos(5*v+2*u))*abs(u)
        line=y+.019*np.cos(wrap_u)-length*np.maximum(abs(u)-1/12,0)*(1+.13*u)+.009*np.sin(6*v)*u**2
        pts=np.stack([x+fold,line,-3.97+.212*v+.02*np.sin(u*3)*u],axis=-1)
        grid('晾曬織物',pts,np.stack([length*u,.212*v],axis=-1),fabric,balcony)
        for i in [0,-1]:tube('毛巾滾邊',pts[i],.003,fabric,balcony)
    for i in range(5):
        t=.78-.071*i
        hanger(.595+t,.98+.606*(t-.315),-3.681,-.7+.152*i,lining)
    for k in range(4):
        hanger(-.14+.074*k,1.247-k*.038,-3.681,-.729+k*.334,lining)
    # Cuffs and shirt on the near rail.
    sea=mat('湖水藍棉衫','#589ea6',.86,0,'fabric',.2,4.1)
    for x,y,w,h,fabric in [(-.086,1.092,.34,.545,sea),(.069,1.057,.272,.289,blue),(.969,1.019,.216,.109,sea)]:
        u,v=np.meshgrid(np.linspace(-1.,1.,26),np.linspace(0.,1.,25),indexing='ij')
        xx=x+u*w*.5*(.92+.16*v+.26*np.exp(-((v-.218)/.17)**2))
        yy=y-v*h-.067*u**2*(1-v)+.014*np.sin(8*u+v*3)*v
        zz=-3.565-.09*u+.017*np.sin(11*u+v*2)+.008*np.cos(22*u-v)-.034*v
        p=np.stack([xx,yy,zz],axis=-1)
        grid('晾曬棉衫',p,np.stack([u*w,v*h],axis=-1),fabric,balcony)
        tube('衣襬',p[:,-1],.004,fabric,balcony)
    def far(n,x,y,z,w,h,d,m):
        return box(n,x,y,z,w,h,d,m,0,street)
    def pipe(n,pts,r,m):
        return tube(n,pts,r,m,street,sides=8)
    stucco=[mat('外牆磁磚'+str(i),c,.78,kind='stone') for i,c in enumerate(['#d2c2aa','#b8957a','#e5dbca','#aca596','#c1c5bd'])]
    shade=mat('雨遮陰面','#5d6766',.77)
    ivory=mat('雨遮白漆','#e8e3d7',.56)
    bronze=mat('外窗鋁框','#475556',.42,.15)
    canal=mat('路面','#444442',.88,kind='stone')
    green=mat('青綠烤漆','#4e7775',.5,.1)
    pot=mat('赤陶花盆','#ac603d',.75)
    leaves=[mat('葉片'+str(i),c,.67) for i,c in enumerate(['#364926','#466030','#6a822e','#2e4727','#5b7834'])]
    panes=[mat('映天窗玻璃'+str(i),c,.32,.11,glow=.028) for i,c in enumerate(['#303639','#647078','#2a2929','#777677','#262524','#838076'])]
    # Individual potted plants for the upper terrace and the sidewalk.
    def shrub(x,y,z,size):
        cylinder('陶盆',x,y+.105*size,z,.132*size,.21*size,pot,street,12)
        cylinder('花盆口',x,y+.215*size,z,.147*size,.04*size,pot,street,12)
        faces=[];verts=[];indices=[]
        for j in range(7):
            a=j*2.394;h=rng.uniform(.25,.72);r=rng.uniform(.075,.29)
            c=np.array([x,y+.203*size,z]);d=np.array([r*cos(a),h,r*sin(a)])*size
            pipe('枝條',[c,c+d],.006*size,leaves[0])
            for m in range(11):
                k=rng.random()*.63+.37;b=a+m*2.39
                f=c+k*d;g=f+size*np.array([.135*cos(b),rng.uniform(-.068,.087),.135*sin(b)])
                l=np.array([-.044*sin(b),0,.044*cos(b)])*size
                mid=.5*(f+g)+np.array([0,.028*size,0]);idx=len(verts)
                verts.extend([f,mid+l,g,mid-l,mid])
                faces.extend([(idx+i,idx+(i+1)%4,idx+4) for i in range(4)])
                indices.extend([rng.randrange(5)]*4)
        o=mesh('陽台植栽',verts,faces,leaves[0],smooth=False,group=street)
        for m in leaves[1:]:o.data.materials.append(m)
        o.data.polygons.foreach_set('material_index',np.array(indices,np.int32))
    exec((ROOT/'studio/street.py').read_text(),dict(globals(),**locals()))
    for group,tag in [(street,'street'),(balcony,'balcony')]:
        for ob in items[group].objects:ob['outside']=tag
    assert round(bpy.data.objects['馬路'].location.z+.105,3)==round(ground,3)
    print('Exterior:',storey,ground,opposite,len(items[street].objects),flush=True)
build_outside()
