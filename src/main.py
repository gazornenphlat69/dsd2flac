"""Start the DSD to FLAC window, or convert files without one.

    DSD2FLAC.exe                       open the window
    DSD2FLAC.exe --convert FILE ...    convert in the console (see --convert --help)
"""

import ctypes
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def _sharp_text_on_windows() -> None:
    """Ask Windows not to blur the window on high-DPI screens."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass


def _convert(argv: list[str]) -> int:
    import argparse

    from converter import BIT_DEPTHS, SAMPLE_RATES, Settings, convert_file
    from dsd_reader import DsdFileError

    parser = argparse.ArgumentParser(prog="DSD2FLAC --convert",
                                     description="Convert DSF or DFF files to FLAC without the window.")
    parser.add_argument("files", nargs="+", help="DSF or DFF files")
    parser.add_argument("-r", "--rate", type=int, choices=SAMPLE_RATES, default=88200,
                        help="output sample rate (default 88200)")
    parser.add_argument("-b", "--bits", type=int, choices=BIT_DEPTHS, default=24,
                        help="bit depth (default 24)")
    parser.add_argument("-s", "--gain", type=float, default=4.0, help="volume change in dB (default 4)")
    parser.add_argument("-n", "--no-dither", action="store_true", help="turn dither off")
    parser.add_argument("-d", "--dop", action="store_true", help="DoP mode: keep the DSD data in the FLAC")
    parser.add_argument("-o", "--out-dir", help="folder for the FLAC files (default: beside each source)")
    args = parser.parse_args(argv)

    settings = Settings(sample_rate=args.rate, bit_depth=args.bits, scale_db=args.gain,
                        dither=not args.no_dither, dop=args.dop, out_dir=args.out_dir)
    status = 0
    for path in args.files:
        try:
            result = convert_file(path, settings)
        except (DsdFileError, OSError, ValueError) as err:
            print(f"ERROR {path}: {err}", file=sys.stderr)
            status = 1
            continue
        print(f"{path} -> {result.output}")
        if result.warning:
            print(f"  note: {result.warning}")
    return status


def run() -> None:
    if len(sys.argv) > 1 and sys.argv[1] == "--convert":
        sys.exit(_convert(sys.argv[2:]))
    from gui import App

    _sharp_text_on_windows()
    App().mainloop()


if __name__ == "__main__":
    run()
