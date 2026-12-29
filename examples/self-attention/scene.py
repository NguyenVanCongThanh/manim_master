from logic import WK, WQ, WV, X, attention
from manim import DOWN, RIGHT, MathTex, VGroup

from vizworkspace.components.common import Lesson
from vizworkspace.components.diagrams import FlowNode, flow
from vizworkspace.components.math import MatrixView
from vizworkspace.components.ml import TokenRow
from vizworkspace.design.theme import T, label


def matrix(title, data, color=T.cyan, precision=0, focus=None):
    return MatrixView(title, data, color, focus=focus, precision=precision)


def equation(a, op, b, c):
    return VGroup(a, label(op, 32, T.muted), b, label("=", 32, T.muted), c).arrange(
        RIGHT, buff=0.25
    )


class Main(Lesson):
    def construct(self):
        self.header("Self-Attention   /   Từ token đến ngữ cảnh", "02    /    TRANSFORMER")
        words = ["Mèo", "đuổi", "chuột"]
        q, k, v, dot, scaled, a, out = attention()
        tokens = TokenRow(words, ["[1, 0]", "[0, 1]", "[1, 1]"], focus=1)
        self.page(
            1,
            "Mỗi từ được biểu diễn bằng hai con số",
            tokens,
            "Ta sẽ tính xem từ “đuổi” lấy thông tin từ ba từ như thế nào.",
            focus=[tokens[1]],
        )
        row = flow(
            FlowNode("Query", "Q  /  truy vấn"),
            FlowNode("Key", "K  /  khóa", T.purple),
            FlowNode("Value", "V  /  giá trị", T.green),
        )
        self.page(
            2,
            "Ba vai trò của cùng một đầu vào",
            VGroup(*row[0]).arrange(RIGHT, buff=0.6),
            "Q so với K để tính trọng số. V mang thông tin cần tổng hợp.",
            focus=list(row[0]),
        )
        for i, (key, name, w, result, color) in enumerate(
            [
                ("Q", "truy vấn", WQ, q, T.cyan),
                ("K", "khóa", WK, k, T.purple),
                ("V", "giá trị", WV, v, T.green),
            ]
        ):
            diagram = equation(
                matrix("X  ·  3×2", X, focus=1),
                "×",
                matrix("W" + key + "  ·  2×2", w, color),
                matrix(key + "  ·  3×2", result, color, focus=1),
            )
            self.page(
                i + 3,
                f"Chiếu X thành {name} {key}",
                diagram,
                "Mỗi hàng là một token. Các ma trận W ở đây là số minh họa.",
                focus=[diagram[0].rows[1], diagram[2], diagram[4].rows[1]],
            )
        diagram = equation(
            matrix("Q", q, focus=1),
            "×",
            matrix("Kᵀ", k.T, T.purple),
            matrix("QKᵀ", dot, T.amber, focus=1),
        )
        self.page(
            6,
            "Tính điểm cho từng cặp token",
            diagram,
            "Hàng thứ hai chứa điểm của “đuổi” với Mèo, đuổi và chuột.",
            focus=[diagram[0].rows[1], diagram[2], diagram[4].rows[1]],
        )
        calc = VGroup(
            label("đuổi  ×  chuột", 26, T.amber),
            MathTex(r"[0, 1]\cdot [1,2] = 0\times 1+1\times 2=2", font_size=48),
        ).arrange(DOWN, buff=0.45)
        self.page(
            7,
            "Đọc một ô trong bảng điểm",
            calc,
            "Lấy truy vấn của “đuổi” nhân vô hướng với khóa của “chuột”.",
            focus=[calc[1]],
        )
        diagram = VGroup(
            matrix("Điểm", dot, T.amber, focus=1),
            MathTex(r"\div\sqrt{2}\quad\to"),
            matrix("Điểm đã chia", scaled, T.purple, 2, 1),
        ).arrange(RIGHT, buff=0.5)
        self.page(
            8,
            "Điều chỉnh theo số chiều của khóa",
            diagram,
            "Mỗi khóa có 2 chiều. Chia cho √2 giúp hạn chế điểm quá lớn trước softmax.",
            focus=[diagram[0].rows[1], diagram[2].rows[1]],
        )
        calc = VGroup(
            MathTex(r"a_j=\frac{e^{s_j}}{\sum_i e^{s_i}}", font_size=46),
            label("0,71     0,71     1,41    →    0,25     0,25     0,50", 26, T.amber, mono=True),
        ).arrange(DOWN, buff=0.4)
        self.page(
            9,
            "Softmax biến một hàng điểm thành trọng số",
            calc,
            "Lũy thừa cơ số e rồi chia cho tổng. Các số hiển thị đã làm tròn.",
            focus=[calc[0], calc[1]],
        )
        diagram = VGroup(
            matrix("Điểm đã chia", scaled, T.purple, 2, 1),
            label("softmax  →", 24),
            matrix("A", a, T.amber, 2, 1),
        ).arrange(RIGHT, buff=0.4)
        self.page(
            10,
            "Mỗi hàng có tổng trọng số bằng 1",
            diagram,
            "Trong hàng “đuổi”, token “chuột” nhận khoảng một nửa trọng số.",
            focus=[diagram[0].rows[1], diagram[2].rows[1]],
        )
        tokens = TokenRow(
            words,
            [
                f"{weight:.2f} × [{int(x)}, {int(y)}]"
                for weight, (x, y) in zip(a[1], v, strict=True)
            ],
        )
        self.page(
            11,
            "Nhân từng vector V với trọng số tương ứng",
            tokens,
            "Ba vector giá trị đóng góp với ba hệ số trên cùng một hàng của A.",
            focus=list(tokens),
        )
        calc = VGroup(
            MathTex(r"z_2=a_{21}v_1+a_{22}v_2+a_{23}v_3"),
            label(
                f"đuổi   [0, 1]   →   [{out[1, 0]:.2f}, {out[1, 1]:.2f}]", 32, T.green, mono=True
            ),
        ).arrange(DOWN, buff=0.6)
        self.page(
            12,
            "Cộng các vector đã nhân trọng số",
            calc,
            "Biểu diễn mới của “đuổi” kết hợp thông tin từ cả ba token.",
            focus=[calc[0], calc[1]],
        )
        diagram = equation(
            matrix("A  ·  3×3", a, T.amber, 2, 1),
            "×",
            matrix("V  ·  3×2", v, T.green),
            matrix("Z  ·  3×2", out, T.cyan, 2, 1),
        )
        self.page(
            13,
            "Tính đồng thời cho mọi token",
            diagram,
            "Z có 3 hàng và 2 cột. Mỗi hàng là một vector đã có ngữ cảnh.",
            focus=[diagram[0].rows[1], diagram[2], diagram[4].rows[1]],
        )
        formula = MathTex(
            r"\mathrm{Attention}(Q,K,V)=\mathrm{softmax}\left(\frac{QK^\top}{\sqrt{d_k}}\right)V",
            font_size=46,
        )
        self.page(
            14,
            "Một đầu attention, không dùng mặt nạ",
            formula,
            "Multi-head lặp lại với các phép chiếu riêng, ghép kết quả rồi chiếu đầu ra.",
        )
