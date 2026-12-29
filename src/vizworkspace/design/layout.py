from dataclasses import dataclass

from manim import config


@dataclass(frozen=True)
class SafeFrame:
    margin: float = 0.05

    def contains(self, obj):
        return abs(obj.get_x()) + obj.width / 2 <= config.frame_width * (0.5 - self.margin) and abs(
            obj.get_y()
        ) + obj.height / 2 <= config.frame_height * (0.5 - self.margin)
