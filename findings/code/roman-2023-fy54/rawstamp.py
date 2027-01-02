from imgfile import *

def block(file,n,base,used,nbytes):
    lens,sizes=limits(4194304,nbytes)
    slack=sizes.sum()-used
    assert 0<=slack<.5*4194304
    last=int(sizes[:n].sum())
    start=max(0,int(last-slack));stop=min(used,int(sizes[:n+1].sum()))
    b=fetch(file,base+start,base+stop)
    hits=[]
    for a in re.finditer(re.escape(struct.pack('<I',lens[n])), b[:last-start+8]):
        i=a.start()-4
        if i<0 or i>last-start or n==0 and i!=0:continue
        try:
            z,end=decode(b,i,lens[n:n+1])
            if n==len(lens)-1 and start+end!=used:continue
            if start+end<sizes[:n+1].sum()-slack:continue
            hits.append(z)
        except (ValueError,struct.error,AssertionError):continue
    assert len(hits)==1,(file,n,len(hits))
    return np.frombuffer(hits[0],'<u2').reshape(512,4096)

