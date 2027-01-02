# 2027-01-02　3 機種の部品選定に使う台帳

12b559f から [LS-D03・第 7 章](../docs/REQUIREMENTS.md)を具体化し、[8 台帳の部品候補](../docs/IC_CANDIDATES.md)を追加した。機種別の命令語長、電源計測器の先行、桁直列の見積もりの比較条件を維持した。

## 照合

各台帳の公開マスターを読み取り、候補表の型番と PartNumber を Python で突き合わせた。下表は照合した作業コピーのリビジョンと候補数。対象は各リポジトリの overview/ 配下。

| 台帳 | リビジョン | マスター | 件数 |
|---|---|---|---:|
| 7400SeriesCollection | 2c679fb1 | 7400_series_ic_overview.json | 5 |
| 4000SeriesCollection | df9d202 | 4000_series_ic_overview.json | 2 |
| K155SeriesCollection | 5e8788d | K1_series_ic_overview.json | 2 |
| K1802SeriesCollection | 5934872 | K1802_series_ic_overview.json | 2 |
| TeslaMHSeriesCollection | bff8ba7 | tesla_mh_series_ic_overview.json | 3 |
| VariousDIPSeriesCollection | b22c6cf | various_dip_series_ic_overview.json | 3 |
| MCPAndAnalogDIPSeriesCollection | 0b60687 | mcp_and_analog_dip_series_ic_overview.json | 4 |
| MemoryDIPSeriesCollection | c44f287 | memory_dip_series_ic_overview.json | 2 |

8 台帳 23 件が一致。MCP3202-BI/P、MCP4922-E/P は Variants の完全型番とも一致。SRAM 3 種の容量、番地幅と予約後の残量、12 bit の理想の刻み、変更した文書のリンクを確認した。

ponytail の手順で既存マスターを参照し、部品台帳の複製は作らず、用途と確認項目だけを整理した。今回の範囲は候補と要求の照合。論理変更や回路・基板の生成はなく、部品の一次資料による定格照合、実機試験は未実施。

## 残課題

計測入出力の誤差と整定、SRAM の実型番ごとの端子・電流・動作時間、乗算器の符号と積の読出しを比較する。入手性と採用は個別に審査する。
