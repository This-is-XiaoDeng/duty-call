"""值日表 HTML 生成与自适应缩放。"""

from __future__ import annotations

from html import escape

from PySide6.QtGui import QTextDocument

from .types import DutyStudents

MAX_FONT_SIZE = 320
MIN_FONT_SIZE = 6

_TABLE_STYLE = (
    "text-align: center; background:#fff; "
    "border-collapse:separate; border-spacing:0; border-radius:18px; "
    "overflow:hidden; box-shadow:0 2px 8px rgba(0,0,0,0.03);"
)


def _render_table(
    duty_students: DutyStudents,
    font_size: int,
    padding_vertical: int,
    padding_horizontal: int,
    *,
    stretch: bool = True,
) -> str:
    """生成表格 HTML。

    Qt 的富文本引擎不支持 CSS ``width:100%``，只认 ``<table width="100%">``
    属性；不带上该属性时表格永远按内容宽度渲染，右侧会留下大片空白。
    ``stretch=False`` 用于量出表格不被拉伸时的自然宽度。
    """

    cell_style = (
        f"padding:{padding_vertical}px {padding_horizontal}px; "
        "text-align:center; border-bottom:1px solid #eef2f6"
    )
    rows = []
    for work, students in duty_students.items():
        cells = [f'<td style="{cell_style}">{escape(work)}</td>']
        cells.extend(
            f'<td style="{cell_style}">{escape(student)}</td>' for student in students
        )
        rows.append("<tr>" + "".join(cells) + "</tr>")
    width_attr = ' width="100%"' if stretch else ""
    return (
        f'<table{width_attr} style="{_TABLE_STYLE} font-size:{font_size}px">'
        + "".join(rows)
        + "</table>"
    )


def _measure(html: str, max_width: int | None = None) -> QTextDocument:
    document = QTextDocument()
    document.setDocumentMargin(0)
    document.setHtml(html)
    if max_width is not None:
        document.setTextWidth(max_width)
    return document


def build_students_table(
    duty_students: DutyStudents,
    max_width: int,
    max_height: int,
) -> str:
    """生成能填满给定区域的表格 HTML。

    在 ``[MIN_FONT_SIZE, MAX_FONT_SIZE]`` 之间二分出能同时满足两个约束的
    最大字号：表格自然宽度不超过 ``max_width``，且按 ``max_width`` 排布后的
    高度不超过 ``max_height``。内边距随字号等比例收缩。

    字号只由可用区域决定，因此行数少时字会相应变大，长表格也会尽量铺满
    屏幕而不是缩成一团；若最小字号仍放不下，则返回最小字号的结果。
    """

    max_width = max(1, max_width)
    max_height = max(1, max_height)

    def sizes(font_size: int) -> tuple[int, int]:
        return (
            max(4, round(font_size * 0.25)),
            max(6, round(font_size * 0.6)),
        )

    def fits(font_size: int) -> bool:
        padding_vertical, padding_horizontal = sizes(font_size)
        natural = _measure(
            _render_table(
                duty_students,
                font_size,
                padding_vertical,
                padding_horizontal,
                stretch=False,
            )
        )
        if natural.idealWidth() > max_width:
            return False
        stretched = _measure(
            _render_table(
                duty_students,
                font_size,
                padding_vertical,
                padding_horizontal,
            ),
            max_width,
        )
        return stretched.size().height() <= max_height

    low, high = MIN_FONT_SIZE, MAX_FONT_SIZE
    best = None
    while low <= high:
        middle = (low + high) // 2
        if fits(middle):
            best = middle
            low = middle + 1
        else:
            high = middle - 1

    if best is None:
        best = MIN_FONT_SIZE
    else:
        # 内边距取整会让“是否放得下”在个别字号上不严格单调，向上补查一下。
        while best < MAX_FONT_SIZE and fits(best + 1):
            best += 1

    padding_vertical, padding_horizontal = sizes(best)
    return _render_table(
        duty_students, best, padding_vertical, padding_horizontal
    )
