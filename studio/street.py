"""Street proportions in the three photographs, without signs or other identifying marks."""
from collections import defaultdict
batches=defaultdict(lambda:[[],[]])
def block(n,x,y,z,w,h,d,m):
    # Share a mesh for repeated elements and leave hard edges split for the lighting cache.
    verts,fs=batches[n,m]
    start=len(verts)
    pts=[(x+a*w/2,y+b*h/2,z+c*d/2) for a,b,c in [
        (-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1),(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1)]]
    for face in [(0,1,2,3),(5,4,7,6),(3,2,6,7),(4,5,1,0),(4,0,3,7),(1,5,6,2)]:
        verts.extend(pts[i] for i in face)
        fs.append((start,start+1,start+2,start+3));start+=4
def finish():
    for (n,m),(verts,fs) in batches.items():
        o=mesh(n,verts,fs,m,smooth=False,group=street)
        o['repeat']=True
def beam(a,b,w,m):
    pipe('鋼構桿件',[a,b],w,m)
def car(x,z,colour,truck=False):
    g=ground
    def part(n,dx,y,dz,w,h,d,m,r=.025):
        box(n,x+dx,g+y,z+dz,w,h,d,m,r,street)
    part('車體',0,.558,0,1.72,.63,4.19,colour,.19)
    part('座艙',0,.92,-.29 if not truck else -.986,1.59,.92,2.74 if not truck else 1.69,colour,.24)
    part('後窗',0,1.079,1.082 if not truck else -.139,1.329,.417,.042,panes[4],.018)
    for k in [-1,1]:
        part('車燈',k*.621,.712,2.094,.327,.137,.03,red)
        for l in [-1,1]:
            part('車窗',k*.793,1.085,-.99+l*.394 if truck else -.29+l*.606,.024,.435,.667 if truck else 1.063,panes[4])
            cylinder('車輪',x+k*.796,g+.308,z+l*1.361,.316,.19,lining,street,16,axis='x')
    if truck:part('車斗',0,.882,1.04,1.488,.073,1.846,lining)
def ac(x,y,z):
    far('室外機',x,y,z+.217,.89,.605,.443,ivory)
    cylinder('散熱風扇',x-.113,y,z+.449,.243,.019,shade,street,24,axis='z')
    for i in range(-7,8):
        dy=i*.032
        block('散熱格柵',x-.113,y+dy,z+.468,2*sqrt(.241**2-dy**2),.01,.011,ivory)
    pipe('冷媒管',[(x+.4,y-.19,z+.23),(x+.544,y-.19,z+.18),(x+.608,y-.095,z+.087),(x+.62,y+1.06,z+.066)],.027,ivory)
def awning(x,y,z,w,d,m,weather):
    a=far('浪板雨棚',x,y,z+d/2,w,.06,d,m);a.rotation_euler.x=-.107
    far('雨棚封邊',x,y-.053*d,z+d,w,.095,.038,ivory)
    for i in np.arange(-w*.5+.035,w*.5,.178):
        b=far('屋面肋條',x+i,y+.051,z+d/2,.024,.04,d,m if rng.random()>weather else rust);b.rotation_euler.x=-.107
        if rng.random()<weather:
            t=rng.uniform(.35,.88)
            b=far('雨蝕',x+i+.02,y+.036-.107*d*(t-.5),z+d*t,.069,.012,rng.uniform(.1,.225)*d,rust);b.rotation_euler.x=-.107
def front_window(x,y,z,w,h,bars):
    far('窗楣',x,y,z+.04,w+.082,h+.09,.106,bronze)
    for t in [-1.5,-.5,.5,1.5]:
        block('玻璃',x+t*w/4,y,z+.106,w/4-.022,h-.024,.035,rng.choice([panes[0],panes[2],panes[4],lining]))
        block('窗扇',x+(t-.5)*w/4,y,z+.131,.043,h,.056,satin)
    for dy in [-.5,.215,.5]:block('鋁窗',x,y+h*dy,z+.137,w,.043,.064,satin)
    if bars:
        for i in range(23):block('窗花',x+w*(i/22-.5),y,z+.348,.021,h+.06,.02,satin)
        for i in range(7):block('窗花',x,y+h*(i/6-.5),z+.348,w+.052,.022,.026,satin)
        for i in range(4):
            ax=x+w*(i/4-.375)
            pipe('窗花拱頂',[(ax+.114*w*cos(t),y+.333*h+.159*h*sin(t),z+.365) for t in np.linspace(0,pi,10)],.013,ivory)
        far('凸窗台',x,y-.53*h,z+.156,w+.14,.083,.48,ivory)
def terrace(x,z,bay,side):
    g=ground;w=4.34;tier=g+6.44
    far('透天外牆',x,g+4.697,z-5.95,w,9.394,11.9,stucco[2 if not side else 0])
    far('騎樓內壁',x,g+1.598,z+.065,w-.12,3.201,.16,shade)
    if bay!=0:
        for i in range(34):block('店面捲門',x,g+.132+i*.086,z+.167,w-.16,.079,.08,bronze if i%4 else shade)
        if bay==1:
            front_window(x,g+1.49,z+.19,2.32,2.78,False)
            for i in range(17):block('鐵門格',x+i*.135-1.08,g+1.53,z+.47,.023,2.848,.023,satin)
    for k in [-1,1]:far('騎樓柱',x+k*(w/2-.131),g+1.625,z+.382,.26,3.25,.78,stucco[3])
    awning(x,g+3.37,z+.25,w-.016,3.34,[roof,roof,zinc,roof][bay%4],.44 if side else (.125 if bay==0 else .038))
    for k in [-1,1]:beam((x+k*2.062,g,z+3.56),(x+k*2.062,g+3.24,z+3.56),.04,shade)
    if bay==1:far('空白招牌',x,g+3.414,z+3.62,4.186,.923,.159,ivory)
    # The second level has projecting barred window bays and narrow orange door recesses.
    far('突出窗間牆',x,g+4.943,z+.448,3.32,2.766,.93,stucco[2])
    far('門扇',x-1.73,g+4.708,z+.144,.802,2.181,.113,orange)
    front_window(x,g+4.962,z+.939,2.56,1.326,bay not in [-2,-3])
    awning(x,g+5.832,z+1.043,2.772,.571,roof if bay==2 else satin,.035)
    if bay in [1,2,-2]:ac(x+.865,g+3.899,z+1.016)
    far('陽台樓板',x,tier,z+.766,w,.217,1.601,stucco[4])
    far('三樓磁磚矮牆',x,tier+.55,z+1.453,w,.929,.181,stucco[2])
    for i in range(8):block('欄牆磚縫',x,tier+.149+i*.119,z+1.551,w,.005,.006,stucco[3])
    front_window(x,tier+1.293,z,2.706,2.195,False)
    far('頂層屋簷',x,tier+2.932,z+.761,w+.005,.125,1.579,ivory)
    far('頂層柱',x-2.092,tier+1.483,z+1.416,.146,2.853,.151,stucco[2])
    if bay in [0,-1]:
        for k in [-1,1]:far('春聯',x+k*1.466,tier+1.839,z+.043,.145,1.066,.038,red)
        far('門楣紅紙',x,tier+2.587,z+.047,1.008,.154,.038,red)
    if bay==1:
        for i in range(8):block('格柵',x+.01+.258*i,tier+1.902,z+1.223,.028,1.947,.052,satin)
        for i in range(6):block('格柵',x+.892,tier+1.119+.347*i,z+1.258,2.21,.027,.064,satin)
        far('白磁磚外牆',x,tier+3.152,z+1.335,4.348,.949,.172,stucco[2])
        for i in range(5):shrub(x-1.52+.491*i,tier+.139,z+1.115,rng.uniform(2.26,3.32))
        for i in range(29):
            block('九重葛',x+1.05+rng.uniform(-.63,.65),tier+1.955+rng.uniform(-.6,.88),z+1.342,.099,.117,.107,flower)
    if bay==2:pipe('排水管',[(x-2.01,g+.08,z+1.581),(x-2.01,tier+3.622,z+1.581)],.037,satin)
def tree(x,y,z,r):
    verts=[];faces=[];col=[]
    trunk=np.array([x,y,z])
    for i in range(13):
        a=i*2.39;spread=r*rng.uniform(.26,.86)
        crown=trunk+[cos(a)*spread,3.2+r*rng.uniform(-.32,.72),sin(a)*spread]
        pipe('樹幹',[trunk,trunk+[.063,1.76,0],crown],.036,shade)
        for j in range(126):
            d=np.array([rng.uniform(-1,1) for _ in range(3)])
            d/=max(.01,np.linalg.norm(d))
            p=crown+d*r*rng.uniform(.21,.636)
            q=p+np.array([.23*cos(j),rng.uniform(-.24,.22),.23*sin(j)])
            h=.108*np.array([-sin(j),.34,cos(j)]);s=(p+q)*.5
            index=len(verts);verts.extend([p,s+h,q,s-h]);faces.append(tuple(index+k for k in range(4)))
            col.append(rng.randrange(5))
    o=mesh('路樹樹冠',verts,faces,leaves[0],smooth=False,group=street)
    for m in leaves[1:]:o.data.materials.append(m)
    o.data.polygons.foreach_set('material_index',np.array(col,np.int32))
    o['repeat']=True

rust=mat('鏽斑','#9b5741',.8)
red=mat('胭脂紅','#863738')
flower=mat('花序','#b63b67')
roof=mat('淺綠鐵皮','#bcc8bc',.62)
zinc=mat('灰藍鐵皮','#aab6c9',.53)
orange=mat('檜色門板','#aa6037',.7)
far('馬路',0,ground-.105,-33,78,.21,61,canal)
for x in [-21.1,14.97]:
    far('人行道',x,ground+.042,-23.16,30.12,.101,6.211,stucco[3])
for k in range(-4,6):
    terrace((k+.5)*4.34+(-6.09 if k<0 else -.091),opposite,k,k<0)
# Narrow street running back **between** the buildings.
for i in range(3):
    z=opposite-1.83-i*3.42
    far('巷側窗',-6.075,ground+5.12,z,.094,1.05,1.25,bronze)
    far('巷側雨遮',-5.796,ground+5.742,z,.68,.105,1.442,stucco[4])
    far('巷側氣窗',-6.028,ground+2.361,z,.16,.587,.89,panes[4])
    far('氣窗小簷',-5.879,ground+2.728,z,.487,.084,1.026,green)
    for k in range(8):block('防盜窗',-5.996,ground+5.12,z-.56+k*.164,.027,1.108,.021,satin)
for j in range(20):
    block('鐵皮山牆',-6.046,ground+8.162,opposite-j*.297,.049,2.447,.227,roof)
for x in [-6.9,3.89,8.97]:
    cylinder('水塔',x,ground+10.212,opposite-6.83,.589,1.702,satin,street,24)
    for t in [9.54,10.17,10.87]:cylinder('水塔束帶',x,ground+t,opposite-6.83,.621,.038,ivory,street,24)
# Rooftop pavilion, cross braces and the distinctive red fascia.
for x in [2.26,6.17,9.364]:
    for z in [opposite+.41,opposite-6.676]:
        beam((x,ground+9.32,z),(x,ground+11.698,z),.064,bronze)
    beam((x,ground+9.416,opposite+.41),(x,ground+11.592,opposite-6.676),.047,bronze)
    beam((x,ground+11.592,opposite+.41),(x,ground+9.416,opposite-6.676),.047,bronze)
for i in range(12):block('桁架',5.87,ground+11.621,opposite+.65-i*.729,7.533,.062,.074,bronze)
far('頂棚',5.87,ground+11.711,opposite-3.413,7.57,.118,8.338,shade)
far('頂棚紅邊',5.87,ground+11.738,opposite+.75,7.646,.159,.122,red)
far('頂棚側邊',2.069,ground+11.736,opposite-3.413,.127,.157,8.338,red)
for i in [0,1]:
    pipe('架空纜線',[(x,ground+4.59+i*.236+.0015*x*x,-19.25-.213*i) for x in np.linspace(-24,24,32)],.011,lining)
pipe('街燈柱',[(-8.15,ground,-18.89),(-8.15,-1.351,-18.89),(-8.18,-1.162,-18.91),(-8.27,-.922,-18.96),(-8.54,-.687,-19.06),(-9.249,-.594,-19.13)],.069,satin)
far('路燈',-9.38,-.607,-19.144,.706,.162,.36,shade)
car(-4.958,-28.673,frame)
car(-1.28,-26.793,bronze,True)
for i in range(12):shrub(rng.choice([-6.6,.481,10.776,12.05])+rng.uniform(-.78,.78),ground+.086,-20.846-rng.random()*.64,rng.uniform(1.,2.17))
for x,z,r in [(-6.51,-39.38,2.44),(-.192,-35.7,2.2),(-4.2,-45,2.1),(-1.7,-48,2.377),(-7.64,-43.2,2.458)]:
    tree(x,ground+.92,z,r)
for x,z in [(-5.637,-36.449),(-5.63,-42.369),(-.55,-38.868),(-.263,-45.24)]:
    shrub(x,ground+.05,z,2.338)
for x in [-9.05,3.02]:far('巷內矮圍牆',x,ground+.946,-46,7.48,1.942,18.31,stucco[4])
# Setback towers have separate depths. No photographic plate or baked-in addresses.
dark=mat('背光玻璃','#17181c',.76)
rose=mat('遠方紅磚','#ba817a',.78)
towerColor=mat('遠方外牆','#ccaFA5',.82)
def tower(x,z,w,h,style):
    y=ground+h*1.56
    far('後排大樓',x,y,z-4.337,w,h*3.12,8.674,towerColor if not style else stucco[3])
    for j in range(h):
        level=ground+(j+.5)*3.12
        if style:
            block('水平色帶',x,level-.935,z+.071,w,1.214,.142,rose)
            for k in range(14):block('橫向窗帶',x+w*((k+.5)/14-.5),level+.22,z+.044,w/14-.18,1.38,.153,rng.choice([dark,panes[0],panes[3],bronze]))
        else:
            for k in range(6):
                ax=x+(k-2.5)*w/6
                block('大樓窗洞',ax,level,z+.082,w*.087,1.711,.21,dark if k in [0,1,5] else rng.choice([panes[0],dark,bronze]))
                block('窗格',ax,level+.268,z+.202,w*.091,.048,.037,satin)
                if k==3:block('大樓窗洞',ax+1,level,z+.096,.345,.94,.238,bronze)
            if j%6==0:block('層間線腳',x,level-1.44,z+.114,w+.26,.246,.524,ivory)
            if j%3==2:block('深色腰板',x-w*.33,level,z+.142,w*.243,.932,.146,dark)
    for k in [-1,1]:block('梁柱',x+k*(w*.5-.202),y,z+.183,.397,h*3.12,.6,ivory if not style else rose)
for data in [(-1.17,-72,9.16,5,1),(-37,-60,14,14,0),(-23.338,-62.62,13.84,15,0),(-9.1,-64.71,14.33,15,0),(5.18,-60.21,10.88,15,0),(19.74,-54.5,18.34,12,1),(32.55,-44.83,12.765,13,1)]:tower(*data)
# A handful of curbside scooters, with mirrors and two separate wheels.
def scooter(x,z,angle,paint):
    g=ground+.107
    def pt(a,b,h):return x+cos(angle)*a+sin(angle)*b,g+h,z-sin(angle)*a+cos(angle)*b
    def body(label,a,b,h,w,d,t,m,rr):
        o=box(label,*pt(a,b,h),w,t,d,m,rr,street);o.rotation_euler.z=-angle
    for k in [-1,1]:
        cx,cy,cz=pt(0,.581*k,.228)
        o=cylinder('輪胎',cx,cy,cz,.228,.151,lining,street,16,.027,axis='x')
        o.rotation_euler.z=-angle
        o=cylinder('輪軸',cx,cy,cz,.113,.17,satin,street,16,.014,axis='x')
        o.rotation_euler.z=-angle
    body('踏板',0,.021,.277,.439,.925,.13,shade,.051)
    body('車殼',0,.368,.557,.479,.926,.388,paint,.134)
    body('坐墊',0,.316,.762,.465,.942,.159,lining,.076)
    body('前擋',0,-.426,.611,.484,.232,.793,paint,.093)
    body('後燈',0,.841,.632,.32,.034,.091,red,.011)
    body('前燈',0,-.49,.988,.387,.239,.173,paint,.073)
    beam(pt(-.348,-.467,.971),pt(.348,-.467,.971),.028,lining)
    for k in [-1,1]:
        beam(pt(k*.119,-.458,.987),pt(k*.299,-.484,1.24),.009,satin)
        body('後照鏡',.299*k,-.484,1.24,.147,.049,.118,lining,.042)
for pair in [(-5.37,-22.48,-1,shade),(-4.227,-20.58,-1.08,lining),(1.426,-21.712,-.287,frame),(2.292,-21.441,.282,bronze),(11.9,-21.87,.253,ivory)]:
    scooter(*pair)
finish()
