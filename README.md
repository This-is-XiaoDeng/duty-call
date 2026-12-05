# 📅 DutyCall

这是一个把值日表展示并大声念出来的程序，主要为希沃一体机设计，部分功能仅支持 Windows 系统。

## 配置

```json
{
    "schedule": {           // 值日表
        "0": [              // 星期
            ["1", "XXX"],   // 值日的学生，第一位为工作（名字或别名），第二位为名字
            ["2", "YYY", "歪歪歪"], // 可选的第三位是 TTS 朗读名：表格仍显示第二位，语音改读第三位
        ]
    },
    "workAlias": {          // 工作的别名
        "1": "课室/拖地",
    },
    "reminder": {               // 提醒设置
        "tts": true,            // 是否启用 TTS 语音提醒
        "times": [              // 提醒的时间
            [16, 20]            // 第一位为小时，第二位为分钟
        ],
        "alive_time": 45,       // 提醒持续时间（秒），超过该时间后提醒窗口会关闭，但是 TTS 会持续播放。
        "text": "今日值日的同学有: {}",  // TTS 播报文本模板，{} 会被替换为学生名单
        "name_separator": ", ", // TTS 播报时学生姓名之间的分隔符
        "volume": 60            // TTS 前设置系统音量（0-100）并解除静音，设为 0 则不修改音量
    }
}
```

值日表会根据窗口可用空间自动调整字号和内边距，尽量铺满整个屏幕；行数较多或列数较多时也不会超出屏幕。

值日表的每一条可以是 `[工作, 名字]`，也可以带可选的第三项 `[工作, 名字, 朗读名]`。第三项只影响 TTS 播报：屏幕上的表格仍然显示第二项，语音则读第三项，用来处理容易被读错的名字。第三项为空字符串时按第二位朗读。

### 内置配置

除了在程序目录放一份 `config.json`，也可以把配置直接编进程序：

1. 打开 `duty_call/config.py`，找到字符串常量 `BUILTIN_CONFIG`；
2. 把上面那种完整配置（JSON 文本）填进这个字符串，可以用三引号多行字符串书写；
3. 重新打包程序（例如运行 `build.bat`）。

`BUILTIN_CONFIG` 不为空时，程序启动后会直接使用内置的配置，不再读取程序目录下的 `config.json`；把它改回空字符串（`BUILTIN_CONFIG = ""`）即可恢复从 `config.json` 读取配置的行为。

## 许可

```
DutyCall - A program to read duty schedule aloud.
Copyright (C) 2026  SunaōkamiNya

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.
```