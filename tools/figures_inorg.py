"""無機の優先A 11要点の図。部品は figures.py と共通。"""
import math
try: from figures import *
except ImportError: from figs import *
FIG={}
O2='<b class="t">○</b>';X2='<b class="r">×</b>'
def k47():
    o=[]
    for x,n,m,a,b,c in ((0,'トタン（Znめっき）','Zn','Znが先に溶ける','鉄は守られる','t'),(172,'ブリキ（Snめっき）','Sn','Feが先に溶ける','鉄がさびる','r')):
        o+=[M(x+84,18,n,'',13.5,1),R(x+4,92,160,58,'i',0),M(x+84,142,'Fe','on',14,1)]
        o+=[R(x+4,76,56,16,'z' if m=='Zn' else 'g2',0),R(x+108,76,56,16,'z' if m=='Zn' else 'g2',0),M(x+26,88,m,'on',11.5,1),M(x+142,88,m,'on',11.5,1),F(f'M{x+40} 76Q{x+42} 42 {x+84} 42Q{x+126} 42 {x+128} 76H{x+108}V92H{x+60}V76z','w'),T(x+84,60,'水','middle','s',11.5)]
        if m=='Zn':o+=[A(x+54,80,x+70,62,'t',2.4),T(x+72,76,'Zn²⁺','start','t',12.5,1),A(x+44,102,x+76,112,'v',2),T(x+80,118,'e⁻','start','on',13,1)]
        else:o+=[A(x+84,98,x+84,76,'r',2.4),T(x+91,73,'Fe²⁺','start','r',12,1),A(x+78,108,x+40,98,'v',2),T(x+44,118,'e⁻','middle','on',13,1)]
        o+=[M(x+84,172,a,c,13,1),M(x+84,190,b,'',13)]
    return S(222,*o,L(170,8,170,196,'n',1),M(170,215,'イオン化傾向　Zn ＞ Fe ＞ Sn','',13.5,1),alt='傷のついたトタンとブリキ')
FIG['K047']=(k47(),'傷が付いたときに差が出る。Znは鉄より酸化されやすいので、鉄の身代わりになる。傷がなければ、どちらも水や酸素を防ぐ。')
def tube(x,y,ppt,c='#fff'):
    g=f'<path d="M{x-15} {y+22}V{y+62}A15 15 0 0 0 {x+15} {y+62}V{y+22}z" class="fw2"/>'
    if ppt:g+=f'<path d="M{x-15} {y+58}Q{x-7} {y+52} {x} {y+57}T{x+15} {y+57}V{y+62}A15 15 0 0 1 {x-15} {y+62}z" fill="{c}" stroke="#7d8f96"/>'
    return g+P(f'M{x-16} {y}V{y+62}A16 16 0 0 0 {x+16} {y+62}V{y}')
def k48():
    o=[M(66,18,'PbSO₄（白色）','',13.5,1),M(236,18,'PbCl₂（白色）','',13.5,1),L(136,8,136,176,'n',1)]
    o+=[F('M20 50H112V130Q112 136 106 136H26Q20 136 20 130z','w'),P('M19 34V129Q19 137 27 137H105Q113 137 113 129V34'),'<rect x="46" y="28" width="40" height="96" class="bp"/>','<path d="M46 50H41V129H91V50H86V124H46z" fill="#fff" stroke="#7d8f96"/>',M(66,92,'Pb','on',14,1),M(66,156,'表面を覆うので','',12),M(66,173,'希硫酸に溶け続けない','r',12,1)]
    o+=[tube(186,40,1),tube(286,40,0),A(212,76,258,76,'r',2.2),M(235,68,'加熱','r',11.5,1),A(258,92,212,92,'t',2.2),M(235,109,'冷却','t',11.5,1),M(186,138,'冷水','',12.5,1),M(286,138,'熱水','',12.5,1),M(186,156,'沈殿する','',12),M(286,156,'溶ける','r',12.5,1)]
    return S(180,*o,alt='硫酸鉛と塩化鉛')
FIG['K048']=(k48(),'どちらも白い。熱水に溶けるのはPbCl₂で、熱水にも難溶のAgClと見分けられる。')
FIG['K050']=('<table><tr><th>反応する相手</th><th>金属</th><th>できるもの</th></tr><tr><td><b>常温の水</b></td><td>Li・K・Ca・Na<br><small>Sr・Baも</small></td><td>水酸化物<br>＋H₂</td></tr><tr><td><b class="r">熱水</b></td><td>Mg</td><td>Mg(OH)₂<br>＋H₂</td></tr><tr><td><b class="r">高温の水蒸気</b></td><td>Al・Zn・Fe</td><td>酸化物<br>＋H₂</td></tr><tr><td>反応しない</td><td>Ni以降の金属<br><small>通常の条件で</small></td><td>－</td></tr></table>','イオン化傾向が小さいほど、反応させるのに高い温度が要る。上の条件で反応する金属は、下の条件でも反応する。MgやAlの表面は、空気中で酸化皮膜に覆われる。')
def k51():
    o=[];cols=[(136,'Mg'),(212,'Ca'),(288,'Ba')]
    o+=[T(4,20,'Mg〜Baの傾向','start','s',12)]+[M(x,20,n,'',15,1) for x,n in cols]
    for y,n,v,c in ((34,'水酸化物',['溶けにくい','少し溶ける','溶ける'],'t'),(112,'硫酸塩',['溶ける','少し溶ける','難溶'],'r')):
        o+=[R(92,y,244,64,'n',8),T(4,y+30,n,'start','',13.5,1)]+[M(x,y+24,t,'',12.5,1 if t in('溶ける',) else 0) for (x,_),t in zip(cols,v)]
        o+=[(F(f'M104 {y+50}L322 {y+38}V{y+56}H104z','p'+c) if c=='t' else F(f'M104 {y+38}L322 {y+50}V{y+56}H104z','p'+c)),M(212,y+54,'下の周期ほど溶けやすい' if c=='t' else '下の周期ほど溶けにくい',c,11.5,1)]
    o+=[R(92,190,244,34,'n',8),T(4,212,'炭酸塩','start','',13.5,1),M(214,212,'どれも難溶（沈殿する）','',13,1)]
    return S(230,*o,alt='2族の塩の溶けやすさ')
FIG['K051']=(k51(),'水酸化物と硫酸塩は、向きが逆。帯の太さは傾向だけを表し、溶解度の値ではない。')
def box(x,y,w,h,a,b='',c='n'): return R(x,y,w,h,c,9)+M(x+w/2,y+(h/2+5 if not b else h/2-3),a,'',14,1)+(M(x+w/2,y+h/2+14,b,'s',12) if b else '')
def k52():
    return S(262,box(95,6,150,48,'CaCO₃','石灰石・固まった漆喰','w'),box(196,176,136,48,'CaO','生石灰','pr'),box(8,176,136,48,'Ca(OH)₂','消石灰','pt'),
      A(222,58,268,170,'r',3),T(256,100,'強く熱する','start','',12.5),T(264,118,'CO₂が出る','start','r',13,1),
      A(192,200,148,200,'t',3),M(170,246,'水 H₂O を加える','t',13,1),
      A(76,172,120,60,'k',3),T(84,100,'CO₂を吸う','end','',13,1),T(78,118,'H₂Oが出る','end','s',12),alt='石灰石、生石灰、消石灰の循環')
FIG['K052']=(k52(),'元のCaCO₃に戻る輪。漆喰は乾いて固まるだけでなく、空気中のCO₂と反応して固まる。O₂は関わらない。')
def k56():
    o=[box(52,8,236,46,'NaCl＋NH₃＋CO₂＋H₂O','食塩水にNH₃を先に溶かす','w'),A(130,56,104,86,'k',2.4),A(210,56,236,86,'k',2.4),
       box(38,90,126,46,'NaHCO₃','沈殿する','pr'),box(176,90,126,46,'NH₄Cl','溶液に残る','pt'),
       A(101,138,101,184,'k',2.6),T(108,180,'加熱','start','',12.5,1),A(239,138,239,184,'k',2.6),
       box(38,188,126,42,'Na₂CO₃','製品','n'),box(176,188,126,42,'CaCl₂','副産物','n'),
       P('M99 160H14V31',c='r',w=2.4),A(14,31,48,31,'r',2.4),P('M241 160H326V31',c='t',w=2.4),A(326,31,292,31,'t',2.4),
       '<rect x="1" y="96" width="30" height="20" class="bc"/>',M(16,111,'CO₂','r',12.5,1),'<rect x="309" y="96" width="30" height="20" class="bc"/>',M(324,111,'NH₃','t',12.5,1),
       box(22,270,86,42,'CaCO₃','石灰石','w'),box(146,270,60,42,'CaO','','w'),box(244,270,88,42,'Ca(OH)₂','','w'),
       A(110,291,143,291,'k',2.4),M(127,308,'加熱','',11,1),A(208,291,241,291,'k',2.4),M(225,308,'＋H₂O','',11,1),
       P('M126 289V250H14V160',c='r',w=2.4),T(24,245,'CO₂を補う','start','r',11.5,1),P('M288 268V246H170V160',c='k',w=2),A(170,160,235,160,'k',2),T(176,154,'Ca(OH)₂','start','',11.5,1)]
    return S(318,*o,alt='アンモニアソーダ法の流れ')+'<p class="eqs">2NaHCO₃ → Na₂CO₃＋<b class="r">CO₂</b>＋H₂O<br>2NH₄Cl＋Ca(OH)₂ → CaCl₂＋<b class="t">2NH₃</b>＋2H₂O<br><b>全体　2NaCl＋CaCO₃ → Na₂CO₃＋CaCl₂</b></p>'
FIG['K056']=(k56(),'NH₃は回収して繰り返し使う。CO₂は一部が戻り、足りない分を石灰石から補う。だから、全体の式にはNH₃もCO₂も残らない。')
def k57():
    o=[M(170,16,'空気（O₂・H₂O）','',13,1)]
    for x in(60,130,210,280):o+=[A(x,26,x,52,'k',2.2),T(x+8,44,'×','start','r',15,1)]
    o+=[R(10,56,320,24,'f',4),M(170,73,'緻密な酸化皮膜（Crの酸化物）','on',13,1),R(10,80,320,58,'i',4),M(170,114,'Fe ＋ Cr（ステンレス鋼）','on',14,1),M(170,160,'表面だけが酸化され、内部は守られる（不動態）','t',13,1)]
    return S(168,*o,alt='不動態の皮膜')+'<table><tr><th>合金</th><th>主な成分</th></tr><tr><td><b>ステンレス鋼</b></td><td>Fe・<b class="r">Cr</b><small>（Niを含むものもある）</small></td></tr><tr><td>黄銅</td><td>Cu・Zn</td></tr><tr><td>青銅</td><td>Cu・Sn</td></tr></table>'
FIG['K057']=(k57(),'さびにくいのは「酸化されないから」ではない。表面が先に酸化され、その皮膜が内部の腐食を抑える。')
def k59():
    o=[];st=[('SiO₂','ケイ砂など','n','NaOHと高温で反応'),('Na₂SiO₃','ケイ酸ナトリウム','w','水を加えて熱する'),('水ガラス','粘りのある液体','w','塩酸を加える'),('ケイ酸','ゲル状','pr','乾燥させる'),('シリカゲル','乾燥剤になる','n','')]
    for i,(a,b,c,n) in enumerate(st):
        y=6+i*66;o.append(R(8,y,150,40,c,9)+M(83,y+18,a,'',14,1)+M(83,y+34,b,'s',11.5))
        if n:o+=[A(83,y+42,83,y+64,'r' if i==2 else 'k',2.4),T(98,y+58,n,'start','r' if i==2 else '',12.5,1)]
    o+=[T(170,24,'酸性酸化物が','start','s',12),T(170,41,'強塩基と反応する','start','s',12),T(170,222,'弱酸の遊離','start','r',12.5,1),T(170,239,'（還元ではない）','start','s',12),T(170,290,'小さな孔が多く、','start','s',12),T(170,307,'水分子を吸着する','start','s',12)]
    return S(316,*o,alt='二酸化ケイ素からシリカゲルまで')
FIG['K059']=(k59(),'塩基で溶かし、酸で固め、乾かす。水ガラスをそのまま乾かしても、シリカゲルにはならない。')
FIG['K071']=(f'<table class="mx"><tr><th>乾燥剤＼気体</th><th>酸性<br><small>HCl CO₂</small></th><th>中性<br><small>O₂ N₂ H₂</small></th><th>塩基性<br><small>NH₃</small></th></tr><tr><td><b>酸性</b><br><small>濃硫酸<br>P₄O₁₀</small></td><td>{O2}</td><td>{O2}</td><td>{X2}</td></tr><tr><td><b>中性</b><br><small>無水CaCl₂</small></td><td>{O2}</td><td>{O2}</td><td>{X2}<br><small class="nw">結び付く</small></td></tr><tr><td><b>塩基性</b><br><small>ソーダ石灰<br>CaO</small></td><td>{X2}</td><td>{O2}</td><td>{O2}</td></tr></table><table class="exc"><tr><th colspan="2">特に重要な例外</th></tr><tr><td class="nw">NH₃ と 無水CaCl₂　{X2}</td><td>CaCl₂と結び付く</td></tr><tr><td class="nw">H₂S と 濃硫酸　{X2}</td><td>酸性どうしでも、H₂Sが酸化される</td></tr></table>','水を取り除き、目的の気体とは反応しないものを選ぶ。○×は、表に挙げた気体についての判定。')
def k78():
    o=[];w=18.4;x0=6
    have={1:[1,18],2:[1,2,*range(13,19)],3:[1,2,*range(13,19)],4:range(1,19),5:range(1,19)}
    nm={(4,3):'Sc',(4,6):'Cr',(4,7):'Mn',(4,8):'Fe',(4,10):'Ni',(4,11):'Cu',(4,12):'Zn',(5,11):'Ag',(4,1):'K',(4,2):'Ca',(2,13):'B',(3,13):'Al'}
    for p,gs in have.items():
        for g in gs:
            t=3<=g<=12;x=x0+(g-1)*w;y=26+(p-1)*20
            o.append(f'<rect x="{x:.1f}" y="{y}" width="{w-1.4:.1f}" height="18.6" rx="2" class="{"bpr" if t and g<12 else "bpr2" if t else "bn2"}"/>')
            if (p,g) in nm:o.append(M(x+w/2-.7,y+13.5,nm[p,g],'r' if t else 's',10.5,1))
    o+=[M(x0+(g-.5)*w-.7,84,str(g),'r',9.5) for g in range(3,13)]+[T(x0+2*w,52,'遷移元素（3〜12族）','start','r',13,1),T(x0+2*w,69,'第4周期のScから。すべて金属','start','',11.5)]
    o+=[M(170,150,'第4周期の電子配置','',13.5,1)]
    for i,(e,k) in enumerate((('Cr',(2,8,13,1)),('Fe',(2,8,14,2)),('Cu',(2,8,18,1)))):
        y=196+i*28;o+=[M(40,y,e,'r',14,1)]+[M(100+j*62,y,str(v),'t' if j==3 else '',15,1 if j>1 else 0) for j,v in enumerate(k)]
    o+=[M(100+j*62,172,n,'s',12) for j,n in enumerate(('K殻','L殻','M殻','N殻'))]+[f'<rect x="260" y="158" width="52" height="106" rx="8" class="bn"/>',M(286,282,'最外殻は1か2','t',12.5,1),M(190,282,'ここが増える','',12)]
    return S(268,'<g transform="translate(0,-22)">',*o,'</g>',alt='遷移元素の位置と電子配置')
FIG['K078']=(k78(),'原子番号が増えても、電子は主に内側のM殻に入る。だから、第4周期の遷移元素の最外殻電子は、通常1個か2個。12族（Znなど）は、遷移元素に含めない分け方もある。')
FIG['K084']=(f'<table class="mx"><tr><th>金属</th><th>塩酸<br>希硫酸</th><th>硝酸<br>熱濃硫酸</th><th>王水</th></tr><tr><td><b>Cu</b></td><td>{X2}</td><td>{O2}</td><td>{O2}</td></tr><tr><td><b>Ag</b></td><td>{X2}</td><td>{O2}</td><td><b class="r">△</b><br><small>AgClが覆う</small></td></tr><tr><td><b>Pt・Au</b></td><td>{X2}</td><td>{X2}</td><td>{O2}</td></tr></table><p class="calc">天然で単体が見つかる：<b class="r">Au・Pt・Ag・Cu</b></p>','イオン化傾向が小さい金属ほど、単体のまま見つかりやすい。金は、ふつうの酸1種類だけでは溶けにくい。Agは王水中でAgClの皮膜ができ、溶けにくくなる。王水は濃硝酸と濃塩酸を1：3で混ぜたもの。')
CSS=CSS+'''.lv{stroke:#fff}.fv{fill:#fff}.bi{fill:#7b6a60}.bz{fill:#5f8fa8}.bg2{fill:#a08a3c}.bp{fill:#6d7580}.bc{fill:var(--bg)}.bf{fill:#0b7285}.fw2{fill:#bfd5e0}.bn2{fill:none;stroke:var(--line)}.bpr2{fill:var(--red);fill-opacity:.08;stroke:var(--red);stroke-dasharray:2 2}
.mx td:not(:first-child),.mx th:not(:first-child){text-align:center}.mx td b.t,.mx td b.r{font-size:1.25rem;line-height:1.3}
.fig .eqs{font-size:.84rem;text-align:center;color:var(--ink);margin:8px -6px}.eqs b.r{color:var(--red)}.eqs b.t{color:var(--ok)}.fig .exc td b.r{font-size:1.1rem}'''
