import zlib,struct,glob,os
z=zlib.decompressobj()
buf=b'';start=True;skip=0
for path in sorted(glob.glob('chunk??')):
 for chunk in iter(lambda:None,None):pass
 with open(path,'rb') as f:
  while block:=f.read(262144):
   buf+=z.decompress(block)
   if start:print(buf[:12]);start=False;buf=buf[12:]
   while len(buf)>=12:
    n,size=struct.unpack('<IQ',buf[:12]);assert n<2048
    if len(buf)<12+n+size:break
    name=buf[12:12+n].decode()
    if 'gen26' in name or 'aston' in name or 'LICENSE' in name:print(name,size)
    if '/teams/astonmartin/' in name or name.endswith('gen26/ATTRIBUTION.json'):open('../../AMR26/Racecraft/'+os.path.basename(name),'wb').write(buf[12+n:12+n+size])
    buf=buf[12+n+size:]
print(buf[12:90])

