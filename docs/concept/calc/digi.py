# 机上計算: 7400 の加減算だけでデジタル側に 8 桁と分数を残せるか / アナログの種を仕上げる回数
from decimal import Decimal as D, getcontext
import random, math
random.seed(20270101); getcontext().prec=40
def q(x,p): getcontext().prec=p; y=+x; getcontext().prec=40; return y
print('== A. 逆数と平方根の仕上げ (仮数10桁で計算, 8桁目の半分 5e-9 まで)')
for seed in (.02,.01,.004):
  worst={'recip':0,'sqrt':0}
  for _ in range(3000):
    x=D(random.uniform(1,10)); t=1/x; y=q(t*(1+D(random.choice((-1,1))*seed)),10); n=0
    while abs(y/t-1)>D('5e-9') and n<9: y=q(y*q(2-q(x*y,12),12),10); n+=1
    worst['recip']=max(worst['recip'],n)
    t=x.sqrt(); y=q(t*(1+D(random.choice((-1,1))*seed)),10); n=0
    while abs(y/t-1)>D('5e-9') and n<9: y=q((y+q(x/y,12))/2,10); n+=1
    worst['sqrt']=max(worst['sqrt'],n)
  print('種の誤差',seed,worst)
print('== B. 手回し計算機の方式: 8桁×8桁, 8桁÷8桁 の加減算の回数')
def mulc(b): return sum(map(int,str(b)))
def divc(a,b,nq=9):
  c=0; r=a
  while r<b: r*=10
  while r>=b*10: b*=10
  for _ in range(nq):
    while r>=b: r-=b; c+=1
    c+=1; r*=10   # 引きすぎの検出 1 回
  return c
R=[(random.randint(10**7,10**8-1),random.randint(10**7,10**8-1)) for _ in range(50000)]
m=[mulc(b) for _,b in R]; d=[divc(a,b) for a,b in R]
print('mul 平均',sum(m)/len(m),'最大(理論)',8*9); print('div 平均',sum(d)/len(d),'最大(理論) ',9*10)
# 1 加減算 = 桁直列で (桁+1) 位相
for name,c,w in (('mul平均',36,9),('mul最大',72,9),('div最大',90,10)): print(name,c*w,'位相 ->',c*w*10/1000,'ms @10us')
print('== C. 約分: 8桁どうし / 17桁と16桁 のユークリッド(桁送り引き算)')
def gcdcost(a,b):
  c=0;s=0
  while b:
    s+=1; k=max(0,len(str(a))-len(str(b)))
    for i in range(k,-1,-1):
      t=b*10**i
      while a>=t: a-=t; c+=1
      c+=1
    a,b=b,a
  return c,s
for w in (8,17):
  L=[gcdcost(random.randint(10**(w-1),10**w-1),random.randint(10**(w-2),10**(w-1)-1)) for _ in range(20000)]
  mx=max(x[0] for x in L); av=sum(x[0] for x in L)/len(L)
  print(w,'桁 平均',round(av),'試行中の最大',mx,'割り算の段数最大',max(x[1] for x in L),'位相 平均',round(av*(w+1)),'最大',mx*(w+1),'->',round(mx*(w+1)/100),'ms')
f=[1,1]
while f[-1]<10**8: f.append(f[-1]+f[-2])
print('8桁で段数が最大の組(隣り合うフィボナッチ)',f[-2],f[-3],gcdcost(f[-2],f[-3]))
print('== D. 自然対数を桁ごとの足し算と表で (x=1..10, 内部11桁)')
def ln_digit(x,K=10,prec=11):
  one=10**prec; X=int(x*one); tab=[round(math.log(2)*one)]+[int((1+D(10)**-k).ln()*one) for k in range(1,K+1)]
  y=int(D(10).ln()*one); T=10*one; n=0
  for k in range(0,K+1):
    while X+(X if k==0 else X//10**k)<=T: X+=X if k==0 else X//10**k; y-=tab[k]; n+=1
  y-= (T-X)//10   # 残りは 1 次の項 ln(T/X)~(T-X)/T
  return D(y)/one,n
w=0;c=0;s=0
for _ in range(5000):
  x=D(random.randint(10**7,10**8-1))/10**7; v,n=ln_digit(x); w=max(w,abs(v-x.ln())); c=max(c,n); s+=n
print('最大の絶対誤差',f'{float(w):.1e}','足し算の回数 平均',s/5000,'最大',c,'表',11,'語')
