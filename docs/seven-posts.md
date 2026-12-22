# 七つの投稿（静止投影）

超伝導の磁束、ロボットの図、ブラックホールの光線、確率、視覚モデル、シナプス、四つの機構から、離散で受け入れられる主張だけを取る。動画は再生しない。

- 11 本の渦は `11 Phi_0`
- 衝突径数 10、8、6 の曲がりは、積分すると表示の 34、49、99 度に 1 度以内で近い
- 臨界衝突径数は約 5.2
- 環の歯数は 24。カムの駆動と停留は 360 度
- 五次軌道は 0、0.5、1
- 確率の期待値は 2.2。視覚モデルの出力和は 1。シナプスは 5 段

閉形式の正本は SSIS `flux_quantum_reference`、`schwarzschild_ray_reference`、`mechanism_train_reference`。確率・視覚・シナプスに新しい物理閉形式は置かない。

```sh
python -m unittest discover -s tests -p 'test_seven_posts.py'
```
