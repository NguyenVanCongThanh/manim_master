"""Side-by-side Merge Sort visualization with synchronized Python code execution.

Demonstrates top-down divide-and-conquer recursion, auxiliary L/R merge tracks,
two-pointer comparisons, and stability via duplicate keys (27a and 27b).
"""

from __future__ import annotations

from logic import CODE_LINES, DEMO_VALUES, Event, TaggedValue, trace_merge_sort
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    Line,
    Rectangle,
    RoundedRectangle,
    Scene,
    Triangle,
    VGroup,
    Write,
)

from vizworkspace.design.theme import T, apply_theme, label
from vizworkspace.media.sfx import ambient_bed, cue
from vizworkspace.qa.checkpoints import checkpoint

# Layout constants (16:9 frame: x in [-7.11, 7.11], y in [-4.0, 4.0]; 5% safe: x in [-6.4, 6.4])
LEFT_CX = -3.14
ARRAY_Y = 1.65
PITCH = 0.92
TILE_SIZE = 0.80

CODE_LEFT_X = 0.42
CODE_RIGHT_X = 6.36
CODE_CX = (CODE_LEFT_X + CODE_RIGHT_X) / 2
CODE_TOP_Y = 1.98
CODE_STEP_Y = 0.232

MERGE_Y = -0.28
MERGE_TILE = 0.72
MERGE_PITCH = 0.82


def make_value_glyph(item: TaggedValue, font_size: int = 24, color: str = T.white) -> VGroup:
    """Render integer value, adding a crisp small tag for duplicate keys (27a / 27b)."""
    if item.uid in ("27a", "27b"):
        base = label(str(item.value), font_size, color, bold=True)
        tag_color = T.cyan if item.uid == "27a" else T.amber
        tag = label(item.uid[-1], max(11, int(font_size * 0.56)), tag_color, bold=True)
        tag.next_to(base, RIGHT, buff=0.025).align_to(base, DOWN).shift(DOWN * 0.03)
        grp = VGroup(base, tag)
        return grp
    return VGroup(label(item.label, font_size, color, bold=True))


def make_tile(
    item: TaggedValue,
    size: float = TILE_SIZE,
    stroke: str = T.border_strong,
    fill: str = "#101724",
    font_size: int = 24,
) -> VGroup:
    """Single crisp square array tile bound to a TaggedValue."""
    box = RoundedRectangle(
        corner_radius=0.08,
        width=size,
        height=size,
        fill_color=fill,
        fill_opacity=1.0,
        stroke_color=stroke,
        stroke_width=1.8,
    )
    txt = make_value_glyph(item, font_size=font_size, color=T.white)
    txt.move_to(box.get_center())
    return VGroup(box, txt)


def make_pointer(name: str, color: str, pointing_down: bool = True) -> VGroup:
    """Clean triangular pointer marker labeled with i, j, or k."""
    tri = Triangle(fill_opacity=1.0, fill_color=color, stroke_width=0).scale(0.10)
    if pointing_down:
        tri.rotate(PI)
        lbl = label(name, 16, color, bold=True, mono=True)
        return VGroup(lbl, tri).arrange(DOWN, buff=0.05)
    lbl = label(name, 16, color, bold=True, mono=True)
    return VGroup(tri, lbl).arrange(DOWN, buff=0.05)


class Main(Scene):
    def construct(self):
        apply_theme(self, T)
        events, final_sorted = trace_merge_sort(DEMO_VALUES)

        # ---- Header ----
        title = label("Merge Sort — Divide & Conquer", 28, T.white, bold=True)
        title.move_to([-6.36, 3.24, 0], aligned_edge=LEFT)
        stats_lbl = self._make_stats(0, 0)
        header_line = Line(
            [-6.36, 2.86, 0], [6.36, 2.86, 0], color=T.border_subtle, stroke_width=1.3
        )
        col_divider = Line(
            [0.14, -3.08, 0], [0.14, 2.72, 0], color=T.border_subtle, stroke_width=1.2
        )
        footer = label(
            "Ref: CLRS Ch. 2  ·  Sedgewick & Wayne Algorithms (4th ed.)  ·  VisuAlgo",
            14,
            T.muted,
        ).move_to([0.0, -3.44, 0])

        # ---- Code Panel (Right) ----
        code_panel_bg = RoundedRectangle(
            corner_radius=0.10,
            width=CODE_RIGHT_X - CODE_LEFT_X,
            height=4.72,
            fill_color="#0A0F1A",
            fill_opacity=0.96,
            stroke_color=T.border_default,
            stroke_width=1.3,
        ).move_to([CODE_CX, 0.30, 0])
        code_header = label("python  ·  top-down merge sort", 14, T.muted)
        code_header.move_to([CODE_LEFT_X + 0.22, 2.40, 0], aligned_edge=LEFT)

        code_mobs = VGroup()
        for idx, line_text in enumerate(CODE_LINES):
            y = CODE_TOP_Y - idx * CODE_STEP_Y
            if line_text.strip() == "":
                mob = Dot(radius=0, fill_opacity=0, stroke_opacity=0)
            else:
                color = self._code_color(line_text)
                mob = label(line_text, 14, color, mono=True, limit=5.55)
            mob.move_to([CODE_LEFT_X + 0.22, y, 0], aligned_edge=LEFT)
            code_mobs.add(mob)

        code_hl = Rectangle(
            width=(CODE_RIGHT_X - CODE_LEFT_X) - 0.16,
            height=0.22,
            fill_color=T.yellow,
            fill_opacity=0.17,
            stroke_color=T.yellow,
            stroke_width=1.0,
        ).move_to([CODE_CX, CODE_TOP_Y, 0])
        code_hl.set_opacity(0)

        # ---- Live Variables Strip (below Code Panel) ----
        vars_bg = RoundedRectangle(
            corner_radius=0.08,
            width=CODE_RIGHT_X - CODE_LEFT_X,
            height=0.78,
            fill_color="#0A0F1A",
            fill_opacity=0.96,
            stroke_color=T.border_subtle,
            stroke_width=1.2,
        ).move_to([CODE_CX, -2.62, 0])
        vars_text = self._make_vars(None)

        # ---- Main Array a[0..5] (Left top) ----
        arr_lbl = label("a", 19, T.cyan, bold=True, mono=True)
        arr_lbl.move_to([self._slot_x(0) - 0.64, ARRAY_Y, 0])

        tiles: list[VGroup] = []
        indices = VGroup()
        for idx, item in enumerate(DEMO_VALUES):
            t = make_tile(item, size=TILE_SIZE, stroke=T.border_strong)
            t.move_to([self._slot_x(idx), ARRAY_Y, 0])
            tiles.append(t)
            ind = label(str(idx), 15, T.muted, mono=True)
            ind.move_to([self._slot_x(idx), ARRAY_Y - 0.62, 0])
            indices.add(ind)
        tile_group = VGroup(*tiles)

        # Range bracket under array
        range_bracket = self._make_bracket(0, 5, T.cyan)
        ptr_k = make_pointer("k", T.green, pointing_down=True)
        ptr_k.move_to([self._slot_x(0), ARRAY_Y + 0.72, 0]).set_opacity(0)

        # ---- Caption Strip (Left bottom) ----
        caption_bg = RoundedRectangle(
            corner_radius=0.08,
            width=6.12,
            height=0.78,
            fill_color="#0A0F1A",
            fill_opacity=0.92,
            stroke_color=T.border_subtle,
            stroke_width=1.1,
        ).move_to([LEFT_CX, -2.62, 0])
        caption = label("Unsorted input — notice 27a before 27b", 18, T.white, limit=5.82)
        caption.move_to(caption_bg.get_center())

        # ---- Recursion Tree (Middle Left) ----
        tree_nodes, tree_edges, tree_group = self._build_tree()

        # Intro animation + warm audible ambient bed across the timeline
        ambient_bed(self, 45.3, gain=-18.0)
        self.add(title, stats_lbl, header_line, col_divider, footer)
        self.play(
            FadeIn(code_panel_bg),
            FadeIn(code_header),
            FadeIn(vars_bg),
            FadeIn(vars_text),
            FadeIn(arr_lbl),
            FadeIn(tile_group, shift=UP * 0.15),
            FadeIn(indices),
            FadeIn(caption_bg),
            FadeIn(caption),
            run_time=1.0,
        )
        self.add(code_hl)
        self.play(FadeIn(code_mobs), run_time=0.4)
        checkpoint(
            self,
            "intro",
            fixed={"title": title, "stats": stats_lbl, "footer": footer},
            array=tile_group,
            code=code_panel_bg,
            caption=caption_bg,
        )
        self.play(
            Create(range_bracket),
            FadeIn(tree_group),
            run_time=0.9,
        )
        self.wait(0.8)

        # Track state across events
        merge_layer: VGroup | None = None
        left_tiles: list[VGroup] = []
        right_tiles: list[VGroup] = []
        ptr_i: VGroup | None = None
        ptr_j: VGroup | None = None
        cmp_lbl: VGroup | None = None
        tree_visible = True
        completed_merges = 0
        sorted_nodes: set[tuple[int, int]] = set()
        first_merge_done = False

        # Pace factor: show first split & merge clearly, slightly faster on right half,
        # slow and deliberate on the hero final merge [0..5]
        def speed(ev: Event) -> float:
            if ev.lo == 0 and ev.hi == 5 and ev.kind in (
                "merge_start", "compare", "take", "tail", "merge_done"
            ):
                return 1.0
            if not first_merge_done:
                return 1.0
            return 0.68

        for ev in events:
            sp = speed(ev)
            is_hero_tie = (
                ev.kind == "compare"
                and ev.lo == 0
                and ev.hi == 5
                and ev.note.startswith("27a == 27b")
            )

            # Update stats, code line highlight, variables strip, caption cleanly (no glyph morph)
            new_stats = self._make_stats(ev.comparisons, ev.writes)
            new_vars = self._make_vars(ev)
            new_caption = label(ev.note, 17, T.yellow if is_hero_tie else T.white, limit=5.80)
            new_caption.move_to(caption_bg.get_center())
            self.remove(stats_lbl, vars_text, caption)
            stats_lbl, vars_text, caption = new_stats, new_vars, new_caption
            self.add(stats_lbl, vars_text, caption)
            hl_y = CODE_TOP_Y - ev.line * CODE_STEP_Y

            if ev.kind == "call":
                cue(self, "tick", gain=-9.0)
                new_bracket = self._make_bracket(ev.lo, ev.hi, T.cyan)
                anims = [
                    code_hl.animate.move_to([CODE_CX, hl_y, 0]).set_opacity(1.0),
                    range_bracket.animate.become(new_bracket),
                ]
                node = tree_nodes.get((ev.lo, ev.hi))
                if node is not None:
                    anims.append(
                        node[0].animate.set_stroke(T.yellow, width=2.4).set_fill("#1B2436")
                    )
                self.play(*anims, run_time=0.45 * sp)

            elif ev.kind == "split":
                cue(self, "tick", gain=-10.0)
                anims = [
                    code_hl.animate.move_to([CODE_CX, hl_y, 0]).set_opacity(1.0),
                ]
                node = tree_nodes.get((ev.lo, ev.hi))
                if node is not None:
                    anims.append(node[0].animate.set_stroke(T.cyan, width=2.0))
                self.play(*anims, run_time=0.52 * sp)

            elif ev.kind == "base":
                node = tree_nodes.get((ev.lo, ev.hi))
                anims = [
                    code_hl.animate.move_to([CODE_CX, hl_y, 0]).set_opacity(1.0),
                ]
                if node is not None:
                    anims.append(
                        node[0].animate.set_stroke(T.green, width=2.0).set_fill("#12231A")
                    )
                    sorted_nodes.add((ev.lo, ev.hi))
                self.play(*anims, run_time=0.48 * sp)

            elif ev.kind == "merge_start":
                cue(self, "whoosh", gain=-9.0, duration=0.55)
                # Hide recursion tree and build auxiliary L/R tracks
                anims = [
                    code_hl.animate.move_to([CODE_CX, hl_y, 0]).set_opacity(1.0),
                    range_bracket.animate.become(self._make_bracket(ev.lo, ev.hi, T.amber)),
                ]
                if tree_visible:
                    anims.append(FadeOut(tree_group))
                    tree_visible = False
                self.play(*anims, run_time=0.45 * sp)

                # Build L and R tracks cleanly separated
                left_tiles, right_tiles, merge_layer, ptr_i, ptr_j, cmp_lbl = (
                    self._build_merge_workspace(ev.left, ev.right)
                )
                l_copies = [tiles[ev.lo + idx].copy() for idx in range(len(ev.left))]
                r_copies = [tiles[ev.mid + 1 + idx].copy() for idx in range(len(ev.right))]
                # Add labels & pointers first, then fly copies down to track slots
                labels_only = VGroup(merge_layer[0], merge_layer[1])
                self.play(
                    FadeIn(labels_only),
                    *(
                        c.animate.move_to(dst.get_center()).scale(MERGE_TILE / TILE_SIZE)
                        for c, dst in zip(l_copies, left_tiles, strict=True)
                    ),
                    *(
                        c.animate.move_to(dst.get_center()).scale(MERGE_TILE / TILE_SIZE)
                        for c, dst in zip(r_copies, right_tiles, strict=True)
                    ),
                    run_time=0.72 * sp,
                )
                # Swap flown copies for styled L (cyan) and R (amber) tiles
                self.remove(*l_copies, *r_copies)
                self.add(*left_tiles, *right_tiles)
                ptr_k.move_to([self._slot_x(ev.lo), ARRAY_Y + 0.72, 0])
                self.play(
                    FadeIn(ptr_i),
                    FadeIn(ptr_j),
                    ptr_k.animate.set_opacity(1.0),
                    run_time=0.35 * sp,
                )
                if ev.lo == 0 and ev.hi == 5:
                    checkpoint(
                        self,
                        "hero_merge_start",
                        fixed={"title": title, "stats": stats_lbl, "footer": footer},
                        array=tile_group,
                        merge_tracks=VGroup(*left_tiles, *right_tiles),
                        code=code_panel_bg,
                        caption=caption_bg,
                    )

            elif ev.kind == "compare":
                if is_hero_tie:
                    cue(self, "chime", gain=-3.0)
                else:
                    cue(self, "tick", gain=-10.0)
                assert ptr_i is not None and ptr_j is not None and cmp_lbl is not None
                li = left_tiles[ev.i]
                rj = right_tiles[ev.j]
                new_cmp = label(
                    ev.note,
                    20,
                    T.yellow if is_hero_tie else T.white,
                    bold=is_hero_tie,
                ).move_to([LEFT_CX, -1.52, 0])
                self.remove(cmp_lbl)
                cmp_lbl = new_cmp
                self.add(cmp_lbl)
                self.play(
                    code_hl.animate.move_to([CODE_CX, hl_y, 0]).set_opacity(1.0),
                    li[0].animate.set_stroke(T.yellow, width=2.8),
                    rj[0].animate.set_stroke(T.yellow, width=2.8),
                    run_time=0.52 * sp,
                )
                if is_hero_tie:
                    checkpoint(
                        self,
                        "hero_stability_tie",
                        fixed={"title": title, "stats": stats_lbl, "footer": footer},
                        array=tile_group,
                        merge_tracks=VGroup(*left_tiles, *right_tiles, cmp_lbl),
                        code=code_panel_bg,
                        caption=caption_bg,
                    )
                    self.wait(0.9)

            elif ev.kind in ("take", "tail"):
                cue(self, "pop", gain=-6.0)
                assert ptr_i is not None and ptr_j is not None
                src_tiles = left_tiles if ev.side == "L" else right_tiles
                src_idx = ev.i if ev.side == "L" else ev.j
                src_tile = src_tiles[src_idx]
                item = ev.left[src_idx] if ev.side == "L" else ev.right[src_idx]
                dst_pos = [self._slot_x(ev.k), ARRAY_Y, 0]

                # Reset unselected comparison partner outline
                other_anims = []
                if ev.kind == "take":
                    other_tiles = right_tiles if ev.side == "L" else left_tiles
                    other_idx = ev.j if ev.side == "L" else ev.i
                    other_color = T.amber if ev.side == "L" else T.cyan
                    if other_idx < len(other_tiles):
                        other_anims.append(
                            other_tiles[other_idx][0].animate.set_stroke(other_color, width=1.8)
                        )

                mover = src_tile.copy()
                self.add(mover)
                old_tile = tiles[ev.k]
                new_tile = make_tile(item, size=TILE_SIZE, stroke=T.green, fill="#112219")
                new_tile.move_to(dst_pos)

                move_anims = [
                    code_hl.animate.move_to([CODE_CX, hl_y, 0]).set_opacity(1.0),
                    ptr_k.animate.move_to([self._slot_x(ev.k), ARRAY_Y + 0.72, 0]),
                    mover.animate.move_to(dst_pos).scale(TILE_SIZE / MERGE_TILE),
                    src_tile.animate.set_opacity(0.28),
                    *other_anims,
                ]
                self.play(*move_anims, run_time=0.68 * sp)
                self.remove(mover, old_tile)
                tiles[ev.k] = new_tile
                tile_group = VGroup(*tiles)
                self.add(new_tile)

                # Advance pointer i or j visually
                next_i = ev.i + (1 if ev.side == "L" else 0)
                next_j = ev.j + (1 if ev.side == "R" else 0)
                ptr_anims = []
                if ev.side == "L":
                    if next_i < len(left_tiles):
                        ptr_anims.append(
                            ptr_i.animate.move_to(
                                [left_tiles[next_i].get_x(), MERGE_Y - 0.62, 0]
                            )
                        )
                    else:
                        ptr_anims.append(ptr_i.animate.set_opacity(0.22))
                else:
                    if next_j < len(right_tiles):
                        ptr_anims.append(
                            ptr_j.animate.move_to(
                                [right_tiles[next_j].get_x(), MERGE_Y - 0.62, 0]
                            )
                        )
                    else:
                        ptr_anims.append(ptr_j.animate.set_opacity(0.22))
                self.play(*ptr_anims, run_time=0.26 * sp)

            elif ev.kind == "merge_done":
                cue(self, "pulse", gain=-6.0)
                completed_merges += 1
                first_merge_done = True
                sorted_nodes.add((ev.lo, ev.hi))
                cleanup = [
                    code_hl.animate.move_to([CODE_CX, hl_y, 0]).set_opacity(1.0),
                    range_bracket.animate.become(self._make_bracket(ev.lo, ev.hi, T.green)),
                    ptr_k.animate.set_opacity(0.0),
                ]
                if merge_layer is not None:
                    cleanup.append(FadeOut(merge_layer))
                if left_tiles or right_tiles:
                    cleanup.append(FadeOut(VGroup(*left_tiles, *right_tiles)))
                if ptr_i is not None:
                    cleanup.append(FadeOut(ptr_i))
                if ptr_j is not None:
                    cleanup.append(FadeOut(ptr_j))
                if cmp_lbl is not None:
                    cleanup.append(FadeOut(cmp_lbl))
                self.play(*cleanup, run_time=0.45 * sp)
                merge_layer = None
                left_tiles = []
                right_tiles = []
                ptr_i = None
                ptr_j = None
                cmp_lbl = None

                # Bring recursion tree back with newly sorted node glowing green
                node = tree_nodes.get((ev.lo, ev.hi))
                if node is not None:
                    node[0].set_stroke(T.green, width=2.2).set_fill("#12231A")
                if not tree_visible:
                    self.play(FadeIn(tree_group), run_time=0.40 * sp)
                    tree_visible = True
                self.wait(0.30 * sp)

        # ---- Final Summary Beat ----
        assert [x.uid for x in final_sorted] == ["3", "10", "19", "27a", "27b", "38"]
        summary_box = RoundedRectangle(
            corner_radius=0.10,
            width=6.20,
            height=1.78,
            fill_color="#0A1412",
            fill_opacity=0.96,
            stroke_color=T.green,
            stroke_width=1.6,
        ).move_to([LEFT_CX, -0.82, 0])
        s1 = label("Sorted:  [3, 10, 19, 27a, 27b, 38]", 20, T.green, bold=True)
        s2 = label("Time:  O(n log n)  —  best, avg, worst", 18, T.white)
        s3 = label("Space:  O(n) auxiliary  +  O(log n) stack", 18, T.white)
        s4 = label("Stable:  yes  (L[i] <= R[j] keeps 27a before 27b)", 17, T.cyan)
        summary_lines = VGroup(s1, s2, s3, s4).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        summary_lines.move_to(summary_box.get_center())

        final_caption = label(
            "Done — 11 comparisons, 16 writes, stability preserved",
            17,
            T.green,
            bold=True,
            limit=5.80,
        ).move_to(caption_bg.get_center())

        self.remove(caption)
        caption = final_caption
        self.add(caption)
        cue(self, "resolve", gain=-4.0)
        self.play(
            FadeOut(tree_group),
            code_hl.animate.set_opacity(0.0),
            FadeIn(summary_box),
            Write(summary_lines),
            *(t[0].animate.set_stroke(T.green, width=2.2) for t in tiles),
            run_time=1.0,
        )
        checkpoint(
            self,
            "summary",
            fixed={"title": title, "stats": stats_lbl, "footer": footer},
            array=tile_group,
            summary=summary_box,
            code=code_panel_bg,
            caption=caption_bg,
        )
        self.wait(2.8)

    # ---- Helpers ----
    def _slot_x(self, idx: int) -> float:
        return LEFT_CX + (idx - 2.5) * PITCH

    def _make_stats(self, comparisons: int, writes: int) -> VGroup:
        lbl = label(
            f"Comparisons: {comparisons:2d}   Writes: {writes:2d}",
            16,
            T.muted,
            mono=True,
        )
        lbl.move_to([6.36, 3.24, 0], aligned_edge=RIGHT)
        return VGroup(lbl)

    def _make_vars(self, ev: Event | None) -> VGroup:
        if ev is None:
            r1 = "lo = -    mid = -    hi = -    depth = -"
            r2 = "i  = -    j   = -    k  = -"
        else:
            mid_s = "-" if ev.mid is None else str(ev.mid)
            i_s = "-" if ev.i is None else str(ev.i)
            j_s = "-" if ev.j is None else str(ev.j)
            k_s = "-" if ev.k is None else str(ev.k)
            r1 = f"lo = {ev.lo}    mid = {mid_s}    hi = {ev.hi}    depth = {ev.depth}"
            r2 = f"i  = {i_s}    j   = {j_s}    k  = {k_s}"
        t1 = label(r1, 14, T.cyan, mono=True)
        t2 = label(r2, 14, T.amber, mono=True)
        grp = VGroup(t1, t2).arrange(DOWN, buff=0.10, aligned_edge=LEFT)
        grp.move_to([CODE_CX, -2.62, 0])
        return grp

    def _make_bracket(self, lo: int, hi: int, color: str) -> VGroup:
        x0 = self._slot_x(lo) - 0.36
        x1 = self._slot_x(hi) + 0.36
        y = ARRAY_Y - 0.88
        return VGroup(
            Line([x0, y, 0], [x1, y, 0], color=color, stroke_width=2.6),
            Line([x0, y, 0], [x0, y + 0.11, 0], color=color, stroke_width=2.2),
            Line([x1, y, 0], [x1, y + 0.11, 0], color=color, stroke_width=2.2),
        )

    def _code_color(self, line: str) -> str:
        s = line.strip()
        if s.startswith("#"):
            return T.muted
        if s.startswith("def "):
            return T.cyan
        if s.startswith(("if ", "else:", "while ", "return")):
            return T.purple_light
        return T.white

    def _build_tree(self):
        coords = {
            (0, 5): (LEFT_CX, 0.18),
            (0, 2): (LEFT_CX - 1.56, -0.52),
            (3, 5): (LEFT_CX + 1.56, -0.52),
            (0, 1): (LEFT_CX - 2.24, -1.24),
            (2, 2): (LEFT_CX - 0.90, -1.24),
            (3, 4): (LEFT_CX + 0.90, -1.24),
            (5, 5): (LEFT_CX + 2.24, -1.24),
            (0, 0): (LEFT_CX - 2.66, -1.90),
            (1, 1): (LEFT_CX - 1.82, -1.90),
            (3, 3): (LEFT_CX + 0.48, -1.90),
            (4, 4): (LEFT_CX + 1.32, -1.90),
        }
        edges_spec = [
            ((0, 5), (0, 2)),
            ((0, 5), (3, 5)),
            ((0, 2), (0, 1)),
            ((0, 2), (2, 2)),
            ((3, 5), (3, 4)),
            ((3, 5), (5, 5)),
            ((0, 1), (0, 0)),
            ((0, 1), (1, 1)),
            ((3, 4), (3, 3)),
            ((3, 4), (4, 4)),
        ]
        nodes: dict[tuple[int, int], VGroup] = {}
        edges = VGroup()
        for parent, child in edges_spec:
            px, py = coords[parent]
            cx, cy = coords[child]
            edges.add(
                Line(
                    [px, py - 0.18, 0],
                    [cx, cy + 0.18, 0],
                    color=T.border_default,
                    stroke_width=1.4,
                )
            )
        for (lo, hi), (x, y) in coords.items():
            txt_s = f"[{lo}]" if lo == hi else f"[{lo}..{hi}]"
            w = 0.58 if lo == hi else 0.92
            box = RoundedRectangle(
                corner_radius=0.08,
                width=w,
                height=0.36,
                fill_color="#0E1420",
                fill_opacity=1.0,
                stroke_color=T.border_default,
                stroke_width=1.4,
            ).move_to([x, y, 0])
            lbl = label(txt_s, 13, T.white, mono=True).move_to(box.get_center())
            nodes[(lo, hi)] = VGroup(box, lbl)
        group = VGroup(edges, *nodes.values())
        return nodes, edges, group

    def _build_merge_workspace(
        self, left: tuple[TaggedValue, ...], right: tuple[TaggedValue, ...]
    ):
        l_cx = LEFT_CX - 1.56
        r_cx = LEFT_CX + 1.56
        l_tiles: list[VGroup] = []
        r_tiles: list[VGroup] = []

        l_lbl = label("L (left copy)", 16, T.cyan, bold=True).move_to([l_cx, MERGE_Y + 0.68, 0])
        r_lbl = label("R (right copy)", 16, T.amber, bold=True).move_to([r_cx, MERGE_Y + 0.68, 0])

        for idx, item in enumerate(left):
            x = l_cx + (idx - (len(left) - 1) / 2) * MERGE_PITCH
            t = make_tile(item, size=MERGE_TILE, stroke=T.cyan, fill="#0B1B24", font_size=21)
            t.move_to([x, MERGE_Y, 0])
            l_tiles.append(t)

        for idx, item in enumerate(right):
            x = r_cx + (idx - (len(right) - 1) / 2) * MERGE_PITCH
            t = make_tile(item, size=MERGE_TILE, stroke=T.amber, fill="#1F180D", font_size=21)
            t.move_to([x, MERGE_Y, 0])
            r_tiles.append(t)

        ptr_i = make_pointer("i", T.cyan, pointing_down=False)
        ptr_i.move_to([l_tiles[0].get_x(), MERGE_Y - 0.62, 0])
        ptr_j = make_pointer("j", T.amber, pointing_down=False)
        ptr_j.move_to([r_tiles[0].get_x(), MERGE_Y - 0.62, 0])
        cmp_lbl = VGroup(Dot(radius=0, fill_opacity=0, stroke_opacity=0)).move_to(
            [LEFT_CX, -1.52, 0]
        )

        layer = VGroup(l_lbl, r_lbl)
        return l_tiles, r_tiles, layer, ptr_i, ptr_j, cmp_lbl
