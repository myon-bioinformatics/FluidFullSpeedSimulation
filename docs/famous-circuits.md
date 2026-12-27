# Famous Circuits の静止レッスン

[Famous Circuits](https://iamtechartist.com/famous-circuits/) のインタラクティブ 3D を、
番号付きカードと手送りコマに写す。Kirchhoff 代数は Aoi、素子の閉形式は SciSeqInfSuites、
ここはブリッジ電流と整流の離散受入だけ。

## 回路一覧（最初の四系統）

- **Wheatstone bridge** (`wheatstone`): 二分岐の分圧差がブリッジ電圧
- **Bridge rectifier** (`rectifier`): 理想全波 |V| − V_f
- **RLC / 555 系** (`rlc`): 既存 RLC 離散受入を再利用
- **CMOS / flip-flop** (`cmos`): 離散状態の 0/1 を並置

## Wheatstone 受け入れ

| 状態 | V_bridge / V | I_total / A | 比誤差 |
|:---|---:|---:|---:|
| 平衡 | 0.000e+00 | 0.005000 | 0.000e+00 |
| 不平衡 | -0.227273 | 0.004773 | 0.166667 |

[計算コード](../fluidlib/famous_circuits_sim.py)

## 静止投影（アニメーションなし）

3D ボードやオシロの再生は書かない。カード・手送りレッスン・端点だけ残す。

### 四枚ポスター

```toon
"card-board":
  title: Famous Circuits の四枚（静止）
  numbered: true
  layout: grid
  cards[4]:
    - id: wheatstone
      title: Wheatstone bridge
      lines[3]:
        - text: 二分岐の分圧差がブリッジ電圧
        - text: R1/R2 = R3/R4 で V_bridge = 0
        - text: 代数は Aoi Kirchhoff
          tone: tip
      badge: 平衡
    - id: rectifier
      title: Bridge rectifier
      lines[3]:
        - text: 理想全波 |V| − V_f
        - text: 極性を入れても同じ出力側
        - text: 閉形式は SSIS 参照
          tone: tip
      badge: 整流
    - id: rlc
      title: RLC / 555 系
      lines[3]:
        - text: 既存 RLC 離散受入を再利用
        - text: 発振器の物理閉形式は SSIS
        - text: fluidlib/rlc_circuit_sim.py
          tone: tip
      badge: 過渡
    - id: cmos
      title: CMOS / flip-flop
      lines[3]:
        - text: 離散状態の 0/1 を並置
        - text: 連続半導体モデルは SSIS
        - text: アニメなしの state_frames
          tone: tip
      badge: 論理
  columns: 2
  caption: 3D ボードの代わりに番号付きカード。手で回すノブは書かない。
  tags[2]: 回路,Famous Circuits
```

### レッスン

```toon
frames:
  title: Famous Circuits レッスン
  numbered: false
  guide: true
  frames[4]:
    - label: 01 物語
      checklist:
        sections[1]:
          - heading: 01 物語
            items[2]{label,state}:
              名前の付いた回路の役割を一文で残す,info
              Wheatstone・整流・RLC・論理の四系統,info
    - label: 02 四段
      checklist:
        sections[1]:
          - heading: 02 四段
            items[2]{label,state}:
              定義 → 平衡条件 → 観測量 → 受入,info
              Famous Circuits の four steps を静止コマに写す,info
    - label: 03 課題
      checklist:
        sections[1]:
          - heading: 03 課題
            items[2]{label,state}:
              平衡を崩して V_bridge ≠ 0 を見る,info
              整流は正負入力で同じ |V| 側,info
    - label: 04 確認
      checklist:
        sections[1]:
          - heading: 04 確認
            items[2]{label,state}:
              電流合計と質量／電荷の保存を数値で見る,info
              数学命題は Aoi、閉形式は SSIS,info
```

### 端点コマ

```toon
frames:
  title: Wheatstone の端点
  numbered: false
  guide: true
  frames[2]:
    - label: 平衡
      checklist:
        sections[1]:
          - heading: 平衡
            items[3]{label,state}:
              V_bridge / V  0.0,info
              I_total / A  0.005,info
              比誤差  0.0,info
    - label: 不平衡
      checklist:
        sections[1]:
          - heading: 不平衡
            items[3]{label,state}:
              V_bridge / V  -0.227273,info
              I_total / A  0.004773,info
              比誤差  0.166667,info
```
```toon
frames:
  title: 理想整流の端点
  numbered: false
  guide: true
  frames[2]:
    - label: 正入力
      checklist:
        sections[1]:
          - heading: 正入力
            items[2]{label,state}:
              Vin / V  3.0,info
              Vout / V  2.3,info
    - label: 負入力
      checklist:
        sections[1]:
          - heading: 負入力
            items[2]{label,state}:
              Vin / V  -3.0,info
              Vout / V  2.3,info
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.famous_circuits
python -m unittest discover -s tests -p 'test_famous_circuits.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
