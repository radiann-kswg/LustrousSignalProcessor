# 2027-01-02 03:30　桁直列の約分と補償部品の資料照合

基準 8638971。[約分の見積もり](../docs/REDUCTION.md)に数え方と結果を記載。ponytail で digi.py を確認。以前の概算には SRAM アクセスと割り戻しの内訳がないので、比較してから引く案を別に計数した。

- tdd で 1/1 の手計算、正整数 1〜99 の 9,801 組、作業幅の端と対象外入力を定め、試験が計数器の追加前に失敗することを確認。Python 3.14 で `python -B docs/concept/calc/test_reduction.py` と `python -B docs/concept/calc/reduction.py` を実行。商・余りを divmod、約分結果を Fraction と照合。3 種の桁数すべてに互除法の回数が少なくても遅い例があり、回帰試験に追加。
- wolfram-language の評価器は内部エラー、ローカルでは 6×7 の出力なし。Wolfram 未実行。Jupyter の SymPy 1.14.0 と下の式で、商の各桁の和から減算回数を独立に計算した。8・12・16 桁の各 5 例で全列一致。少数の例と固定標本であり、GPU を使う規模の探索はしていない。制御回路、実測、時間上限は未検証。

```python
from sympy import fibonacci, gcd, integer_log

def digits(x):
    return integer_log(x, 10)[0] + 1

def check(a, b):
    x, y = a, b
    g = int(gcd(x, y))
    ops = []
    while y:
        ops.append((x, y, 0))
        x, y = y, x % y
    assert x == g
    ops.extend([(a,g,1), (b,g,1)])
    r = digits(a) + digits(b)
    w = r + 4
    sub = cmp = scan = pos = 0
    for x,y,save in ops:
        m,n = digits(x),digits(y)
        if m < n:
            continue
        q, t = divmod(x,y)
        k = m - n + 1
        s = sum(map(int,str(q)))
        pos += k
        scan += m + 1 - digits(t) if t else m
        cmp += (k+s)*(n+1)
        sub += s*(n+1)
        w += save*k + s*(n+1)
        r += (k+2*s)*(2*n+1)
    r += scan
    return (len(ops)-2,pos,cmp,sub,scan,r,w,len(ops)+pos+cmp+sub+scan+r+w)

def fib(d):
    k = 2
    while fibonacci(k+1) < 10**d:
        k += 1
    return int(fibonacci(k)),int(fibonacci(k-1))

samples = {8:(92689770,46942780),12:(123282932780,669224421180),
           16:(8670923733441753,4632390354841662)}
for p, sample in samples.items():
    for pair in [(84,126),fib(p),fib(2*p),(10**p-1,1),sample]:
        print(p,*check(*pair))
```

## 温度補償資料の再確認

datasheets の手順で [対数と指数の候補](../docs/LOG_EXP.md)の図と表を再確認。KOA の LT73 第 2 頁で 3300・3600・3900 ppm/K の行は係数許容差 ±10 %、LT732A は 510 Ω〜3 kΩ。1 kΩ は範囲内。AD647 はメーカー PDF の画像取得がタイムアウトしたため、[Rev A の公開写し](https://docs.ampnuts.ru/analog.com.datasheet/ad647/AD647.pdf#page=5)の第 5 頁と版表示を確認。図 25 右下の RTC は 1 kΩ、＋3500 ppm。メーカー資料の抽出結果と一致。メーカー PDF そのものの画像との同一性は未確認。いずれも文書の保存なし。

## 残課題

別見積もりの計数手順と照合し、桁数別の IC 数と 5 V 電流は独立に見積もる。実回路の制御と SRAM タイミング、補償回路の温度試験は未了。
