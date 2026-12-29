from manim import RIGHT, Square, tempconfig

from vizworkspace.components.algorithms import ArrayView, IndexPointer, RangeHighlight
from vizworkspace.components.common import Caption, TitleBlock
from vizworkspace.components.diagrams import CodePanel, FlowNode, flow
from vizworkspace.components.math import MatrixView
from vizworkspace.components.ml import TokenRow
from vizworkspace.design.layout import SafeFrame
from vizworkspace.qa.layout import audit


def test_geometry():
    assert len(audit({"a": Square(), "b": Square()})) == 1
    assert audit({"offscreen": Square().shift(8 * RIGHT)})
    assert not audit({"left": Square(), "right": Square().shift(3 * RIGHT)})


def test_components(tmp_path):
    with tempconfig({"media_dir": str(tmp_path)}):
        array = ArrayView([1, 2, 3, 4])
        pointer = IndexPointer(array, 0, "M")
        pointer.move_to_index(3)
        assert pointer.get_x() == array[0].get_x()
        for obj in [
            array,
            RangeHighlight(array, 1, 3),
            TitleBlock("Tìm kiếm"),
            Caption("Tiếng Việt " * 20),
            TokenRow(["Mèo", "đuổi"]),
            MatrixView("X", [[1, 2], [3, 4]]),
            CodePanel(["print(42)"]),
            flow(FlowNode("A"), FlowNode("B")),
        ]:
            assert SafeFrame().contains(obj)
