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

## 再現手順

[GIF不要の原稿](famous-circuits-rich.md) を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.famous_circuits --rich-markdown > docs/famous-circuits-rich.md
python -m scripts.famous_circuits
python -m unittest discover -s tests -p 'test_famous_circuits.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
