# 対数と指数の試作候補

2027-01-02　段階 2 の前の調査　｜　[詳細要件 5・7 章、問い 19・24](REQUIREMENTS.md)

**対数用の特性と DIP 外形の両方を優先して、LS318 と LS312 を比較する。** LS318 は対数特性の規格があり、LS312 は PDIP の注文表記と外形図がそろう。どちらもメーカーが PDIP を掲載している。製造継続の明示、必要数の確保、納期は未確認。今回調べた専用 IC には新規設計に推奨される DIP を確認できなかった。段階 3 の試作後に採否を決める。

## 1. 整合したトランジスタ対

| 候補 | メーカー資料の確認箇所 | 残る条件 |
|---|---|---|
| [Linear Systems LS318 PDIP 8L RoHS](https://www.linearsystems.com/bipolartransistors/ls318) | [Doc 201118 Rev A9、1〜2 頁](https://www.linearsystems.com/_files/ugd/7e8069_7102449fb4824768b71e5c90f90724ac.pdf)。同一チップの NPN 対。25 ℃、VCE＝5 V、IC＝10・100・1000 µA の対数特性 Δre は最大 1.5 Ω。10 µA での両素子の VBE 差は代表 0.4 mV、最大 1 mV | 製品ページは PDIP 8L を挙げるが、この版の外形図は TO-71・TO-78。PDIP での規格適用、端子と外形は要照合。Δre は装置の百分率誤差に直接換算しない |
| [Linear Systems LS312 PDIP 8L RoHS](https://www.linearsystems.com/bipolartransistors/ls310-series) | [Doc 201121 Rev A15、1・2・5・6 頁](https://www.linearsystems.com/_files/ugd/7e8069_abd48d69d7e141cf962f71fc455103ed.pdf#page=5)。同一チップの整合 NPN 対。5 頁の標準注文表記と 6 頁の PDIP 外形を照合 | 対数の直線性は別途評価。LS318 の数値や端子配置は転用しない |
| [THAT 300](https://thatcorp.com/selection-transistor-arrays/) | DIP-14 の掲載があるが、[2026-09-01 終息通知 1 頁](https://thatcorp.com/wp-content/uploads/2026/09/THAT-EOL-Memo.pdf)で 300 系が対象。最終注文は 2026-09-30 まで | 継続供給を前提とする候補から外す |

## 2. 専用 IC との比較

| 型番 | 根拠 | 扱い |
|---|---|---|
| LOG100JP | [TI 掲載資料の包装追補 2009-06-16、追補 1 頁](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/14/Log100JP.pdf#page=10)で 14 端子 CDIP、NRND | 旧資料では新規設計非推奨。現在の製造状況は未確認 |
| [AD538ADZ](https://www.analog.com/en/products/AD538.html) | [Rev E、10・16 頁](https://www.analog.com/media/en/technical-documentation/data-sheets/AD538.pdf#page=10)。18 端子セラミック DIP。対数比と逆対数の各部を別に使える。対数比の単独使用には温度補償と尺度調整が必要 | メーカーの現行表示は新規設計非推奨。両機能の比較資料に限る |
| [LOG101AID](https://www.ti.com/product/LOG101) | [SBOS242B、包装追補 2025-11-11、追補 1 頁](https://www.ti.com/lit/ds/symlink/log101.pdf#page=11)で Active、Production、8 端子 SOIC | 対数比の比較用。DIP の候補には数えない |

## 3. 温度補償

[AD647 Rev A、5 頁 図 25 と 6 頁](https://www.analog.com/media/en/technical-documentation/data-sheets/ad647.pdf#page=5)は対数比の回路例。温度補償に 1 kΩ、正の温度係数 3500 ppm/℃ の抵抗を使う。図の入力極性とトランジスタの種類は一組で扱う。正の振幅を受けるときの極性変換も審査する。

- リード付き候補は [Vishay TFPTL10L1001FL2B、文書 33027、2026-07-03 改訂、1 頁](https://www.vishay.com/docs/33027/tfptl.pdf)。25 ℃ で 1 kΩ、温度係数は 4110 ±400 ppm/K。シリーズ掲載と型番例を確認。補償回路の定数を再検討する。
- 表面実装の比較例は [KOA LT732A、2024-11-20 表記の 2 頁](https://www.koaspeer.com/pdfs/LT73.pdf#page=2)。3300 ppm/K ±10 % の欄に 1 kΩ が入る。温度係数の測定区間は 25〜75 ℃。25 ℃ 一点の仕様とは区別する。

いずれも図 25 の部品との互換は未確認。温度係数のばらつき、トランジスタとの温度差、自己発熱、補償後の傾きとゼロ点のずれを調べる。回路例の精度を新機の保証値にしない。

## 4. 段階 3 の比較案

1. 同じ単位で正の入力 A、B を用意し、A/B が 0.1、1、10 のときに対数側の換算値が −20、0、＋20 dB となるかを調べる。これは内部の計算値。端子電圧との対応を別に決める。
2. 逆対数側へは同じ 3 点を独立に与え、0.1、1、10 と比較する。往復だけでは互いの倍率誤差が相殺される。各点で温度、整定時間、出力の飽和、基準との差を記録し、0 dB は絶対誤差で扱う。
3. 両入力を同じ倍率で変え、比が同じときのずれを記録する。ゼロ・負入力、分母の不確かさが 0 に掛かる場合、指数出力の範囲外は正常値と区別する。無効な結果は次の演算へ渡さない。
