# 中心性の上位と最短経路（静止投影）

既存の回路と橋の模型で、媒介中心性の上位を読む順に並べ、届く上位のあいだは最短経路で結ぶ。
読む順の直線は辺ではない。中心性の計算は ONTO、図の正本は Aoi
`research/centrality-spine`。ここは経路の各歩が回路の辺であることだけを受け入れる。
模型の順位は現場の重要度ではない。図は再生しない。

## 数値受け入れ

<!-- errors -->
| 検査 | 値 |
|:---|---:|
| グラフ | 177 |
| 経路が辺だけか | true |
| 受け入れ | true |
| アニメーションしたか | false |
| bridge の経路 | a c d |
| ffss-money の経路 | bank-a central-bank bank-b |
| ffss-gold の経路 | bank-a vault bank-b |
| ffss-rare-metal の経路 | market maker-a refiner-a mine |
| ffss-circulation の経路 | artery brain vein |
| ffss-still の経路 | pot receiver |
| ffss-thermal-coal の経路 | aux steam boiler fuel |
| ffss-thermal-lng の経路 | steam hrsg gt |
| ffss-metal の経路 | air off-8h burner |
| ffss-steam の経路 | feed boiler furnace |
| ffss-r32 の経路 | compressor condenser |
| ffss-house の経路 | heat room+2 outdoor |
| ffss-heat-pump の経路 | condenser compressor evaporator |
| ffss-csf の経路 | blood subarachnoid-1 |
| ffss-outlets の経路 | なし |
| ffss-moniac の経路 | side header store |
| ffss-cask の経路 | kentucky-ground air kentucky-top |
| ffss-still-cuts の経路 | brouillis pot tails1 |
| ffss-still-bonne の経路 | heads pot heart |
| ffss-shishi の経路 | basin tube bucket |
| ffss-cup の経路 | bowl cup bucket |
| ffss-utube の経路 | left right |
| ffss-bottle の経路 | basin bottle |
| ffss-organ の経路 | cleared kidney plasma |
| ffss-somen の経路 | take/1:0 floor take/1:9 |
| ffss-bamboo の経路 | take/0:9 take/0:8 take/0:7 |
| ffss-drape の経路 | basin take/1:19 take/1:18 take/1:17 take/1:16 take/1:15 take/1:14 take/1:13 take/1:12 take/1:11 take/1:10 take/1:9 take/1:8 take/1:7 take/1:6 take/1:5 take/1:4 take/1:3 take/1:2 take/1:1 take/1:0 take/0:39 take/0:38 take/0:37 take/0:36 take/0:35 take/0:34 take/0:33 take/0:32 take/0:31 take/0:30 take/0:29 |
| ffss-steam-lng の経路 | exhaust gt grid |
| ffss-clock の経路 | clock sea |
| ffss-rain の経路 | sky plane:19 |
| ffss-csf-blocked の経路 | blood ventricles-1 subarachnoid-1 |
| ffss-cask-soak の経路 | air scotland scotland:wood |
| ffss-csf-paired の経路 | subarachnoid-1 blood ventricles-2 subarachnoid-2 |
| ffss-dam の経路 | bed:14 bed:15 bed:16 |
| ffss-rna-turnover の経路 | degraded baseline supply |
| ffss-rna-competition の経路 | なし |
| ffss-coupling-filled の経路 | drive chamber turbine load |
| ffss-coupling-locked の経路 | drive load |
| ffss-coupling-empty の経路 | なし |
| ffss-daniell-none の経路 | cu2_anode cu2_cathode |
| ffss-daniell-porous の経路 | so4_anode so4_cathode |
| ffss-daniell-wall の経路 | なし |
| ffss-atom の経路 | K L M |
| ffss-sir の経路 | R I S |
| ffss-rc2 の経路 | gnd v1 vin |
| ffss-traffic の経路 | in queue out |
| ffss-packet の経路 | drop buffer in |
| ffss-supply の経路 | factory store |
| ffss-settlement の経路 | bank-a bank-b |
| ffss-speed の経路 | sea t1 |
| ffss-flume の経路 | flume:0 flume:1 flume:2 flume:3 flume:4 flume:5 flume:6 flume:7 flume:8 flume:9 flume:10 |
| ffss-flume-hopper の経路 | flume:0 flume:1 flume:2 flume:3 flume:4 flume:5 flume:6 flume:7 flume:8 flume:9 flume:10 flume:11 |
| ffss-clock-shapes の経路 | clepsydra sea cone |
| ffss-bernoulli の経路 | downstream upper upstream |
| ffss-gripper の経路 | ambient gap supply |
| ffss-willans-coal の経路 | steam boiler fuel |
| ffss-willans-lng の経路 | gt grid steam |
| ffss-predator の経路 | predator prey |
| ffss-compete の経路 | n1 n2 |
| ffss-toggle の経路 | u v |
| ffss-pk の経路 | eliminated central peripheral |
| ffss-bateman の経路 | A B C |
| ffss-consecutive の経路 | A B C |
| ffss-reversible の経路 | A B |
| ffss-thermal2 の経路 | body1 body2 |
| ffss-gene の経路 | mrna protein |
| ffss-nephron の経路 | medulla plasma urine |
| ffss-chemostat の経路 | biomass substrate feed |
| ffss-brusselator の経路 | A X Y B |
| ffss-facilitated の経路 | inside outside |
| ffss-henry の経路 | gas liquid |
| ffss-donnan の経路 | inside outside |
| ffss-immune の経路 | cytokine effector |
| ffss-wheatstone-bridge の経路 | gnd va vs |
| ffss-fill の経路 | sea tank |
| ffss-drain の経路 | sea tank |
| ffss-orifice の経路 | sea tank |
| ffss-delay の経路 | A B |
| ffss-weir の経路 | sea tank |
| ffss-valve の経路 | sea tank |
| ffss-loop の経路 | A B |
| ffss-hammer の経路 | down up |
| ffss-energy-coal の経路 | ボイラ 蒸気 発電端 |
| ffss-energy-lng の経路 | ガスタービン 発電端 蒸気 |
| ffss-blood-links の経路 | 静脈 脳 心臓（左） |
| ffss-heat の経路 | heat:14 heat:15 heat:16 |
| ffss-acoustic の経路 | pipe:19 pipe:20 pipe:21 |
| ffss-shallow の経路 | eta:39 eta:40 eta:41 |
| ffss-poiseuille の経路 | shell:38 shell:39 shell:40 shell:41 |
| ffss-string の経路 | bead:6 bead:7 bead:8 bead:9 |
| ffss-link-chain の経路 | link:1 link:2 link:3 link:4 |
| ffss-cockcroft の経路 | cw:2 cw:3 cw:4 |
| ffss-lead の経路 | lead:1 lead:2 lead:3 lead:4 |
| ffss-neutron の経路 | scatter:1 scatter:2 scatter:3 |
| ffss-gait の経路 | stance_knee hip swing_knee |
| ffss-governor の経路 | left-ball pivot right-ball |
| ffss-rack の経路 | crank arm sector rack |
| ffss-treadle の経路 | flywheel crank rod treadle |
| ffss-balance の経路 | load beam rider |
| ffss-five-bar の経路 | left-coupler pen right-coupler right-crank |
| ffss-pendulum2 の経路 | bob2 bob1 pivot |
| ffss-rail の経路 | capacitor resistor rail |
| ffss-mm の経路 | product substrate |
| ffss-hill の経路 | product substrate |
| ffss-substrate-inhibition の経路 | product substrate |
| ffss-competitive の経路 | inhibitor substrate product |
| ffss-second-order の経路 | A C B |
| ffss-autocatalytic の経路 | A B |
| ffss-weak-acid の経路 | A- HA H+ |
| ffss-nernst の経路 | anode cathode |
| ffss-cytokine の経路 | cytokine complex internalized |
| ffss-nephron-urea の経路 | excreted plasma medulla |
| ffss-langmuir の経路 | adsorbed vacant |
| ffss-harvest の経路 | harvested population |
| ffss-mutual の経路 | loop1 loop2 |
| ffss-coupled の経路 | left mass1 mass2 right |
| ffss-spring2 の経路 | mass1 mass2 |
| ffss-rlc の経路 | capacitor inductor resistor |
| ffss-rl の経路 | emf inductor |
| ffss-lorenz の経路 | x y |
| ffss-fitzhugh の経路 | v w |
| ffss-hemoglobin の経路 | arterial tissue |
| ffss-rabi の経路 | u v w |
| ffss-vacuum の経路 | ambient tank |
| ffss-joule の経路 | ambient filament |
| ffss-radiative の経路 | body environment |
| ffss-planet の経路 | space surface sun |
| ffss-runaway の経路 | ambient vessel |
| ffss-titration の経路 | acid vessel base |
| ffss-oldham の経路 | input mid output |
| ffss-hoeken の経路 | A D C |
| ffss-cardan の経路 | rim pinion ring |
| ffss-scissor の経路 | base stage:0 stage:1 platform |
| ffss-allele の経路 | AA AB BB |
| ffss-belt の経路 | magazine belt shot |
| ffss-typewriter の経路 | board tile magazine |
| ffss-lif の経路 | input membrane spike |
| ffss-chain の経路 | air links scale |
| ffss-rectifier の経路 | vin diodes vout |
| ffss-lattice の経路 | 0,-1 0,0 0,1 |
| ffss-logistic の経路 | なし |
| ffss-bounce の経路 | height velocity |
| ffss-pendulum の経路 | omega theta |
| ffss-van-der-pol の経路 | v x |
| ffss-driven-oscillator の経路 | t v x |
| ffss-cart-pendulum の経路 | omega vx x |
| ffss-charged-particle の経路 | vx vy vz |
| ffss-coriolis の経路 | x vx vy y |
| ffss-kepler の経路 | vx x vy |
| ffss-rocket の経路 | height velocity mass |
| ffss-projectile の経路 | vx x |
| ffss-spin の経路 | mx my |
| ffss-foucault の経路 | x vx vy y |
| ffss-geostrophic の経路 | u v |
| ffss-atmosphere の経路 | altitude column |
| ffss-hall の経路 | なし |
| ffss-hawk-dove の経路 | dove hawk |
| ffss-isostatic の経路 | depression uplift |
| ffss-centrifuge の経路 | なし |
| ffss-osmosis の経路 | なし |
| ffss-stokes の経路 | distance velocity |
| ffss-rotor-drag の経路 | なし |
| ffss-torsion の経路 | omega theta |
| ffss-plasma の経路 | v x |
| ffss-mirror の経路 | vz z |
| ffss-piston の経路 | v x |
| ffss-dielectric-slab の経路 | v x |
| ffss-eddy-brake の経路 | v x |
| ffss-joint の経路 | angle speed |
| ffss-photoelectric の経路 | v x |
| ffss-rolling の経路 | distance speed spin |
| ffss-rutherford の経路 | vx x vy |
| ffss-tennis の経路 | w1 w2 |
| ffss-elastic-wall の経路 | v-big x-big x-small |
| ffss-afir の経路 | なし |
| ffss-disk-bowl の経路 | pd xd x |
| ffss-adiabatic-piston の経路 | v x |
<!-- /errors -->

## 計算条件

- 橋の模型、お金、金、レアメタル、血液循環、蒸留、火力、金属、蒸気、冷媒、部屋、ヒートポンプ、脳脊髄液、出口
- MONIAC、樽、初留、本留、ししおどし、杯、U 字管、びん、臓器、そうめん、竹、垂らし
- LNG の水の輪、水時計、雨の流出、吸収の止まった脳脊髄液、木が吸う樽、開いた経路と止まった経路の対
- ダム決壊、RNA、流体継手、ダニエル電池、原子の殻、SIR、二段 RC、待ち行列、決済
- 作動流体の速さ、傾いた樋、じょうごつきの樋、三つの水時計、ベルヌーイの物体、ベルヌーイのつかみ
- Willans の火力、捕食、競争、相互抑制、薬物動態、崩壊、反応、熱、遺伝子、ネフロン、ケモスタット、振動子、膜、免疫、橋回路
- 水槽の積分と排水、オリフィス、輸送遅れ、堰、浮き弁、連結の環、水撃、燃料と血流の行き先
- 熱拡散、音響管、浅水、ポアズイユの殻、弦、リンク鎖、コッククロフト・ウォルトン、鉛の層、中性子、歩行
- 調速機、ラック、踏み板、天秤、五節、二重振り子、導体レール、酵素、電離、電池、サイトカイン、尿素、吸着、収穫
- 相互誘導、連成、二体ばね、RLC、RL、ローレンツ、フィッツヒュー・南雲、ヘモグロビン、ラビ、真空、発熱、放射、惑星、熱暴走、滴定
- オルダム継手、ホーケン、カルダン、シザーリフト、対立遺伝子、ベルト射出、タイプライタ、LIF、落下鎖、整流、格子歩行
- 状態方程式はパラメータを固定し、変わる状態変数を節点にする。ロジスティック、落下、振り子、振動、軌道、回転、沈降、関節
- 読む順は ONTO の媒介中心性で、同点を残した上位

### 四枚

- **01 模型**: 二つの三角を橋でつなぐ / ハブと孤立点も置く
- **02 評価**: 媒介中心性は ONTO が計算する / 次数の上位とは一致しない
- **03 読む順**: 上位を同点ごと直線に並べる / その直線は辺ではない
- **04 経路**: 上位のあいだは模型の最短経路 / 図は再生しない

静止コマ: 上位の読む順と経路
手送り: 中心性の上位と最短経路
対比: 直線と経路

[計算コード](../fluidlib/centrality_spine_sim.py)

## 再現手順

```sh
python -m scripts.centrality_spine
python -m unittest discover -s tests -p 'test_centrality_spine.py'
```
