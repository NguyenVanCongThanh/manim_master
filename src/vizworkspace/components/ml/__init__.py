from manim import RIGHT, VGroup

from vizworkspace.components.diagrams import FlowNode
from vizworkspace.design.theme import T


class TokenRow(VGroup):
    def __init__(self, tokens, details=None, focus=None):
        super().__init__(
            *(
                FlowNode(t, details[i] if details else "", T.amber if i == focus else T.cyan)
                for i, t in enumerate(tokens)
            )
        )
        self.arrange(RIGHT, buff=0.34)
