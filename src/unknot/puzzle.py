import collections
import itertools

import numpy as np

DTYPE_OFFSET = np.dtype(int)
DTYPE_PIECE = np.dtype(bool)
DTYPE_PUZZLE = np.dtype("b")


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
        return self.assemble()[0]

    def assemble(self):
        puzzle = np.full(self.shape, -1, dtype=DTYPE_PUZZLE)
        collisions = collections.defaultdict(set)
        # Iterate over pieces and offsets, enumerating corresponding indices
        for index, (piece, offset) in enumerate(zip(self.pieces, self.offsets)):
            # For each piece, construct a bbox for locating the piece in the puzzle
            ranges = zip(self.origin + offset, self.origin + offset + piece.shape)
            bbox = tuple([slice(start, stop) for start, stop in ranges])
            # Record any collisions with other pieces already located in the puzzle
            for collision in np.unique(puzzle[bbox][piece]):
                if collision >= 0:
                    collisions[index].add(collision)
                    collisions[collision].add(index)
            # Copy the piece into the larger puzzle
            puzzle[bbox][piece] = index
        return puzzle, collisions

    def collisions(self):
        return self.assemble()[1]

    def neighbors(self):
        neighbors = []
        # Construct the powerset of all possible subsets of pieces
        indices = list(range(1, len(self.offsets)))
        combos = [itertools.combinations(indices, n + 1) for n in range(len(indices))]
        powerset = itertools.chain.from_iterable(combos)
        # Iterate over the Cartesian product of piece subsets, 3 axes, and 2 directions
        for pieces, axis, delta in itertools.product(powerset, range(3), [-1, 1]):
            # Create a new neighbor by moving pieces along that axis in that direction
            new_offsets = self.offsets.copy()
            new_offsets[tuple((pieces, (axis,) * len(pieces)))] += delta
            neighbor = Puzzle(self.pieces, new_offsets)
            # Collect neighbors that are valid, with no collisions between pieces
            if not neighbor.collisions():
                neighbors.append(neighbor)
        return neighbors


def validate_offsets(offsets, only_positive=False):
    if offsets.dtype != DTYPE_OFFSET:
        raise ValueError(f"offsets must have dtype {DTYPE_OFFSET}: {offsets.dtype}")
    if len(offsets.shape) != 2 or offsets.shape[1] != 3:
        raise ValueError(f"offsets must have a shape of (?, 3): {offsets.shape}")
    if only_positive and offsets.min() < 0:
        raise ValueError(f"negative offsets are not allowed: {offsets.min()}")
