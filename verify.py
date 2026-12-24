"""Knit A20 teaching projects. Python 3.9+. Read-only and offline.
This reader is deliberately specific to the supplied Altium 18 PCB format.
It checks the selected placements and pad nets, not a production release.
"""
from pathlib import Path
import sys, re, struct, hashlib, zipfile, io, math, csv, itertools
from collections import Counter
ROOT=Path(__file__).resolve().parent
SLUG='a20-channel-reuse'
KEYS=['before', 'result', 'practice']
def require(condition,message):
    if not condition: raise ValueError(message)
def parse_manifest(b):
    return {line[66:]:line[:64] for line in b.decode('utf-8-sig').splitlines() if line}
def digest(b):
    return hashlib.sha256(b).hexdigest()
def get_pack():
    zpath=ROOT/(SLUG+'.zip')
    if zpath.exists():
        outer=parse_manifest((ROOT/'SHA256SUMS.txt').read_bytes())
        require(digest(zpath.read_bytes())==outer.get(zpath.name),'ZIP checksum mismatch')
        with zipfile.ZipFile(zpath) as z:
            require(z.testzip() is None,'ZIP CRC failed')
            files={name:z.read(name) for name in z.namelist()}
            require(len(files)==len(z.namelist()),'Duplicate file in package')
        manifest=parse_manifest(files.pop('SHA256SUMS.txt'))
    else:
        manifest=parse_manifest((ROOT/'SHA256SUMS.txt').read_bytes())
        for k in manifest:
            require(Path(k).is_absolute()==False and '..' not in Path(k).parts, 'Expected relative project names only')
        files={name:(ROOT/name).read_bytes() for name in manifest}
    require({k:digest(v) for k,v in files.items()}==manifest,'Project SHA-256 mismatch. Keep the reference files unchanged and edit a copy.')
    for k in KEYS:
        path=k+'/A20-'+k.capitalize()+'.PrjPcb'
        paths=re.findall(rb'(?im)^DocumentPath=([^\r\n]+)',files[path])
        for v in paths:
            s=v.decode('gbk').replace('\\','/')
            if s.lower().endswith(('.pcbdoc','.schdoc','.pcblib','.schlib')):
                require(k+'/'+s in files,'Missing document '+s)
    print('Verified',len(files),'files and',len(KEYS),'project document lists')
    return files
def u32(b,i):return struct.unpack_from('<I',b,i)[0]
def u16(b,i):return struct.unpack_from('<H',b,i)[0]
def streams(b):
    require(b[:8]==bytes.fromhex('D0CF11E0A1B11AE1'),'Expected a binary PcbDoc, not a PDF or text file')
    width=1<<u16(b,30)
    require(width in [512,4096],'Unsupported sector size')
    def sect(j):
        require(0<=j<len(b)//width-1,'Invalid sector index')
        return b[width*(1+j):width*(2+j)]
    def ints(x):return list(struct.unpack('<%dI'%(len(x)//4),x))
    pointers=ints(b[76:512])
    key=u32(b,68)
    for n in range(u32(b,72)):
        extra=ints(sect(key));pointers.extend(extra[:-1]);key=extra[-1]
    fat=[]
    for pt in pointers[:u32(b,44)]:fat.extend(ints(sect(pt)))
    def stream(pt):
        parts=[];visited=set()
        while pt<0xFFFFFFFA:
            require(pt not in visited,'Loop in compound document')
            visited.add(pt);parts.append(sect(pt));pt=fat[pt]
        return b''.join(parts)
    directory=stream(u32(b,48))
    records=[]
    for j in range(0,len(directory),128):
        entry=directory[j:j+128];name=entry[:max(0,u16(entry,64)-2)].decode('utf-16-le')
        records.append((name,entry))
    def lookup(pt,dest):
        visited=set()
        while pt<len(records):
            require(pt not in visited,'Invalid stream hierarchy')
            visited.add(pt);name,e=records[pt]
            if name.lower()==dest.lower():return e
            right=(len(dest),dest.upper())>(len(name),name.upper())
            pt=u32(e,72 if right else 68)
        raise ValueError('Missing '+dest+' stream in PcbDoc')
    def read(section):
        folder=next(e for name,e in records if name==section+'6' and e[66]==1)
        obj=lookup(u32(folder,76),'Data')
        size=u32(obj,120)
        require(size>=4096,'Small streams are outside this case reader')
        return stream(u32(obj,116))[:size]
    return read
def board(b):
    read=streams(b)
    def obj(data):
        return dict(x.split('=',1) for x in data.decode('gbk','replace').rstrip('\0').split('|') if '=' in x)
    def items(key,pads=False):
        chunk=read(key);i=0
        while i<len(chunk):
            if pads:i+=1
            row=[]
            for j in range(6 if pads else 1):
                length=u32(chunk,i);i+=4;row.append(chunk[i:i+length]);i+=length
            yield row if pads else obj(row[0])
        require(i==len(chunk),key+' stream format mismatch')
    def mil(v):return float(v.removesuffix('mil'))*.0254
    out=obj(read('Board'))
    vx,vy=([mil(s)for k,s in out.items() if re.fullmatch(a+r'\d+',k)]for a in ['VX','VY'])
    ox,oy=min(vx),min(vy)
    wh=[max(vx)-ox,max(vy)-oy]
    require(math.dist(wh,[197,100])<.01,'Unexpected board extent')
    parts={};ids=[];nets=[a['NAME'] for a in items('Nets')]
    for a in items('Components'):
        ref=a['SOURCEDESIGNATOR'];ids.append(ref)
        parts[ref]=(round(mil(a['X'])-ox,5),round(mil(a['Y'])-oy,5),round(float(a.get('ROTATION','0')),5)%360,a['LAYER'])
    pads=[]
    for name,_,_,_,p,_ in items('Pads',True):
        x,y=struct.unpack_from('<ii',p,13);ix=u16(p,3);j=u16(p,7)
        pads.append((ids[j] if j<len(ids)else '',name[1:].decode('gbk','replace'),nets[ix]if ix<len(nets)else '',round(.00000254*x-ox,5),round(.00000254*y-oy,5),round(.00000254*struct.unpack_from('<i',p,45)[0],5)))
    require(len(parts)==len(ids)==205 and len(pads)==772,'Expected 205 parts and 772 pads')
    return parts,pads
def pattern(parts,n):
    refs=['K'+str(500+n),'D'+str(600+n),'R'+str(600+n),'R'+str(500+n),'D'+str(620+n)]
    x,y=parts[refs[0]][:2];s=1 if n<=10 else -1
    return [(round(s*(u-x),4),round(s*(v-y),4),round((ang+(0 if n<=10 else 180))%360,2),layer) for u,v,ang,layer in (parts[q] for q in refs)]
def pins(pads):return Counter(p[:3] for p in pads)
def holes(pads):
    targets={q:q for q in ('J102','J103','J104','J105')}
    found={p[0]:p[3:5]for p in pads if p[0] in targets and p[2]=='GND' and abs(p[5]-3.0)<.0001}
    require(len(found)==4,'Expected four grounded 3 mm holes')
    return found
def match(a,b):
    names=sorted(a)
    options=[(sum(math.dist(a[u],b[v])for u,v in zip(names,perm)),perm)for perm in itertools.permutations(sorted(b))]
    return dict(zip(names,min(options)[1]))
def check_A(data,copy=None):
    before,layout,trial=[data[k][0]for k in KEYS];pads=data['result'][1]
    refs={r for r in layout if before[r]==layout[r]}
    require(refs==set('J101 J102 J103 J104 J105 J201 J301 J601 J602 J603 J604'.split()),'Fixed placements mismatch')
    require(sorted(p for p in pads if p[0] in refs)==sorted(p for p in data['before'][1] if p[0] in refs),'Fixed pads differ')
    require([r for r in layout if trial[r]!=layout[r]]==['D611'],'Expected one displaced D611')
    for j in range(1,21):require(pattern(layout,1)==pattern(layout,j),'Channel %d mismatch'%j)
    for j in range(1,6):
        require(abs(layout['C40'+str(j)][0]-layout['U40'+str(j)][0]+4.625)<.0001,'Capacitor position differs')
    for net,group in [('LOAD1',('K501.5','D601.2','J601.1')),('LOAD11',('K511.5','D611.2','J603.1'))]:
        require(all(any(p[0]+'.'+p[1]==key and p[2]==net for p in pads)for key in group),'Pin membership '+net)
    print('20/20 patterns incl. CH1. 7 connectors and 4 holes unchanged. LOAD1 and LOAD11 pad names match.')
    x,y,a,side=layout['D611'];u,v=layout['K511'][:2]
    print('D611 relative to K511 in mm: X %+.4f  Y %+.4f  absolute angle %.2f deg'%(x-u,y-v,a))
    if copy:
        parts,actual=board(Path(copy).read_bytes());rest=sorted(r for r in layout if r!='D611' and parts.get(r)!=layout[r])
        print('D611 in the copy',parts.get('D611'),'  other changed placements',rest)
        require(not rest,'Other placements changed')
        require(parts['D611']==layout['D611'],'D611 has not reached the reference pose')
        require(pins(actual)==pins(pads),'Pad membership changed')
        print('D611 restored. 204 other placements match. Inspect routing, clearances and DRC in AD.')
def run():
    files=get_pack();data={}
    for k in KEYS:
        parts,pads=board(files[k+'/'+k.capitalize()+'.PcbDoc'])
        rows=list(csv.DictReader(io.StringIO(files['data/'+k+'.csv'].decode('utf-8-sig'))))
        expected={r['ref']:(float(r['x_mm']),float(r['y_mm']),float(r['deg']),r['side'])for r in rows}
        require(parts==expected,'Placement CSV mismatch '+k+' '+str([(t,parts[t],expected.get(t))for t in parts if parts[t]!=expected.get(t)][:3]))
        print(k,'205 parts, 772 pads, CSV matches')
        data[k]=parts,pads
    require(all(pins(b)==pins(data[KEYS[0]][1])for a,b in data.values()),'Net assignments differ')
    if len(sys.argv)>2:raise SystemExit('python verify.py [path/to/copy.PcbDoc]')
    check_A(data,sys.argv[1] if len(sys.argv)==2 else None)
if __name__=='__main__':run()
