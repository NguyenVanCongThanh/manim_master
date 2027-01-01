from logic import BOTTLENECK, INPUT_SHAPE, OUT_CLASSES, STAGES
from manim import (
    DOWN,
    RIGHT,
    UP,
    AnimationGroup,
    Create,
    FadeIn,
    FadeOut,
    LaggedStart,
    ThreeDScene,
    TransformFromCopy,
    VGroup,
)

from vizworkspace.choreography import (
    ELEVATED_HERO,
    FRONT,
    HERO_ISO,
    CameraPose,
    CameraRig,
    MeterBar,
    glow_stroke,
    hud_header,
    passing_pulse,
    subtle_floor_grid,
)
from vizworkspace.components.spatial import UNet3D
from vizworkspace.design.theme import T, apply_theme, label, tex
from vizworkspace.media.sfx import ambient_bed, cue
from vizworkspace.qa.checkpoints import checkpoint


def _stage_tex(c, d, h, w, role_text, color):
    return VGroup(
        tex(rf"C = {c}\;\;({d}\times {h}\times {w})", size=25, color=color),
        label(role_text, 17, T.muted, italic=True, limit=4.4),
    ).arrange(DOWN, buff=0.10)


class Main(ThreeDScene):
    def construct(self):
        apply_theme(self, T)
        rig = CameraRig(self, initial=FRONT)

        # Subtle procedural harmonic bed inspired by 3Blue1Brown sound design.
        ambient_bed(self, duration=33.0, gain=-26.0)

        # Screen-fixed header with unified Latin Modern Roman + MathTex.
        header = hud_header(
            "The 3D U-Net Blueprint",
            right_tex=(
                rf"1\times {INPUT_SHAPE[0]}\times {INPUT_SHAPE[1]}\times {INPUT_SHAPE[2]}"
                rf"\;\longrightarrow\;{OUT_CLASSES}\text{{ classes}}"
            ),
            accent=T.muted,
        )
        rig.fixed(header)

        # True 3D volumetric U-Net (X = channels, Y = height, Z = depth).
        net = UNet3D(stages=STAGES, bottleneck=BOTTLENECK, x_step=1.82, y_step=0.96)
        net.scale(0.79).move_to([0.0, -0.06, 0.0]).rebuild_paths()
        floor = subtle_floor_grid(width=12.6, height=4.4, step=1.0, y_offset=-1.68, opacity=0.45)

        # Keep skip concat slots out of the scene until Beat 6 so copies arrive cleanly.
        net.remove(net.skip_slots_group)

        # Pre-wrap 3D paths with soft optical halos so signal pulses read crisply on #000000.
        down_glow = VGroup(
            *(
                glow_stroke(p, color=T.blue_light, core_width=T.strokes.connector)
                for p in net.down_paths
            )
        )
        up_glow = VGroup(
            *(
                glow_stroke(p, color=T.amber_light, core_width=T.strokes.connector)
                for p in net.up_paths
            )
        )
        skip_glow = VGroup(
            *(glow_stroke(p, color=T.green, core_width=T.strokes.emphasis) for p in net.skip_paths)
        )

        # Screen-fixed intuition gauges (Where vs What) + opening question.
        where_m = MeterBar("Spatial Detail  (Where)", T.blue, 1.0, width=2.45).move_to(
            [-4.65, -2.98, 0.0]
        )
        what_m = MeterBar("3D Context  (What)", T.purple_light, 0.16, width=2.45).move_to(
            [4.65, -2.98, 0.0]
        )
        opening_q = label(
            "How does one network see the whole organ and pinpoint exact voxel edges?",
            21,
            T.yellow_light,
            italic=True,
            limit=11.6,
        ).move_to([0.0, -3.02, 0.0])

        # --- Beat 1: Flat front silhouette reveal (0.0 -> 4.6 s) ---
        self.next_section("front_reveal")
        rig.prepare_fixed(opening_q)
        cue(self, "pop", gain=-16.0)
        self.play(
            FadeIn(floor),
            LaggedStart(
                *(FadeIn(b, shift=UP * 0.16) for b in net.encoder_group),
                FadeIn(net.blocks["bottleneck"], shift=UP * 0.16),
                *(FadeIn(b, shift=UP * 0.16) for b in reversed(net.decoder_group)),
                lag_ratio=0.09,
            ),
            run_time=2.0,
        )
        self.play(FadeIn(opening_q), run_time=0.7)
        checkpoint(self, "front_u", fixed={"header": header, "question": opening_q}, net=net)
        self.wait(1.3)

        # --- Beat 2: Dramatic 3D depth reveal (4.6 -> 8.2 s) ---
        self.next_section("depth_reveal")
        axis_hint = label(
            "Depth emerges:  X = channels,   Y = height,   Z = slice depth",
            19,
            T.muted,
            italic=True,
            limit=10.6,
        ).move_to([0.0, -3.02, 0.0])
        rig.prepare_fixed(axis_hint)
        self.play(FadeOut(opening_q), run_time=0.35)
        rig.move_to(
            HERO_ISO,
            run_time=2.2,
            sfx_whoosh=True,
            whoosh_gain=-20.0,
            added_anims=[FadeIn(axis_hint)],
        )
        checkpoint(self, "hero_tilt", fixed={"header": header, "hint": axis_hint}, net=net)
        self.wait(1.1)

        # --- Beat 3: Encoder descent with gentle dynamic camera tracking (8.2 -> 15.2 s) ---
        self.next_section("encoder_sweep")
        self.play(FadeOut(axis_hint), run_time=0.35)
        rig.prepare_fixed(where_m, what_m)
        self.play(FadeIn(where_m), FadeIn(what_m), run_time=0.6)

        # Gentle zoom & center offset keep every slab clear of the header rule at y = 2.90.
        enc_schedule = [
            (0, 1.00, 0.20, "Encoder · full resolution", -1.4, 0.18),
            (1, 0.62, 0.50, "Conv3d + Pool (÷8 voxels)", -0.8, 0.05),
            (2, 0.34, 0.80, "Conv3d + Pool (÷8 voxels)", -0.2, -0.10),
        ]
        prev_tag = None
        for lv, wf, cf, role_txt, fx, fy in enc_schedule:
            c, d, h, w = STAGES[lv]
            tag = _stage_tex(c, d, h, w, role_txt, T.blue_light).move_to([0.0, -3.00, 0.0])
            rig.prepare_fixed(tag)
            pose = CameraPose(
                phi_deg=40.0,
                theta_deg=-74.0 + lv * 3.5,
                zoom=0.96,
                frame_center=(fx, fy, 0.0),
            )
            anims = [
                net.animate_focus([f"enc_{lv}"], dim_opacity=0.14, include_skips=False),
                where_m.animate_to(wf),
                what_m.animate_to(cf),
                Create(down_glow[lv]),
                passing_pulse(net.down_paths[lv], color=T.yellow_light, time_width=0.55),
                FadeIn(tag),
            ]
            if prev_tag is not None:
                anims.append(FadeOut(prev_tag))
            cue(self, "tick", gain=-16.0)
            rig.move_to(pose, run_time=1.45, added_anims=anims)
            prev_tag = tag
            self.wait(0.35)

        # --- Beat 4: Bottleneck spotlight (15.2 -> 18.8 s) ---
        self.next_section("bottleneck")
        bc, bd, bh, bw = BOTTLENECK
        bn_tag = _stage_tex(
            bc, bd, bh, bw, "Bottleneck · broadest 3D context", T.purple_light
        ).move_to([0.0, -3.00, 0.0])
        rig.prepare_fixed(bn_tag)
        cue(self, "chime", gain=-14.0)
        rig.move_to(
            CameraPose(phi_deg=44.0, theta_deg=-66.0, zoom=1.04, frame_center=(0.0, -0.35, 0.0)),
            run_time=1.5,
            added_anims=[
                net.animate_focus(["bottleneck"], dim_opacity=0.14, include_skips=False),
                where_m.animate_to(0.14),
                what_m.animate_to(1.00),
                FadeOut(prev_tag),
                FadeIn(bn_tag),
            ],
        )
        checkpoint(
            self,
            "bottleneck",
            fixed={"header": header, "where": where_m, "what": what_m, "tag": bn_tag},
            net=net,
        )
        prev_tag = bn_tag
        self.wait(1.6)

        # --- Beat 5: Decoder ascent (18.8 -> 24.4 s) ---
        self.next_section("decoder_sweep")
        dec_schedule = [
            (2, 0.34, "Up-conv · spatial size ×8", 0.5, -0.05),
            (1, 0.62, "Up-conv · fine edges missing", 1.1, 0.08),
            (0, 1.00, "Restored size — blurred edges?", 1.5, 0.22),
        ]
        for idx, (lv, wf, role_txt, fx, fy) in enumerate(dec_schedule):
            c, d, h, w = STAGES[lv]
            tag = _stage_tex(c, d, h, w, role_txt, T.amber_light).move_to([0.0, -3.00, 0.0])
            rig.prepare_fixed(tag)
            pose = CameraPose(
                phi_deg=42.0,
                theta_deg=-64.0 + idx * 3.0,
                zoom=0.95,
                frame_center=(fx, fy, 0.0),
            )
            cue(self, "tick", gain=-17.0)
            rig.move_to(
                pose,
                run_time=1.35,
                added_anims=[
                    net.animate_focus([f"dec_{lv}"], dim_opacity=0.15, include_skips=False),
                    where_m.animate_to(wf),
                    Create(up_glow[idx]),
                    passing_pulse(net.up_paths[idx], color=T.yellow_light, time_width=0.55),
                    FadeOut(prev_tag),
                    FadeIn(tag),
                ],
            )
            prev_tag = tag
            self.wait(0.32)

        # --- Beat 6: Pullback & 3D Skip Connection Reveal (24.4 -> 32.0 s) ---
        self.next_section("skip_connections")
        # Clear bottom meters and stage label BEFORE skip caption enters (zero overlap!).
        self.play(FadeOut(where_m), FadeOut(what_m), FadeOut(prev_tag), run_time=0.45)

        skip_note = (
            VGroup(
                label("Skip connections:", 21, T.green, bold=True, limit=3.8),
                label("Copy & Concatenate high-res detail along channels", 21, T.white, limit=7.8),
            )
            .arrange(RIGHT, buff=0.16)
            .move_to([0.0, -3.02, 0.0])
        )
        rig.prepare_fixed(skip_note)

        # Pull camera back to elevated hero pose while restoring encoder + decoder.
        rig.move_to(
            ELEVATED_HERO,
            run_time=1.7,
            sfx_whoosh=True,
            whoosh_gain=-21.0,
            added_anims=[
                net.animate_focus(
                    [key for key in net.blocks if not key.startswith("skip_")],
                    active_opacity=0.92,
                    dim_opacity=0.92,
                    include_skips=False,
                ),
                FadeIn(skip_note),
            ],
        )

        # Copy high-res encoder prisms along arched 3D green skip paths (encoder stays lit!).
        cue(self, "pulse", gain=-15.0)
        copy_anims = [
            TransformFromCopy(
                net.blocks[f"enc_{lv}"].prism,
                net.blocks[f"skip_{lv}"].prism,
                path_arc=-0.16,
            )
            for lv in range(len(STAGES))
        ]
        self.play(
            LaggedStart(*(Create(arc) for arc in skip_glow), lag_ratio=0.18),
            LaggedStart(*copy_anims, lag_ratio=0.18),
            run_time=2.2,
        )
        # Send luminous packets traveling across all 3 skip bridges simultaneously.
        cue(self, "resolve", gain=-14.0)
        self.play(
            AnimationGroup(
                *(passing_pulse(p, color=T.green_light, time_width=0.50) for p in net.skip_paths),
                lag_ratio=0.12,
            ),
            run_time=1.5,
        )
        checkpoint(self, "full_3d_u", fixed={"header": header, "skip_note": skip_note}, net=net)

        # Gentle 3B1B-style ambient orbit during reading pause.
        rig.begin_drift(rate=0.065)
        self.wait(max(2.6, 32.0 - self.time))
        rig.stop_drift()
