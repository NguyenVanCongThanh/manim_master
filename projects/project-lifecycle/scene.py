"""End-to-end project lifecycle animation for manim_master.

Traces one project packet and its SHA-256 chain across four gates:
Source -> Render & QA -> Backblaze B2 -> viz view.
Grounded in repository source at Git revision 59eee87.
"""

from __future__ import annotations

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Circle,
    Create,
    CubicBezier,
    DashedVMobject,
    Dot,
    FadeIn,
    FadeOut,
    Line,
    MoveAlongPath,
    MovingCameraScene,
    Polygon,
    Rectangle,
    Restore,
    RoundedRectangle,
    Transform,
    VGroup,
    Write,
)

from vizworkspace.design.theme import TS, S, T, apply_theme, label
from vizworkspace.media.sfx import ambient_bed, cue
from vizworkspace.qa.checkpoints import checkpoint

STATIONS_X = (-5.1, -1.7, 1.7, 5.1)
SPINE_Y = 1.65
STATION_RADIUS = 0.21


def _chip(
    text: str,
    *,
    color: str,
    fill: str | None = None,
    size: int = TS.micro,
    mono: bool = True,
    pad_x: float = 0.22,
    pad_y: float = 0.11,
    stroke_width: float = S.normal,
    text_color: str | None = None,
) -> VGroup:
    """Sharp rectangular flat token (cards/rounded frames reserved for literal UI)."""
    txt = label(text, size, text_color or color, mono=mono, limit=8.0)
    box = Rectangle(
        width=txt.width + 2 * pad_x,
        height=txt.height + 2 * pad_y,
        stroke_color=color,
        stroke_width=stroke_width,
        fill_color=fill or T.surface,
        fill_opacity=0.92,
    )
    txt.move_to(box.get_center())
    return VGroup(box, txt)


def _badge(
    text: str,
    color: str,
    *,
    size: int = 16,
    mono: bool = False,
) -> VGroup:
    """Compact semantic status label with crisp thin outline."""
    txt = label(text, size, color, bold=True, mono=mono, limit=4.5)
    box = Rectangle(
        width=txt.width + 0.24,
        height=txt.height + 0.14,
        stroke_color=color,
        stroke_width=S.thin,
        fill_color=T.bg,
        fill_opacity=0.95,
    )
    txt.move_to(box.get_center())
    return VGroup(box, txt)


def _cmd_bar(cmd: str, detail: str, accent: str) -> VGroup:
    """Single-line command banner anchored above the active spine section."""
    cmd_lbl = label(cmd, 20, accent, bold=True, mono=True, limit=6.0)
    sep = label("·", 18, T.muted, limit=0.6)
    det_lbl = label(detail, 17, T.muted, mono=True, limit=6.5)
    row = VGroup(cmd_lbl, sep, det_lbl).arrange(RIGHT, buff=0.22)
    underline = Line(
        row.get_left() + DOWN * 0.14,
        row.get_right() + DOWN * 0.14,
        color=accent,
        stroke_width=S.thin,
        stroke_opacity=0.65,
    )
    return VGroup(row, underline)


def _make_station(x: float, title_text: str, sub_text: str, color: str) -> VGroup:
    ring = Circle(
        radius=STATION_RADIUS,
        stroke_color=color,
        stroke_width=S.emphasis,
        fill_color=T.bg,
        fill_opacity=1.0,
    ).move_to([x, SPINE_Y, 0])
    core = Dot(ring.get_center(), radius=0.075, color=color)
    title_lbl = label(title_text, 22, T.white, bold=True, limit=3.0).move_to(
        [x, SPINE_Y + 0.56, 0]
    )
    sub_lbl = label(sub_text, 16, T.muted, mono=True, limit=3.1).move_to([x, SPINE_Y - 0.50, 0])
    return VGroup(ring, core, title_lbl, sub_lbl)


class Main(MovingCameraScene):
    def construct(self) -> None:
        apply_theme(self)
        ambient_bed(self, 45.6, gain=-18.0)

        self._build_spine()
        self._act_intro()
        self._act_render_stage()
        self._act_qa_inspect()
        self._act_b2_sync()
        self._act_viewer_merge()
        self._act_summary()

    def _build_spine(self) -> None:
        specs = (
            ("Source", "projects/demo/", T.cyan),
            ("Render & QA", "outputs/demo/mid/", T.amber),
            ("Backblaze B2", "s3://bucket/renders/", T.purple),
            ("viz view", "127.0.0.1:8765", T.cyan),
        )
        self.stations = VGroup(
            *(
                _make_station(x, title_text, sub_text, color)
                for x, (title_text, sub_text, color) in zip(STATIONS_X, specs, strict=True)
            )
        )
        self.rails = VGroup(
            *(
                Line(
                    [STATIONS_X[i] + STATION_RADIUS + 0.06, SPINE_Y, 0],
                    [STATIONS_X[i + 1] - STATION_RADIUS - 0.06, SPINE_Y, 0],
                    color=T.border_default,
                    stroke_width=S.connector,
                )
                for i in range(3)
            )
        )
        self.spine = VGroup(self.rails, self.stations)

    def _act_intro(self) -> None:
        self.title = label(
            "A Project's Journey Through manim_master",
            34,
            T.white,
            bold=True,
            limit=12.4,
        ).move_to([0, 3.20, 0])
        self.caption = label(
            "Follow one artifact and its SHA-256 chain across four gates.",
            22,
            T.muted,
            limit=12.0,
        ).move_to([0, -2.75, 0])

        self.play(Write(self.title), run_time=0.9)
        cue(self, "tick", gain=-9.0)
        self.play(FadeIn(self.stations[0], shift=UP * 0.12), run_time=0.45)
        for i in range(3):
            self.play(
                Create(self.rails[i]),
                FadeIn(self.stations[i + 1], shift=UP * 0.12),
                run_time=0.42,
            )
            cue(self, "tick", gain=-10.0)

        self.src_toml = _chip("project.toml", color=T.cyan, size=17)
        self.src_scene = _chip("scene.py", color=T.cyan, size=17)
        self.src_hash = _chip("source: 8c2e", color=T.yellow, size=16, stroke_width=S.thin)
        self.src_group = (
            VGroup(self.src_toml, self.src_scene, self.src_hash)
            .arrange(DOWN, buff=0.18)
            .move_to([STATIONS_X[0], -0.25, 0])
        )
        self.src_stem = Line(
            [STATIONS_X[0], SPINE_Y - 0.72, 0],
            [STATIONS_X[0], self.src_group.get_top()[1] + 0.08, 0],
            color=T.cyan,
            stroke_width=S.thin,
            stroke_opacity=0.7,
        )

        self.play(
            Create(self.src_stem),
            FadeIn(self.src_group, shift=DOWN * 0.12),
            FadeIn(self.caption),
            run_time=0.85,
        )
        checkpoint(
            self,
            "overview_start",
            title=self.title,
            spine=self.spine,
            source_files=self.src_group,
            caption=self.caption,
        )
        self.wait(1.65)

    def _act_render_stage(self) -> None:
        self.camera.frame.save_state()
        cue(self, "whoosh", gain=-8.0)

        # Zoom to Stations 1-2; hide Stations 3-4 so nothing clips at frame edges.
        self.play(
            FadeOut(self.title),
            FadeOut(self.caption),
            self.stations[2].animate.set_opacity(0.0),
            self.stations[3].animate.set_opacity(0.0),
            self.rails[1].animate.set_opacity(0.0),
            self.rails[2].animate.set_opacity(0.0),
            self.camera.frame.animate.set(width=11.0).move_to([-2.95, 0.15, 0]),
            run_time=1.05,
        )

        cmd = _cmd_bar("viz check → viz render", "runner.py:render (--profile mid)", T.amber)
        cmd.move_to([-2.95, 2.66, 0])
        self.play(FadeIn(cmd, shift=DOWN * 0.08), run_time=0.4)

        check_ok = _badge("load() + LaTeX ok", T.green, size=16, mono=True).move_to(
            [STATIONS_X[0], -1.65, 0]
        )
        lock_badge = _badge("mid.lock (LOCK_EX)", T.amber, size=16, mono=True).move_to(
            [STATIONS_X[1], 0.72, 0]
        )
        cue(self, "tick", gain=-8.0)
        self.play(FadeIn(check_ok), FadeIn(lock_badge), run_time=0.55)

        # Dashed amber staging directory below Station 2 (behind inner chips).
        stage_rect = Rectangle(
            width=3.25,
            height=1.95,
            stroke_color=T.amber,
            stroke_width=S.normal,
            fill_color=T.surface,
            fill_opacity=0.22,
        ).move_to([STATIONS_X[1], -0.68, 0])
        stage_rect.set_z_index(-2)
        stage_border = DashedVMobject(stage_rect, num_dashes=30, dashed_ratio=0.58)
        stage_border.set_z_index(-1)
        stage_lbl = label("tmp/stage/", 16, T.amber, mono=True, limit=2.6).move_to(
            stage_rect.get_top() + DOWN * 0.24
        )
        self.play(Create(stage_border), FadeIn(stage_lbl), run_time=0.45)

        # Move a copy of source packet into staging (keep original source intact).
        packet_copy = _chip("scene.py + 8c2e", color=T.cyan, size=16).move_to(
            self.src_scene.get_center()
        )
        self.play(packet_copy.animate.move_to([STATIONS_X[1], -0.58, 0]), run_time=1.05)

        staged_video = _chip("video.mp4 (720p@60)", color=T.amber, size=16)
        staged_layout = _chip("layout.json", color=T.muted, size=16, stroke_width=S.thin)
        staged_manifest = _chip("manifest: 8c2e / a4f9", color=T.yellow, size=16)
        staged_items = (
            VGroup(staged_video, staged_layout, staged_manifest)
            .arrange(DOWN, buff=0.11)
            .move_to([STATIONS_X[1], -0.82, 0])
        )
        self.play(Transform(packet_copy, staged_items), run_time=0.95)

        probe_ok = _badge("probe(): fps / duration ok", T.green, size=16, mono=True).move_to(
            [STATIONS_X[1], -2.02, 0]
        )
        cue(self, "pulse", gain=-8.0)
        self.play(FadeIn(probe_ok, shift=UP * 0.08), run_time=0.45)
        self.wait(0.35)

        # Promote staging -> verified outputs/demo/mid/, archiving prior metadata to .prev/.
        prev_chip = _badge(".prev/", T.muted, size=16, mono=True).move_to([STATIONS_X[1], -0.82, 0])
        prev_chip.set_z_index(1)
        solid_box = Rectangle(
            width=3.25,
            height=1.95,
            stroke_color=T.green,
            stroke_width=S.connector,
            fill_color=T.surface,
            fill_opacity=0.22,
        ).move_to(stage_rect.get_center())
        solid_box.set_z_index(-2)
        promoted_lbl = label("outputs/demo/mid/", 16, T.green, mono=True, limit=2.9).move_to(
            stage_lbl.get_center()
        )
        note_promote = label(
            "Atomic swap after probe passes — prior metadata kept in .prev/",
            18,
            T.green_light,
            limit=9.0,
        ).move_to([-2.95, -2.42, 0])

        cue(self, "chime", gain=-7.0)
        self.play(
            self.stations[1][0].animate.set_stroke(color=T.green),
            self.stations[1][1].animate.set_color(T.green),
            FadeOut(stage_border),
            FadeIn(solid_box),
            Transform(stage_lbl, promoted_lbl),
            prev_chip.animate.move_to([0.75, -0.68, 0]),
            FadeOut(lock_badge),
            FadeIn(note_promote),
            run_time=0.85,
        )
        checkpoint(
            self,
            "render_promoted",
            cmd=cmd,
            source=self.src_group,
            stage_box=solid_box,
            probe=probe_ok,
            prev=prev_chip,
            note=note_promote,
        )
        self.wait(1.20)

        self._r_cmd = cmd
        self._r_check_ok = check_ok
        self._r_solid_box = solid_box
        self._r_stage_lbl = stage_lbl
        self._r_packet = packet_copy
        self._r_probe_ok = probe_ok
        self._r_prev = prev_chip
        self._r_note = note_promote

    def _act_qa_inspect(self) -> None:
        cmd = _cmd_bar("viz inspect", "qa/report.py:inspect  ·  frames.py", T.green)
        cmd.move_to([-1.7, 2.66, 0])

        self.play(
            FadeOut(self._r_cmd),
            FadeOut(self._r_check_ok),
            FadeOut(self._r_solid_box),
            FadeOut(self._r_stage_lbl),
            FadeOut(self._r_packet),
            FadeOut(self._r_probe_ok),
            FadeOut(self._r_prev),
            FadeOut(self._r_note),
            FadeOut(self.src_stem),
            FadeOut(self.src_group),
            self.stations[0].animate.set_opacity(0.28),
            self.rails[0].animate.set_opacity(0.28),
            self.stations[2].animate.set_opacity(0.22),
            self.rails[1].animate.set_opacity(0.22),
            self.camera.frame.animate.set(width=10.8).move_to([-1.7, 0.22, 0]),
            run_time=0.9,
        )
        self.play(FadeIn(cmd, shift=DOWN * 0.08), run_time=0.35)

        # Left panel: Stale-hash guard comparison.
        guard_title = label("Hash Guard", 20, T.white, bold=True, limit=3.0).move_to(
            [-3.55, 0.42, 0]
        )
        manifest_tag = _chip("manifest: 8c2e", color=T.yellow, size=16).move_to([-3.55, -0.18, 0])
        recomp_bad = _chip("current:  9d10", color=T.red, size=16).move_to([-3.55, -0.82, 0])
        blocked = _badge("Stale review: blocked", T.red, size=16).move_to([-3.55, -1.62, 0])

        self.play(
            FadeIn(guard_title),
            FadeIn(manifest_tag),
            FadeIn(recomp_bad),
            run_time=0.55,
        )
        cue(self, "pulse", gain=-7.0)
        self.play(FadeIn(blocked, shift=UP * 0.06), run_time=0.4)
        self.wait(1.30)

        # Flip to matching hash -> green gate opens.
        recomp_ok = _chip("current:  8c2e", color=T.green, size=16).move_to([-3.55, -0.82, 0])
        verified = _badge("Hashes verified", T.green, size=16).move_to([-3.55, -1.62, 0])
        cue(self, "chime", gain=-7.5)
        self.play(
            Transform(recomp_bad, recomp_ok),
            Transform(blocked, verified),
            run_time=0.55,
        )

        # Right panel: QA deliverables (2x2 contact sheet + technical.json + Local only).
        deliv_title = label("QA Bundle", 20, T.white, bold=True, limit=3.0).move_to(
            [0.25, 0.42, 0]
        )
        tiles = VGroup()
        for idx, ts in enumerate(("0 s", "15 s", "30 s", "45 s")):
            r, c = divmod(idx, 2)
            tile_box = Rectangle(
                width=1.08,
                height=0.62,
                stroke_color=T.cyan,
                stroke_width=S.thin,
                fill_color=T.surface_alt,
                fill_opacity=0.95,
            )
            tile_bar = Line(
                tile_box.get_left() + RIGHT * 0.14 + UP * 0.08,
                tile_box.get_right() + LEFT * 0.14 + UP * 0.08,
                color=T.blue_light,
                stroke_width=S.hairline,
            )
            tile_ts = label(ts, 16, T.white, mono=True, limit=0.9).move_to(
                tile_box.get_bottom() + UP * 0.18
            )
            tile = VGroup(tile_box, tile_bar, tile_ts).move_to(
                [-0.36 + c * 1.22, -0.08 - r * 0.76, 0]
            )
            tiles.add(tile)
        sheet_lbl = label("contact-sheet.png", 16, T.muted, mono=True, limit=2.8).move_to(
            [0.25, -1.32, 0]
        )
        tech_chip = _chip("technical.json: Passed", color=T.green, size=16).move_to(
            [0.25, -1.86, 0]
        )
        local_badge = _badge("Local only", T.amber, size=16).move_to([STATIONS_X[1], 0.74, 0])

        bridge = Line(
            [-2.05, -0.50, 0],
            [-1.12, -0.50, 0],
            color=T.green,
            stroke_width=S.connector,
        )
        self.play(
            Create(bridge),
            FadeIn(deliv_title),
            FadeIn(tiles, lag_ratio=0.12),
            FadeIn(sheet_lbl),
            FadeIn(tech_chip),
            FadeIn(local_badge),
            run_time=1.45,
        )
        checkpoint(
            self,
            "qa_verified",
            cmd=cmd,
            guard=VGroup(guard_title, manifest_tag, recomp_bad, blocked),
            deliverables=VGroup(deliv_title, tiles, sheet_lbl, tech_chip),
        )
        self.wait(1.55)

        self._qa_group = VGroup(
            cmd,
            guard_title,
            manifest_tag,
            recomp_bad,
            blocked,
            bridge,
            deliv_title,
            tiles,
            sheet_lbl,
            tech_chip,
            local_badge,
        )

    def _act_b2_sync(self) -> None:
        cue(self, "whoosh", gain=-8.0)
        cmd = _cmd_bar("viz push", "storage/sync.py → s3.py (S3Storage)", T.purple)
        cmd.move_to([0.0, 2.76, 0])

        self.play(
            FadeOut(self._qa_group),
            self.stations[2].animate.set_opacity(1.0),
            self.rails[1].animate.set_opacity(1.0),
            self.stations[0].animate.set_opacity(0.0),
            self.rails[0].animate.set_opacity(0.0),
            self.stations[3].animate.set_opacity(0.0),
            self.rails[2].animate.set_opacity(0.0),
            self.camera.frame.animate.set(width=11.6).move_to([0.0, 0.08, 0]),
            run_time=0.95,
        )
        self.play(FadeIn(cmd, shift=DOWN * 0.08), run_time=0.35)

        names = ("video.mp4", "manifest.json", "technical.json", "contact-sheet.png")
        ys = (0.14, -0.44, -1.02, -1.60)

        local_col = VGroup()
        remote_slots = VGroup()
        for name, y in zip(names, ys, strict=True):
            local_col.add(_chip(name, color=T.cyan, size=16).move_to([-2.75, y, 0]))
            slot_box = Rectangle(
                width=2.65,
                height=0.44,
                stroke_color=T.purple_dark,
                stroke_width=S.thin,
                fill_color=T.surface,
                fill_opacity=0.45,
            ).move_to([2.75, y, 0])
            remote_slots.add(DashedVMobject(slot_box, num_dashes=20, dashed_ratio=0.55))

        bucket_hdr = label("renders/demo/mid/", 16, T.purple_light, mono=True, limit=3.2).move_to(
            [2.75, 0.64, 0]
        )
        local_hdr = label("local outputs", 16, T.cyan, mono=True, limit=2.6).move_to(
            [-2.75, 0.64, 0]
        )

        self.play(
            FadeIn(local_hdr),
            FadeIn(bucket_hdr),
            FadeIn(local_col, lag_ratio=0.08),
            FadeIn(remote_slots, lag_ratio=0.08),
            run_time=0.75,
        )

        # Pass 1: initial push (head_object -> 404, upload all 4).
        head_lbl = _badge("head_object() → 404", T.purple_light, size=16, mono=True).move_to(
            [0.0, 0.64, 0]
        )
        cue(self, "pulse", gain=-8.0)
        self.play(FadeIn(head_lbl), run_time=0.35)

        uploaded = VGroup()
        arcs = VGroup()
        for i, (name, y) in enumerate(zip(names, ys, strict=True)):
            arc = CubicBezier(
                [-1.38, y, 0],
                [-0.4, y + 0.14, 0],
                [0.4, y + 0.14, 0],
                [1.38, y, 0],
                color=T.purple,
                stroke_width=S.normal,
            )
            arc.set_z_index(-1)
            arcs.add(arc)
            tok = _chip(name, color=T.purple_light, size=16).move_to(local_col[i].get_center())
            tok.set_z_index(2)
            uploaded.add(tok)

        self.play(
            *(Create(a) for a in arcs),
            *(uploaded[i].animate.move_to([2.75, ys[i], 0]) for i in range(4)),
            run_time=1.75,
            lag_ratio=0.10,
        )
        meta_lbl = label("Metadata.sha256 saved", 16, T.green_light, mono=True, limit=3.2).move_to(
            [2.75, -2.08, 0]
        )
        cue(self, "chime", gain=-7.5)
        self.play(FadeIn(meta_lbl), FadeOut(remote_slots), FadeOut(arcs), run_time=0.45)
        self.wait(1.15)

        # Pass 2: idempotent re-push (video matches -> skip, technical.json changed -> upload).
        pass2_lbl = _badge("Re-push: a4f9 == a4f9", T.green, size=16, mono=True).move_to(
            [0.0, 0.64, 0]
        )
        skip_tag = _badge("skipped (0 B)", T.green, size=16, mono=True).move_to([0.0, ys[0], 0])
        changed_tok = _chip("technical.json (c71b)", color=T.amber, size=16).move_to(
            [-2.75, ys[2], 0]
        )
        re_arc = Line(
            [-1.32, ys[2], 0],
            [1.32, ys[2], 0],
            color=T.amber,
            stroke_width=S.connector,
        )
        re_arc.set_z_index(-1)
        cue(self, "pulse", gain=-8.0)
        self.play(
            Transform(head_lbl, pass2_lbl),
            local_col[0].animate.set_opacity(0.45),
            local_col[1].animate.set_opacity(0.45),
            local_col[3].animate.set_opacity(0.45),
            FadeIn(skip_tag),
            Transform(local_col[2], changed_tok),
            run_time=0.75,
        )
        updated_remote = _chip("technical.json (c71b)", color=T.amber, size=16).move_to(
            [-2.75, ys[2], 0]
        )
        updated_remote.set_z_index(2)
        self.play(
            Create(re_arc),
            updated_remote.animate.move_to([2.75, ys[2], 0]),
            FadeOut(uploaded[2]),
            run_time=1.15,
        )
        cue(self, "tick", gain=-8.0)
        self.play(FadeOut(re_arc), run_time=0.25)

        # Presigned share URL.
        share_pill = _chip(
            "viz share → presign_get (24h S3v4 URL)",
            color=T.purple_light,
            size=16,
        ).move_to([0.0, -2.48, 0])
        cue(self, "chime", gain=-7.5)
        self.play(FadeIn(share_pill, shift=UP * 0.08), run_time=0.85)
        checkpoint(
            self,
            "b2_synced",
            cmd=cmd,
            local_col=local_col,
            remote_col=uploaded,
            share_pill=share_pill,
        )
        self.wait(1.70)

        self._b2_group = VGroup(
            cmd,
            local_hdr,
            bucket_hdr,
            local_col,
            uploaded,
            updated_remote,
            head_lbl,
            skip_tag,
            meta_lbl,
            share_pill,
        )

    def _act_viewer_merge(self) -> None:
        cue(self, "whoosh", gain=-8.0)
        cmd = _cmd_bar("viz view", "127.0.0.1:8765  ·  qa/viewer.py", T.cyan)
        cmd.move_to([1.7, 2.78, 0])

        self.play(
            FadeOut(self._b2_group),
            self.stations[1].animate.set_opacity(0.95),
            self.stations[2].animate.set_opacity(0.95),
            self.stations[3].animate.set_opacity(1.0),
            self.rails[1].animate.set_opacity(0.95),
            self.rails[2].animate.set_opacity(0.95),
            self.stations[0].animate.set_opacity(0.0),
            self.rails[0].animate.set_opacity(0.0),
            self.camera.frame.animate.set(width=12.0).move_to([1.7, 0.12, 0]),
            run_time=1.0,
        )
        self.play(FadeIn(cmd, shift=DOWN * 0.08), run_time=0.35)

        # Literal browser viewport (only RoundedRectangle in the whole film).
        browser_box = RoundedRectangle(
            corner_radius=0.14,
            width=6.9,
            height=2.65,
            stroke_color=T.border_strong,
            stroke_width=S.connector,
            fill_color=T.surface,
            fill_opacity=0.96,
        ).move_to([2.35, -1.32, 0])
        title_sep = Line(
            browser_box.get_left() + UP * 0.90,
            browser_box.get_right() + UP * 0.90,
            color=T.border_default,
            stroke_width=S.thin,
        )
        dots = VGroup(
            *(
                Dot(
                    browser_box.get_corner(UP + LEFT) + RIGHT * (0.30 + i * 0.20) + DOWN * 0.22,
                    radius=0.055,
                    color=c,
                )
                for i, c in enumerate((T.red, T.amber, T.green))
            )
        )
        url_lbl = label("http://127.0.0.1:8765", 16, T.white, mono=True, limit=4.0).move_to(
            [1.65, -0.22, 0]
        )
        csrf_lbl = label("X-Viz-Request: 1", 16, T.muted, mono=True, limit=2.8).move_to(
            [4.55, -0.22, 0]
        )
        browser_chrome = VGroup(browser_box, title_sep, dots, url_lbl, csrf_lbl)
        self.play(Create(browser_box), Create(title_sep), FadeIn(dots), FadeIn(url_lbl), FadeIn(csrf_lbl), run_time=0.65)

        # Two API feeds converging into the browser.
        local_arc = CubicBezier(
            [STATIONS_X[1], 0.95, 0],
            [STATIONS_X[1], 0.35, 0],
            [-0.45, 0.45, 0],
            [0.10, -0.02, 0],
            color=T.cyan,
            stroke_width=S.connector,
        )
        local_feed_lbl = label("GET /api/videos", 16, T.cyan, mono=True, limit=2.7).move_to(
            [-0.45, 0.72, 0]
        )
        remote_arc = CubicBezier(
            [STATIONS_X[2], 0.95, 0],
            [STATIONS_X[2], 0.42, 0],
            [2.50, 0.42, 0],
            [2.50, -0.02, 0],
            color=T.purple,
            stroke_width=S.connector,
        )
        remote_feed_lbl = label(
            "GET /api/storage/remote (120s TTL)", 16, T.purple_light, mono=True, limit=4.0
        ).move_to([3.80, 0.64, 0])

        cue(self, "pulse", gain=-8.0)
        self.play(
            Create(local_arc),
            Create(remote_arc),
            FadeIn(local_feed_lbl),
            FadeIn(remote_feed_lbl),
            run_time=1.15,
        )

        # Left column inside browser: merged catalog rows.
        catalog_hdr = label("buildMergedCatalog()", 16, T.muted, mono=True, limit=3.2).move_to(
            [0.95, -0.68, 0]
        )
        row_specs = (
            ("demo / mid", "Synced", T.green, -1.14),
            ("draft / mid", "Local only", T.amber, -1.68),
            ("archive / final", "Cloud only", T.purple_light, -2.22),
        )
        rows = VGroup()
        cloud_badge_idx = 2
        for name, state_txt, col, y in row_specs:
            r_name = label(name, 16, T.white, mono=True, limit=2.2)
            r_badge = _badge(state_txt, col, size=16)
            r_name.move_to([0.12, y, 0])
            r_badge.move_to([2.06, y, 0])
            rows.add(VGroup(r_name, r_badge))

        # Right column inside browser: mini Range-streamed video player + A/B loop bar.
        player_rect = Rectangle(
            width=2.50,
            height=1.22,
            stroke_color=T.green,
            stroke_width=S.normal,
            fill_color=T.bg,
            fill_opacity=0.95,
        ).move_to([4.38, -1.32, 0])
        play_tri = Polygon(
            [-0.14, 0.16, 0],
            [-0.14, -0.16, 0],
            [0.18, 0.0, 0],
            stroke_color=T.green,
            fill_color=T.green,
            fill_opacity=0.85,
        ).move_to(player_rect.get_center() + UP * 0.12)
        range_lbl = label("206 Range", 16, T.green_light, mono=True, limit=2.3).move_to(
            player_rect.get_bottom() + UP * 0.22
        )
        loop_bar = VGroup(
            Line([3.32, -2.20, 0], [5.52, -2.20, 0], color=T.border_default, stroke_width=S.normal),
            Line([3.85, -2.20, 0], [4.95, -2.20, 0], color=T.cyan, stroke_width=S.emphasis),
            label("A", 16, T.cyan, mono=True, limit=0.4).move_to([3.70, -2.20, 0]),
            label("B", 16, T.cyan, mono=True, limit=0.4).move_to([5.12, -2.20, 0]),
        )
        player_group = VGroup(player_rect, play_tri, range_lbl, loop_bar)

        self.play(
            FadeIn(catalog_hdr),
            FadeIn(rows, lag_ratio=0.14),
            FadeIn(player_group, shift=UP * 0.08),
            run_time=1.35,
        )
        self.wait(1.30)

        # Async Pull from archive/final -> JobManager (202) -> atomic download -> Synced.
        pull_path = CubicBezier(
            [-1.10, -2.22, 0],
            [-2.45, -2.22, 0],
            [-2.45, 0.05, 0],
            [STATIONS_X[1], 0.90, 0],
            color=T.cyan,
            stroke_width=S.connector,
        )
        pull_lbl = _badge("POST /pull (202)", T.cyan, size=16, mono=True).move_to(
            [-2.42, -1.62, 0]
        )
        pull_lbl.set_z_index(3)
        replace_lbl = _badge(".tmp → os.replace", T.green_light, size=16, mono=True).move_to(
            [-2.25, -0.58, 0]
        )
        replace_lbl.set_z_index(3)
        pulse_dot = Dot([-1.10, -2.22, 0], radius=0.09, color=T.cyan)

        cue(self, "pulse", gain=-7.5)
        self.play(Create(pull_path), FadeIn(pull_lbl), FadeIn(pulse_dot), run_time=0.55)
        self.play(MoveAlongPath(pulse_dot, pull_path), FadeIn(replace_lbl), run_time=1.55)

        synced_badge = _badge("Synced", T.green, size=16).move_to(
            rows[cloud_badge_idx][1].get_center()
        )
        cue(self, "chime", gain=-7.0)
        self.play(
            Transform(rows[cloud_badge_idx][1], synced_badge),
            FadeOut(pulse_dot),
            run_time=0.55,
        )
        checkpoint(
            self,
            "viewer_merged",
            cmd=cmd,
            browser=browser_chrome,
            feeds=VGroup(local_feed_lbl, remote_feed_lbl),
            pull=pull_lbl,
        )
        self.wait(1.80)

        self._viewer_group = VGroup(
            cmd,
            browser_chrome,
            local_arc,
            local_feed_lbl,
            remote_arc,
            remote_feed_lbl,
            catalog_hdr,
            rows,
            player_group,
            pull_path,
            pull_lbl,
            replace_lbl,
        )

    def _act_summary(self) -> None:
        cue(self, "whoosh", gain=-8.5)
        self.play(
            FadeOut(self._viewer_group),
            self.stations[0].animate.set_opacity(1.0),
            self.rails[0].animate.set_opacity(1.0),
            self.stations[1].animate.set_opacity(1.0),
            self.stations[2].animate.set_opacity(1.0),
            self.stations[3].animate.set_opacity(1.0),
            self.rails[1].animate.set_opacity(1.0),
            self.rails[2].animate.set_opacity(1.0),
            Restore(self.camera.frame),
            run_time=1.1,
        )

        end_title = label(
            "One SHA-256 Chain Across Four Gates",
            34,
            T.white,
            bold=True,
            limit=12.0,
        ).move_to([0, 3.18, 0])
        end_caption = label(
            "Render safely  ·  Inspect honestly  ·  Sync idempotently  ·  Review in viz view",
            22,
            T.green_light,
            limit=12.2,
        ).move_to([0, -1.65, 0])
        chain_line = Line(
            [STATIONS_X[0], SPINE_Y, 0],
            [STATIONS_X[3], SPINE_Y, 0],
            color=T.green,
            stroke_width=S.emphasis,
        )
        runner_dot = Dot([STATIONS_X[0], SPINE_Y, 0], radius=0.13, color=T.yellow)
        hash_pill = _chip("sha256: a4f9", color=T.yellow, size=18).move_to([0, -0.45, 0])

        cue(self, "resolve", gain=-7.0)
        self.play(FadeIn(end_title), FadeIn(hash_pill), FadeIn(runner_dot), run_time=0.55)
        self.play(
            Create(chain_line),
            MoveAlongPath(runner_dot, chain_line),
            FadeIn(end_caption),
            run_time=1.45,
        )
        checkpoint(
            self,
            "overview_end",
            title=end_title,
            spine=self.spine,
            hash_pill=hash_pill,
            caption=end_caption,
        )
        self.wait(2.45)
