import re,sys
t=open(sys.argv[1]).read()
for ref,old,new in [('J1','(xy 0 4.72) (xy 0.44 5.33) (xy -0.44 5.33)','(xy 0 3.92) (xy 0.44 4.53) (xy -0.44 4.53)'),
                    ('J2','(xy 0 4.62) (xy 0.44 5.23) (xy -0.44 5.23)','(xy 0 3.82) (xy 0.44 4.43) (xy -0.44 4.43)'),
                    ('J3','(xy 0 4.62) (xy 0.44 5.23) (xy -0.44 5.23)','(xy 0 3.82) (xy 0.44 4.43) (xy -0.44 4.43)')]:
    i=t.find('(property "Reference" "%s"'%ref); s=t.rfind('\n\t(footprint',0,i); e=t.find('\n\t(footprint',i)
    pat=re.escape(old).replace(r'\ ',r'\s+'); n,k=re.subn(pat,new,t[s:e]); assert k==1,(ref,k); t=t[:s]+n+t[e:]
open(sys.argv[2],'w').write(t)
