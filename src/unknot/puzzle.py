import collections
import itertools
import math

import networkx as nx
import numpy as np

DTYPE_OFFSET = np.dtype(int)
DTYPE_PIECE = np.dtype(bool)
DTYPE_PUZZLE = np.dtype("b")


class Puzzle:
    def __init__(self, pieces, offsets=None):
        self.pieces = pieces
        if offsets is None or len(offsets) == 0:
            self.offsets = np.zeros((len(self), 3), dtype=DTYPE_OFFSET)
        else:
            validate_offsets(offsets)
            self.offsets = offsets
            self._pad_offsets()
            self._normalize_offsets()

    def _normalize_offsets(self):
        first = self.offsets[0]
        correction = np.vstack(list(itertools.repeat(-first, len(self))))
        self.offsets = self.offsets + correction

    def _pad_offsets(self):
        padding = np.zeros((len(self) - len(self.offsets), 3), dtype=DTYPE_OFFSET)
        self.offsets = np.vstack((self.offsets, padding))

    def __hash__(self):
        return hash((tuple(p.tobytes() for p in self.pieces), self.offsets.tobytes()))

    def __len__(self):
        return len(self.pieces)

    def __eq__(self, other):
        return all(
            np.all(s == o) for s, o in zip(self.pieces, other.pieces, strict=True)
        ) and np.all(self.offsets == other.offsets)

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
        array = np.full(self.shape, -1, dtype=DTYPE_PUZZLE)
        # Iterate over pieces and offsets, enumerating corresponding indices
        for index, (piece, offset) in enumerate(zip(self.pieces, self.offsets)):
            # For each piece, construct a bbox for locating the piece in the puzzle
            ranges = zip(self.origin + offset, self.origin + offset + piece.shape)
            bbox = tuple([slice(start, stop) for start, stop in ranges])
            # Copy the piece into the larger puzzle
            array[bbox][piece] = index
        return array

    def disassemblies(self):
        return [disassembly for disassembly in self._valid_moves()]

    def neighbors(self):
        neighbors = []
        disassemblies = self.disassemblies()
        for pieces, axis in self._valid_moves(1):
            if (pieces, axis) in disassemblies:
                continue
            new_offsets = self.offsets.copy()
            new_offsets[(pieces, (axis,) * len(pieces))] += 1
            neighbors.append(Puzzle(self.pieces, new_offsets))
        return neighbors

    def _collisions(self, axis, delta=math.inf):
        def collisions1d(pieces):
            result = collections.defaultdict(set)
            # Iterate through the pieces, tracking the space to the previous piece
            previous, space = None, 0
            for current in pieces:
                # Count up empty space during iteration
                if current < 0:
                    space += 1
                else:
                    # Record a collision if the space between pieces is less than delta
                    if previous is not None and current != previous and space < delta:
                        result[previous].add(current)
                    previous, space = current, 0
            return result

        # Sweep the puzzle along the selected axis, then aggregate all found collisions
        collisions = np.apply_along_axis(collisions1d, axis, self.asarray()).flatten()
        return {k: set.union(*[c[k] for c in collisions]) for k in range(len(self))}

    def _valid_moves(self, delta=math.inf):
        def inverted(dict):
            inverted = collections.defaultdict(set)
            for k, v in dict.items():
                inverted[v].add(k)
            return inverted

        moves = []
        for axis in range(3):
            # Construct a directed collision graph
            collisions = nx.DiGraph()
            collisions.add_nodes_from(range(len(self)))
            collisions.add_edges_from(
                (a, b) for a, s in self._collisions(axis, delta).items() for b in s
            )
            # Group pieces that must move together based on collision dependencies
            groups = nx.condensation(collisions)
            if groups.order() > 1:
                # Find the smallest subgroups of all pieces that can move immediately
                leaves = list(filter(lambda n: not groups.out_edges(n), groups))
                pieces_of = inverted(groups.graph["mapping"])
                moves.extend((tuple(pieces_of[leaf]), axis) for leaf in leaves)
        return moves


def validate_offsets(offsets, only_positive=False):
    if offsets.dtype != DTYPE_OFFSET:
        raise ValueError(f"offsets must have dtype {DTYPE_OFFSET}: {offsets.dtype}")
    if len(offsets.shape) != 2 or offsets.shape[1] != 3:
        raise ValueError(f"offsets must have a shape of (?, 3): {offsets.shape}")
    if only_positive and offsets.min() < 0:
        raise ValueError(f"negative offsets are not allowed: {offsets.min()}")
