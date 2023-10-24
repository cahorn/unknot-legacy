import json

import numpy as np

from . import puzzle


def load(filename):
    with open(filename) as puzzle_file:
        data = json.load(puzzle_file)
    return puzzle_from_builtins(data)


def puzzle_from_builtins(data):
    pieces = [piece_from_builtins(p) for p in data.get("pieces")]
    if data.get("offsets") is None:
        return puzzle.Puzzle(pieces)
    else:
        offsets = np.array(data["offsets"], dtype=puzzle.DTYPE_OFFSET)
        return puzzle.Puzzle(pieces, offsets)


def piece_from_builtins(data):
    if data.get("type") == "sparse":
        offsets = np.array(data.get("data"), dtype=puzzle.DTYPE_OFFSET)
        return piece_from_sparse(offsets)
    else:
        raise ValueError(f"no valid datatype: {data}")
    pass


def piece_from_sparse(offsets):
    puzzle.validate_offsets(offsets, only_positive=True)
    shape = offsets.max(axis=0) + 1
    piece = np.zeros(shape, dtype=puzzle.DTYPE_PIECE)
    for index in offsets:
        piece[*index] = True
    return piece
