# レーダーの反響（静止投影）

反響の遅れから距離を戻す。動画は再生しない。

- `R = c Δt / 2`。100 µs から 300 µs の表示は、SI の光速で同じキロメートルに丸まる
- 200 µs は 29.98 km
- 1 µs・3 GHz は 3000 周期
- 繰り返し 1 kHz は搬送波と別。`c / (2 PRF)` は約 150 km

閉形式の正本は SSIS `radar_echo_reference`。

```sh
python -m unittest discover -s tests -p 'test_radar_echo.py'
```
