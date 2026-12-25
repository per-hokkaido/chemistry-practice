"""高分子の優先A 5要点と、有機（不斉炭素）の図。部品は figures.py と共通。"""
import math
from figures import *
FIG={}
def box(x,y,w,h,a,c='n',cl='',z=14): return R(x,y,w,h,c,8)+M(x+w/2,y+h/2+z*.36,a,cl,z,1)
def eq(x1,y1,x2,y2,g=4.5):
    """可逆を表す逆向きの2本矢印"""
    d=math.hypot(x2-x1,y2-y1);nx,ny=-(y2-y1)/d*g,(x2-x1)/d*g
    return A(x1+nx,y1+ny,x2+nx,y2+ny,'k',1.8)+A(x2-nx,y2-ny,x1-nx,y1-ny,'k',1.8)
# K092
def k92():
    o=[]
    for i,(n,br,ok,why) in enumerate((('乳酸',('OH','COOH','H','CH₃'),1,'4つとも違う'),('2-ブロモブタン',('Br','C₂H₅','H','CH₃'),1,'4つとも違う'),('2-プロパノール',('OH','CH₃','H','CH₃'),0,'CH₃が2つ'),('1-プロパノール',('OH','C₂H₅','H','H'),0,'Hが2つ'))):
        x,y=(i%2)*172,(i//2)*186;cx,cy=x+84,y+90
        o+=[R(x+1,y+1,166,178,'n',10),M(cx,y+22,n,'',14,1)]
        dup=[b for b in br if br.count(b)>1]
        for (dx,dy),b,c in zip(((0,-1),(1,0),(0,1),(-1,0)),br,('r','t','g','y')):
            o.append(L(cx+dx*13,cy+dy*12,cx+dx*30,cy+dy*24,'k',2))
            bx,by=cx+dx*53,cy+dy*36;w=46 if len(b)>2 else 32
            o+=[f'<rect x="{bx-w/2}" y="{by-12}" width="{w}" height="24" rx="7" class="q{"d" if b in dup else c if ok else "n"}"/>',M(bx,by+5,b,'on' if b in dup or ok else '',13,1)]
        o+=[M(cx-(4 if ok else 0),cy+6,'C','',17,1)]+([T(cx+3,cy-6,'＊','start','r',14,1)] if ok else [])
        o+=[M(cx,y+168,('○ ' if ok else '× ')+why,'t' if ok else 'r',13,1)]
    return S(368,*o,alt='不斉炭素の見分け方')
FIG['K092']=(k92(),'4つの異なる原子・原子団が、単結合で付いたCが不斉炭素。1つずつ書き出し、同じものが2つあれば外れる。すぐ隣の原子だけでなく、枝の先まで見て比べる。C=OやC≡Cの炭素は、相手が4つないので外れる。')
# K140
def pent(x,y,r=22,a=-90): return ' '.join(f'{x+r*math.cos(math.radians(a+72*k)):.1f},{y+r*math.sin(math.radians(a+72*k)):.1f}' for k in range(5))
def k140():
    o=[M(170,18,'ヌクレオチド（3つの部品）','',14,1)]
    o+=[C(52,64,19,'r','P',15),L(71,64,122,64,'k',2.4),f'<polygon points="{pent(146,66,27)}" class="bw k1"/>',M(146,71,'糖','',14,1),L(172,58,214,58,'k',2.4),box(214,40,84,36,'塩基','pt','t'),
        M(52,100,'リン酸','r',12.5,1),M(146,112,'五炭糖','',12.5,1),M(256,94,'A・G・C・T','s',12),M(193,50,'1′位','',11.5,1),M(98,56,'5′位','',11.5,1),L(4,126,336,126,'n',1),M(170,148,'DNAの二重らせん（平らに描いた図）','',13,1)]
    for i,(a,b,n) in enumerate((('A','T',2),('G','C',3),('T','A',2))):
        y=196+i*56
        for x,s,bx in((52,a,82),(288,b,204)):
            o+=[f'<polygon points="{pent(x,y,17,-90 if x<100 else 90)}" class="bw k1"/>',M(x,y+5,'糖','',11.5),L(x+16 if x<100 else x-16,y-3,bx if x<100 else bx+54,y-3,'k',2),box(bx,y-17,54,28,s,'pr' if n==3 else 'pt','r' if n==3 else 't',15)]
            if i<2:o+=[L(x,y+16,x,y+18,'k',2),C(x,y+28,10,'r','P',11),L(x,y+38,x,y+40,'k',2)]
        for k in range(n):o.append(L(140,y-3+(k-(n-1)/2)*8,200,y-3+(k-(n-1)/2)*8,'r',2,'4 5'))
        o.append(M(170,y+26,f'水素結合 {n}本','r',11.5,1))
    o+=[M(52,172,'5′末端','r',11.5,1),M(288,172,'3′末端','t',11.5,1),M(52,340,'3′末端','t',11.5,1),M(288,340,'5′末端','r',11.5,1)]
    return S(346,*o,alt='ヌクレオチドとDNAの塩基対')+'<table><tr><th></th><th>糖（2′位の炭素）</th><th>塩基</th></tr><tr><td><b>DNA</b></td><td>デオキシリボース<br><small>2′位は <b class="r">H</b></small></td><td>A・G・C・<b class="r">T</b></td></tr><tr><td><b>RNA</b></td><td>リボース<br><small>2′位は <b class="r">OH</b></small></td><td>A・G・C・<b class="r">U</b></td></tr></table>'
FIG['K140']=(k140(),'糖とリン酸が交互につながって鎖になり、塩基どうしの水素結合が2本の鎖をつなぐ。2本の鎖は、5′末端と3′末端の向きが逆。リンPがあるのはリン酸だけ。AMPは、アデニン・リボース・リン酸1個からなる。')
# K141
def ring(cx,cy,kind):
    P1={1:(42,0),2:(20,24),3:(-20,24),4:(-42,0),5:(-20,-24),'O':(22,-24)};q=lambda k:(cx+P1[k][0],cy+P1[k][1]);o=[]
    def bond(a,b,w=2):o.append(L(*q(a),*q(b),'k',w))
    bond(1,2,2.6);bond(2,3,4.4);bond(3,4,2.6);bond(4,5)
    def sub(k,d,s,c='',dx=0,a='middle',l=15):
        x,y=q(k);o.append(L(x,y,x,y+d*l,c or 'k',2));o.append(T(x+dx,y+d*(l+(4 if d<0 else 14)),s,a,c,12.5,1 if c else 0))
    sub(5,-1,'CH₂OH');sub(4,1,'OH',dx=-4);sub(3,-1,'OH',l=12);sub(2,1,'OH')
    if kind!='chain':
        o+=[L(*q(5),cx+13,cy-24,'k',2),L(cx+29,cy-18,*q(1),'k',2),T(cx+22,cy-19.5,'O','middle','',13.5,1)]
        sub(1,1 if kind=='a' else -1,'OH','r',dx=4,l=17)
    else:
        x,y=q(5);o+=[L(x,y,x+14,y,'k',2),T(x+17,y+5,'OH','start','',12.5)]
        x,y=q(1);o+=[T(x,y+5,'C','middle','r',14,1),L(x+5,y-8,x+15,y-20,'r',2),L(x+9,y-5,x+19,y-17,'r',2),T(x+16,y-23,'O','start','r',14,1),L(x+7,y+6,x+15,y+14,'r',2),T(x+16,y+24,'H','start','r',14,1)]
        o[0]=L(cx+37,cy+6,*q(2),'k',2.6)
    o.append(T(cx+(30 if kind!='chain' else 28),cy+(4 if kind!='chain' else 0),'1','end' if kind=='chain' else 'middle','s',11))
    return ''.join(o)
def k141():
    return S(306,M(82,16,'α-グルコース','',13.5,1),M(258,16,'β-グルコース','',13.5,1),ring(78,84,'a'),ring(254,84,'b'),
      R(56,164,228,138,'pr',12),ring(156,232,'chain'),M(252,184,'鎖状','r',14,1),T(278,279,'ホルミル基','end','r',12,1),T(278,294,'（アルデヒド基）','end','r',10.5),
      eq(54,134,78,160),eq(304,132,274,160),alt='グルコースの環状構造と鎖状構造')+k141b()
def k141b():
    hexa=lambda x,y:f'<polygon points="{x-30},{y} {x-15},{y-20} {x+15},{y-20} {x+30},{y} {x+15},{y+20} {x-15},{y+20}" class="bw k1"/>'
    o=[]
    for y,n,k in((20,'マルトース：還元性あり',1),(114,'スクロース：還元性なし',0)):
        c=y+48;o+=[T(4,y,n,'start','t' if k else 'r',13.5,1),hexa(62,c),M(62,c+5,'グルコース','',10.5,1),T(94,c-8,'1位','start','',11,1),L(92,c,122,c,'k',2.2),M(131,c+5,'O','',14,1),L(140,c,170,c,'k',2.2),T(168,c-8,'4位' if k else '2位','end','',11,1)]
        o+=[hexa(200,c) if k else f'<polygon points="{pent(200,c,30)}" class="bw k1"/>',*([M(200,c+5,'グルコース','',10.5,1)] if k else [M(200,c+1,'フルク','',10.5,1),M(200,c+14,'トース','',10.5,1)])]
        if k:o+=[L(230,c,256,c,'r',2.4),T(260,c+5,'OH','start','r',15,1),T(234,c-8,'1位','start','r',11,1),T(260,c+22,'遊離のOH','start','r',11,1)]
        else:o+=[T(240,c-3,'1位も2位も','start','r',11.5,1),T(240,c+14,'結合に使われた','start','r',11.5,1)]
    return S(194,*o,alt='マルトースとスクロースの比較')
FIG['K141']=(k141(),'OHがあるだけでは、還元性は示さない。見るのは、1位（フルクトースでは2位）に遊離のOHが残っているか。そこが開くと、ホルミル基が現れる。フルクトースはケトンだが、塩基性の水溶液中でアルデヒドに変わる。トレハロースとサリシンは、スクロースと同じく開環できない。')
# K145
def k145():
    o=[M(170,16,'主に存在する形','',13.5,1)];f=lambda y,t:f'<text x="164" y="{y}" text-anchor="middle" font-size="16" font-weight="700">{t}</text>'
    rows=((24,'pH 2','酸性','<tspan class="r">H₃N⁺</tspan>–CH₂–COOH','+1','r',('陰極へ',)),(122,'pH 約6','等電点付近','<tspan class="r">H₃N⁺</tspan>–CH₂–<tspan class="t">COO⁻</tspan>','0','k',('等電点では','移動しない')),(220,'pH 12','塩基性','H₂N–CH₂–<tspan class="t">COO⁻</tspan>','−1','t',('陽極へ',)))
    for y,p,n,t,q,c,mv in rows:
        o+=[R(1,y,338,60,{'r':'pr','k':'n','t':'pt'}[c],10),T(9,y+25,p,'start','',14,1),T(9,y+44,n,'start','s',11),f(y+36,t),C(264,y+(29 if len(mv)==1 else 20),13 if len(mv)>1 else 15,c,q,13)]
        o+=[T(285,y+34,mv[0],'start','',12,1)] if len(mv)==1 else [M(296,y+45+0*k,t2,'',10.5,1) if 0 else T(282 if k==0 else 282,y+18+k*0+(0 if k==0 else 14),t2,'start','',10.5,1) for k,t2 in enumerate(mv)]
    for y,t in((84,'–COOH の H⁺ が外れる'),(182,'–NH₃⁺ の H⁺ が外れる')):o+=[eq(130,y+4,130,y+34),T(148,y+23,t,'start','r',13,1)]
    return S(284,*o,alt='pHによるグリシンの電荷')
FIG['K145']=(k145(),'pHを上げると、COOH、NH₃⁺の順にH⁺が外れる。平均の電荷は＋1→0→−1と変わる。電離平衡なので、1種類だけになるわけではない。H₂N–CH₂–COOHの形は、水溶液中ではほとんどない。結晶でも双性イオンで並ぶ。')
# K146
def k146():
    t=lambda x,y,s,z=15:f'<text x="{x}" y="{y}" text-anchor="middle" font-size="{z}" font-weight="700">{s}</text>'
    r=lambda s:f'<tspan class="r">{s}</tspan>'
    g=lambda s:f'<tspan class="t">{s}</tspan>'
    X=dict(n=44,a=98,c=150,m=202,b=254,o=310);y=140
    o=[R(1,6,160,44,'w',9),R(179,6,160,44,'w',9),t(81,34,'H₂N–CHR₁–CO–'+r('OH'),14.5),t(259,34,r('H')+'–NH–CHR₂–COOH',14.5),
      A(170,54,170,84,'k',2.6),A(180,66,226,66,'r',2.4),T(232,71,'H₂O が外れる','start','r',13,1),R(6,90,328,92,'w',9),R(132,94,90,84,'pt',9)]
    for a,b,k in(('n','a','k'),('a','c','k'),('c','m','t'),('m','b','k'),('b','o','k')):
        p={'n':16,'a':12,'c':8,'m':8,'b':12,'o':24};o.append(L(X[a]+p[a]+1,y,X[b]-p[b]-1,y,k,3 if k=='t' else 2))
    o+=[t(X['n'],y+5,'H₂N'),t(X['a'],y+5,'CH'),t(X['c'],y+5,g('C')),t(X['m'],y+5,g('N')),t(X['b'],y+5,'CH'),t(X['o'],y+5,'COOH')]
    o+=[L(X['c']-3,y-9,X['c']-3,y-23,'t',2),L(X['c']+3,y-9,X['c']+3,y-23,'t',2),t(X['c'],y-27,g('O')),L(X['m'],y+9,X['m'],y+20,'t',2),t(X['m'],y+35,g('H'))]
    for k,q in(('a','R₁'),('b','R₂')):o+=[L(X[k],y+9,X[k],y+20,'k',2),t(X[k],y+35,q,14)]
    o+=[T(8,200,'N末端','start','',13,1),T(8,216,'遊離のアミノ基','start','s',11),M(177,200,'ペプチド結合','t',13,1),T(332,200,'C末端','end','',13,1),T(332,216,'遊離のカルボキシ基','end','s',11)]
    return S(224,*o,alt='ペプチド結合のでき方')+'<table class="mx"><tr><th>つなぎ方</th><th>結合の数</th><th>外れる水</th></tr><tr><td>ジペプチド</td><td>1</td><td>1</td></tr><tr><td>トリペプチド</td><td>2</td><td>2</td></tr><tr><td>環状ジペプチド</td><td><b>2</b></td><td><b>2</b></td></tr></table>'
FIG['K146']=(k146(),'数えるのは–CO–NH–のCとNの結合。このNは、遊離のアミノ基には数えない。鎖状なら（アミノ酸の数−1）個、環状ならアミノ酸の数と同じになる。')
# K147
sw=lambda *c:'<span class="sw">'+('<i>→</i>'.join(f'<i style="background:{x}"></i>' for x in c))+'</span>'
FIG['K147']=(f'<table><tr><th>反応</th><th>見ている所</th><th>色</th></tr><tr><td><b>ビウレット</b><br><small>NaOH＋CuSO₄</small></td><td>ペプチド結合<br><b class="t">–CO–NH–</b> が<br><b class="r">2個以上</b></td><td>{sw("#9a3b86")}赤紫色</td></tr><tr><td><b>ニンヒドリン</b><br><small>加えて温める</small></td><td>遊離のアミノ基<br><b class="r">–NH₂</b></td><td>{sw("#6a3f9a")}青紫〜赤紫色</td></tr><tr><td><b>キサントプロテイン</b><br><small>濃硝酸と加熱<br>→塩基</small></td><td><b class="r">ベンゼン環</b><br><small>主にチロシン、トリプトファン</small></td><td>{sw("#ecc93e","#e58a1f")}黄色→橙黄色</td></tr></table>','ジペプチドは結合が1個なので、ビウレット反応を示さない。グリシンだけのペプチドはベンゼン環がないので、キサントプロテイン反応を示さない。橙黄色になるのは、塩基を加えてから。フェニルアラニンは反応しにくい。色の濃さは、濃度などで変わる。')
CSS='''.qr{fill:#c92a4b}.qt{fill:#0b7285}.qg{fill:#5c6b70}.qy{fill:#8a5fae}.qd{fill:#c92a4b}.qn{fill:none;stroke:var(--line);stroke-width:1.6}.k1{stroke:var(--ink);stroke-width:1.8}
.sw{display:flex;align-items:center;gap:3px}.sw i{font-style:normal;font-size:.8rem}.sw i[style]{width:22px;height:16px;border-radius:4px;border:1px solid #7d8f96}'''
