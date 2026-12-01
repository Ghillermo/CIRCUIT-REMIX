"""Circuit Remix Alpha 0.17S (MIT): Alpha 0.17 without the functions that create, change or delete files on the card by themselves (project copy
sesscopy, pack delete pkdel, sample copy smpcopy, the project's synth sounds projsnd, the extra automation lanes xlanes, pattern restore's
card read is a read only and stays; the nosd option), so without the pack's patches either (rpatch: they write the pack's patch bank and need
projsnd; OPT nopatch) (the marker A0.17S)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_a017  # noqa: E402
import rhbuild  # noqa: E402

NAME = "A0.17S"


def build(name=NAME):
    with rhbuild.options(nopatch=True):                          # without the pack's patches (rpatch needs projsnd), as Alpha 0.13S-0.16S
        return build_a017.build(name, nosd=True)


if __name__ == "__main__":
    build().finish()
