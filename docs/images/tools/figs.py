"""図 2〜6 と README の案内板。使い方: python3 figs.py <ロゴの URL> <出力フォルダ>"""
from lt import *
import sys
logo,out=sys.argv[1:3]; W=1280; P=64; V='構想 第 0.5 版'
def save(n,title,w,h,b): open(f'{out}/{n}.dc.html','w').write(page(title,w,h,b,logo))
def foot(H,l,r=''):
    return box(P,H-84,W-2*P,1,'',f'background: {LINE}')+l+(txt(W-P-620,H-68,620,r,16,MUTE,30,align='right') if r else '')
def leg(x,y,s,on=True): return lamp(x,y+10,on)+txt(x+20,y,420,s,16,MUTE,30)

# 図 2 桁の見込み
rows=[('足し算・引き算','抵抗の誤差 ±0.1 %',2.8),('掛け算 1 回','乗算 IC の誤差 0.4 %',2.1),('対数・指数','幅 10⁵ 倍、誤差は幅の 0.1 %',2.0),('掛け算 2 回','乗算 IC の誤差 0.4 % を 2 段',1.8),('掛け算 1 回','乗算 IC の誤差 2 %',1.4)]
H=780; b=mast(W,'図 2',V,'アナログだけでは、8 桁に届かない','調整をしないときの見込み。灯の数が、信じてよい桁数に当たる。')
x0,cw,cg=468,72,12; y0=250
for i in range(8): b+=txt(x0+i*(cw+cg),212,cw,f'{i+1}',16,MUTE,26,600,MONO,'center')
b+=txt(x0+8*(cw+cg),212,76,'桁数',16,MUTE,26,align='right')
b+=txt(P,212,300,'演算と、置いた条件',16,MUTE,26)
def bar(y,v,name,cond,lab):
    s=txt(P,y-4,360,name,20,INK,32,700)+txt(P,y+26,380,cond,16,MUTE,26)
    for i in range(8):
        f=max(0,min(1,v-i)); X=x0+i*(cw+cg)
        s+=box(X,y+2,cw,44,'',f'border: 1px solid {"#6b5435" if f else LINE}; border-radius: 6px; background: {"#241b12" if f else BG}')
        if f>.02: s+=box(X+5,y+7,round((cw-10)*f),34,'',f'border-radius: 3px; background: {LAMP}; box-shadow: 0 0 12px rgba(255,179,71,.45)')
    return s+txt(x0+8*(cw+cg),y+6,76,lab,20,LAMP,36,600,MONO,'right')
for k,(n,c,v) in enumerate(rows): b+=bar(y0+k*70,v,n,c,f'{v:.1f}')
yl=y0+5*70-2; b+=box(P,yl,W-2*P,1,'',f'background: {LINE}')
b+=bar(yl+18,8,'デジタル層','十進の専用部（16 版の仮枠）','8')
b+=foot(H,txt(P,H-68,700,'95 % の場合がこの中に入る見方。入力は「1」の半分から 1 の間。',16,MUTE,30),'机上の計算。実測ではない。')
save('Precision','桁数の見込み',W,H,b)

# 図 3 表示の決まり
H=936; b=mast(W,'図 3',V,'点いている桁だけを、信じてよい','答えの確かさを 3 段階の灯で示し、分からない桁は 0 で埋めずに消す。')
lit=lambda s,pre,dot=None: [('+',0,0)]+[(s[i],1,dot==i) if i<len(s) else ('8',0,0) for i in range(8)]+[(pre,1,0) if pre else ('m',0,0)]+[('V',0,0),('M',0,0)]
one=[('+',0,0)]+[('8',0,0)]*7+[('1',1,0)]+[('m',0,0),('V',0,0),('M',0,0)]
R=[('正確','1 ÷ 3 × 3','途中で一度も丸めていない。分数のまま<br>計算して、ちょうど 1 に戻る。',one,1),
   ('丸め','1 ÷ 3','分数 1/3 は、中で正確に持つ。<br>表示のときだけ、8 桁に丸める。',lit('33333333','m',3),1),
   ('','99999999 × 3 ÷ 7','中の桁（16 版は 8 桁）を超えて、中で丸めた。<br>後で割り切れる形になっても、この灯のまま。',lit('42857142','M',2),2),
   ('無理数またはアナログ','1 ÷ 3','電圧で解いた答えと、無理数。<br>一度でも混ざれば、最後までこの灯。',lit('333','m'),1),
   ('示せない','1 ÷ 0','振り切れた、割る数が小さすぎる。<br>0 は出さず、別の灯で知らせる。',lit('',''),0)]
for k,(n,e,d,c,on) in enumerate(R):
    y=216+k*124
    if k and n: b+=box(P,y-12,W-2*P,1,'',f'background: {LINE}')
    if n: b+=lamp(P,y+21,bool(on))+txt(P+24,y+8,232,n,22,INK,36,700)
    b+=txt(P+24,y+46 if n else y+27,210,e,20,LAMP,32,400,MONO)
    b+=txt(328,y+14,384,d,18,INK,32)+tubes(W-P-452,y+12,c,w=34)
    if not on: b+=lamp(W-P-452-44,y+38,True,14)
b+=foot(H,txt(P,H-68,720,'管は左から、符号、数字 8 桁、接頭辞、単位、右端（°C・K・% の置き場所）。',16,MUTE,30),'灯の段は、値の形ではなく、過程で決める。')
save('Display','表示の決まり',W,H,b)

# 図 4 つなぎ目
H=800; b=mast(W,'図 4',V,'つなぎ目を先に決め、手順部は同じ口を使う','専用部の口は 4 種類だけ。段階 4 ではキーが、段階 5 では手順部が、同じ口を動かす。')
kx,kw=P,300; sx,sw=836,W-P-836; ky,kh=228,140; ty,th=408,140; ah=92; ay=588
mx=600; mw=132
# 口の 4 線: 左の縦の母線 x=440
bus=440; port=mx
ys=[280,344,408,472]; names=['計算の番号','開始','終わり','異常']
py,ph=228,320
b+=line(kx+kw,ky+70,bus,ky+70,color=LAMP)+line(kx+kw,ty+40,bus,ty+40,color=MUTE,dash=True)
b+=line(bus,ky+70,bus,ty+40,color=LAMP)+line(bus,py+ph//2,mx-16,py+ph//2,'キーと手順部を、専用部の口へつなぐ')
for n,y in zip(names,ys):
    o=n in('計算の番号','開始')
    b+=line(mx+mw+16,y+24,sx-1,y+24,f'{n}を専用部へ',head=True) if o else line(sx,y+24,mx+mw+17,y+24,f'専用部から{n}を返す',head=True)
b+=line(kx+150,ty+th,kx+150,ay-1,'手順部からアナログ層へ、初期値・演算・保持の切替',color=MUTE,head=True,dash=True)
b+=panel(kx,ky,kw,kh,'キー','利用者が押して動かす。','段階 4')
b+=panel(kx,ty,kw,th,'手順部','計算の順番と分かれ道。<br>16・24・32 版で別の母板。','段階 5',False)
b+=box(mx-16,py,mw+32,ph,'',f'border: 1px solid {LINE}; border-radius: 6px; background: {PANEL}')
for n,y in zip(names,ys): b+=box(mx,y+4,mw,40,n,f'background: {BG}; border: 1px solid #6b5435; border-radius: 6px; display: flex; align-items: center; justify-content: center; font-size: 18px; line-height: 24px')
b+=txt(mx-16,py+14,mw+32,'専用部の口',16,MUTE,26,align='center')
b+=panel(sx,py,sw,ph,'十進の専用部','既約分数を持ち、計算する。<br>桁数は 8・12・16 桁。','段階 4')
for i,t in enumerate(['四則','約分','丸め','桁送り']): b+=box(sx+24+(i%2)*168,py+148+(i//2)*68,156,48,t,f'border: 1px solid {LINE}; border-radius: 6px; display: flex; align-items: center; justify-content: center; font-size: 18px; line-height: 24px')
b+=txt(kx+166,ty+th+4,420,'初期値・演算・保持の切替',16,MUTE,32)
b+=box(P,ay,W-2*P,ah,'',f'background: {PANEL}; border: 1px solid {LINE}; border-radius: 6px')+lamp(P+24,ay+41)+txt(P+46,ay+28,200,'アナログ層',22,INK,36,700)+txt(P+220,ay+30,860,'読み取った電圧の値（12〜13 bit）は、手順部が足し引きと比較に使う。',18,INK,32)
b+=foot(H,leg(P,H-68,'段階 4 までに作る')+leg(P+230,H-68,'段階 5 で作る',False),'命令、レジスタの数、IC の数は決まっていない。')
save('Ports','専用部の口',W,H,b)

# 図 5 作る順番
H=632; b=mast(W,'図 5',V,'測る目から作り、最後に CPU になる','対数・指数は最初から設計に入れ、段階 3 で試す。16・24・32 版は別の筐体で、どれから作るかは段階 4 の終わりに選ぶ。')
S=[('画面の上の模擬','2 つの層を、<br>画面で並べて見る'),('電源計測器','電圧・電流・電力を<br>読む'),('加減と掛け算','電力の式を解いて、<br>計測器と比べる'),('割り算と積分','円の崩れを測る。<br>対数と指数も試す'),('十進の専用部','分数を正確に数え、<br>2 つの答えを並べる'),('手順部','手順を読み取り、<br>2 つの層を動かす')]
g=20; cw=(W-2*P-5*g)//6; ry=312
for a,z,t in ((0,0,'試す'),(1,1,'測る'),(2,3,'電圧で解く'),(4,4,'二層になる'),(5,5,'CPU になる')):
    x=P+a*(cw+g); w=(z-a)*(cw+g)+cw; b+=txt(x,222,w,t,20,LAMP,32,700)+box(x,260,w,3,'',f'background: {LAMP}')
b+=line(P+8,ry,P+5*(cw+g)+8,ry,color=OFF,dash=True)
for i,(t,d) in enumerate(S):
    x=P+i*(cw+g)
    b+=box(x,ry-10,20,20,'',f'border-radius: 50%; border: 2px solid {MUTE}; background: {BG}')
    b+=txt(x,ry+24,cw,f'{i}',40,INK,48,500,MONO)+txt(x,ry+80,cw,t,20,INK,30,700)+txt(x,ry+122,cw,d,18,MUTE,30)
b+=foot(H,leg(P,H-68,'まだ始めていない（全段階）',False),'管の表示は、高圧の通電が認められてから。それまでは LED。')
save('Roadmap','作る順番',W,H,b)

# 図 6 表示の桁を足すしくみ
H=968; b=mast(W,'図 6',V,'桁は、上 4 桁と下 4 桁の間に足す','標準の 8 桁を、上 4 桁・下 4 桁・記号の 3 つの駆動に分けられる形にする。12 桁と 16 桁は、その間に足す。')
tw,tg,gg,x0=34,4,16,392
def grp(x,y,cells,lab,ext=False):
    n=len(cells); w=n*(tw+tg)-tg; c=OFF if ext else LAMP
    s=tubes(x,y,cells,w=tw,g=tg,h=60)+box(x,y+68,w,9,'',f'border: 2px {"dashed" if ext else "solid"} {c}; border-top: none; border-radius: 0 0 5px 5px')
    return s+txt(x-30,y+82,w+60,lab,15,MUTE if ext else INK,24,align='center',css='white-space: nowrap'),x+w+gg
on=lambda t: [(c,1,0) for c in t]; off=lambda n: [('8',0,0)]*n
for k,(t,d,ins,lab) in enumerate((('標準の 8 桁','ND814Mk02 と ND419Mk01 の組。<br>管 12 本、駆動 IC 3 個',0,''),('12 桁','間に ND414Mk01 を入れる。<br>管 16 本、駆動 IC 4 個',4,'足す 4 桁（ND414Mk01）'),('16 桁','間に ND814Mk01 を入れる。<br>管 20 本、駆動 IC 5 個',8,'足す 8 桁（ND814Mk01）'))):
    y=232+k*164
    if k: b+=box(P,y-20,W-2*P,1,'',f'background: {LINE}')
    b+=lamp(P,y+13,not ins)+txt(P+24,y,280,t,22,INK,36,700)+txt(P+24,y+40,300,d,16,MUTE,26)
    s,x=grp(x0,y,on('+'),'符号'); b+=s
    s,x=grp(x,y,on('1234'),'上 4 桁'); b+=s
    if ins: s,x=grp(x,y,off(ins),lab,True); b+=s
    s,x=grp(x,y,on('5678'),'下 4 桁'); b+=s
    s,x=grp(x,y,on('mV')+[('M',0,0)],'記号 3 本'); b+=s
py=724; pw=(W-2*P-24)//2
b+=panel(P,py,pw,148,'入口は、記号の駆動','電源、制御の入力、拡張の連携は、記号の駆動回路<br>（ND419Mk01 の側）に置く。端子の並びは未定。')
b+=panel(P+pw+24,py,pw,148,'桁の割り振りは、走査器','左から 1〜4 桁目が上 4 桁、右端の 4 桁が下 4 桁、<br>その間が足した桁。桁数は設定で決める。')
b+=foot(H,leg(P,H-68,'標準の組')+leg(P+170,H-68,'足せる拡張（破線）',False),'基板の分け方と端子の並びは未定。高圧の通電は保留。')
save('Extend','表示の桁を足すしくみ',W,H,b)

# README の案内板（リンクの文字は琥珀）
for n,t,d in (('NavConcept','構想を読む','どんな機械か、何が決まったか'),('NavRoadmap','作る順番を見る','6 つの段階と、次へ進む目安'),('NavInherited','前身から受け継いだもの','旧 7400sCCP16 の決定と資料'),('NavLog','作業の続きを見る','済んだことと、残っていること')):
    w,h=560,112; b=box(0,0,w,h,'',f'background: {PANEL}; border: 1px solid {LINE}; border-radius: 6px')+lamp(26,33)
    b+=txt(50,20,440,f'<span style="text-decoration: underline; text-underline-offset: 6px; text-decoration-thickness: 2px">{t}</span>',24,LAMP,36,700)+txt(50,62,480,d,18,INK,30)+txt(496,20,40,'→',24,LAMP,36,500,MONO,'right')
    save(n,t,w,h,b)
