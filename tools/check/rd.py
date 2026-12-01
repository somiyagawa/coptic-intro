import re,unicodedata,sys
def units(path):
    t=open(path,encoding='utf-8').read()
    out={}
    for m in re.finditer(r'<span class="rb"><span class="rt" aria-hidden="true"><span class="rl">(.*?)</span><span class="rk">(.*?)</span></span><span class="rw">(.*?)</span></span>',t,flags=re.S):
        rl,rk,rw=m.groups()
        rk=re.sub(r'<i class="kc">(.*?)</i>',r'[\1]',rk); rk=re.sub(r'<[^>]+>','',rk)
        rw=unicodedata.normalize('NFC',re.sub(r'<[^>]+>','',rw))
        out.setdefault(rw,{}); out[rw][(re.sub(r'<[^>]+>','',rl),rk)]=out[rw].get((re.sub(r'<[^>]+>','',rl),rk),0)+1
    return out
if __name__=='__main__':
    U=units(sys.argv[1])
    for pat in sys.argv[2:]:
        rx=re.compile(unicodedata.normalize('NFC',pat))
        hits=[(w,r) for w,r in U.items() if rx.search(w)]
        print('##',pat,len(hits))
        for w,r in sorted(hits,key=lambda x:x[0])[:14]:
            print('    %-14s %s'%(w,'  |  '.join('%s=%s×%d'%(a,b,n) for (a,b),n in r.items())))
