"""Entry point of the `dev` tool. Needs Python 3.11 or newer and nothing else."""
import sys

if sys.version_info < (3, 11):
    sys.exit(f"dev needs Python 3.11 or newer, this is {sys.version.split()[0]}. Set DEV_PYTHON to a newer one.")
sys.dont_write_bytecode = True

from devtool.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
