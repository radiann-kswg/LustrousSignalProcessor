from lt import *
import sys
W,H=1280,760; P=64; g=72
A=228; D=474; h=170                       # 上段・下段の枠の上端と高さ
b=mast(W,'図 1','構想 第 0.5 版','同じ式を電圧で解き、数で確かめる','アナログ計算機 LustrousSignal の全体のしくみ。速くて粗い答えと、ゆっくりで正確な答えを、並べて見せる。')
c1,w1=P,232; c2,w2=c1+w1+g,396; c3=c2+w2+40; rail=c1+w1+g//2; ya,yd=A+h//2,D+h//2
# 線（枠の下に描く）
b+=line(c1+w1,ya,rail,ya)+line(rail,ya,rail,yd)+line(rail,ya,c2-1,ya,'キーとつまみから同じ口を通ってアナログ層へ',head=True)
b+=line(c1+w1,yd,rail,yd,color=MUTE,dash=True)+line(rail,yd,c2-1,yd,'同じ口から十進の専用部へ。段階 5 では手順部もこの口を動かす',head=True)
b+=line(c2+w2,ya,c3-1,ya,'アナログ層から表示へ',head=True)+line(c2+w2,yd,c3-1,yd,'十進の専用部から表示へ',head=True)
m1,m2=c2+118,c2+278
b+=line(m1,D,m1,A+h+1,'専用部からアナログ層へ、DAC で初期値と係数を渡す',head=True)+line(m2,A+h,m2,D-1,'アナログ層から専用部へ、ADC で電圧を読み取る',head=True)
b+=txt(m1-106,A+h+22,94,'DAC 係数',16,MUTE,32,align='right')+txt(m2+12,A+h+22,100,'ADC 読取り',16,MUTE,32)
b+=txt(c1,A+h+10,w1,'どちらから動かしても、<br>つなぎ目は同じ',16,MUTE,28)
b+=panel(c1,A,w1,h,'キーとつまみ',f'式を組み、始める<br><span style="font-family: {MONO}; font-size: 26px; line-height: 44px; color: {LAMP}">1 ÷ 3</span>')
b+=panel(c2,A,w2,h,'アナログ層','掛け算・割り算・対数・指数・積分を、<br>連続した電圧で解く。','2〜3 桁')
b+=panel(c2,D,w2,h,'十進の専用部','既約分数の四則を、<br>足し引きの繰り返しで正確に数える。','8・12・16 桁')
b+=panel(c1,D,w1,h,'手順部','計算の順番と、<br>アナログ層の操作。','',False)
# 表示: 符号 + 数字 8 桁 + 接頭辞 + 単位 + 右端（12 本）
off=[('8',0,0)]
sym=[('m',1,0),('V',0,0),('M',0,0)]
an=[('+',0,0)]+[('3',1,0)]*3+off*5+sym
di=[('+',0,0)]+[('3',1,0)]*3+[('3',1,1)]+[('3',1,0)]*4+sym
for y,cells,cap in ((A,an,'信じてよい桁だけを点け、残りは消す。'),(D,di,'8 桁まで点く。中では 1/3 のまま持つ。')):
    b+=txt(c3,y+2,W-P-c3,'1 ÷ 3 の答え',16,MUTE,26)+tubes(c3,y+h//2-33,cells,w=30)+txt(c3,y+h//2+46,W-P-c3,cap,18,INK,30)
# 凡例
b+=box(P,676,W-2*P,1,'',f'background: {LINE}')+lamp(P,702)+txt(P+20,692,210,'役割が決まったもの',16,MUTE,30)+lamp(P+230,702,False)+txt(P+250,692,400,'段階 5 で足す。命令語は 16・24・32 bit を比べる',16,MUTE,30)
b+=txt(W-P-500,692,500,'管は 12 本。中の桁数は 16・24・32 版で 8・12・16 桁（仮枠）。',16,MUTE,30,align='right')
open(sys.argv[2],'w').write(page('LustrousSignal 全体のしくみ',W,H,b,sys.argv[1]))
