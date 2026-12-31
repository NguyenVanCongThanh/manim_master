# Component catalog

Import from vizworkspace. The new examples compose native Manim objects and preserve their identity between operations.

| Module | Example | Meaning |
|---|---|---|
| components.math.grid | `g = IndexedGrid([[1,1],[3,4]], pitch=.9, size=36)` | Square slots, optional brackets. None reserves a blank location |
| components.math.grid | `g.cell(0,1)`, `g.row(0)`, `g.column(1)`, `g.slot(0,1)` | Live values and location anchors. Copy before transferring an operand that remains in use |
| components.math.tensor | `stack = TensorStack(np.arange(24).reshape(2,3,4), ["#70E2CF","#FFBC76"])` | Plane index follows axis 0. Draw back first for the featured view |
| components.math.tensor | `self.play(*stack.separate(2.3))` | Add 2.3 to the gap while holding the stack center fixed |
| qa.checkpoints | `checkpoint(self,"arrival",fixed={"title":title},matrix=g)` | Check projected bounds of independent groups with optional screen-fixed overlays |
| qa.motion | `sample_times({"transfer":[1,3]},4)` | Returns start, middle and end seconds. inspect builds the offline player automatically |
| design.theme | `label("Find 23",28,T.cyan,bold=True)` | Use a subject-specific palette and the verified font roles |
| design.layout | `SafeFrame(margin=.05).contains(obj)` | Static 2D frame bounds |

Study [arithmetic](../projects/attention-dot-product/scene.py), [slicing](../projects/tensor-slice/scene.py), [search](../projects/search-window/scene.py) and [tracking](../projects/render-journey/scene.py).

Legacy APIs remain for archived work. Lesson.page groups titles and caption panels. ArrayView, IndexPointer and RangeHighlight display inclusive arrays. MatrixView formats values with precision and row focus. TokenRow, FlowNode, FlowEdge, flow and CodePanel serve explicitly boxed layouts. Avoid selecting them by default for new mathematical explanations.
