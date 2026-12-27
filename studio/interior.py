"""Reverse side of the room. Maintain all original furniture transforms in design space."""
g='玄關與門套'
charcoal=mat('深銅烤漆','#3d3934',.31,.41)
silk=mat('霧鎳','#a6a49b',.29,.67)
bronz=mat('舊黃銅','#8d7554',.37,.60)
basket=mat('燕麥帆布','#bfaa8c',.82,0,'fabric',.12,3.2)
weft=mat('棕麻帶','#775339',.61,0,'fabric',.06,4)
darkcloth=mat('灰藍針織','#394246',.79,0,'twill',.19,3.65)
iron=mat('霧黑把手','#373330',.29,.46)
ash=mat('橡木封邊','#c2aa90',.49,0,'oak')
sage=mat('松針綠','#516158',.48,0,'stone')
rust=mat('陶土紅','#ae6545',.54,0,'stone')
matte=mat('玄關灰泥','#c2bcac',.75,0,'stone')
# Cover the returns at the two original rough openings. Local positive depth always points indoors.
for front in [True,False]:
    width,h=(.8,2.04) if front else (.72,2.02)
    def xyz(u,y,d):return (-2.125+d,y,3.025+u) if front else (.53+u,y,3.505-d)
    def panel(n,u,y,d,w,height,depth,m,r=.001):
        return box(n,*xyz(u,y,d),*([depth,height,w] if front else [w,height,depth]),m,r,g)
    def ring(n,u,y,d,r,depth,m):
        cylinder(n,*xyz(u,y,d),r,depth,m,g,36,.001,'x' if front else 'z')
    for s in [-1,1]:
        panel('門套側料',s*(width/2+.036),h/2+.026,-.027,.072,h+.06,.104,charcoal,.002)
        panel('門框壓條',s*(width/2+.012),h/2,.029,.018,h,.014,iron)
        panel('隔音封條',s*(width/2-.002),h/2,.009,.007,h,.014,rubber)
    panel('門套上緣',0,h+.05,-.028,width+.14,.104,.106,charcoal,.003)
    panel('門楣折邊',0,h+.013,.029,width+.047,.018,.014,iron)
    panel('門底封條',0,.008,-.007,width+.16,.025,.12,rubber)
    panel('防刮門檻',0,.007,.045,width+.006,.014,.075,silk,.003)
    for y in [.268,1.061,h-.22]:
        cylinder('鉸鏈',*xyz(-width/2,y,.042),.009,.122,iron,g,24,.001)
        for sign in [-1,1]:cylinder('軸承圈',*xyz(-width/2,y+.028*sign,.042),.0095,.004,bronz,g,24)
    u=width*.35
    ring('把手圓底',u,.977,.019,.037,.017,silk)
    ring('把手轉軸',u,.977,.038,.018,.029,silk)
    panel('霧面把手',u-.053,.99,.056,.128,.022,.025,silk,.007)
    ring('鎖座',u,.873,.012,.026,.019,iron)
    ring('鎖芯',u,.873,.025,.019,.01,silk)
    panel('鎖舌',u,.873,.031,.026,.004,.004,iron)
    if front:
        ring('貓眼銅套',0,1.51,.01,.015,.02,bronz)
        ring('貓眼',0,1.51,.021,.010,.004,black)
        panel('輔助鎖',u,1.221,.027,.085,.134,.054,bronz,.008)
        ring('旋鈕面板',u,1.22,.058,.029,.01,silk)
        panel('旋鈕',u,1.22,.076,.014,.047,.025,bronz,.004)
        for dy in [-.049,.049]:
            for dx in [-.027,.027]:ring('銅螺絲',u+dx,1.221+dy,.056,.003,.003,metal)
    else:
        for y in [.164,.476]:panel('通風百葉外框',0,y,.020,.645,.016,.019,iron)
        for x in [-.315,.315]:panel('通風側框',x,.32,.02,.016,.322,.019,iron)
        for y in np.arange(.19,.46,.034):
            a=panel('折斜百葉',0,y,.022,.615,.006,.016,charcoal)
            a.rotation_euler.x=.5
        for z in [3.24,3.27,3.30]:box('門檻止滑槽',.53,.0805,z,.76,.002,.004,metal,.0006,g)
# Inside returns, backing for painted walls, panel door and switches
for side in [-1,1]:
    box('批土牆角',2.141*side,1.32,3.514,.056,2.65,.049,wall,0,g)
    box('後牆暗縫封底',side*1.067,2.657,3.514,2.14,.039,.046,wall,0,g)
box('後牆背襯',-.955,1.335,3.535,2.284,2.68,.034,wall,0,g)
box('電箱內縫',-2.088,1.54,2.14,.006,.349,.25,matte,.002,g)
box('電箱面板',-2.084,1.54,2.14,.009,.339,.239,white,.003,g)
box('電箱拉扣',-2.074,1.54,2.225,.012,.061,.021,silk,.004,g)
for y in [1.41,1.67]:cylinder('電箱合頁',-2.076,y,2.028,.005,.038,silk,g)
for x,y,z,front in [(-2.113,1.163,2.453,True),(-.197,1.166,3.49,False)]:
    def switch(n,u,d,w,h,t,m):
        return box(n,x+d if front else x+u,y,z+u if front else z-d,t if front else w,h,w if front else t,m,.003,g)
    switch('燈座',0,.007,.132,.079,.018,white)
    for u in [-.037,0,.037]:
        switch('按鍵',u,.018,.034,.044,.009,trim)
        o=switch('指示窗',u,.023,.013,.003,.002,matte);o.location.z+=.012
# Compact framed print on the column. Layered mountain contours in an oval sun.
g='廊間版畫'
ink=mat('苔墨','#303f3b',.73)
haze=mat('雲霧','#a6afa0',.77)
def landscape(X,Y,Z,s,face):
    def p(u,v,d):return (X+d,Y+v*s,Z+u*s) if face else (X+u*s,Y+v*s,Z-d)
    def slab(n,u,v,d,w,h,t,m):
        box(n,*p(u,v,d),t if face else w*s,h*s,w*s if face else t,m,.00065,g)
    slab('畫框背板',0,0,.009,.55,.703,.018,ash)
    slab('裱紙',0,0,.020,.537,.687,.007,papers)
    for j in [-1,1]:
        slab('框邊',j*.27,0,.022,.013,.70,.025,oakdark)
        slab('框邊',0,j*.345,.022,.54,.012,.025,oakdark)
    slab('畫紙',0,0,.024,.43,.558,.001,ceram)
    cylinder('落日',*p(-.066,.106,.025),.091*s,.001,rust,g,80,0,'x' if face else 'z')
    for i,m in enumerate([haze,sage,ink]):
        vv=[];ff=[]
        for j in range(110):
            t=j/109;u=(t-.5)*.43
            y=.10-.092*i+.049*sin(t*4.97+i*3.5)+.013*sin(11*t-i*3)+.0035*sin(72*t+sin(t*123+i))
            for h in [-.279,y]:vv.append(p(u,h,.026+.001*i))
            if j:ff.append((2*j-2,2*j,2*j+1,2*j-1))
        mesh('層巒',vv,ff,m,group=g)
    for j in range(5):
        slab('水波',.03+.032*sin(j*2.7),-.183-.012*j,.030,.124-.019*j,.002,.0007,papers)
landscape(-1.845,1.576,1.227,.72,True)
# Entrance wall is kept open for walking. Soft woven mat and slip-ons in the door recess.
g='玄關織物'
jute=mat('地墊混紗','#988a70',.87,0,'twill',.14,5.4)
edgecloth=mat('棉麻包布','#584d41',.86,0,'fabric',.14,4)
box('地墊包邊',-1.683,.004,3.005,.65,.008,.867,edgecloth,.004,g)
box('平織地墊',-1.683,.009,3.005,.636,.006,.851,jute,.003,g)
for i in [-1,1]:
    for j in range(3):
        box('織帶',-1.683+i*(.274-j*.013),.012,3.005,.005 if j!=1 else .011,.0016,.85,edgecloth,0,g)
    for j in range(58):
        z=2.592+.0145*j
        tube('穗', [(-1.683+i*(.322+t*.025),.008-.005*t,z+.003*sin(t*4+j*2)) for t in np.linspace(0,1,5)],.0018,basket,g,sides=4)
for j in [-1,1]:
    x=-1.57+.035*j;z=3.229+.069*j;theta=-.12+.065*j
    def foot(u,v,y):return stack(x+u*cos(theta)-v*sin(theta),y,z+u*sin(theta)+v*cos(theta))
    u,t=net(72,10,0,2*pi,0,pi)
    r=.98+.035*sn(t)
    p=foot(.133*sn(u)*r,.054*cs(u)*r*(1+.09*sn(u)),.024+.011*cs(t))
    grid('室內鞋底',p,stack(u,t),edgecloth,g)
    u,t=net(72,9,0,2*pi,0,1)
    grid('鞋床',foot(.132*sn(u)*t,.054*cs(u)*t*(1+.09*sn(u)),.035+.002*cs(t*pi/2)),stack(sn(u)*t,cs(u)*t),basket,g)
    u,t=net(28,36,0,1,0,pi)
    p=foot(-.012+.097*u+.007*sn(t),.055*cs(t),.028+(.071-.019*u)*sn(t)**.8)
    thick(grid('布鞋面',p,stack(u*.1,t*.05),sage,g),.004)
    for a in [p[0],p[-1]]:tube('鞋口',a,.0025,linen,g)

# A soft canvas carry bag hangs from the low branch with a folded scarf on the upper branch.
g='衣帽架配件'
x=-1.678;z=2.193
u,t=net(97,52,0,2*pi,0,1)
def signed(a,b):return np.sign(a)*ab(a)**b
f=.011*sn(5*u+5*t)+.007*sn(11*u-2*t)+.005*sn(9*t+4*u)
X=x+(.066+f+.013*sn(6*u)*t**3)*signed(cs(u),.59)-.024*t
Z=z+(.17-.024*t+f)*signed(sn(u),.62)-.034*t
Y=.568+.343*t+.018*sn(u*3)*t+.018*t**4*cs(4*u+1.1)+.012*(1-t)**4*cs(7*u)
p=stack(X,Y,Z)
thick(grid('棉布提袋',p,stack(u*.122,t*.337),basket,g,True),.003)
for a in [p[:,0],p[:,-1],p[:,-3]]:tube('提袋包邊',a,.0025,weft,g)
for i in [24,72]:tube('側縫',p[i],.002,basket,g)
box('袋底',x,.574,z,.11,.01,.312,basket,.005,g)
for side in [-1,1]:
    a,b=net(60,4,0,pi,-1,1)
    strap=stack(x-.024+side*.055*(1-sn(a))-.082*sn(a)**1.35+.012*sn(3*a),
      .844+(.397+.011*b)*sn(a)**.78,z-.037+(.086+.01*b)*cs(a)+.096*sn(a))
    thick(grid('棉織提帶',strap,stack(a*.204,b*.01),weft,g),.0035)
    for k in [-1,1]:
        box('補強片',x-.024+side*.054,.865,z-.037+k*.084,.009,.065,.022,weft,.003,g)
        cylinder('黃銅鉚釘',x-.024+side*.059,.845,z-.037+k*.084,.0045,.003,brass,g,20,.001,'x')
# A long knitted scarf folds around the forward peg.
u,t=net(38,104,-1,1,-1.36,1.36)
bend=np.clip(t*6,-pi/2,pi/2)
drop=.034*(1-cs(bend))+np.maximum(0,ab(t)-pi/12)*(.521+.071*np.sign(t))
amp=.007*cs(u*6.5+2.1*t)+.004*sn(u*9-3*t)+.006*sn(t*11+u*4)*drop
p=stack(-1.725+.061*u+.028*drop+.017*sn(5*drop+u*2),
        1.645+.05*u-drop+.017*cs(5*u)*drop+amp*cs(bend),
        2.192+(.036+amp)*sn(bend)-.11*drop)
thick(grid('垂掛針織圍巾',p,stack(u*.07,t*.60),darkcloth,g),.004)
for v in (p[0],p[-1]):tube('圍巾鎖邊',v,.002,darkcloth,g)
for v in (p[:,0],p[:,-1]):
    for j,q in enumerate(v):tube('圍巾織穗',[q+[.003*sin(j+t*3),-.048*t,.006*sin(2*t+j)] for t in np.linspace(0,1,7)],.0014,darkcloth,g,sides=5)
cylinder('衣帽架銅環',-1.88,1.766,2.14,.022,.014,bronz,g,32,.001)
for y in [.181,.839,1.137,1.447]:cylinder('榫接環',-1.88,y,2.14,.0255,.008,bronz,g,32,.001)
# Low-key task lighting, a striped cup, stationery and the folded dark garment seen on the chair.
g='工作角'
for z in [1.21,1.48]:
    box('椅子橫檔',.935,.391,z,.35,.045,.029,oak,.003,g)
for x in [.78,1.09]:
    box('椅座橫檔',x,.387,1.345,.03,.042,.324,oak,.004,g)
    for z in [1.19,1.50]:box('椅腳墊',x,.006,z,.033,.012,.033,iron,.002,g)
# Cotton shirt loops over the seat back with tuck folds and two stitched hems.
u,t=net(93,107,-1,1,-.333,.41)
bend=np.clip(t/.037,-pi/2,pi/2)
drop=.037*(1-cs(bend))+np.maximum(0,ab(t)-pi*.037/2)
fold=.007*sn(u*10.1+3*t)+.005*sn(u*18.3-7*t)+.004*sn(u*29+7*t)+.013*sn(t*23-3*u)*drop
X=1.10+(.049+.81*fold+.02*drop)*sn(bend)-.19*drop*(t<0)
Y=.879-.021*ab(u)**2-drop+fold*cs(bend)+.035*sn(6*u+.5)*drop
Z=1.34+.176*u+.015*sn(7*t+3*u)
p=stack(X,Y,Z)
thick(grid('椅背針織外套',p,stack(.18*u,t),darkcloth,g,True),.005)
for a in [p[:,0],p[:,-1],p[0],p[-1],p[:,2],p[:,-3]]:tube('外套縫線',a,.0023,darkcloth,g)
for side in [-1,1]:
    u,t=net(32,52,0,2*pi,0,1)
    w=.064-.023*t+.004*sn(5*u+5*t)+.009*sn(t*28+sn(u*3)+side)*t
    p=stack(1.062-.161*t+.037*cs(4*t)+w*cs(u),.851-.47*t+.008*sn(6*t+u),1.34+side*(.153+.073*sn(t*pi*.78))+w*.73*sn(u))
    grid('外套衣袖',p,stack(u*.06,t*.47),darkcloth,g,True)
    for v in [p[:,-1],p[:,-4]]:tube('針織袖口',v,.003,darkcloth,g)
def vessel(x,y,z,r,h,m):
    a,u=net(60,20,0,2*pi,0,1)
    rad=r*(.772+.22*u+.06*sn(pi*u)+.008*cs(u*86))
    thick(grid('手拉坯',stack(x+rad*sn(a),y+h*u,z+rad*cs(a)),stack(a*r,h*u),m,g),.003)
    for t in [.9,1]:
        tube('釉口',[(x+r*sin(k),y+h*t,z+r*cos(k)) for k in np.arange(64)*pi/32],.0015,bronz if t==.9 else m,g,True)
    cylinder('器底',x,y+.002,z,r*.78,.004,m,g,36,.001)
vessel(1.336,.789,1.063,.042,.087,sage)
cylinder('紅茶',1.336,.866,1.063,.039,.002,coffee,g,48)
tube('杯耳',[(1.336-.033-.031*sin(a),.835+.025*cos(a),1.063) for a in np.linspace(0,pi,28)],.005,sage,g)
vessel(1.708,.789,1.473,.035,.098,ceram)
for i in range(5):
    a=i*2.4;dx=.039*cos(a);dz=.039*sin(a)
    tube('鉛筆',[(1.708+dx*t,.797+t*(.158+.009*(i%3)),1.473+dz*t) for t in [0,1]],.004,[iron,ash,sage,red,brass][i],g,sides=6)
    tube('鉛筆尾帽',[(1.708+dx*t,.797+t*(.158+.009*(i%3)),1.473+dz*t) for t in [.94,1.01]],.0043,brass,g)
book(1.394,.791,1.311,.192,.012,.141,red,-.067)
tube('鋼筆',[(1.353+t*.09,.809,1.253+t*.11) for t in [0,1]],.005,iron,g,sides=12)
tube('筆帽',[(1.353+t*.09,.809,1.253+t*.11) for t in [.66,1.03]],.006,brass,g,sides=12)
# Reveal the joints and recesses between the doors and the six original drawers.
for i,z in enumerate([2.171,2.759]):
    for j in range(4):
        box('抽屜暗縫',1.47,.765-j*.23,z,.004,.0028,.578,charcoal,.001,g)
    for y in [.65,.42,.19]:
        for s in [-1,1]:
            cylinder('抽屜把手銅座',1.467,y,z+s*.042,.009,.01,bronz,g,16,.001,'x')
            cylinder('抽屜螺帽',1.4475,y,z+s*.042,.002,.001,silk,g,12,0,'x')
    for y in [1.331,1.469]:cylinder('長把手圓座',1.47,y,2.465+(2*i-1)*.07,.012,.009,bronz,g,24,.001,'x')
    if i==0:box('門板毛刷條',1.503,1.445,2.465,.01,1.36,.009,iron,0,g)
    box('門板側封邊',1.475,1.445,z+(2*i-1)*.284,.008,1.345,.005,ash,.001,g)
box('衣櫃收邊',1.488,2.106,2.465,.038,.028,1.176,ash,.003,g)
box('書桌收邊',1.238,.754,1.325,.018,.006,.91,ash,.001,g)
for z in [1.234,1.41]:cylinder('書桌抽屜座',1.28,.68,z,.012,.015,bronz,g,20,.001,'x')
# Recessed bedside lamp, tiny ribs under the TV, a cable channel and streaming remote.
g='影音與冷藏'
for j in range(22):box('散熱格柵',-2.032,1.235,-1.19+.018*j,.018,.002,.006,rubber,.0006,g)
box('接收窗',-2.006,1.252,-.79,.005,.012,.055,iron,.001,g)
cylinder('待機燈',-2.002,1.252,-.783,.002,.002,mat('待機紅光','#f07b58',.26,glow=1.7),g,20,0,'x')
box('牆面走線槽',-2.107,1.152,-.948,.017,.284,.024,white,.002,g)
box('遙控器',-1.74,.973,-.993,.047,.018,.156,iron,.008,g)
cylinder('遙控轉盤',-1.74,.984,-.969,.016,.003,matte,g,28,.001)
cylinder('確認鈕',-1.74,.986,-.969,.009,.003,black,g,28,.001)
for j in range(3):
    for k in range(3):cylinder('遙控鈕',-1.752+k*.012,.983,-1.038+.014*j,.004,.004,gray,g,16,.001)
def basket_box():
    z=-1.102
    box('編織收納籃',-1.88,.198,z,.288,.178,.369,basket,.014,g)
    box('籃緣',-1.88,.281,z,.291,.016,.372,weft,.005,g)
    box('皮標',-1.734,.211,z,.007,.041,.089,weft,.003,g)
    for u in [-1,1]:cylinder('籃鉚釘',-1.729,.211,z+.033*u,.004,.005,brass,g,20,.001,'x')
basket_box()
for y in [.26,.591,.931]:
    for x in [-1.855,-1.365]:box('擱板托架',x,y,-2.311,.027,.018,.407,white,.004,g)
for x in [-1.878,-1.341]:
    cylinder('冰箱門軸',x,1.236,-2.067,.013,.008,silk,g,28,.001)
for j in range(13):box('壓縮機格柵',-1.324,.131+.009*j,-2.454,.003,.004,.146,iron,.001,g)
# Small grooved canister and a tray soften the appliance silhouette.
cylinder('木托盤',-1.642,1.25,-2.217,.158,.018,ash,g,64,.006)
for x,z,r,h in [(-1.702,-2.266,.067,.182),(-1.589,-2.17,.052,.125)]:
    cylinder('陶罐',x,1.259+h/2,z,r,h,ceram,g,52,.006)
    cylinder('陶罐蓋',x,1.264+h,z,r+.001,.012,ash,g,52,.003)
    cylinder('圓鈕',x,1.274+h,z,r*.21,.015,bronz,g,28,.002)
    for i in range(3):cylinder('陶罐陶紋',x,1.272+i*.006,z,r+.0005,.001,matte,g,48)
