from core import *
from rdkit.Chem.rdMolDescriptors import CalcMolFormula
import html
r=lambda l,**k:dict(l=l,c='r',**k);t=lambda l,**k:dict(l=l,c='t',**k);D=lambda l,**k:dict(l=l,**k)
def chain(*a): p=Pic();p.chain(0,0,a);return p
def mono(*a,left=None):
    p=Pic();b,V=p.ring(0,0,0);x=V[0][0];p.line((x,0),(x+BL*.8,0));p.chain(x+BL*.8+3,0,a,prev=b)
    if left:
        x=V[3][0];p.line((x,0),(x-BL*.8,0));i,*_=p.label(left['l'],x-BL*.8-3,0,COL[left['c']],right=True);p.bond(b+3,i,1)
    return p
def ortho(up,dn):
    p=Pic();b,V=p.ring(0,0,-30)
    for v,l,sg in ((0,up,-1),(1,dn,1)):
        x,y=V[v];e=(x+BL*.72,y+sg*BL*.42);p.line((x,y),e);p.chain(e[0]+3,e[1]+sg*3,l,prev=b+v)
    return p
def anhydride():
    p=Pic();b,V=p.ring(0,0,-30);cs=[];ox=V[0][0]+44
    for v,sg in ((0,-1),(1,1)):
        x,y=V[v];c=(x+24,y+sg*9);p.line((x,y),(c[0]-9,c[1]-sg*3));i,a,bb,cc=p.label('C',c[0]-7,c[1],RED);p.bond(b+v,i,1)
        p.line((cc,c[1]+sg*(CAP/2+3)),(cc,c[1]+sg*(CAP/2+3+BL*.55)),2,RED);_,w,c0=glyphs('O',0,0,RED);j,*_=p.label('O',cc-c0,c[1]+sg*(CAP+6+BL*.55),RED);p.bond(i,j,2);cs.append((i,bb,c[1]))
    o,a,_,oc=p.label('O',ox,0,RED)
    for (i,bx,y),sg in zip(cs,(-1,1)): p.line((bx+2,y-sg*4),(oc-6,sg*(CAP/2+4)),1,RED);p.bond(i,o,1)
    return p
def diazo():
    p=mono(r('N⁺'),'#r',r('N'));x0,y0,x1,y1=p.box
    for x,s in ((x0-7,1),(x1+7,-1)): p.o.append(f'<path d="M{x+s*6:.1f} {y0-6:.1f}H{x:.1f}V{y1+6:.1f}H{x+s*6:.1f}" stroke="currentColor" stroke-width="1.6"/>');p.ext((x,y0-7),(x,y1+7))
    p.label('Cl⁻',p.box[2]+9,0,atom=False);p.ion='.[Cl-]';return p
CO=lambda side='u':r('C',**{side:('=','O','r')})
CC=lambda:(t('CH₂'),'=t',t('CH'))
EST=lambda *a:chain('CH₃','-',CO(),'-r',r('O'),'-',*a)
COOH=lambda:(CO(),'-r',r('OH'))
# id: (群, 名前, 図, 照合用, 官能基, 分類, [反応・見分け方])
L=[
(1,1,'エチレン',chain(t('CH₂'),'=t',t('CH₂')),'C=C','炭素間二重結合','アルケン',['付加反応・付加重合をする']),
(2,1,'アセチレン',chain(t('HC'),'#t',t('CH')),'C#C','炭素間三重結合','アルキン',['4個の原子が一直線に並ぶ','HCl・HCN・酢酸・水が付加する']),
(3,1,'プロペン',chain(*CC(),'-','CH₃'),'C=CC','炭素間二重結合','アルケン',['水が付加すると主に2-プロパノール']),
(4,1,'塩化ビニル',chain(*CC(),'-',r('Cl')),'C=CCl','C=C・塩素原子','ビニル化合物',['アセチレン＋HCl','付加重合でポリ塩化ビニル']),
(5,1,'アクリロニトリル',chain(*CC(),'-',r('C'),'#r',r('N')),'C=CC#N','C=C・シアノ基','ビニル化合物',['アセチレン＋HCN','付加重合してアクリル繊維の主原料']),
(6,1,'酢酸ビニル',EST(t('CH'),'=t',t('CH₂')),'C=COC(C)=O','C=C・エステル結合','ビニル化合物',['アセチレン＋酢酸','ビニル基に付くのは単結合のO']),
(28,1,'スチレン',mono(t('CH'),'=t',t('CH₂')),'C=Cc1ccccc1','炭素間二重結合','ビニル化合物・芳香族',['付加重合でポリスチレン']),
(7,1,'ビニルアルコール',chain(*CC(),'-',r('OH')),'C=CO','C=C・ヒドロキシ基','不安定な物質',['C=CのCにOHが直結','すぐアセトアルデヒドに変わる']),
(29,2,'メタノール',chain('CH₃','-',r('OH')),'CO','ヒドロキシ基','第一級アルコール',['酸化でホルムアルデヒド','ヨードホルム反応は示さない']),
(9,2,'エタノール',chain('CH₃','-','CH₂','-',r('OH')),'CCO','ヒドロキシ基','第一級アルコール',['酸化でアセトアルデヒド→酢酸','ヨードホルム反応を示す']),
(11,2,'1-プロパノール',chain('CH₃','-','CH₂','-','CH₂','-',r('OH')),'CCCO','ヒドロキシ基','第一級アルコール',['OHの付いたCに、Cが1個付く','酸化でアルデヒド→カルボン酸']),
(13,2,'2-プロパノール',chain('CH₃','-',D('CH',d=('-','OH','r')),'-','CH₃'),'CC(O)C','ヒドロキシ基','第二級アルコール',['OHの付いたCに、Cが2個付く','酸化でアセトン。ヨードホルム反応を示す']),
(30,2,'2-メチル-2-プロパノール',chain('CH₃','-',D('C',u=('-','CH₃'),d=('-','OH','r')),'-','CH₃'),'CC(C)(C)O','ヒドロキシ基','第三級アルコール',['OHの付いたCに、Cが3個付く','酸化されにくい']),
(31,2,'ジメチルエーテル',chain('CH₃','-',r('O'),'-','CH₃'),'COC','エーテル結合','エーテル',['エタノールの構造異性体','Naと反応しない']),
(17,2,'ジエチルエーテル',chain('CH₃','-','CH₂','-',r('O'),'-','CH₂','-','CH₃'),'CCOCC','エーテル結合','エーテル',['エタノール2分子から水が外れる（約140℃）']),
(32,3,'ホルムアルデヒド',chain('H','-',CO(),'-r',r('H')),'C=O','ホルミル基（アルデヒド基）','アルデヒド',['メタノールの酸化で生じる','銀鏡反応を示す']),
(8,3,'アセトアルデヒド',chain('CH₃','-',CO(),'-r',r('H')),'CC=O','ホルミル基（アルデヒド基）','アルデヒド',['エタノールの酸化、アセチレン＋水','銀鏡反応・ヨードホルム反応を示す']),
(33,3,'プロピオンアルデヒド',chain('CH₃','-','CH₂','-',CO(),'-r',r('H')),'CCC=O','ホルミル基（アルデヒド基）','アルデヒド',['別名プロパナール。銀鏡反応を示す','1-プロパノールの酸化で生じる']),
(14,3,'アセトン',chain('CH₃','-',CO(),'-','CH₃'),'CC(C)=O','カルボニル基','ケトン',['2-プロパノールの酸化で生じる','ヨードホルム反応を示すが、銀鏡反応は示さない']),
(34,3,'ギ酸',chain('H','-',*COOH()),'OC=O','カルボキシ基','カルボン酸',['H–C=Oの部分はホルミル基でもある','酸なのに銀鏡反応を示す']),
(10,3,'酢酸',chain('CH₃','-',*COOH()),'CC(=O)O','カルボキシ基','カルボン酸',['アセトアルデヒドの酸化で生じる','NaHCO₃と反応してCO₂が発生']),
(12,3,'プロピオン酸',chain('CH₃','-','CH₂','-',*COOH()),'CCC(=O)O','カルボキシ基','カルボン酸',['1-プロパノールを十分に酸化']),
(15,3,'酢酸エチル',EST('CH₂','-','CH₃'),'CCOC(C)=O','エステル結合','エステル',['C=O側が酸、単結合のO側がアルコールに由来','加水分解で酢酸とエタノール']),
(16,3,'無水酢酸',chain('CH₃','-',CO(),'-r',r('O'),'-r',CO(),'-','CH₃'),'CC(=O)OC(C)=O','酸無水物の構造','酸無水物',['酢酸2分子から水が外れる','アセチル化に使う']),
(18,4,'フェノール',mono(r('OH')),'Oc1ccccc1','フェノール性ヒドロキシ基','フェノール類',['炭酸より弱い酸','塩化鉄(Ⅲ)で呈色する']),
(35,4,'ベンジルアルコール',mono('CH₂','-',r('OH')),'OCc1ccccc1','ヒドロキシ基','第一級アルコール',['OHが環に直結していない','塩化鉄(Ⅲ)で呈色しない']),
(19,4,'安息香酸',mono(r('COOH')),'OC(=O)c1ccccc1','カルボキシ基','カルボン酸',['炭酸より強い酸','NaHCO₃と反応してCO₂が発生']),
(20,4,'サリチル酸',ortho([r('OH')],[r('COOH')]),'OC(=O)c1ccccc1O','フェノール性ヒドロキシ基・カルボキシ基','オルト置換体',['塩化鉄(Ⅲ)で呈色する','NaHCO₃と反応してCO₂が発生']),
(36,4,'p-ヒドロキシ安息香酸',mono(r('COOH'),left=r('HO')),'OC(=O)c1ccc(O)cc1','フェノール性ヒドロキシ基・カルボキシ基','パラ置換体',['サリチル酸の位置異性体']),
(21,4,'アセチルサリチル酸',ortho([r('O'),'-r',CO(),'-','CH₃'],[r('COOH')]),'CC(=O)Oc1ccccc1C(=O)O','エステル結合・カルボキシ基','サリチル酸のOHをアセチル化',['環に付くのはO','遊離のフェノール性OHがなく、通常は塩化鉄(Ⅲ)で呈色しない']),
(37,4,'サリチル酸メチル',ortho([r('OH')],[CO('d'),'-r',r('O'),'-','CH₃']),'COC(=O)c1ccccc1O','フェノール性ヒドロキシ基・エステル結合','サリチル酸のCOOHをエステル化',['環に付くのはC','塩化鉄(Ⅲ)で呈色する']),
(22,4,'ニトロベンゼン',mono(r('NO₂')),'O=[N+]([O-])c1ccccc1','ニトロ基','芳香族ニトロ化合物',['還元するとアニリン']),
(23,4,'アニリン',mono(r('NH₂')),'Nc1ccccc1','アミノ基','芳香族アミン',['弱い塩基。塩酸と塩をつくって溶ける','ニトロベンゼンの還元で生じる']),
(24,4,'塩化ベンゼンジアゾニウム',diazo(),'N#[N+]c1ccccc1.[Cl-]','ジアゾニウム基','イオンからなる塩',['アニリンから低温でつくる','ナトリウムフェノキシドとカップリング']),
(25,4,'クメン',mono(r('CH',d=('-r'[0],'CH₃','r')),'-r',r('CH₃')),'CC(C)c1ccccc1','イソプロピル基（置換基）','芳香族炭化水素',['ベンゼン＋プロペン','クメン法でフェノールとアセトンになる']),
(26,4,'フタル酸',ortho([r('COOH')],[r('COOH')]),'OC(=O)c1ccccc1C(=O)O','カルボキシ基 2個','オルト置換体',['加熱で水が外れ、無水フタル酸になる']),
(27,4,'無水フタル酸',anhydride(),'O=C1OC(=O)c2ccccc12','酸無水物の構造','環状の酸無水物',['フタル酸の加熱で生じる','ナフタレンの酸化でも生じる'])]
GN={1:'不飽和炭化水素とビニル化合物',2:'アルコールとエーテル',3:'アルデヒド・ケトン・カルボン酸・エステル',4:'芳香族化合物'}
if __name__=='__main__':
    tr=str.maketrans('0123456789','₀₁₂₃₄₅₆₇₈₉');K=.78;e=html.escape
    P={n:p for _,_,n,p,*_ in L}
    def svg(p,k=K):
        s=p.svg();w,h=map(float,re.search(r'width="(\d+)" height="(\d+)"',s).groups())
        return re.sub(r'width="\d+" height="\d+"',f'width="{w*k:.0f}" height="{h*k:.0f}"',s,count=1),w*k
    bad=0;out={};H='';widest=0
    assert sorted(x[0] for x in L)==list(range(1,38)) and len(P)==37
    for g in GN:
        H+=f'<h2>{GN[g]}</h2><div class=g>'
        for i,gg,n,p,sm,fg,cl,nt in L:
            if gg!=g: continue
            a,b=p.smiles(),Chem.CanonSmiles(sm)
            if a!=b: bad+=1;print('NG',i,n,a,b)
            f=CalcMolFormula(Chem.MolFromSmiles(sm)).translate(tr).replace('C₆H₅ClN₂','C₆H₅N₂Cl')
            v,w=svg(p);widest=max(widest,w);out[f's{i:02}']=dict(name=n,formula=f,group=fg,cls=cl,notes=nt,svg=p.svg())
            H+=f'<div class=c><div class=n><i>S{i:02}</i><b>{n}</b><span>{f}</span></div><div class=s>{v}</div><div class=t>{"".join(f"<em class={chr(116) if x in ("C=C","炭素間二重結合","炭素間三重結合") else chr(114)}>{x}</em>" for x in fg.split("・"))}</div><small>{cl}</small><ul>{"".join(f"<li>{e(x)}</li>" for x in nt)}</ul></div>'
        H+='</div>'
    assert not bad;print('照合OK',len(L),'最大幅',widest);json.dump(out,open('structures.json','w'),ensure_ascii=False)
    q=lambda n,k=.82:f'<div class=q>{svg(P[n],k)[0]}<b>{n}</b></div>'
    ar=lambda x:f'<div class=a>{x}<br>→</div>'
    X=[('H','エチレン','ポリエチレン'),('CH₃','プロペン','ポリプロピレン'),('Cl','塩化ビニル','ポリ塩化ビニル'),('CN','アクリロニトリル','ポリアクリロニトリル'),('OCOCH₃','酢酸ビニル','ポリ酢酸ビニル'),('C₆H₅','スチレン','ポリスチレン')]
    T=[('フェノール','○','×'),('サリチル酸','○','○'),('アセチルサリチル酸','×','○'),('サリチル酸メチル','○','×'),('安息香酸','×','○'),('ベンジルアルコール','×','×')]
    H+='<section><h1>並べて見分ける</h1><h2>① アルコールの酸化：OHの付いたCに、Cが何個付いているか</h2>'
    H+=f'<div class=f><strong>第一級</strong>{q("1-プロパノール")}{ar("酸化")}{q("プロピオンアルデヒド")}{ar("酸化")}{q("プロピオン酸")}</div><div class=f><strong>第二級</strong>{q("2-プロパノール")}{ar("酸化")}{q("アセトン")}<p>これ以上は酸化されにくい</p></div><div class=f><strong>第三級</strong>{q("2-メチル-2-プロパノール")}<p>酸化されにくい</p></div>'
    H+=f'<h2>② エステル：酢酸に由来する部分は同じ</h2><div class=f>{q("酢酸エチル",.95)}{q("酢酸ビニル",.95)}<p>違いは右側だけ。酢酸ビニルにはC=Cがあるので付加重合する</p></div>'
    H+='<h2>③ ビニル化合物 CH₂=CH–X：Xだけが違う</h2><table><tr><th>X'+''.join(f'<td>{a}' for a,_,_ in X)+'<tr><th>単量体'+''.join(f'<td>{b}' for _,b,_ in X)+'<tr><th>重合体'+''.join(f'<td>{c}' for _,_,c in X)+'</table>'
    H+='<h2>④ 環に付いた基と試薬</h2><table class=big><tr><th>'+''.join(f'<td>{svg(P[a],.6)[0]}<br>{a}' for a,_,_ in T)+'<tr><th>塩化鉄(Ⅲ)で呈色'+''.join(f'<td>{b}' for _,b,_ in T)+'<tr><th>NaHCO₃でCO₂発生'+''.join(f'<td>{c}' for _,_,c in T)+'</table><p>塩化鉄(Ⅲ)はフェノール性OH、NaHCO₃はCOOHを見分ける。酸の強さは、安息香酸 ＞ 炭酸 ＞ フェノール。</p></section>'
    css='''@page{size:A4;margin:10mm 12mm}*{box-sizing:border-box}body{margin:0;font:10.5pt/1.35 "Noto Sans CJK JP",sans-serif;color:#13282d}h1{font-size:16pt;margin:0}h2{font-size:12pt;margin:7pt 0 3pt;break-after:avoid}p{margin:0}
.g{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:4pt;margin-right:1pt}.c{border:.7pt solid #9fb2b7;border-radius:5pt;padding:4pt 6pt;break-inside:avoid;display:flex;flex-direction:column}.n{display:flex;gap:4pt;align-items:baseline;line-height:1.25}.n i{font-style:normal;color:#5a7077;font-size:9.5pt}.n span{margin-left:auto;color:#48636a;font-size:9.5pt}.s{min-height:42pt;display:flex;align-items:center;justify-content:center;padding:2pt 0}
em{font-style:normal;font-weight:700;font-size:9.5pt;border:1pt solid;border-radius:3pt;padding:0 4pt;margin:0 3pt 2pt 0;display:inline-block}.r{color:#c92a4b}.t em.t,em.t{color:#0b7285}small{font-size:9.5pt;color:#48636a}ul{margin:1pt 0 0;padding-left:11pt;font-size:10pt}
section{break-before:page}.f{display:flex;align-items:center;gap:9pt;margin:5pt 0;break-inside:avoid}.f strong{width:36pt}.q{text-align:center}.q b{display:block;font-size:9.5pt;font-weight:500}.q svg{display:block;margin:auto}.a{text-align:center;font-size:9.5pt;line-height:1.2}.f p{max-width:170pt}
table{border-collapse:collapse;width:calc(100% - 1.5pt);font-size:9pt;text-align:center;table-layout:fixed}td,th{border:.6pt solid #9fb2b7;padding:3pt 2pt;overflow-wrap:anywhere}th{width:64pt;background:#eef4f5;font-size:9pt}.big tr:not(:first-child) td{font-size:13pt;padding:1pt}td svg{max-width:100%;height:auto}'''
    open('s.html','w').write(f'<!doctype html><meta charset=utf-8><style>{css}</style><h1>構造式の一覧</h1><p><em class=r>赤</em>は官能基や特徴的な置換基、<em class=t>青緑</em>は付加反応をする炭素間の多重結合。</p>'+H)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b=pw.chromium.launch();g=b.new_page();g.goto('file:///home/claude/struct/s.html');g.pdf(path='/home/claude/out/構造式の一覧.pdf',prefer_css_page_size=True);b.close()
