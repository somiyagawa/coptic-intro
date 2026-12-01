import re,sys
def plain(h):
    h=re.sub(r'<span class="rt" aria-hidden="true">.*?</span></span>','',h,flags=re.S)
    h=re.sub(r'</(tr|li|p|h3|h2|h4)>','\n',h); h=re.sub(r'</t[dh]>',' │ ',h)
    h=re.sub(r'<[^>]+>','',h); h=re.sub(r'[ \t]+',' ',h); return re.sub(r'\n\s*\n+','\n',h)
def sec(page,sid):
    t=open(page,encoding='utf-8').read()
    i=t.index('<section class="view lesson" id="%s"'%sid); j=t.index('</section>',i); return plain(t[i:j])
if __name__=='__main__':
    print(sec(sys.argv[1],sys.argv[2]))
