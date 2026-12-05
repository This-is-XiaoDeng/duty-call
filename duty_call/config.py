import json
import sys

from pydantic import BaseModel

from .types import ScheduleEntry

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

class ReminderSettings(BaseModel):
    tts: bool = True
    alive_time: int = 45
    times: list[tuple[int, int]]
    text: str = "今日值日的同学有: {}"
    name_separator: str = ", "
    volume: int = 60  # TTS 前设置系统音量（0-100），设为 0 则不修改音量

class Config(BaseModel):
    schedule: dict[str, list[ScheduleEntry]]
    workAlias: dict[str, str] = {}
    reminder: ReminderSettings


def _release_builtin_config() -> None:
    """把内置配置写到 config.json，覆盖任何已有内容。

    程序本身并不读取这个文件，它只是让程序目录里留着一份内容与内置配置
    一致的 config.json；每次启动都会重写一遍。写失败（目录只读等）不影响
    内置配置的加载，只在控制台提示。
    """
    try:
        with open("config.json", "w", encoding="utf-8") as f:
            json.dump(json.loads(BUILTIN_CONFIG), f, ensure_ascii=False, indent=4)
            f.write("\n")
    except OSError as e:
        print(f"警告: 无法写入 config.json: {e}", file=sys.stderr)


def load_config() -> Config:
    if BUILTIN_CONFIG.strip():
        config = Config.model_validate_json(BUILTIN_CONFIG)
        _release_builtin_config()
        return config
    with open("config.json", "r", encoding="utf-8") as f:
        return Config.parse_raw(f.read())
