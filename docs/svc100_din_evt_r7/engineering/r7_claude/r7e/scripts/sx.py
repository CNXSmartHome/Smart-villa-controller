"""Minimal KiCad s-expression parser."""
import re
TOK=re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')
def parse(t):
    st=[[]]
    for m in TOK.finditer(t):
        s=m.group(0)
        if s=='(': st.append([])
        elif s==')': x=st.pop(); st[-1].append(x)
        elif s[0]=='"': st[-1].append(('S',s[1:-1].replace('\\"','"')))
        else: st[-1].append(s)
    return st[0][0] if len(st[0])==1 else st[0]
def name(n): return n[0] if isinstance(n,list) and n else None
def kids(n,k): return [c for c in n if isinstance(c,list) and c and c[0]==k]
def kid(n,k):
    r=kids(n,k); return r[0] if r else None
def val(x): return x[1] if isinstance(x,tuple) else x
