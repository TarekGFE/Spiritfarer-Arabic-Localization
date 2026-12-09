import os,re,sys,collections
root=sys.argv[1]
hdr=re.compile(r'^key: (\S+) (-?\d+) v(\d+) (\w+)\s*$')
stats=collections.Counter(); words=collections.Counter(); uniq=set(); per=collections.Counter()
for dp,_,fs in os.walk(root):
  for f in fs:
    if not f.endswith('.txt'): continue
    p=os.path.join(dp,f); txt=open(p,encoding='utf-8-sig').read().split('\n')
    cur=None; buf=[]
    def flush():
      if cur:
        t='\n'.join(buf).strip('\n'); stats[cur[3]]+=1; w=len(re.sub(r'\{[^}]*\}|\[[^\]]*\]|<[^>]*>','',t).split()); words[cur[3]]+=w
        if t.strip(): uniq.add(t); per[os.path.relpath(p,root).split(os.sep)[0]]+=w
    for line in txt:
      m=hdr.match(line.rstrip('\r'))
      if m: flush(); cur=m.groups(); buf=[]
      else: buf.append(line.rstrip('\r'))
    flush()
print(stats, words, 'unique',len(uniq), 'totalwords',sum(words.values()))
for k,v in per.most_common(): print(v,k)
