import struct,plistlib,sys
import lz4.block
def unpack(d):
    if d[:4]!=b'VLPR': return d
    comp=d[5]; n=struct.unpack('<Q',d[6:14])[0]; p=d[14:]
    if comp==0: return p
    out=b'';i=0
    while p[i:i+4]!=b'bv4$':
        t=p[i:i+4]
        if t==b'bv41':
            u,c=struct.unpack('<II',p[i+4:i+12]);out+=lz4.block.decompress(p[i+12:i+12+c],uncompressed_size=u,dict=out[-65536:]);i+=12+c
        elif t==b'bv4-':
            u,=struct.unpack('<I',p[i+4:i+8]);out+=p[i+8:i+8+u];i+=8+u
        else: raise Exception((comp,t))
    assert len(out)==n; return out
def unarch(b):
    p=plistlib.loads(b);o=p['$objects']
    def r(x):
        if isinstance(x,plistlib.UID): x=o[x.data]
        if x=='$null': return None
        if isinstance(x,dict):
            c=o[x['$class'].data]['$classname'] if '$class' in x else None
            if 'NS.objects' in x and 'NS.keys' not in x: return [r(y) for y in x['NS.objects']]
            if 'NS.data' in x: return x['NS.data']
            if 'NS.string' in x: return x['NS.string']
            return {'_c':c,**{k:r(v) for k,v in x.items() if k!='$class'}}
        return x
    return r(p['$top']['root'])
if __name__=='__main__':
    ps=[unarch(b) for b in unarch(unpack(open(sys.argv[1],'rb').read()))]
    for p in ps:
        bs=[unarch(b) for b in p.pop('buttonStates')]
        print('###',p['name'],len(bs),{k:v for k,v in p.items() if k in('touchMode','layoutOrientation','embedWithDefaultLayout','postExclusiveUnfoldedSequences','unfoldedExclusiveFolderSequence','isSelected')})
        for b in bs: print('  ',b['sequence'],b['parentSequence'],repr(b['name']),repr(b['alias']),b['position'],round(b['widthFactor'],2),round(b['heightFactor'],2),b['widgetShape'],'t%d m%d st%d bg%.2f folded%d hid%d anch%d'%(b['buttonType'],b['slideMode'],b.get('gameingWidgetStyle',-1),b['backgroundAlpha'],b['folded'],b['isHidden'],b.get('touchPointAnchored',0)),'mb%d'%b['mouseButtonAction'],'sx%.2f'%b['sensitivityFactorX'],b['sequenceSet'])
