import logging

import networkx as nx

log = logging.getLogger(__name__)


def graph(puzzle):
    def build_graph(puzzle):
        graph.add_edges_from((puzzle, neighbor) for neighbor in puzzle.neighbors())

    graph = nx.Graph()
    traverse(puzzle, build_graph)
    return graph


def traverse(puzzle, visitor=None):
    frontier = {puzzle}
    visited = set()
    while frontier:
        puzzle = frontier.pop()
        log.info(f"Frontier size: {len(frontier)}")
        log.info(f"States visited: {len(visited)}")
        log.info(f"Examining puzzle with hash: {hash(puzzle)}")
        if visitor:
            visitor(puzzle)
        visited.add(puzzle)
        for neighbor in puzzle.neighbors():
            if neighbor not in visited:
                log.info(f"Discovered new neighbor with hash: {hash(neighbor)}")
                frontier.add(neighbor)
