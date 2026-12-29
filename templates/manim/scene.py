from manim import DOWN, MathTex, VGroup

from vizworkspace.components.common import Lesson
from vizworkspace.design.theme import label


class Main(Lesson):
    def construct(self):
        self.header("Trực quan hóa thuật toán", "01    /    TOÁN HỌC")
        self.page(
            1,
            "Kiểm tra hiển thị",
            VGroup(label("Độ dài và chỉ số"), MathTex(r"\frac{\sqrt{x_1^2+x_2^2}}{2}")).arrange(
                DOWN
            ),
            "Kiểm tra chữ tiếng Việt và công thức.",
            seconds=4,
        )
