"""Retrieve only the public, needed raw OmegaCAM detectors, verifying HDU identity.

The ESO endpoint serves compressed Rice FITS binary tables. Locate a header by
the FITS block grid. Validate EXTNAME and detector geometry. No approximate
detector offset is ever used to decode a pixel.
"""
from pathlib import Path
import hashlib,json,requests,time,re,io,sys,random,warnings,fcntl,os
import pandas as pd,numpy as np
from astropy.io import fits
from datetime import datetime,timezone
folder=Path('omega')
raw=folder/'raw';raw.mkdir(exist_ok=True)
meta=folder/'receipt';meta.mkdir(exist_ok=True)
DATA='https://dataportal.eso.org/dataPortal/file/'
rng=random.Random(520)
def stamp():return datetime.now(timezone.utc).strftime('%H:%M:%S')
def digest(b):return hashlib.sha256(b).hexdigest()
def detector(r):return r.dp_id+'-'+str(r.hdu)
def byte_range(key,a,b):
    assert a>=0 and b>a and b-a<17000000
    with requests.get(DATA+key,headers={'Range':f'bytes={a}-{b-1}','Accept-Encoding':'identity'},stream=True,timeout=100) as r:
        if r.status_code!=206:r.raise_for_status();raise IOError('Range not honored')
        hdr=re.fullmatch(r'bytes (\d+)-(\d+)/(\d+)',r.headers['Content-Range'])
        x,y,L=map(int,hdr.groups())
        assert x==a and y==b-1
        data=r.content
        assert len(data)==b-a
    time.sleep(rng.uniform(.4,1.1));return data,L
def header(data):
    for j in range(0,len(data)-79,80):
        if data[j:j+8]==b'END     ':
            stop=((j+80+2879)//2880)*2880
            with warnings.catch_warnings():
                warnings.simplefilter('ignore')
                h=fits.Header.fromstring(data[:stop].decode('ascii'),sep='')
            return h,stop
    raise ValueError('FITS header too short')
def first(r):
    name=raw/(r.dp_id+'.head')
    if name.exists():
        b=name.read_bytes()
        L=json.loads((meta/(r.dp_id+'.json')).read_bytes())['size']
    else:
        b,L=byte_range(r.dp_id,0,75000)
        if not b.startswith(b'SIMPLE  ='):raise ValueError('not a FITS file')
        h,p=header(b)
        assert h['ARCFILE']==r.dp_id+'.fits'
        assert abs(float(h['MJD-OBS'])-r.mjd_obs)<.5/86400
        assert abs(float(h['EXPTIME'])-r.exposure)<.1
        name.write_bytes(b)
        (meta/(r.dp_id+'.json')).write_text(json.dumps(dict(key=r.dp_id,size=L,sha256=digest(b)),indent=1))
    h,p=header(b)
    ext,hs=header(b[p:])
    assert ext['EXTNAME']=='ESO_CCD_#65'
    return b[:p],L,ext,hs
def chunk_size(ext,n):
    m=ext['PCOUNT']+ext['NAXIS1']*ext['NAXIS2']
    return n+2880*((m+2879)//2880)
def locate(r,phu,L,ext,n):
    ids=[65,66,67,68,73,74,75,76,81,82,83,84,89,90,91,92,69,70,71,72,77,78,79,80,85,86,87,88,93,94,95,96]
    name='ESO_CCD_#'+str(ids[r.hdu-1])
    if r.hdu==1:return len(phu),ext,n
    if r.hdu==2:
        start=len(phu)+chunk_size(ext,n)
        b,size=byte_range(r.dp_id,start,start+14400)
        assert size==L
        h,k=header(b)
        assert h['EXTNAME']==name
        return start,h,k
    center=len(phu)+int(np.rint((L-len(phu))*(r.hdu-1)/32/2880))*2880
    for count in [100,380,1275,2800]:
        start=max(len(phu),center-2880*count)
        stop=min(L,center+2880*count+14400)
        b,size=byte_range(r.dp_id,start,stop)
        assert size==L
        for j in range(0,len(b)-11520,2880):
            if b[j:j+8]!=b'XTENSION':continue
            h,k=header(b[j:j+11520])
            if h.get('EXTNAME')==name:return start+j,h,k
    raise ValueError('target header outside bracketing windows')
def verify(r,file):
    name=detector(r)
    with fits.open(io.BytesIO(file),disable_image_compression=True,memmap=False) as a:
        assert len(a)==2 and a[0].header['ARCFILE']==r.dp_id+'.fits'
        hd=a[1];h=hd.header
        assert h['ZCMPTYPE']=='RICE_1' and h['ZNAXIS1']==2144 and h['ZNAXIS2']==4200
        assert h['ESO DET CHIP INDEX']==1+(r.hdu-1)%16
        if 'CHECKSUM' in h:assert hd.verify_checksum()==1
        if 'DATASUM' in h:assert hd.verify_datasum()==1
        return h
def fetch(r):
    assert r.release_date<'2026-12-27' and r.hdu==32
    name=detector(r);out=raw/(name+'.fits');file=meta/(name+'.json')
    if out.exists():
        if not file.exists():raise ValueError('missing receipt')
        check=json.loads(file.read_bytes())
        assert digest(out.read_bytes())==check['sha256']
        return out
    phu,L,first_ext,n=first(r)
    if file.exists():
        c=json.loads(file.read_bytes())
        start,stop=c['start'],c['stop']
    else:
        start,ext,k=locate(r,phu,L,first_ext,n)
        stop=start+chunk_size(ext,k)
    a,L1=byte_range(r.dp_id,start,stop)
    assert L1==L
    data=phu+a;h=verify(r,data)
    receipt=dict(dp_id=r.dp_id,detector=r.hdu,extension=h['EXTNAME'],size=L,phu_stop=len(phu),start=int(start),stop=int(stop),sha256=digest(data),url=DATA+r.dp_id)
    if file.exists():assert receipt==json.loads(file.read_bytes())
    file.write_text(json.dumps(receipt,indent=1))
    out.write_bytes(data)
    return out
def all_rows():
    name=folder/'frozen.csv'
    assert digest(name.read_bytes())=='c7b1fabd3288992a49aae20ad8b92f95d6345890e963d92c6a3f59e09ca611de'
    return pd.read_csv(name).sort_values(['utc','hdu']).reset_index(drop=True)
def run(limit=33):
    lock=(folder/'stream.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    rows=all_rows();failed=0
    for rep in range(1):
        count=0
        for r in rows.iloc[:limit].itertuples(index=False):
            name=detector(r)
            if (folder/'PAUSE').exists():return
            if (raw/(name+'.fits')).exists() or (folder/'cal'/(name+'.npz')).exists():continue
            if sum(x.stat().st_size for x in raw.glob('*.fits'))>380000000:
                print('space cap',flush=True);return
            count+=1
            try:
                f=fetch(r);failed=0
                print(stamp(),'ok',r.target,name,f.stat().st_size,flush=True)
            except Exception as e:
                print(stamp(),'failed',name,repr(e)[:140],flush=True)
                failed+=1
                if failed>=2:return
                if not isinstance(e,(OSError,requests.RequestException)):raise
                if any(a in str(e) for a in ['401','403','429']):return
                time.sleep(rng.uniform(6.,18.))
            time.sleep(rng.uniform(1.,3.))
        if not count:return
if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else 33)
