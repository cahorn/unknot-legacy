import abc

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np


class Visualizer(abc.ABC):
    @abc.abstractmethod
    def show(self):
        pass


class Matplotlib(Visualizer):
    def show(self, puzzle, title=None):
        # Initialize a figure with a 3d plot
        fig = plt.figure()
        if title is not None:
            fig.suptitle(title)
        ax = fig.add_subplot(projection="3d")
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        ax.set_zlabel("z")
        # Determine which voxels are filled by the puzzle
        puzzle = puzzle.asarray()
        voxels = puzzle >= 0
        # Get the default color cycler and color each piece a different color
        prop_cycle = plt.rcParams["axes.prop_cycle"]
        colors = prop_cycle.by_key()["color"]
        facecolors = np.vectorize(lambda i: colors[i + 1])(puzzle)
        # Plot and show the puzzle
        ax.voxels(voxels, facecolors=facecolors, edgecolor="black")
        ax.set_aspect("equal")
        plt.show()


class NetworkX(Visualizer):
    def show(self, graph):
        nx.draw_networkx(graph, with_labels=False, node_size=50)
        plt.show()
