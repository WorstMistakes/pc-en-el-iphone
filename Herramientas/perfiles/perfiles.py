"""Agrega los perfiles GTA 4, Balatro y Tales of Zestiria a los disenos incluidos en la app."""
import sys, plistlib, copy
sys.path.insert(0,__import__('os').path.dirname(__file__))
from dec import unpack, unarch
UID=plistlib.UID
SRC,DST=sys.argv[1:3]
enc=lambda p: plistlib.dumps(p,fmt=plistlib.FMT_BINARY,sort_keys=False)
root=plistlib.loads(unpack(open(SRC,'rb').read()))
O=root['$objects']; blobs=[O[u.data] for u in O[1]['NS.objects']]
names=[unarch(b)['name'] for b in blobs]
base=blobs[names.index('=kbmfps')]
def tmpl(name):
    # los de teclado salen de =kbmfps; los sticks, de los disenos de mando
    for d in ('=kbmfps','=vGamepad2','=vGamepad3'):
        for b in unarch(blobs[names.index(d)])['buttonStates']:
            if unarch(b)['name']==name: return b
def widget(seq,parent,cmd,alias,x,y,w,h=None,shape='round',mode=0,bg=.5,mouse=0,sens=1.0,folded=False,reveal=0,kids=(),float_=False,src='F',vib=0):
    p=plistlib.loads(tmpl(src)); o=p['$objects']; s=o[1]
    def ref(k,v): o.append(v); s[k]=UID(len(o)-1)
    ref('name',cmd); ref('alias',alias); ref('position','{%r, %r}'%(x,y)); ref('widgetShape',shape)
    cls=o[s['sequenceSet'].data]['$class']; ids=[]
    for k in kids: o.append(k); ids.append(UID(len(o)-1))
    ref('sequenceSet',{'NS.objects':ids,'$class':cls})
    s.update(sequence=seq,parentSequence=parent,widthFactor=float(w),heightFactor=float(h or w),slideMode=mode,
             backgroundAlpha=bg,mouseButtonAction=mouse,sensitivityFactorX=float(sens),sensitivityFactorY=float(sens),
             folded=folded,revealMode=reveal,touchPointAnchored=float_,vibrationStyle=vib)
    if src=='F': s.update(labelAlpha=.82,borderAlpha=.19,highlightAlpha=.77,highlightSizeFactor=1.0,borderWidth=0.0)
    return enc(p)
def profile(name,touch,ws,openseq=-1):
    p=plistlib.loads(base); o=p['$objects']; s=o[1]
    o.append(name); s['name']=UID(len(o)-1)
    arr=copy.deepcopy(o[s['buttonStates'].data]); ids=[]
    for w in ws: o.append(w); ids.append(UID(len(o)-1))
    arr['NS.objects']=ids; o.append(arr); s['buttonStates']=UID(len(o)-1)
    s.update(touchMode=touch,unfoldedExclusiveFolderSequence=openseq,isSelected=False,layoutOrientation=0)
    return enc(p)
R=(640,)
def panel(parent,start,xs,ys,items,mode=0):
    return [widget(start+i,parent,c,a,xs[i%len(xs)],ys[i//len(xs)],900,480,'square',4 if c in FUN else mode,.5,reveal=1 if c in FUN else 0)
            for i,(c,a) in enumerate(items)]
FUN={'SOFTKEYBOARD','PICKPRFL','WIDGETTOOL','SETTINGS','DISCONNECT'}
def menu(seq,x,y,xs,ys):
    items=[('SOFTKEYBOARD','Teclado'),('PICKPRFL','Juegos'),('WIDGETTOOL','Editar'),('SETTINGS','Ajustes'),('ESC','Pausa'),('DISCONNECT','Salir')]
    k=range(seq+1,seq+1+len(items))
    return [widget(seq,-1,'FOLDER','Menú',x,y,720,400,'square',4,.5,folded=True,kids=k)]+panel(seq,seq+1,xs,ys,items)
XS=(.38,.48,.58,.68); YS=(.28,.41,.54)
PIE,AUTO=1,2
pie=[widget(10,PIE,'WASDPAD-SHIFT','Moverte',.17,.64,3000,3000,'largeSquare',0,.001,sens=0,float_=True,src='WASDPAD-SHIFT-CTRL'),
 widget(11,PIE,'MOUSEPAD','Cámara',.69,.5,6200,4600,'largeSquare',0,.001,mouse=4,sens=3,src='MOUSEPAD'),
 widget(12,PIE,'M_LEFT-MOUSEPAD','Disparar',.875,.66,1000,mode=2,sens=3),
 widget(13,PIE,'M_RIGHT','Apuntar',.955,.44,720,mode=3),
 widget(14,PIE,'SPACE','Saltar',.955,.88,720,mode=2),
 widget(15,PIE,'Q','Cubrirse',.79,.86,640,mode=2),
 widget(16,PIE,'R','Recargar',.775,.60,560,mode=2),
 widget(17,PIE,'F','Subir',.87,.36,640,mode=2),
 widget(20,PIE,'FOLDER','Más',.56,.075,720,400,'square',4,.5,folded=True,kids=range(21,32))]
pie+=panel(20,21,XS,YS,[('UPARR','Celu ▲'),('DOWNARR','Celu ▼'),('ENTER','OK'),('BACKSPACE','Volver'),
 ('CTRL','Agacharse'),('E','Acción'),('WHEELUP','Arma +'),('WHEELDOWN','Arma −'),('V','Vista'),('LEFTARR','Celu ◀'),('RIGHTARR','Celu ▶')])
auto=[widget(40,AUTO,'A','◀',.085,.72,1100,mode=1),
 widget(41,AUTO,'D','▶',.215,.72,1100,mode=1),
 widget(42,AUTO,'MOUSEPAD','Cámara',.52,.5,4300,4600,'largeSquare',0,.001,mouse=4,sens=3,src='MOUSEPAD'),
 widget(43,AUTO,'W','Acelerar',.93,.62,1050,mode=1),
 widget(44,AUTO,'S','Frenar',.80,.80,900,mode=1),
 widget(45,AUTO,'SPACE','Mano',.925,.89,640,mode=1),
 widget(46,AUTO,'M_LEFT','Disparar',.80,.50,640,mode=2),
 widget(47,AUTO,'F','Bajar',.93,.33,640,mode=2),
 widget(50,AUTO,'FOLDER','Más',.56,.075,720,400,'square',4,.5,folded=True,kids=range(51,62))]
auto+=panel(50,51,XS,YS,[('WHEELUP','Radio +'),('WHEELDOWN','Radio −'),('X','Sin radio'),('Q','Arma'),
 ('G','Bocina'),('H','Luces'),('V','Vista'),('C','Atrás'),('UPARR','Celu ▲'),('DOWNARR','Celu ▼'),('ENTER','OK')])
gta=[widget(PIE,-1,'FOLDER','A pie',.40,.075,720,400,'square',4,.5,folded=False,reveal=1,kids=[*range(10,18),20]),
 widget(AUTO,-1,'FOLDER','Auto',.48,.075,720,400,'square',4,.5,folded=True,reveal=1,kids=[*range(40,48),50])]+pie+auto+\
 menu(70,.32,.075,(.07,.17,.27),(.28,.41))
bal=[widget(1,-1,'M_RIGHT','Soltar',.955,.5,640,mode=2),widget(2,-1,'ESC','Pausa',.955,.2,640,mode=2)]+menu(70,.045,.2,(.14,.24,.34),(.2,.33))
# Zestiria usa mando: el juego muestra A/B/X/Y y asi andan tambien los menus
TX=(.40,.50,.60); TY=(.24,.37,.50)
zes=[widget(1,-1,'LSPAD','Moverte',.17,.64,3000,3000,'largeSquare',0,.001,sens=.588,float_=True,src='LSPAD'),
 widget(2,-1,'RSVPAD','Cámara',.69,.5,6200,4600,'largeSquare',0,.001,sens=6.03,src='RSVPAD'),
 widget(3,-1,'OSCB','B Atacar',.925,.60,1050,mode=2),
 widget(4,-1,'OSCA','A Artes',.845,.86,900,mode=2),
 widget(5,-1,'OSCX','X Guardia',.785,.60,900,mode=2),
 widget(6,-1,'OSCY','Y',.865,.35,640,mode=2),
 widget(7,-1,'RB','RB Blanco',.955,.33,720,mode=2),
 widget(8,-1,'RT','RT Blast',.945,.89,720,mode=2),
 widget(9,-1,'LB','LB Fusión',.955,.115,720,mode=2),
 widget(10,-1,'LT','LT',.72,.86,640,mode=2),
 widget(20,-1,'FOLDER','Serafines',.42,.075,900,400,'square',4,.5,folded=True,kids=range(21,30))]
zes+=panel(20,21,TX,TY,[('OSCSELECT','Select'),('OSCUP','▲'),('OSCSTART','Start'),('OSCLEFT','◀'),('OSCDOWN','▼'),('OSCRIGHT','▶'),
 ('OSCL3','L3'),('OSCR3','R3'),('ENTER','Enter')],mode=2)
zes+=menu(70,.32,.075,(.07,.17,.27),(.28,.41))
new=[profile('GTA 4',1,gta,PIE),profile('Balatro',ABS:=int(sys.argv[3]),bal),profile('Tales of Zestiria',1,zes)]
arr=O[1]['NS.objects']
for i,b in enumerate(new): O.append(b); arr.insert(1+i,UID(len(O)-1))
open(DST,'wb').write(enc(root))
# control
W,H=852,393
for b in unarch(open(DST,'rb').read())[1:4]:
    p=unarch(b); ws=[unarch(x) for x in p['buttonStates']]; by={w['sequence']:w for w in ws}
    assert len(by)==len(ws)
    for w in ws:
        if w['parentSequence']!=-1: assert w['sequence'] in by[w['parentSequence']]['sequenceSet'],w['name']
        for k in w['sequenceSet']: assert by[k]['parentSequence']==w['sequence']
    def box(w):
        x,y=map(float,w['position'].strip('{}').split(',')); return x*W,y*H,w['widthFactor']*W/1e4/2,w['heightFactor']*W/1e4/2,w['widgetShape']
    vis=lambda w,open_: w['parentSequence']==-1 or w['parentSequence'] in open_
    for op in ([1],[1,20],[1,70],[2],[2,50],[2,70],[70],[20]):
        v=[w for w in ws if vis(w,op) and w['widgetShape']!='largeSquare']
        for i,a in enumerate(v):
            x,y,rx,ry,s=box(a)
            if x-rx<0 or x+rx>W or y-ry<0 or y+ry>H: print('FUERA',p['name'],op,a['alias'])
            for c in v[i+1:]:
                X,Y,RX,RY,S=box(c)
                hit=(((x-X)**2+(y-Y)**2)**.5<rx+RX) if s==S=='round' else (abs(x-X)<rx+RX and abs(y-Y)<ry+RY)
                if hit: print('CHOCA',p['name'],op,a['alias'],c['alias'])
    print(p['name'],len(ws),'ok')
