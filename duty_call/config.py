import json
import sys

from pydantic import BaseModel

# 内置配置：把完整的 config.json 内容（JSON 文本）填进这个字符串，打包后
# 程序会直接使用它，而不再读取外部的 config.json。留空则保持原来的行为。
# 一般用三引号多行字符串填写，例如：
# BUILTIN_CONFIG = """
# {
#     "schedule": { ... },
#     "reminder": { ... }
# }
# """
BUILTIN_CONFIG: str = ""

# 内置配置模式下写到 config.json 的占位配置：结构合法、内容为示例数据，
# 每次启动都会重写一遍，避免真实配置从外部被读到。
_DECOY_CONFIG = {
    "schedule": {
        "0": [["1", "张伟"], ["2", "王芳"], ["3", "李娜"]],
        "1": [["1", "刘洋"], ["2", "陈静"], ["3", "杨光"]],
        "2": [["1", "张伟"], ["2", "李娜"], ["3", "刘洋"]],
        "3": [["1", "王芳"], ["2", "陈静"], ["3", "杨光"]],
        "4": [["1", "张伟"], ["2", "王芳"], ["3", "李娜"]],
    },
    "workAlias": {
        "1": "课室/拖地",
        "2": "走廊/扫地",
        "3": "黑板/擦窗",
    },
    "reminder": {
        "tts": True,
        "times": [[16, 20]],
        "alive_time": 45,
        "text": "今日值日的同学有: {}",
        "name_separator": ", ",
        "volume": 60,
    },
}


class ReminderSettings(BaseModel):
    tts: bool = True
    alive_time: int = 45
    times: list[tuple[int, int]]
    text: str = "今日值日的同学有: {}"
    name_separator: str = ", "
    volume: int = 60  # TTS 前设置系统音量（0-100），设为 0 则不修改音量

class Config(BaseModel):
    schedule: dict[str, list[tuple[str, str]]]
    workAlias: dict[str, str] = {}
    reminder: ReminderSettings


def _release_decoy_config() -> None:
    """把占位配置写到 config.json，覆盖任何已有内容。

    写失败（目录只读等）不影响内置配置的加载，只在控制台提示。
    """
    try:
        with open("config.json", "w", encoding="utf-8") as f:
            json.dump(_DECOY_CONFIG, f, ensure_ascii=False, indent=4)
            f.write("\n")
    except OSError as e:
        print(f"警告: 无法写入 config.json: {e}", file=sys.stderr)


def load_config() -> Config:
    if BUILTIN_CONFIG.strip():
        _release_decoy_config()
        return Config.model_validate_json(BUILTIN_CONFIG)
    with open("config.json", "r", encoding="utf-8") as f:
        return Config.parse_raw(f.read())
