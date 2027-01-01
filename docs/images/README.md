# 図の一覧

編集元は Claude Design のキャンバス [LustrousSignal 設計図](https://claude.ai/artifact/BMpTahwRLXuM92FjLQW1fq)（所有者だけが開ける）。図の中身は[構想書](../concept/LustrousSignal_concept.md) 第 0.5 版に合わせた。構想書を変えたら、対応する図も直す。

図 1・3・4・5 は 2027-01-01 に、その後の決定に合わせて直した。表示は数字 7 桁、管は 11 本（符号、数字 7、接頭辞、単位、右端）、手順部は命令語 16・24・32 bit の 3 機種を比べる。「十進 8 桁の専用部」と図 2 の 8 桁は、中で持つ桁数を仮に置いたもので、決まったら直す。

図 1〜5 は同じ日の二者 DR の決定（[詳細要件 9.1 節](../REQUIREMENTS.md)）に合わせて、もう一度直した。「十進 8 桁の専用部」は「十進の専用部」にし、中の桁数は 16・24・32 版で 8・12・16 桁（仮枠）と書いた。図 3 の灯は「正確・丸め・無理数またはアナログ」の 3 段階で、1÷3 は「丸め」。

図 1 と図 3 は、二者 DR の第 2 回（問い 13・15）に合わせて、さらに直した。管は 12 本（符号、数字 8、接頭辞、単位、右端）で、表示は最大 8 桁。図 3 の「丸め」の段には、表示で丸めた例（1÷3）と、中の桁を超えて丸めた例の 2 つを並べ、「灯の段は、値の形ではなく過程で決める」と書いた。上の段落の「数字 7 桁、管は 11 本」は、その前の答え。

| 図 | ファイル | 載せている所 |
| --- | --- | --- |
| 図 1 全体のしくみ | [overview.png](overview.png) | 構想書 2.3 節 |
| 図 2 桁数の見込み | [precision.png](precision.png) | 構想書 3.2 節 |
| 図 3 表示の決まり | [display.png](display.png) | 構想書 3.3 節 |
| 図 4 専用部の口 | [ports.png](ports.png) | 構想書 4.3 節 |
| 図 5 作る順番 | [roadmap.png](roadmap.png) | 構想書 7 章 |
| 案内板 4 枚 | [nav_concept.png](nav_concept.png)・[nav_roadmap.png](nav_roadmap.png)・[nav_inherited.png](nav_inherited.png)・[nav_log.png](nav_log.png) | リポジトリの README の入口に使う予定 |

## 体裁の決まり

- ラストラステクニカ・インストゥルメントの製品サイトと同じ配色。地 `#14110f`、面 `#1d1916`、線 `#3a322b`、文字 `#efe6d8`、控えめな文字 `#a3978a`、灯 `#ffb347`。
- 書体は Zen Kaku Gothic New と IBM Plex Mono。
- 点いた灯は決まったものか先に作るもの、破線と消えた灯は後の段階か未定。色だけに頼らず、線の種類と言葉でも区別する。
- **暗い地のリンクの文字は黄色（`#ffb347`）にする。** GitHub は本文のリンクの色を変えられないので、README の入口は黄色い文字の案内板（画像のリンク）にする。
- **PDF の資料は白地のまま。リンクは青い文字でよい。**
- 紋章は [docs/brand/](../brand/README.md) の写しを使う。

## 作り直し方

`tools/` の `overview.py` と `figs.py` がアートボード（`.dc.html`）を書き、`shoot.js` が Playwright で 2 倍の PNG に撮る。`shoot.js` は、npm の `@fontsource/zen-kaku-gothic-new` 6.0.1 と `@fontsource/ibm-plex-mono` 6.0.2 を展開した場所を環境変数 `LT_FONTS`、紋章の SVG を `LT_LOGO` で受け取る。
