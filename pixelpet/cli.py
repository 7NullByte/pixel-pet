import sys
from api.pet import build


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 2:
        raise SystemExit("Usage: python -m pixelpet.cli 'user=USERNAME&species=fox' output.svg")
    query, output = args
    svg = build(query)
    with open(output, "w", encoding="utf-8", newline="\n") as file:
        file.write(svg)


if __name__ == "__main__":
    main()
