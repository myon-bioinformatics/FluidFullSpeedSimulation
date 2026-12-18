# 測度空間をつくる（静止ガイド）

> **数学命題の正本は [Aoi `research/measure-space`](https://github.com/myon-bioinformatics/Aoi/tree/main/research/measure-space)。** FFSS ではレッスンを拡げない（静止ガイドの名残のみ）。

素朴な測度から測度空間 `(X, F, μ)` までを、手送りの `guide` コマで残す。
アニメのステップカルーセルは使わない。

## 外測度は上から

外測度は被覆の合計の下限（inf）で決まる。被覆は常に集合を含むので、評価は**上から**である。
「下から」と書いてある説明は誤りで、被覆和の最良上界が外測度になる。

## 手送りコマ

### 01 素朴な測度

- μ(A) ≥ 0
- 対象に 0 以上の数を割り当てれば、それはもう「測度」です。

### 02 有限加法性

- A ∩ B = ∅ のとき μ(A ∪ B) = μ(A) + μ(B)
- 重ならない集合を合わせたとき、大きさが足し算になるルールを入れます。

### 03 完全加法性

- μ(⋃ A_n) = Σ μ(A_n)（交わらない可算個）
- 可算無限個に分けても合計が一致する「完全加法性」を考えます。

### 04 選択公理のパラドックス

- すべての集合に完全加法性を押し付けると破綻しうる（1 = 2）
- そこで、測れる対象を制限します。

### 05 σ-加法族

- X ∈ F / A ∈ F ⇒ Aᶜ ∈ F / 可算和で閉じる
- 測れる集合のリストが「σ-加法族」です。

### 06 外測度

- μ*(A) = inf { Σ |I_k| : A ⊆ ⋃ I_k }
- どんな図形も外から箱で覆い、被覆和の下限で上から評価します。
- 被覆は常に集合を含むので上界側。inf は上からの最良評価です。
- 足し算の「＝」を「≤」（劣加法性）に緩めます。

### 07 カラテオドリ可測

- μ*(E) = μ*(E ∩ A) + μ*(E ∩ Aᶜ)
- どんな集合も誤差なく真っ二つに切れる集合だけを選抜します。
- 選ばれた集合は σ-加法族になり、完全加法性が復活します。

### 完了 測度空間

- (X, F, μ)
- 現代の積分論と確率論を支える「測度空間」です。

### 外測度コマの固定文言

- μ*(A) = inf { Σ |I_k| : A ⊆ ⋃ I_k }
- どんな図形も外から箱で覆い、被覆和の下限で上から評価します。
- 被覆は常に集合を含むので上界側。inf は上からの最良評価です。
- 足し算の「＝」を「≤」（劣加法性）に緩めます。

`06 外測度` の本文に「下から」は置かない。

## 静止レコード

```toon
{"frames": {"title": "\u6e2c\u5ea6\u7a7a\u9593\u3092\u3064\u304f\u308b", "numbered": false, "guide": true, "frames": [{"label": "01 \u7d20\u6734\u306a\u6e2c\u5ea6", "checklist": {"sections": [{"heading": "01 \u7d20\u6734\u306a\u6e2c\u5ea6", "items": [{"label": "\u03bc(A) \u2265 0", "state": "info"}, {"label": "\u5bfe\u8c61\u306b 0 \u4ee5\u4e0a\u306e\u6570\u3092\u5272\u308a\u5f53\u3066\u308c\u3070\u3001\u305d\u308c\u306f\u3082\u3046\u300c\u6e2c\u5ea6\u300d\u3067\u3059\u3002", "state": "info"}]}]}}, {"label": "02 \u6709\u9650\u52a0\u6cd5\u6027", "checklist": {"sections": [{"heading": "02 \u6709\u9650\u52a0\u6cd5\u6027", "items": [{"label": "A \u2229 B = \u2205 \u306e\u3068\u304d \u03bc(A \u222a B) = \u03bc(A) + \u03bc(B)", "state": "info"}, {"label": "\u91cd\u306a\u3089\u306a\u3044\u96c6\u5408\u3092\u5408\u308f\u305b\u305f\u3068\u304d\u3001\u5927\u304d\u3055\u304c\u8db3\u3057\u7b97\u306b\u306a\u308b\u30eb\u30fc\u30eb\u3092\u5165\u308c\u307e\u3059\u3002", "state": "info"}]}]}}, {"label": "03 \u5b8c\u5168\u52a0\u6cd5\u6027", "checklist": {"sections": [{"heading": "03 \u5b8c\u5168\u52a0\u6cd5\u6027", "items": [{"label": "\u03bc(\u22c3 A_n) = \u03a3 \u03bc(A_n)\uff08\u4ea4\u308f\u3089\u306a\u3044\u53ef\u7b97\u500b\uff09", "state": "info"}, {"label": "\u53ef\u7b97\u7121\u9650\u500b\u306b\u5206\u3051\u3066\u3082\u5408\u8a08\u304c\u4e00\u81f4\u3059\u308b\u300c\u5b8c\u5168\u52a0\u6cd5\u6027\u300d\u3092\u8003\u3048\u307e\u3059\u3002", "state": "info"}]}]}}, {"label": "04 \u9078\u629e\u516c\u7406\u306e\u30d1\u30e9\u30c9\u30c3\u30af\u30b9", "checklist": {"sections": [{"heading": "04 \u9078\u629e\u516c\u7406\u306e\u30d1\u30e9\u30c9\u30c3\u30af\u30b9", "items": [{"label": "\u3059\u3079\u3066\u306e\u96c6\u5408\u306b\u5b8c\u5168\u52a0\u6cd5\u6027\u3092\u62bc\u3057\u4ed8\u3051\u308b\u3068\u7834\u7dbb\u3057\u3046\u308b\uff081 = 2\uff09", "state": "info"}, {"label": "\u305d\u3053\u3067\u3001\u6e2c\u308c\u308b\u5bfe\u8c61\u3092\u5236\u9650\u3057\u307e\u3059\u3002", "state": "info"}]}]}}, {"label": "05 \u03c3-\u52a0\u6cd5\u65cf", "checklist": {"sections": [{"heading": "05 \u03c3-\u52a0\u6cd5\u65cf", "items": [{"label": "X \u2208 F / A \u2208 F \u21d2 A\u1d9c \u2208 F / \u53ef\u7b97\u548c\u3067\u9589\u3058\u308b", "state": "info"}, {"label": "\u6e2c\u308c\u308b\u96c6\u5408\u306e\u30ea\u30b9\u30c8\u304c\u300c\u03c3-\u52a0\u6cd5\u65cf\u300d\u3067\u3059\u3002", "state": "info"}]}]}}, {"label": "06 \u5916\u6e2c\u5ea6", "checklist": {"sections": [{"heading": "06 \u5916\u6e2c\u5ea6", "items": [{"label": "\u03bc*(A) = inf { \u03a3 |I_k| : A \u2286 \u22c3 I_k }", "state": "info"}, {"label": "\u3069\u3093\u306a\u56f3\u5f62\u3082\u5916\u304b\u3089\u7bb1\u3067\u8986\u3044\u3001\u88ab\u8986\u548c\u306e\u4e0b\u9650\u3067\u4e0a\u304b\u3089\u8a55\u4fa1\u3057\u307e\u3059\u3002", "state": "info"}, {"label": "\u88ab\u8986\u306f\u5e38\u306b\u96c6\u5408\u3092\u542b\u3080\u306e\u3067\u4e0a\u754c\u5074\u3002inf \u306f\u4e0a\u304b\u3089\u306e\u6700\u826f\u8a55\u4fa1\u3067\u3059\u3002", "state": "info"}, {"label": "\u8db3\u3057\u7b97\u306e\u300c\uff1d\u300d\u3092\u300c\u2264\u300d\uff08\u52a3\u52a0\u6cd5\u6027\uff09\u306b\u7de9\u3081\u307e\u3059\u3002", "state": "info"}]}]}}, {"label": "07 \u30ab\u30e9\u30c6\u30aa\u30c9\u30ea\u53ef\u6e2c", "checklist": {"sections": [{"heading": "07 \u30ab\u30e9\u30c6\u30aa\u30c9\u30ea\u53ef\u6e2c", "items": [{"label": "\u03bc*(E) = \u03bc*(E \u2229 A) + \u03bc*(E \u2229 A\u1d9c)", "state": "info"}, {"label": "\u3069\u3093\u306a\u96c6\u5408\u3082\u8aa4\u5dee\u306a\u304f\u771f\u3063\u4e8c\u3064\u306b\u5207\u308c\u308b\u96c6\u5408\u3060\u3051\u3092\u9078\u629c\u3057\u307e\u3059\u3002", "state": "info"}, {"label": "\u9078\u3070\u308c\u305f\u96c6\u5408\u306f \u03c3-\u52a0\u6cd5\u65cf\u306b\u306a\u308a\u3001\u5b8c\u5168\u52a0\u6cd5\u6027\u304c\u5fa9\u6d3b\u3057\u307e\u3059\u3002", "state": "info"}]}]}}, {"label": "\u5b8c\u4e86 \u6e2c\u5ea6\u7a7a\u9593", "checklist": {"sections": [{"heading": "\u5b8c\u4e86 \u6e2c\u5ea6\u7a7a\u9593", "items": [{"label": "(X, F, \u03bc)", "state": "info"}, {"label": "\u73fe\u4ee3\u306e\u7a4d\u5206\u8ad6\u3068\u78ba\u7387\u8ad6\u3092\u652f\u3048\u308b\u300c\u6e2c\u5ea6\u7a7a\u9593\u300d\u3067\u3059\u3002", "state": "info"}]}]}}]}}
```

## 検証

```sh
python -S -m unittest discover -s tests -p 'test_measure_space_guide.py'
```
