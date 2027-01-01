# 机上計算: アナログ演算の桁数、誤差の伝わり方、8桁に要る条件、分数の桁
import numpy as np, math
from fractions import Fraction as F
rng=np.random.default_rng(20270101); N=400_000
dig=lambda e:-math.log10(e)
print('== 1. 有効桁と要る比率')
for d in (3,4,5,6,8):
    print(d,'桁: 最下位の半分=',f'{0.5*10**-(d):.1e}','of FS(10V)=',f'{10*0.5*10**-d*1e6:.3f} uV  bits=',round(d*math.log2(10),1))
kT=1.380649e-23*300
for R,B in ((10e3,1e3),(10e3,10),(10e3,1)):
    print('熱雑音 R=10k B=',B,'Hz:',f'{math.sqrt(4*kT*R*B)*1e9:.1f} nVrms')
print('12bit ADC LSB/20V', 20/4096*1e3,'mV  /10V',10/4096*1e3)
print('== 2. 抵抗の比 tol と温度')
for tol in (1e-2,1e-3,1e-4):
    a=1+rng.uniform(-tol,tol,N); b=1+rng.uniform(-tol,tol,N)
    e=np.abs(b/a-1); print('tol',tol,'95%',np.quantile(e,.95),'max',e.max(),'桁',round(dig(np.quantile(e,.95)),1))
print('tempco 25ppm/K 差 10K:',25e-6*10)
def chain(n,e_fs):  # x1*x2*... n段, 各段 FS 比の加法誤差
    x=rng.uniform(.5,1,(n+1,N)); t=x[0].copy(); m=x[0].copy()
    for i in range(1,n+1):
        t=t*x[i]; m=m*x[i]+rng.uniform(-e_fs,e_fs,N)
        g=1/ t.clip(1e-9) # スケールし直し無し
    return np.quantile(np.abs(m-t),.95),np.quantile(np.abs(m/t-1),.95)
print('== 3. 乗算の段数 (各段の誤差は FS の一様 ±e)')
for e in (2e-2,4e-3,2.5e-3,1e-3):
    for n in (1,2,4,8):
        a,r=chain(n,e); print('e',e,'n',n,'95% abs/FS',f'{a:.2e}','rel',f'{r:.2e}','桁',round(dig(r),1))
print('== 4. 乗算器の入力が小さいとき 相対誤差 e/(x*y)')
for x in (1,.3,.1,.03): print(x, {e:f'{e/(x*x):.1%}' for e in (2e-2,4e-3)})
print('== 5. 割り算 y/x , e は分子側 FS, 分母 x')
for x in (1,.3,.1,.01): print(x,{e:f'{e/x:.1%}' for e in (2e-2,4e-3)})
print('== 6. 対数: I 比の誤差 = ln10*err_dec ; 1mV/60mV, 温度')
for v in (0.1e-3,0.5e-3,1e-3): print('VBE offset',v,'->',f'{math.exp(v/(1.380649e-23*300/1.602176634e-19))-1:.2%}')
print('kT/q の温度係数 @300K', f'{1/300:.3%}/K', ' 5K で 1 decade の誤差 ->',f'{10**(5/300)-1:.1%}')
print('対数を通した掛け算: log 誤差 0.1%FS(5decade) ->',f'{10**(5*.001)-1:.2%}')
print('== 7. 積分')
for Ib,C in ((65e-12,1e-6),(200e-12,1e-6)): print('bias',Ib,'->',Ib/C*1e6,'uV/s')
for Vos,RC in ((3e-3,1),(50e-6,1),(5e-6,1)): print('Vos',Vos,'RC',RC,'s ->',Vos/RC*1e3,'mV/s, 10 s FS10V ->',f'{Vos/RC*10/10:.2%}')
print('円 x\'=-y y\'=x 減衰: 積分器の有限利得 A0 -> 半径 exp(-2pi/A0)/周')
for A in (1e5,1e6): print(A, f'{1-math.exp(-2*math.pi/A):.1e}')
print('円: 時定数 1% ずれ k1/k2 -> 楕円比',f'{math.sqrt(1.01)-1:.2%}',' 誘電吸収 0.02%:')
print('== 8. 分数: 分子・分母 8 桁どうしの和・積')
import random; random.seed(1)
def fit(D,op,M=20000):
    ok=0;mx=0
    for _ in range(M):
        a=F(random.randint(1,10**D-1),random.randint(1,10**D-1));b=F(random.randint(1,10**D-1),random.randint(1,10**D-1))
        r=a+b if op=='+' else a*b
        k=max(len(str(r.numerator)),len(str(r.denominator))); ok+=k<=8; mx=max(mx,k)
    return ok/M,mx
for D in (1,2,3,4,5,6,8): print('入力',D,'桁: 和',fit(D,'+'),'積',fit(D,'*'))
s=F(0); n=0
while True:
    n+=1; t=s+F(1,n)
    if max(t.numerator,t.denominator)>99_999_999: break
    s=t
print('1+1/2+...+1/n が8桁に収まる最大 n =',n-1,s)
print('1/3*3 =',F(1,3)*3)
print('== 9. 12bit 表示(3.5桁級)で 1/3*3 と 8 桁'); 
v=round(1/3*4096)/4096; print(v*3)
