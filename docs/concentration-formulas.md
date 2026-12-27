# 四つの濃度の式（粒子保存の静止投影）

モル濃度・質量モル濃度・モル分率・質量パーセントを、溶質/溶媒の粒子数と質量の保存で受け入れる。
定義の代数は Aoi、密度を介した換算は SciSeqInfSuites。

## 標本

| 状態 | 粒子合計 | M / (mol/L) | m / (mol/kg) | x | mass% |
|:---|---:|---:|---:|---:|---:|
| 薄い | 100 | 2.0000 | 2.0000 | 0.0200 | 5.5267 |
| 濃い | 100 | 20.0000 | 20.0000 | 0.2000 | 36.9085 |

[計算コード](../fluidlib/concentration_particles_sim.py)

## 静止投影（アニメーションなし）

### レッスン

```toon
frames:
  title: 四つの濃度の式
  numbered: false
  guide: true
  frames[4]:
    - label: 01 モル濃度
      checklist:
        sections[1]:
          - heading: 01 モル濃度
            items[2]{label,state}:
              M = n_solute / V_solution,info
              定義の代数は Aoi、粒子数はここで保存,info
    - label: 02 質量モル濃度
      checklist:
        sections[1]:
          - heading: 02 質量モル濃度
            items[2]{label,state}:
              m = n_solute / kg_solvent,info
              溶媒質量を分母にする,info
    - label: 03 モル分率
      checklist:
        sections[1]:
          - heading: 03 モル分率
            items[2]{label,state}:
              x_A = n_A / (n_A + n_B),info
              粒子数の比だけ,info
    - label: 04 質量パーセント
      checklist:
        sections[1]:
          - heading: 04 質量パーセント
            items[2]{label,state}:
              100 · mass_solute / mass_solution,info
              質量も溶質+溶媒で保存,info
```

### 二標本

```toon
frames:
  title: 濃度の二標本
  numbered: false
  guide: true
  frames[2]:
    - label: 薄い
      checklist:
        sections[1]:
          - heading: 薄い
            items[5]{label,state}:
              M / mol·L⁻¹  2.0,info
              m / mol·kg⁻¹  2.0,info
              x  0.02,info
              mass%  5.5267,info
              粒子合計  100,info
    - label: 濃い
      checklist:
        sections[1]:
          - heading: 濃い
            items[5]{label,state}:
              M / mol·L⁻¹  20.0,info
              m / mol·kg⁻¹  20.0,info
              x  0.2,info
              mass%  36.9085,info
              粒子合計  100,info
```

## 再現手順

この原稿（Markdown + TOON）を Better than Word で開ける。

```sh
PYTHONPATH=../myon-bioinformatics.github.io/vendor python -m scripts.concentration_formulas
python -m unittest discover -s tests -p 'test_concentration_formulas.py'
```

[停止や折り返しを読む](timeline-guides.md) と同じ静止投影の約束に従う。
