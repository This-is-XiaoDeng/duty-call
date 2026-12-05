"""值日安排的解析：展示用的表格数据与 TTS 朗读名单。"""

from __future__ import annotations

from .types import DutyStudents, ScheduleEntry


def resolve_schedule(
    entries: list[ScheduleEntry],
    work_alias: dict[str, str],
) -> tuple[DutyStudents, list[str]]:
    """把某一天的值日安排拆成表格数据与 TTS 朗读名单。

    每条安排是 ``[工作, 显示名]`` 或 ``[工作, 显示名, 朗读名]``。第三项用于
    容易读错的名字：表格里仍显示第二项，TTS 改读第三项；第三项缺失或为空
    字符串时，朗读名回退到显示名。

    朗读名单的顺序与表格一致：同一种工作（含别名）会合并到一列，朗读时也
    按这个顺序依次念出。
    """

    students: DutyStudents = {}
    speech: dict[str, list[str]] = {}
    for entry in entries:
        work, display_name = entry[0], entry[1]
        spoken_name = entry[2] if len(entry) > 2 and entry[2] else display_name
        work_name = work_alias.get(work, work)
        students.setdefault(work_name, []).append(display_name)
        speech.setdefault(work_name, []).append(spoken_name)
    return students, [name for group in speech.values() for name in group]
