# smabo-extension-template

*English / [日本語](./README.md)*

A template for your own program (an extension) that connects to smabo, the smartphone robot. It is written in Python.

Nothing has to be set up or rebuilt in smabo-app. Just connect, and your program can move the robot, read its sensors, or add tools for the LLM. ROS 2 is not needed.

## Getting started

Make your own repository with "Use this template" on this page, and clone it. You need Python 3.11 or later.

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Open smabo-app on the phone, put the PC on the same Wi-Fi, and run this. smabo says "こんにちは" (hello) once it is connected. If speech is turned off in the settings, it stays silent and `tts_off` is printed.

```bash
.venv/bin/python my_program.py
```

If `smabo-app.local` is not found, give the phone's IP address.

```bash
SMABO_SERVER=ws://<phone's IP address>:9090 .venv/bin/python my_program.py
```

## Files

| File | What it is |
|---|---|
| `my_program.py` | **Start here** |
| `smabo_program.py` | Connecting, subscribing and reconnecting. You usually leave it as it is |
| `go_forward.py` | Example: drive 30 cm while watching the position. **Running it moves the robot** |
| `temperature_tool.py` | Example: add a tool the LLM can use |
| `photo_tool.py` | Example: send a picture with a tool's result (when the program has a camera of its own, such as one on the arm's hand) |
| `speech_to_text.py` | Example: take the phone's recording and answer with its text |
| `tests/` | Tests that need no robot |

## Make it yours

Change these four in `my_program.py`.

| What | Meaning |
|---|---|
| `name`, `version` | The name (any you like) and the version. smabo-web shows them in its connection panel |
| `subscribe` | Topics to receive |
| `on_message` | What to do when one arrives |
| `run` | What to send on your own. It is called again after each reconnect |

The topics and their formats are in smabo-protocol's [TOPICS.md](https://github.com/smabo-smartphone-robot/smabo-protocol/blob/main/TOPICS.md). You can send topics of your own, too.
The design document explains more: [外部のプログラムの作り方](https://smabo-smartphone-robot.github.io/architecture/design/external-programs/) (Japanese).

## Keep in mind

- Keep sending `/cmd_vel` while driving, and send speed 0 at the end. The robot stops by itself when the commands stop coming.
- No command has priority over another. Do not drive the robot at the same time as a person or another program.
- The server has no authentication. Use it on a Wi-Fi network that only people you trust can join.
- While `/emergency_stop` is true, the server hands on no `/cmd_vel`, `/joint_trajectory` or `/joint_command`. A program that drives its own motors directly should read `/emergency_stop` and stop. This is a stop in software, not a safety device.

## Adding parts to the robot

| What you add | Topic to send | What to do |
|---|---|---|
| A camera | `/cameras` | On connecting, send the camera's name and position. Answer with a photo on `/camera/snapshot/result` only when the `camera` of `/camera/snapshot` is your name |
| Values such as a temperature | `/sensor_values` | Put your name in `device` and the names, values and units in `values`. Each value may go in a message of its own |
| A battery | `/battery_state` | Put where the battery is (e.g. `base`) in `location`. `phone` is taken by the phone's battery |
| The state of parts | `/diagnostics` | Send a part that does not work at level 1 (warning) or 2 (error). Send level 0 once it is fixed |

## Without a robot, and tests

Run the server and the simulator on a PC as [smabo-sim](https://github.com/smabo-smartphone-robot/smabo-sim)'s README describes, and connect with `SMABO_SERVER=ws://localhost:9090`.

The tests need neither a server nor a robot.

```bash
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest
```

## A real one: smabo-ros

[smabo-ros](https://github.com/smabo-smartphone-robot/smabo-ros/blob/main/README_en.md) is an extension built the same way. It connects to smabo-app's server and brings smabo into ROS 2. Look at it when you build a larger extension.

| What smabo-ros does | Topics it uses | Code |
|---|---|---|
| Connects, reconnects, and passes data to and from ROS 2 | sensor values, `/cmd_vel`, `/joint_trajectory` and others | [`server_bridge_node.py`](https://github.com/smabo-smartphone-robot/smabo-ros/blob/main/smabo_ros_bridge/smabo_ros_bridge/server_bridge_node.py) |
| Turns navigation (Nav2) and arm motion planning (MoveIt 2) into tools for the LLM | `/tools/list`, `/tools/call`, `/tools/result`, `/tools/cancel` | [`llm_tools.py`](https://github.com/smabo-smartphone-robot/smabo-ros/blob/main/smabo_ros/smabo_ros/llm_tools.py) |

## Version

smabo's protocol 8 (smabo-app newer than 0.11.0). The program tells you when the numbers differ.

## License

[MIT](./LICENSE)
