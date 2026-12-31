"""Convert NIfTI-1 (.nii/.nii.gz) 3D CT and segmentation volumes into compact NPZ assets.

Uses only the Python standard library and NumPy so vizworkspace keeps zero heavy
medical-imaging runtime dependencies.
"""

from __future__ import annotations

import argparse
import gzip
import json
import struct
from pathlib import Path

import numpy as np

_NIFTI_DTYPES: dict[int, type] = {
    2: np.uint8,
    4: np.int16,
    8: np.int32,
    16: np.float32,
    64: np.float64,
    256: np.int8,
    512: np.uint16,
    768: np.uint32,
}

# TotalSegmentator v2 total-task label IDs mapped to a compact 5-class demo palette.
_DEMO_LABEL_REMAP: dict[int, tuple[int, str]] = {
    5: (1, "liver"),
    1: (2, "spleen"),
    2: (3, "kidney"),
    3: (3, "kidney"),
    52: (4, "aorta"),
}


def read_nifti(path: str | Path) -> tuple[np.ndarray, dict]:
    """Read a NIfTI-1 file (.nii or .nii.gz) returning (data_xyz, metadata)."""
    file_path = Path(path)
    if file_path.suffix == ".gz":
        with gzip.open(file_path, "rb") as fh:
            raw = fh.read()
    else:
        raw = file_path.read_bytes()
    if len(raw) < 352:
        raise ValueError(f"File too small to be NIfTI-1: {file_path}")
    sizeof_hdr = struct.unpack("<i", raw[:4])[0]
    if sizeof_hdr == 348:
        endian = "<"
    elif struct.unpack(">i", raw[:4])[0] == 348:
        endian = ">"
    else:
        raise ValueError(f"Unsupported NIfTI header size in {file_path}")

    dim = struct.unpack(endian + "8h", raw[40:56])
    ndim = dim[0]
    shape = tuple(int(d) for d in dim[1 : ndim + 1])
    datatype = struct.unpack(endian + "h", raw[70:72])[0]
    if datatype not in _NIFTI_DTYPES:
        raise ValueError(f"Unsupported NIfTI datatype code: {datatype}")
    pixdim = tuple(float(v) for v in struct.unpack(endian + "8f", raw[76:108])[1 : ndim + 1])
    vox_offset = int(struct.unpack(endian + "f", raw[108:112])[0])
    scl_slope, scl_inter = struct.unpack(endian + "ff", raw[112:120])
    sform_code = int(struct.unpack(endian + "h", raw[254:256])[0])
    srows = [list(struct.unpack(endian + "4f", raw[280 + i * 16 : 296 + i * 16])) for i in range(3)]
    dtype = np.dtype(_NIFTI_DTYPES[datatype]).newbyteorder(endian)
    n_elems = int(np.prod(shape))
    arr = np.frombuffer(raw, dtype=dtype, count=n_elems, offset=vox_offset).reshape(
        shape, order="F"
    )
    arr = arr.copy()
    if scl_slope not in (0.0, 1.0) or scl_inter != 0.0:
        if scl_slope == 0.0:
            scl_slope = 1.0
        arr = arr.astype(np.float32) * np.float32(scl_slope) + np.float32(scl_inter)
    meta = {
        "shape_xyz": list(shape),
        "spacing_xyz_mm": [round(v, 4) for v in pixdim],
        "sform_code": sform_code,
        "srows": [[round(v, 4) for v in row] for row in srows],
        "datatype": datatype,
    }
    return arr, meta


def to_radiological_dhw(volume_xyz: np.ndarray) -> np.ndarray:
    """Convert RAS (X=R, Y=A, Z=S) array to radiological (Z, row=A->P, col=R->L)."""
    # Transpose (X, Y, Z) -> (Z, Y, X), then flip Y (A top) and flip X (patient R on viewer left).
    return np.ascontiguousarray(np.transpose(volume_xyz, (2, 1, 0))[:, ::-1, ::-1])


def remap_labels(mask_dhw: np.ndarray) -> np.ndarray:
    """Map TotalSegmentator class IDs to compact demo classes 0..4."""
    out = np.zeros(mask_dhw.shape, dtype=np.uint8)
    src = np.rint(mask_dhw).astype(np.int32)
    for raw_id, (new_id, _) in _DEMO_LABEL_REMAP.items():
        out[src == raw_id] = new_id
    return out


def prepare_bundle(ct_path: Path, seg_path: Path, out_dir: Path, fast_seg_path: Path | None = None):
    ct_xyz, ct_meta = read_nifti(ct_path)
    seg_xyz, seg_meta = read_nifti(seg_path)
    if ct_xyz.shape != seg_xyz.shape:
        raise ValueError(f"CT shape {ct_xyz.shape} != seg shape {seg_xyz.shape}")

    ct_dhw = np.rint(to_radiological_dhw(ct_xyz)).astype(np.int16)
    seg_dhw = remap_labels(to_radiological_dhw(seg_xyz))

    payload: dict[str, np.ndarray] = {
        "volume_hu": ct_dhw,
        "mask": seg_dhw,
        "liver_mask": (seg_dhw == 1).astype(np.uint8),
        "spacing_dhw_mm": np.array(ct_meta["spacing_xyz_mm"][::-1], dtype=np.float32),
    }
    if fast_seg_path is not None and fast_seg_path.is_file():
        fast_xyz, _ = read_nifti(fast_seg_path)
        if fast_xyz.shape == seg_xyz.shape:
            fast_dhw = remap_labels(to_radiological_dhw(fast_xyz))
            payload["mask_fast"] = fast_dhw

    # Save a compact center-cropped 64x64x16 ROI centered on the liver/abdomen for 3D block demos.
    # Full slice stays intact in volume_hu; roi_* keeps clean powers of 2 for 3D U-Net pooling.
    z_slice = int(np.argmax((seg_dhw == 1).sum(axis=(1, 2))))
    liver_yx = np.argwhere(seg_dhw[z_slice] == 1)
    cy, cx = np.rint(liver_yx.mean(axis=0)).astype(int)
    d_len, h_len, w_len = ct_dhw.shape
    z0 = int(np.clip(z_slice - 8, 0, d_len - 16))
    y0 = int(np.clip(cy - 32, 0, h_len - 64))
    x0 = int(np.clip(cx - 32, 0, w_len - 64))
    payload["roi_hu"] = ct_dhw[z0 : z0 + 16, y0 : y0 + 64, x0 : x0 + 64]
    payload["roi_mask"] = seg_dhw[z0 : z0 + 16, y0 : y0 + 64, x0 : x0 + 64]
    payload["roi_origin_dhw"] = np.array([z0, y0, x0], dtype=np.int32)
    payload["featured_z"] = np.array([z_slice], dtype=np.int32)

    out_dir.mkdir(parents=True, exist_ok=True)
    npz_path = out_dir / "abdomen_ct.npz"
    np.savez_compressed(npz_path, **payload)

    class_names = {
        "0": "background",
        "1": "liver",
        "2": "spleen",
        "3": "kidney",
        "4": "aorta",
    }
    meta = {
        "source_repo": "https://github.com/wasserth/TotalSegmentator",
        "source_files": [ct_path.name, seg_path.name]
        + ([fast_seg_path.name] if fast_seg_path else []),
        "license": "Apache-2.0 (TotalSegmentator reference test files)",
        "citation": "Wasserthal et al. (2023), TotalSegmentator: Robust Segmentation of 104 Anatomic Structures in CT Images, Radiology: Artificial Intelligence",
        "orientation_dhw": "Z (inferior->superior), row (anterior->posterior), col (patient right->left, radiological axial)",
        "shape_dhw": list(ct_dhw.shape),
        "spacing_dhw_mm": [round(float(x), 4) for x in payload["spacing_dhw_mm"]],
        "hu_range": [int(ct_dhw.min()), int(ct_dhw.max())],
        "featured_z": z_slice,
        "roi_origin_dhw": [z0, y0, x0],
        "roi_shape_dhw": list(payload["roi_hu"].shape),
        "classes": class_names,
        "voxel_counts": {class_names[str(k)]: int((seg_dhw == k).sum()) for k in range(5)},
        "source_nifti_ct": ct_meta,
        "source_nifti_seg": seg_meta,
    }
    (out_dir / "metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
    return npz_path, meta


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ct", type=Path, required=True, help="Path to 3D CT .nii.gz")
    parser.add_argument("--seg", type=Path, required=True, help="Path to segmentation .nii.gz")
    parser.add_argument(
        "--fast-seg", type=Path, default=None, help="Optional fast segmentation .nii.gz"
    )
    parser.add_argument("--out", type=Path, default=Path("assets/ct-sample"))
    args = parser.parse_args()
    npz_path, meta = prepare_bundle(args.ct, args.seg, args.out, args.fast_seg)
    print(f"Wrote {npz_path} ({npz_path.stat().st_size / 1024:.1f} KiB)")
    print(
        json.dumps(
            {
                k: meta[k]
                for k in ("shape_dhw", "spacing_dhw_mm", "hu_range", "featured_z", "voxel_counts")
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
