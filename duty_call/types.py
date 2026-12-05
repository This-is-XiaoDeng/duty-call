DutyStudents = dict[str, list[str]]

# 值日表里的一条安排：[工作, 显示名] 或 [工作, 显示名, TTS 朗读名]。
# 第三项可选，用于容易读错的名字：表格仍显示第二项，语音改读第三项。
ScheduleEntry = tuple[str, str] | tuple[str, str, str]
