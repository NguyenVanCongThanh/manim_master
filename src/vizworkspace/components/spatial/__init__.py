"""Reusable spatial building blocks (rasters, volumes, overlays, architecture diagrams)."""

from .arch_blocks import TensorBlock, UNetDiagram, block_size_from_shape
from .coords import ImageCoords
from .network3d import PrismBlock3D, UNet3D, volume_dims_from_shape
from .raster import ColorbarScale, ImageRaster, RasterStack, ZoomLocator, to_uint8_rgb
from .segmentation import ErrorMapView, SegmentationOverlay, SplitCompareRaster, compose_overlay_rgb
from .volume import VolumeSliceStack, VoxelGrid3D

__all__ = [
    "ColorbarScale",
    "ErrorMapView",
    "ImageCoords",
    "ImageRaster",
    "PrismBlock3D",
    "RasterStack",
    "SegmentationOverlay",
    "SplitCompareRaster",
    "TensorBlock",
    "UNet3D",
    "UNetDiagram",
    "VolumeSliceStack",
    "VoxelGrid3D",
    "ZoomLocator",
    "block_size_from_shape",
    "compose_overlay_rgb",
    "to_uint8_rgb",
    "volume_dims_from_shape",
]
