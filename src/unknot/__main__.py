import argparse
import logging
import pickle

from . import graph, gui, parse


def main():
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO if args.verbose else logging.WARNING)
    args.func(args)


def main_show(args):
    puzzle = parse.load(args.file)
    visual = gui.Matplotlib()
    visual.show(puzzle, args.file)


def main_enumerate(args):
    puzzle = parse.load(args.infile)
    statespace = graph.graph(puzzle)
    with open(args.outfile, "wb") as fp:
        pickle.dump(statespace, fp)


def main_graph(args):
    with open(args.file, "rb") as fp:
        statespace = pickle.load(fp)
    visual = gui.NetworkX()
    visual.show(statespace)


# main unknot parser
parser = argparse.ArgumentParser(
    prog="unknot", description="Toolkit for analyzing mechanical disassembly puzzles"
)
parser.add_argument(
    "-v", "--verbose", action="store_true", help="enable verbose output"
)
subparsers = parser.add_subparsers(title="subcommands", required=True)

# show subcommand parser
parser_show_msg = "visualize a puzzle"
parser_show = subparsers.add_parser(
    "show",
    description=parser_show_msg.capitalize(),
    help=parser_show_msg,
)
parser_show.add_argument("file", help="a json puzzle file")
parser_show.set_defaults(func=main_show)

# enumerate subcommand parser
parser_enumerate_msg = "enumerate the state space of a puzzle"
parser_enumerate = subparsers.add_parser(
    "enumerate",
    description=parser_enumerate_msg.capitalize(),
    help=parser_enumerate_msg,
)
parser_enumerate.add_argument("infile", help="an input json puzzle file")
parser_enumerate.add_argument("outfile", help="an ouput pickle state space file")
parser_enumerate.set_defaults(func=main_enumerate)

# graph subcommand parser
parser_graph_msg = "visualize a graph of the state space of a puzzle"
parser_graph = subparsers.add_parser(
    "graph",
    description=parser_graph_msg.capitalize(),
    help=parser_graph_msg,
)
parser_graph.add_argument("file", help="a pickle state space file")
parser_graph.set_defaults(func=main_graph)


if __name__ == "__main__":
    main()
