import argparse

from . import gui, parse


def main():
    args = parser.parse_args()
    args.func(args)


def main_show(args):
    puzzle = parse.load(args.file)
    visual = gui.Matplotlib()
    visual.show(puzzle, args.file)


# main unknot parser
parser = argparse.ArgumentParser(
    prog="unknot", description="Toolkit for analyzing mechanical disassembly puzzles"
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


if __name__ == "__main__":
    main()
