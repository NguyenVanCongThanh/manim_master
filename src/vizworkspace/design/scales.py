"""Resolved numeric domains shared by rasters, patches and legends."""

from dataclasses import dataclass

import numpy as np

from .colormaps import map_values


@dataclass(frozen=True)
class ColorScale:
    low: float
    high: float
    mode: str = "gray"

    def __post_init__(self):
        if (
            self.mode not in ("gray", "sequential", "diverging")
            or not np.isfinite([self.low, self.high]).all()
            or self.low > self.high
        ):
            raise ValueError("Invalid color scale")
        if self.mode == "diverging" and self.low != -self.high:
            raise ValueError("Use a symmetric diverging scale")

    @classmethod
    def resolve(cls, values, mode="gray", vmin=None, vmax=None):
        arr = np.asarray(values)
        if mode == "diverging":
            bound = (
                max(abs(float(vmin or 0)), abs(float(vmax or 0)))
                if vmin is not None or vmax is not None
                else float(np.max(np.abs(arr.astype(float))))
            )
            return cls(-bound, bound, mode)
        return cls(
            float(arr.min() if vmin is None else vmin),
            float(arr.max() if vmax is None else vmax),
            mode,
        )

    @property
    def ticks(self):
        return self.low, (self.low + self.high) / 2, self.high

    def rgb(self, data):
        return map_values(data, self.mode, self.low, self.high)
