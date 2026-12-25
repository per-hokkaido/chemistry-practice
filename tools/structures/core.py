"""構造式を、文字も線にしたSVGで描く。描いた図の原子・結合を別に用意したSMILESと照合する。"""
import math,json,re
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from rdkit import Chem
import subprocess
FP=subprocess.check_output("fc-list | grep -i 'LiberationSans-Regular' | head -1 | cut -d: -f1",shell=True,text=True).strip()
F=TTFont(FP);G=F.getGlyphSet();CM=F.getBestCmap();U=F['head'].unitsPerEm
SZ=20;BL=24;CAP=0.7*SZ
SUB=dict(zip('₀₁₂₃₄₅₆₇₈₉','0123456789'))
RED='#c92a4b';TEAL='#0b7285';COL={'r':RED,'t':TEAL,None:'currentColor'}
FR={'CH₃':('C',3),'CH₂':('C',2),'CH':('C',1),'HC':('C',1),'C':('C',0),'OH':('O',1),'HO':('O',1),'O':('O',0),'N':('N',0),'N⁺':('[N+]',0),'Cl':('Cl',0),
 'NH₂':('N',2),'H':('[H]',0),'COOH':('C(=O)O',0),'OCOCH₃':('OC(C)=O',0),'NO₂':('[N+](=O)[O-]',0)}
def glyphs(label,x,y,col):
    """左端x・ベースラインyから描く。戻り値: path, 幅, 主原子の中心x"""
    p=[];x0=x;cen=None;main='H' if label=='H' else 'N' if label.startswith('N') else 'O' if label.startswith('O') else 'C'
    for ch in label:
        s,dy=SZ,0
        if ch in SUB: ch,s,dy=SUB[ch],SZ*.68,SZ*.17
        if ch in '⁺⁻': ch,s,dy={'⁺':'+','⁻':'−'}[ch],SZ*.72,-SZ*.38
        g=CM[ord(ch)];k=s/U;pen=SVGPathPen(G,ntos=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.'))
        G[g].draw(TransformPen(pen,(k,0,0,-k,x,y+dy)));p.append(pen.getCommands());w=G[g].width*k
        if ch==main and cen is None: cen=x+w/2
        x+=w
    return f'<path d="{"".join(p)}" fill="{col}"/>',x-x0,cen
class Pic:
    def __init__(s): s.o=[];s.box=[9e9,9e9,-9e9,-9e9];s.at=[];s.bd=[];s.ion=''
    def ext(s,*pts):
        for x,y in pts: s.box=[min(s.box[0],x),min(s.box[1],y),max(s.box[2],x),max(s.box[3],y)]
    def line(s,a,b,n=1,col='currentColor',inner=None):
        dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy);nx,ny=-dy/L,dx/L
        for f in ({1:[0],2:[-2.6,2.6],3:[-4.6,0,4.6]}[n] if inner is None else [0]):
            s.o.append(f'<path d="M{a[0]+nx*f:.1f} {a[1]+ny*f:.1f}L{b[0]+nx*f:.1f} {b[1]+ny*f:.1f}" stroke="{col}" stroke-width="1.7" stroke-linecap="round"/>')
        s.ext(a,b)
    def label(s,t,x,cy,col='currentColor',atom=True,right=False):
        if right: x-=glyphs(t,0,0,col)[1]
        p,w,c=glyphs(t,x,cy+CAP/2,col);s.o.append(p);s.ext((x,cy-CAP/2-(3 if re.search('[⁺⁻]',t) else 0)),(x+w,cy+CAP/2+(5 if re.search('[₀-₉]',t) else 1)))
        i=None
        if atom: s.at.append(t);i=len(s.at)-1
        return i,x,x+w,c
    def bond(s,i,j,n): s.bd.append((i,j,n))
    def chain(s,x,cy,toks,prev=None):
        """toks: 'CH₃','-','=','#' と dict(l='C',u=('=','O'),d=('-','CH₃'),red=1)"""
        n=1;first=True
        for t in toks:
            if isinstance(t,str) and t[0] in '-=#':
                n={'-':1,'=':2,'#':3}[t[0]];s.line((x+3,cy),(x+3+BL*.85,cy),n,COL[t[1:] or None]);x+=BL*.85+6;continue
            t=t if isinstance(t,dict) else dict(l=t);col=COL[t.get('c')]
            i,a,b,c=s.label(t['l'],x,cy,col)
            if prev is not None:s.bond(prev,i,n)
            prev=i;x=b
            for k,sg in (('u',-1),('d',1)):
                if k in t:
                    bt,lab,*r=t[k];m={'-':1,'=':2}[bt];cc=COL[r[0] if r else None]
                    s.line((c,cy+sg*(CAP/2+4)),(c,cy+sg*(CAP/2+4+BL*.62)),m,cc)
                    _,w,c0=glyphs(lab,0,0,cc);j,*_=s.label(lab,c-c0,cy+sg*(CAP+8+BL*.62),cc);s.bond(i,j,m)
        return prev
    def ring(s,cx,cy,rot,R=25):
        V=[(cx+R*math.cos(math.radians(rot+60*k)),cy+R*math.sin(math.radians(rot+60*k))) for k in range(6)];b=len(s.at);s.at+=['*']*6
        for k in range(6):
            p,q=V[k],V[(k+1)%6];s.line(p,q);d=1+(k%2==1);s.bond(b+k,b+(k+1)%6,d)
            if d==2:
                f=lambda u:(u[0]+(cx-u[0])*.2,u[1]+(cy-u[1])*.2);a,e=f(p),f(q);s.line((a[0]+(e[0]-a[0])*.08,a[1]+(e[1]-a[1])*.08),(e[0]+(a[0]-e[0])*.08,e[1]+(a[1]-e[1])*.08),1)
        return b,V
    def svg(s):
        m=4;x,y,X,Y=s.box;w,h=X-x+2*m,Y-y+2*m
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x-m:.1f} {y-m:.1f} {w:.1f} {h:.1f}" width="{w:.0f}" height="{h:.0f}" fill="none">{"".join(s.o)}</svg>'
    def smiles(s):
        rw=Chem.RWMol();idx=[];want={}
        for t in s.at:
            if t=='*': idx.append(rw.AddAtom(Chem.Atom(6)));continue
            f,h=FR[t];fm=Chem.MolFromSmiles(f);o=rw.GetNumAtoms();rw.InsertMol(fm);idx.append(o)
            if fm.GetNumAtoms()==1: want[o]=h
        for i,j,n in s.bd: rw.AddBond(idx[i],idx[j],{1:Chem.BondType.SINGLE,2:Chem.BondType.DOUBLE,3:Chem.BondType.TRIPLE}[n])
        for a in rw.GetAtoms(): a.SetNumRadicalElectrons(0); a.SetNumExplicitHs(0); a.SetNoImplicit(a.GetAtomicNum()==1)
        m=rw.GetMol();m.UpdatePropertyCache(strict=True);Chem.SanitizeMol(m)
        for o,h in want.items():
            assert m.GetAtomWithIdx(o).GetTotalNumHs(includeNeighbors=True)-sum(n.GetAtomicNum()==1 for n in m.GetAtomWithIdx(o).GetNeighbors())==h,f'Hの数が合わない: {o} 図{h} 計算{m.GetAtomWithIdx(o).GetTotalNumHs()}'
        return Chem.CanonSmiles(Chem.MolToSmiles(Chem.RemoveHs(m))+s.ion)
