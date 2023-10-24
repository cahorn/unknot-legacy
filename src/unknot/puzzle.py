import numpy as np

DTYPE_OFFSET = np.dtype(int)
DTYPE_PIECE = np.dtype(bool)
DTYPE_PUZZLE = np.dtype("B")


class Puzzle:
    def __init__(self, pieces, offsets=None):
        self.pieces = pieces
        if offsets is None or len(offsets) == 0:
            self.offsets = np.zeros((len(pieces), 3), dtype=DTYPE_OFFSET)
        else:
            validate_offsets(offsets)
            self.offsets = self._pad_offsets(offsets, len(pieces))

    @staticmethod
    def _pad_offsets(offsets, length, above=False):
        validate_offsets(offsets)
        padding = np.zeros((length - len(offsets), 3), dtype=DTYPE_OFFSET)
        return np.vstack((offsets, padding) if not above else (padding, offsets))

    @property
    def bounds(self):
        return (self.minimum, self.maximum)

    @property
    def minimum(self):
        return self.offsets.min(axis=0)

    @property
    def maximum(self):
        shapes = np.vstack([p.shape for p in self.pieces])
        return (self.offsets + shapes).max(axis=0)

    @property
    def origin(self):
        return -self.minimum

    @property
    def shape(self):
        return self.maximum - self.minimum

    def asarray(self):
        array = np.zeros(self.shape, dtype=DTYPE_PUZZLE)
        for index, (piece, offset) in enumerate(zip(self.pieces, self.offsets)):
            ranges = zip(self.origin + offset, self.origin + offset + piece.shape)
            slices = tuple([slice(start, stop) for start, stop in ranges])
            array[slices][piece] = index + 1
        return array


def validate_offsets(offsets, only_positive=False):
    if offsets.dtype != DTYPE_OFFSET:
        raise ValueError(f"offsets must have dtype {DTYPE_OFFSET}: {offsets.dtype}")
    if len(offsets.shape) != 2 or offsets.shape[1] != 3:
        raise ValueError(f"offsets must have a shape of (?, 3): {offsets.shape}")
    if only_positive and offsets.min() < 0:
        raise ValueError(f"negative offsets are not allowed: {offsets.min()}")
