import numpy as np
import pytest
from manim import OUT, tempconfig

from vizworkspace.choreography.network import copy_along_skip, expand_feature_map, route_skip_arc
from vizworkspace.components.operators import (
    SlidingWindow3DSpec,
    TransposeWindowSpec,
    output_shape_3d,
    transpose_output_shape,
    window_positions_3d,
)
from vizworkspace.components.spatial import (
    ErrorMapView,
    SegmentationOverlay,
    SplitCompareRaster,
    TensorBlock,
    UNetDiagram,
    VolumeSliceStack,
    VoxelGrid3D,
)
from vizworkspace.design.colormaps import blend_overlay, map_labels
from vizworkspace.domains.cv import (
    avg_pool3d,
    binary_cross_entropy,
    center_crop_nd,
    class_balance,
    concat_channels,
    confusion_regions,
    contour_mask,
    conv1x1_3d,
    conv3d_multi,
    conv_transpose3d,
    convolve3d,
    correlate3d,
    dice_score,
    extract_multiplanar,
    iou_score,
    load_ct_sample,
    max_pool3d,
    nearest_upsample3d,
    relu,
    sigmoid,
    sobel_kernels_3d,
    soft_dice_loss,
    softmax,
    synthetic_ct_phantom,
    trilinear_upsample3d,
    window_hu,
)


def test_label_mapping_and_overlay():
    labels = np.array([[0, 1], [2, 3]], dtype=np.uint8)
    rgb = map_labels(labels)
    assert rgb.shape == (2, 2, 3) and rgb.dtype == np.uint8
    assert not np.array_equal(rgb[0, 1], rgb[1, 0])
    base = np.full((2, 2, 3), 100, dtype=np.uint8)
    blended = blend_overlay(base, labels, alpha=0.5)
    # Background pixel (0) remains untouched.
    np.testing.assert_array_equal(blended[0, 0], base[0, 0])
    assert not np.array_equal(blended[0, 1], base[0, 1])


def test_3d_sliding_window_and_transpose_specs():
    assert output_shape_3d((6, 7, 8), (3, 3, 3), stride=1, padding=0) == (4, 5, 6)
    assert output_shape_3d((6, 7, 8), (3, 3, 3), stride=1, padding=1) == (6, 7, 8)
    assert output_shape_3d((8, 8, 8), (2, 2, 2), stride=2, padding=0) == (4, 4, 4)

    spec = SlidingWindow3DSpec((4, 5, 6), (2, 3, 2), stride=(1, 2, 1), padding=(0, 1, 0))
    positions = list(window_positions_3d(spec))
    assert len(positions) == int(np.prod(spec.out_shape))
    assert len(spec.taps(0, 0, 0)) == 2 * 3 * 2

    # Transposed conv overlap map exposes checkerboard overlap for k=3, s=2 vs clean k=2, s=2.
    assert transpose_output_shape((2, 2, 2), (2, 2, 2), stride=2) == (4, 4, 4)
    clean_t = TransposeWindowSpec((2, 2), (2, 2), stride=2)
    assert np.all(clean_t.overlap_map() == 1)
    checker_t = TransposeWindowSpec((2, 2), (3, 3), stride=2, padding=0)
    assert checker_t.overlap_map().max() > 1


def test_conv3d_vs_correlate3d_independent_loop():
    vol = np.arange(1, 1 + 3 * 4 * 5, dtype=float).reshape(3, 4, 5)
    # Asymmetric 3D kernel exposes any axis flip or transpose mistake.
    kernel = np.arange(-12, 12, dtype=float).reshape(2, 3, 4)
    corr = correlate3d(vol, kernel, stride=1, padding=0)
    conv = convolve3d(vol, kernel, stride=1, padding=0)
    assert corr.shape == conv.shape == (2, 2, 2)
    assert not np.allclose(corr, conv)
    for oz, oy, ox in np.ndindex(corr.shape):
        exp_corr = sum(
            vol[oz + kz, oy + ky, ox + kx] * kernel[kz, ky, kx]
            for kz in range(2)
            for ky in range(3)
            for kx in range(4)
        )
        exp_conv = sum(
            vol[oz + kz, oy + ky, ox + kx] * kernel[1 - kz, 2 - ky, 3 - kx]
            for kz in range(2)
            for ky in range(3)
            for kx in range(4)
        )
        assert corr[oz, oy, ox] == pytest.approx(exp_corr)
        assert conv[oz, oy, ox] == pytest.approx(exp_conv)

    gz, gy, gx = sobel_kernels_3d()
    assert gz.shape == gy.shape == gx.shape == (3, 3, 3)


def test_multi_channel_pool_upsample_transpose_crop_concat():
    x = np.arange(2 * 4 * 4 * 4, dtype=float).reshape(2, 4, 4, 4)
    w = np.ones((3, 2, 3, 3, 3), dtype=float) * 0.1
    b = np.array([1.0, -1.0, 0.5])
    y = conv3d_multi(x, w, bias=b, padding=1)
    assert y.shape == (3, 4, 4, 4)

    pooled = max_pool3d(y, kernel_size=2, stride=2)
    assert pooled.shape == (3, 2, 2, 2)
    avg = avg_pool3d(np.ones((2, 4, 4, 4)), kernel_size=2, stride=2)
    np.testing.assert_allclose(avg, 1.0)

    up_nn = nearest_upsample3d(pooled, scale_factor=2)
    assert up_nn.shape == (3, 4, 4, 4)
    up_tri = trilinear_upsample3d(pooled, (4, 4, 4))
    assert up_tri.shape == (3, 4, 4, 4)
    assert np.isfinite(up_tri).all()

    small = np.array([[[1.0, 2.0], [3.0, 4.0]], [[5.0, 6.0], [7.0, 8.0]]])
    kt = np.ones((2, 2, 2), dtype=float)
    up_t = conv_transpose3d(small, kt, stride=2)
    assert up_t.shape == (4, 4, 4)
    # Non-overlapping 2x2x2 kernel with ones equals nearest-neighbor repeat.
    np.testing.assert_allclose(up_t, nearest_upsample3d(small, 2))

    # Verify conv_transpose3d is the exact adjoint of correlate3d (no bias).
    rng = np.random.default_rng(7)
    u = rng.normal(size=(2, 3, 3))
    v = rng.normal(size=(4, 6, 6))
    k = rng.normal(size=(2, 2, 2))
    lhs = float(np.sum(conv_transpose3d(u, k, stride=2) * v))
    rhs = float(np.sum(u * correlate3d(v, k, stride=2)))
    assert lhs == pytest.approx(rhs)

    cropped = center_crop_nd(y, (2, 2, 2))
    assert cropped.shape == (3, 2, 2, 2)
    joined = concat_channels(cropped, pooled, axis=0)
    assert joined.shape == (6, 2, 2, 2)
    head = conv1x1_3d(joined, np.ones((2, 6)) * 0.5, bias=[0.0, 1.0])
    assert head.shape == (2, 2, 2, 2)
    assert np.all(relu(np.array([-2.0, 0.0, 3.0])) == [0.0, 0.0, 3.0])
    assert sigmoid(0.0) == pytest.approx(0.5)
    np.testing.assert_allclose(softmax(head, axis=0).sum(axis=0), 1.0)


def test_medical_ct_and_real_bundle():
    phantom, mask = synthetic_ct_phantom((8, 12, 12))
    assert phantom.shape == mask.shape == (8, 12, 12)
    assert mask.sum() > 0
    win = window_hu(phantom, "abdomen")
    assert 0.0 <= win.min() <= win.max() <= 1.0
    views = extract_multiplanar(phantom, 4, 6, 6)
    assert views["axial"].shape == (12, 12)
    assert views["coronal"].shape == (8, 12)
    assert views["sagittal"].shape == (8, 12)

    bundle = load_ct_sample()
    assert bundle["volume_hu"].shape == bundle["mask"].shape
    assert bundle["roi_hu"].shape == (16, 64, 64)
    dice = dice_score(bundle["mask_fast"] == 1, bundle["mask"] == 1)
    assert 0.9 < dice <= 1.0


def test_metrics_and_contours():
    gt = np.zeros((6, 6), dtype=np.uint8)
    gt[1:5, 1:5] = 1
    pred = np.zeros((6, 6), dtype=np.uint8)
    pred[1:5, 2:6] = 1
    # Intersection = 12, GT = 16, Pred = 16, Union = 20
    assert iou_score(pred, gt) == pytest.approx(12 / 20)
    assert dice_score(pred, gt) == pytest.approx(24 / 32)
    assert 0.0 <= soft_dice_loss(pred.astype(float), gt.astype(float)) <= 1.0
    assert binary_cross_entropy(gt.astype(float), gt.astype(float)) < 1e-5
    reg = confusion_regions(pred, gt)
    assert int((reg == 1).sum()) == 12
    assert int((reg == 2).sum()) == 4
    assert int((reg == 3).sum()) == 4
    edge = contour_mask(gt)
    assert int(edge.sum()) == 12
    bal = class_balance(gt)
    assert bal["foreground"] == 16 and bal["total"] == 36


def test_new_spatial_and_network_components(tmp_path):
    with tempconfig({"media_dir": str(tmp_path)}):
        vol, mask = synthetic_ct_phantom((6, 10, 12))
        stack = VolumeSliceStack(window_hu(vol, "abdomen"), slice_indices=[0, 2, 4], pitch=0.1)
        assert len(stack.slices) == 3
        assert stack.highlight_frame(1).width > stack.slice_width
        assert stack.depth_order(OUT * 10) == [0, 1, 2]
        assert stack.apply_depth_order(-OUT * 10) == [2, 1, 0]
        assert len(stack.separate(0.2)) == 3

        cube = VoxelGrid3D((3, 3, 3), voxel_size=0.25, gap=0.04)
        assert cube.voxel(1, 1, 1) is not None
        cube.set_voxel_style([(0, 0, 0), (1, 1, 1)], color="#4ADE80", opacity=0.9)

        ov = SegmentationOverlay(window_hu(vol[3], "abdomen"), mask[3], pitch=0.2, contour=True)
        ov.set_mask(mask[2], alpha=0.6)
        err = ErrorMapView(window_hu(vol[3], "abdomen"), mask[2], mask[3], pitch=0.2)
        assert err.legend().width > 0
        cmp = SplitCompareRaster(ov.render_rgb(), err.render_rgb(), pitch=0.2, split=0.5)
        assert cmp.animate_split(0.8) is not None

        b1 = TensorBlock(0.4, 1.2, 0.3, title="C=16", subtitle="8×16×16")
        b2 = TensorBlock(0.6, 0.8, 0.2, title="C=32", subtitle="4×8×8")
        assert route_skip_arc(b1, b2) is not None
        assert copy_along_skip(b1, b2) is not None
        assert expand_feature_map(b2, b1) is not None

        diag = UNetDiagram(
            stages=[(16, 16, 64, 64), (32, 8, 32, 32), (64, 4, 16, 16)],
            bottleneck=(128, 2, 8, 8),
        )
        assert "bottleneck" in diag.blocks and "skip_0" in diag.blocks
        diag.focus_only(["enc_0", "skip_0", "dec_0"])
