# smabo-extension-template

*[English](./README_en.md) / 日本語*

スマホロボット smabo につなぐ、自分のプログラム（機能拡張）のテンプレートです。Python で書かれています。

smabo-app の設定も、ビルドし直しも要りません。つなぐだけで、ロボットを動かす、センサーの値を読む、LLM のツールを足す、といったことができます。ROS 2 は使いません。

## 使い方

このページの「Use this template」から自分のリポジトリを作り、手元に置きます。Python 3.11 以上が要ります。

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

スマホで smabo-app を開き、PC を同じ Wi-Fi につないで実行します。つながると、smabo が「こんにちは」と話します（読み上げの設定がオフのときは話さず、`tts_off` と表示されます）。

```bash
.venv/bin/python my_program.py
```

`smabo-app.local` が見つからないときは、スマホの IP アドレスを渡します。

```bash
SMABO_SERVER=ws://<スマホの IP アドレス>:9090 .venv/bin/python my_program.py
```

## ファイル

| ファイル | 内容 |
|---|---|
| `my_program.py` | **ここから書き始める** |
| `smabo_program.py` | 接続・トピックの申し込み・つなぎ直し。ふつうは変えない |
| `go_forward.py` | 例: 位置を見ながら 30 cm 走る。**実行するとロボットが動きます** |
| `temperature_tool.py` | 例: LLM が使えるツールを足す |
| `photo_tool.py` | 例: ツールの結果に画像を付ける（手先のカメラなど、自分のカメラを持つとき） |
| `speech_to_text.py` | 例: スマホの録音を受け取り、文字にして返す |
| `tests/` | ロボットなしで動くテスト |

## 自分のプログラムにする

`my_program.py` の次の 4 つを書き換えます。

| 書くもの | 内容 |
|---|---|
| `name`・`version` | 名前（好きなもの）と版。smabo-web の「接続」に出る |
| `subscribe` | 受け取るトピック |
| `on_message` | 届いたときにすること |
| `run` | 自分から送ること。つなぎ直すたびに、もう一度呼ばれる |

トピックの一覧と形は、smabo-protocol の [TOPICS.md](https://github.com/smabo-smartphone-robot/smabo-protocol/blob/main/TOPICS.md) にあります。独自のトピックも送れます。
くわしい説明は、設計書の「[外部のプログラムの作り方](https://smabo-smartphone-robot.github.io/architecture/design/external-programs/)」にあります。

## 気をつけること

- 走らせるときは `/cmd_vel` を送り続け、終わるときは速度 0 を送ります。途切れると、ロボットが自分で止まります。
- 指令に優先順位はありません。人の操作やほかのプログラムと、同時に動かさないでください。
- サーバーに認証はありません。信頼できる人だけが使う Wi-Fi で使ってください。
- `/emergency_stop` が true の間は、サーバーが `/cmd_vel`・`/joint_trajectory`・`/joint_command` を配りません。自分のモーターを直接動かすプログラムは、`/emergency_stop` を受け取って止めてください。これはソフトウェアの停止で、安全装置ではありません。

## ロボットに部品を足す

| 足すもの | 送るトピック | すること |
|---|---|---|
| カメラ | `/cameras` | つないだときにカメラの名前と位置を送る。`/camera/snapshot` の `camera` が自分の名前のときだけ、`/camera/snapshot/result` で写真を返す |
| 温度などの値 | `/sensor_values` | `device` に自分の名前、`values` に名前・値・単位を入れる。値ごとに別のメッセージで送ってもよい |
| 電池 | `/battery_state` | `location` に電池の場所（例 `base`）を入れる。`phone` はスマホの電池に使われている |
| 部品の状態 | `/diagnostics` | 動かない部品を、レベル 1（警告）か 2（エラー）で送る。直ったらレベル 0 を送る |

## 実機なしで試す・テスト

[smabo-sim](https://github.com/smabo-smartphone-robot/smabo-sim) の README のとおりに、PC でサーバーとシミュレータを動かし、`SMABO_SERVER=ws://localhost:9090` でつなぎます。

テストは、サーバーもロボットもなしで動きます。

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```

## 実装例: smabo-ros

[smabo-ros](https://github.com/smabo-smartphone-robot/smabo-ros) は、同じしくみで作られた機能拡張の 1 つです。smabo-app のサーバーにつなぎ、smabo を ROS 2 で使えるようにします。大きな機能拡張を作るときの参考になります。

| smabo-ros がしていること | 使っているトピック | コード |
|---|---|---|
| 接続とつなぎ直し、ROS 2 との受け渡し | センサーの値、`/cmd_vel`、`/joint_trajectory` など | [`server_bridge_node.py`](https://github.com/smabo-smartphone-robot/smabo-ros/blob/main/smabo_ros_bridge/smabo_ros_bridge/server_bridge_node.py) |
| ナビゲーション（Nav2）とアームの動作計画（MoveIt 2）を、LLM のツールにする | `/tools/list`・`/tools/call`・`/tools/result`・`/tools/cancel` | [`llm_tools.py`](https://github.com/smabo-smartphone-robot/smabo-ros/blob/main/smabo_ros/smabo_ros/llm_tools.py) |

## 対応する版

smabo のプロトコル 8（0.11.0 より新しい smabo-app）。番号が違うと、つないだときに知らせます。

## ライセンス

[MIT](./LICENSE)
