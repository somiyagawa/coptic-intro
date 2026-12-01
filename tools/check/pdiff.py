import re,sys,difflib
def plain(h):
    h=re.sub(r'<span class="rt" aria-hidden="true">.*?</span></span>','',h,flags=re.S)
    h=re.sub(r'</(td|th|li|p|h3|h4|tr)>','\n',h)
    return re.sub(r'<[^>]+>','',h)
def secs(h):
    d={}
    for m in re.finditer(r'<section class="view lesson" id="([^"]+)"',h):
        j=h.find('</section>',m.start()); d[m.group(1)]=plain(h[m.start():j])
    return d
a=secs(open(sys.argv[1],encoding='utf-8').read()); b=secs(open(sys.argv[2],encoding='utf-8').read())
only=sys.argv[3].split(',') if len(sys.argv)>3 else None
for sid in b:
    if only and sid not in only: continue
    if a.get(sid)==b[sid]: continue
    A=[x.strip() for x in re.split(r'(?<=。)|\n',a.get(sid,'')) if x.strip()]; B=[x.strip() for x in re.split(r'(?<=。)|\n',b[sid]) if x.strip()]
    print('#####',sid)
    for l in difflib.unified_diff(A,B,lineterm='',n=0):
        if l.startswith(('---','+++','@@')): continue
        print(l[:300])
