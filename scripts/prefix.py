import sys,re,pathlib
base=sys.argv[2].rstrip('/'); root=pathlib.Path(sys.argv[1])
for f in root.rglob('*.html'):
    s=f.read_text(encoding='utf8')
    s=re.sub(r'((?:href|src)=")/(?!/)',lambda m:m.group(1)+base+'/',s)
    s=re.sub(r'((?:href|src)=)/(?!/)([^\s>"]+)',lambda m:m.group(1)+base+'/'+m.group(2),s)
    s=re.sub(r'(url\(\s*["\']?)/(?!/)',lambda m:m.group(1)+base+'/',s)
    f.write_text(s,encoding='utf8')
