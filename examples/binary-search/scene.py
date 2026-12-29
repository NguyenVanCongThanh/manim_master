from logic import trace
from manim import DOWN, UP, FadeIn, FadeOut, MathTex, VGroup

from vizworkspace.components.algorithms import ArrayView, IndexPointer, RangeHighlight
from vizworkspace.components.common import Caption, Lesson
from vizworkspace.design.theme import T, label


class Main(Lesson):
    def construct(self):
        self.header("Tìm kiếm nhị phân", "01    /    THUẬT TOÁN")
        values = [2, 5, 8, 12, 16, 23, 38, 56, 72]
        array = ArrayView(values).shift(DOWN * 0.25)
        self.play(FadeIn(array), run_time=0.8)
        note = Caption("Mảng đã tăng dần. Làm thế nào để tìm số 23 mà không dò từng ô?")
        self.play(FadeIn(note))
        self.wait(3.6)
        self.play(FadeOut(note), run_time=0.4)
        for target in (23, 21):
            states = list(trace(values, target))
            for step, (lo, mid, hi) in enumerate(states):
                value = values[mid]
                found = value == target
                color = T.green if found else T.amber
                groups = {}
                for i, key in [(lo, "L"), (mid, "M"), (hi, "R")]:
                    groups.setdefault(i, []).append(key)
                pointers = VGroup(
                    *(
                        IndexPointer(array, i, "·".join(keys), color if i == mid else T.cyan)
                        for i, keys in groups.items()
                    )
                )
                title = label(
                    f"Tìm {target}     •     L = {lo}     R = {hi}     M = ⌊({lo} + {hi}) / 2⌋ = {mid}",
                    25,
                    mono=True,
                ).shift(UP * 1.68)
                sign = "=" if found else ("<" if value < target else ">")
                compare = label(
                    f"a[{mid}] = {value}   {sign}   {target}", 27, color, bold=True
                ).shift(DOWN * 1.88)
                msg = (
                    f"Tìm thấy {target} tại chỉ số {mid}."
                    if found
                    else f"Từ L đến M đều quá nhỏ. Biên trái mới là {mid + 1}."
                    if value < target
                    else f"Từ M đến R đều quá lớn. Biên phải mới là {mid - 1}."
                )
                if not step and target == 21:
                    msg = "Thử lại với 21. Lần này, phần tử giữa nhỏ hơn mục tiêu."
                new = VGroup(
                    pointers,
                    title,
                    compare,
                    RangeHighlight(array, lo, hi),
                    RangeHighlight(array, mid, mid, color),
                )
                changes = [
                    cell.animate.set_opacity(1 if lo <= i <= hi else 0.23)
                    for i, cell in enumerate(array)
                ]
                next_note = Caption(msg)
                self.play(*changes, FadeIn(new), FadeIn(next_note), run_time=0.8)
                note = next_note
                self.checkpoint(
                    array=array, pointers=pointers, title=title, compare=compare, caption=note
                )
                self.wait(7 if target == 23 else 5)
                self.play(FadeOut(new), FadeOut(note), run_time=0.4)
        missing = Caption("Không còn vị trí nào cần xét. Số 21 không có trong mảng.")
        empty = label("L = 5   >   R = 4", 32, T.amber, bold=True).shift(UP * 1.3)
        self.play(
            FadeIn(empty),
            array.animate.set_opacity(0.25),
            FadeIn(missing),
        )
        self.wait(4)
        self.play(FadeOut(empty), FadeOut(missing), FadeOut(array))
        self.page(
            1,
            "Mỗi bước giữ lại nhiều nhất một nửa",
            VGroup(
                label("9   →   4   →   2   →   1   →   0", 34, T.cyan, mono=True),
                MathTex(r"T(n)=O(\log n)", font_size=55),
            ).arrange(DOWN, buff=0.6),
            "Với 9 phần tử, ta cần tối đa 4 lần so sánh ở giữa.",
            seconds=10,
        )
