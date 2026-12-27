# 漏れ積分発火の離散受入（静止投影）

生体ニューロンの LIF を前進オイラーで離散化し、発火回数と膜電位標本を受け入れる。
シグモイド恒等式は Aoi、膜電位の閉形式は SciSeqInfSuites。

## 数値受け入れ

| 検査 | 値 |
|:---|---:|
| 終了スパイク数 | 1 |
| V_∞ = V_r + R I | -5.000000e-02 V |
| 最終 V | -5.653999e-02 V |

[計算コード](../fluidlib/lif_neuron_sim.py)

## 静止投影（アニメーションなし）

### レッスン

```toon
frames:
  title: 生体と人工のニューロン
  numbered: false
  guide: true
  frames[4]:
    - label: 01 漏れ積分
      checklist:
        sections[1]:
          - heading: 01 漏れ積分
            items[2]{label,state}:
              τ_m dV/dt = -(V - V_r) + R I,info
              閾値で発火しリセットする（離散オイラー）,info
    - label: 02 閾値とリセット
      checklist:
        sections[1]:
          - heading: 02 閾値とリセット
            items[2]{label,state}:
              V が V_th に達したら V_reset へ戻す,info
              閉形式の膜電位は SSIS の LIF 参照,info
    - label: 03 人工ニューロン
      checklist:
        sections[1]:
          - heading: 03 人工ニューロン
            items[2]{label,state}:
              z = Σ w_i x_i + b、y = σ(z),info
              シグモイド恒等式は Aoi の数学命題,info
    - label: 04 役割分担
      checklist:
        sections[1]:
          - heading: 04 役割分担
            items[2]{label,state}:
              数学 → Aoi / 閉形式 → SSIS / 離散受入 → FFSS,info
              3D ボードやアニメ再生は置かない,info
```

### 端点コマ

```toon
frames:
  title: LIF 離散標本の端点
  numbered: false
  guide: true
  frames[2]:
    - label: 開始
      checklist:
        sections[1]:
          - heading: 開始
            items[3]{label,state}:
              t / s  0.0,info
              膜電位 / V  -0.07,info
              spikes  0,info
    - label: 終了
      checklist:
        sections[1]:
          - heading: 終了
            items[3]{label,state}:
              t / s  0.05,info
              膜電位 / V  -0.05654,info
              spikes  1,info
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.lif_neuron
python -m unittest discover -s tests -p 'test_lif_neuron.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
