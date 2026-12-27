# `ffss:` クイズ / モデル参照データ契約

汎用クイズ UI（PySaiyanWeBoo）が読む問題データと、解説から「該当パラメータでシミュレーションを開く」連携の正本。回路の計算は既存の `ffss:` フェンスと `case_views` のまま。数式の代数は Aoi。画面の描画は PySaiyanWeBoo。工房の `categories` 行は github.io が持つ。

検証は `fluidlib.quiz_contract`。例は [examples/pharmacist-exam-quiz.toon](examples/pharmacist-exam-quiz.toon)。

```sh
python -S ffss.py quiz docs/examples/pharmacist-exam-quiz.toon --json
```


静的な利用側は、検証済みの生成物 [quiz-ui.toon](quiz-ui.toon) を固定して読む。設問の正本は上記の元 TOON のみで、生成物の手編集はしない。ffss_quiz_ui: の外枠は生成済み UI データを示し、回路や元のクイズとして再解釈しない。生成時にモデル ID・回路・開くリンクまで正本の検証器が確認する。

```sh
python -S ffss.py quiz docs/examples/pharmacist-exam-quiz.toon --toon > docs/quiz-ui.toon
```

## 回路フェンスとの見分け

どちらも先頭が `ffss:` の TOON。

| 種類 | 見分け | 実行 |
| --- | --- | --- |
| 回路 | `observe`・`circuit`・`cases` など既存キー。`schema` は書かない | `case_views` |
| クイズ | `schema: ffss-quiz/1` | `validate_quiz` |

回路フェンスにクイズキーを足さない。`case_views` は未知キーを拒む。

## パック

| キー | 必須 | 内容 |
| --- | --- | --- |
| `schema` | はい | `ffss-quiz/1` |
| `id` | はい | 工房の実験 ID と同じ slug `[a-z][a-z0-9-]*`。`categories.members` に足せる |
| `category` | はい | 既存分野の slug。資格・学習は `study` |
| `title` | はい | 1 行の題 |
| `note` | いいえ | 1 行の注意 |
| `items` | はい | 1 問以上 |

## 問題

| キー | 必須 | 内容 |
| --- | --- | --- |
| `id` | はい | パック内で一意な slug |
| `format` | はい | `choice` / `multi` / `numeric` / `text` |
| `prompt` | はい | 問題文 |
| `choices` | 選択式 | `{id, text}` を 2 件以上 |
| `answer` | はい | 選択式は choice id。複数選択は id の列。数値は `{value, unit?, tolerance?}`。記述は文字列または受理する文字列の列 |
| `hints` | いいえ | 段階ヒント。書いた順に開く |
| `explanation` | はい | 解説 |
| `model` | いいえ | `fluidlib.simulation_model_graph.models()` の `name`（例 `ffss-pk`） |
| `case` | いいえ | 工房の実験・解説 ID（例 `pharmacist-exam-formulas`、`oral-dose`） |
| `conditions` | いいえ | 開くときのパラメータ。有限の数、文字列、それらの列。入れ子の列は不可。キー `case` / `model` / `experiment` は予約 |
| `tags` | いいえ | 重複なしの札 |
| `difficulty` | いいえ | `easy` / `medium` / `hard` |
| `circuit` | いいえ | 既存の回路 `ffss:` ブロック。`checkpoints` も可 |
| `open` | いいえ | 解説から開く先。省略時は `case` / `model` / `circuit` から組む |

`open` は `case`・`model`・`experiment`（`E34` など）・`params`・`circuit` を取る。どれか 1 つの参照が要る。`params` も `conditions` と同じ値と予約キーの規則。`model` は文字列のモデル ID。

## `categories` 互換

工房の行は今までどおり `{id, label, members}`。`attach_quiz_to_categories` はパックの `category` の `members` にパック `id` を足す。既存の実験 ID は動かさない。クイズを工房の選択肢にするときは、github.io 側がその ID を登録する。

既存の資格・学習 6 項目（`how-to-write`、`pharmacist-exam-formulas`、`nursing-exam-formulas`、`care-worker-exam-formulas`、`nursery-teacher-exam-formulas`、`civil-service-exam-formulas`）はそのまま残る。

## シミュレーションを開く

`simulation_open(item)` は次を返す。

- `href`: `#simulation?case=…&model=…&パラメータ`
- `case` / `model` / `experiment` / `params` / `circuit`（`params` の名前は、github.io の題材 `case` の条件欄 `params[n]{name,…}` と同じ。押すとその値で計算し直す）

href の予約キーは `case`・`model`・`experiment` だけ。パラメータの文字列は通常の query 符号化で、カンマは `%2C`。列は JSON 配列（例 `openings=%5B1%2C0.5%5D`）なので、文字列 `"a,b"` と列 `["a","b"]` は別の href になる。`circuit` だけの項目は href が `#simulation` で、回路本体は `open.circuit` に入る。JSON の `open.params` は構造を保つ。

`quiz_ui_payload` は UI 向け JSON。各問の `open.href` が入る。

## 置かないもの

- クイズ画面、進捗、採点 UI（PySaiyanWeBoo）
- 工房の `categories` 原稿そのもの（github.io）
- 問題の自動生成（Aoi の子 Issue）
