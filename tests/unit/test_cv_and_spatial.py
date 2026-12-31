import numpy as np
import pytest
from manim import OUT, Scene, tempconfig

from vizworkspace.components.cv import (
    convolve2d,
    correlate2d,
    sample_edge_image,
    sobel_kernels,
)
from vizworkspace.components.math.grid import IndexedGrid
from vizworkspace.components.math.tensor import TensorStack
from vizworkspace.components.operators import SlidingWindowSpec, output_shape, window_positions
from vizworkspace.components.spatial import (
    ColorbarScale,
    ImageCoords,
    ImageRaster,
    RasterStack,
    ZoomLocator,
)
from vizworkspace.design.colormaps import contrast_ratio, map_values
from vizworkspace.design.theme import label
from vizworkspace.qa.checkpoints import checkpoint


def test_image_coords_asymmetric():
    coords = ImageCoords(rows=4, cols=6, pitch=0.5, center=(1.0, -0.5, 0.0))
    assert coords.width == pytest.approx(3.0)
    assert coords.height == pytest.approx(2.0)
    tl = coords.pixel_center(0, 0)
    tr = coords.pixel_center(0, 5)
    bl = coords.pixel_center(3, 0)
    assert tl[0] < tr[0] and tl[1] > bl[1]
    assert coords.patch_size(3, 2) == pytest.approx((1.0, 1.5))
    with pytest.raises(IndexError):
        coords.pixel_center(4, 0)


def test_colormaps_and_contrast():
    data = np.array([[-4.0, 0.0], [2.0, 4.0]])
    gray = map_values(data, mode="gray")
    seq = map_values(data, mode="sequential")
    div = map_values(data, mode="diverging")
    for img in (gray, seq, div):
        assert img.shape == (2, 2, 3) and img.dtype == np.uint8
    assert contrast_ratio("#FFFFFF", "#000000") == pytest.approx(21.0, abs=0.1)
    assert not np.array_equal(div[0, 0], div[1, 1])
    with pytest.raises(ValueError, match="NaN"):
        map_values(np.array([[np.nan, 0.0]]))


def test_sliding_window_and_cv_ops():
    # Asymmetric image & asymmetric kernel expose transpose or flip bugs.
    img = np.arange(1, 21, dtype=float).reshape(4, 5)
    kernel = np.array([[1, 2, 0], [-1, 0, 3]])
    assert output_shape((4, 5), (2, 3), stride=1, padding=0, dilation=1) == (3, 3)
    assert output_shape((4, 5), (2, 3), stride=2, padding=1, dilation=1) == (3, 3)
    spec = SlidingWindowSpec((4, 5), (2, 3), stride=1, padding=1, dilation=1)
    positions = list(window_positions(spec))
    assert len(positions) == spec.out_shape[0] * spec.out_shape[1]
    taps = spec.taps(0, 0)
    assert any(is_pad for _, _, is_pad in taps)

    corr = correlate2d(img, kernel)
    conv = convolve2d(img, kernel)
    assert corr.shape == conv.shape == (3, 3)
    assert not np.allclose(corr, conv)
    # Cross-correlation at (0, 0) vs independent loop:
    expected = sum(img[r, c] * kernel[r, c] for r in range(2) for c in range(3))
    assert corr[0, 0] == pytest.approx(expected)
    # Sobel Gx is antisymmetric under 180-degree rotation.
    sample = sample_edge_image(10)
    gx, _ = sobel_kernels()
    np.testing.assert_allclose(correlate2d(sample, gx), -convolve2d(sample, gx))


def test_spatial_and_grid_components(tmp_path):
    with tempconfig({"media_dir": str(tmp_path)}):
        arr = sample_edge_image(10)
        raster = ImageRaster(arr, pitch=0.3, colormap="gray", vmin=0, vmax=9)
        patch = raster.extract_numeric_patch(4, 4, 3, 3, size=20, renderer="text")
        np.testing.assert_allclose(
            patch.cell(1, 1).get_center(), raster.pixel_center(5, 5), atol=1e-6
        )
        locator = ZoomLocator(raster, 4, 4, 3, 3, width=1.2)
        assert locator.move_focus(2, 2, 3, 3) is not None
        bar = ColorbarScale(-28, 28, mode="diverging", title="Gx")
        assert bar.width > 0

        padded = IndexedGrid(
            [[0, 1], [2, 3]],
            pitch=0.6,
            size=20,
            brackets=False,
            renderer="text",
            fills=[["#112233", "#445566"], ["#778899", "#AABBCC"]],
            padding_mask=[[True, False], [False, False]],
        )
        assert len(padded.ghost_borders) == 1

        stack = RasterStack(np.stack([arr, arr * 0.5]), pitch=0.25, spacing=0.6)
        assert stack.depth_order([0, 0, 5]) == [1, 0]
        assert stack.depth_order([0, 0, -5]) == [0, 1]

        tstack = TensorStack(np.arange(16).reshape(2, 2, 4), ["#ffffff", "#00ffff"])
        assert tstack.depth_order(OUT * 10) == [1, 0]


def test_shrink_warning_in_checkpoint(tmp_path, monkeypatch):
    monkeypatch.setenv("VIZ_LAYOUT", str(tmp_path / "layout.json"))
    with tempconfig({"media_dir": str(tmp_path)}):
        scene = Scene()
        tiny = label("A very long label that definitely exceeds limit", 32, limit=2.0)
        assert hasattr(tiny, "_viz_shrunk")
        checkpoint(scene, "shrink", fixed={"tiny": tiny})
        assert scene.pose_records[0]["text_warnings"][0]["group"] == "tiny"


@pytest.mark.parametrize("stride,padding,dilation", [(1, 0, 1), (2, 1, 2), (2, 3, 1), (1, 2, 3)])
@pytest.mark.parametrize("flip", [True, False])
def test_filter_geometry(stride, padding, dilation, flip):
    a = np.arange(35).reshape(5, 7)
    k = np.array([[2, 1, 0], [3, -1, 4]])
    spec = SlidingWindowSpec(a.shape, k.shape, stride, padding, dilation)
    actual = (convolve2d if flip else correlate2d)(
        a, k, stride=stride, padding=padding, dilation=dilation
    )
    assert spec.out_shape == actual.shape
    for r, c in np.ndindex(actual.shape):
        total = 0
        for u, v in np.ndindex(k.shape):
            i, j = r * stride - padding + u * dilation, c * stride - padding + v * dilation
            if 0 <= i < 5 and 0 <= j < 7:
                total += a[i, j] * (k[1 - u, 2 - v] if flip else k[u, v])
        assert total == actual[r, c]
        assert spec.origin(r, c) == spec.taps(r, c)[0][0]
    np.testing.assert_equal(
        correlate2d(a, k, padding=1, pad_mode="reflect"),
        correlate2d(np.pad(a, 1, mode="reflect"), k),
    )


def test_invalid_parameters():
    from vizworkspace.components.spatial import to_uint8_rgb

    for bad in (1.5, True, 0, -1, np.nan):
        with pytest.raises(ValueError):
            SlidingWindowSpec((3, 4), (2, 2), stride=bad)
    with pytest.raises(ValueError):
        ImageCoords(1, 2, np.nan)
    with pytest.raises(ValueError):
        correlate2d([[1]], np.empty((0, 1)))
    with pytest.raises(ValueError):
        to_uint8_rgb(np.full((1, 1, 3), 2.0))
    assert to_uint8_rgb(np.ones((1, 1, 3), dtype=int)).max() == 1
    assert to_uint8_rgb(np.ones((1, 1, 3), dtype=float)).max() == 255


def test_scale_and_update(tmp_path):
    from vizworkspace.design.scales import ColorScale

    with tempconfig({"media_dir": str(tmp_path)}):
        data = np.array([[0, 4], [8, 9]])
        obj = ImageRaster(data, pitch=1, pixel_scale=2)
        obj.shift(OUT).scale(1.2)
        assert obj.current_coords().pitch == pytest.approx(1.2)
        patch = obj.extract_numeric_patch(0, 1, 1, 1)
        assert patch.slot(0, 0).get_fill_color().to_hex().upper() == "#717171"
        with pytest.raises(IndexError):
            obj.extract_numeric_patch(-2, 0, 1, 1)
        with pytest.raises(IndexError):
            obj.patch_frame(-1, 0, 2, 2)
        obj.patch_frame(-1, 0, 2, 2, allow_padding=True)
        old = obj.image.pixel_array.copy()
        data[:] = 0
        obj.update_values(data)
        assert obj.data.max() == 9
        np.testing.assert_equal(old, obj.image.pixel_array)
        obj.set_values(data)
        assert not obj.image.pixel_array[:, :, :3].any()
        anim = obj.reveal_values(np.full_like(data, 9))
        anim.begin()
        anim.interpolate(0.4)
        assert not obj.data.any()
        anim.finish()
        assert obj.data.min() == 9
        assert obj.image.pixel_array[:, :, :3].min() == 255
        stack = np.array([[[0, 1]], [[0, 100]]])
        assert RasterStack(stack)[0].vmax == 100
        assert RasterStack(stack, per_channel=True)[0].vmax == 1
        scale = ColorScale.resolve([-3, 8], "diverging")
        assert scale.ticks == (-8, 0, 8)
        assert ColorbarScale(scale).width > 0
        np.testing.assert_equal(scale.rgb([[0]]), map_values([[0]], "diverging"))
        obj.rotate(0.5)
        with pytest.raises(ValueError):
            obj.current_coords()
