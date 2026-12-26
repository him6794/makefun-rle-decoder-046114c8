import os
from pathlib import Path

_LETTER_TO_SPACE = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ", b" " * 52
)
_IDENTITY = bytes.maketrans(b"", b"")

_EXP1 = {
    b: tuple(bytes([b]) * n for n in range(10))
    for b in range(256)
    if 65 <= b <= 90 or 97 <= b <= 122
}


def decode(data: bytes) -> bytes:
    if not data or not data.strip():
        return b""
    counts = data.translate(_LETTER_TO_SPACE).split()
    letters = data.translate(_IDENTITY, delete=b"0123456789 \t\r\n")
    out = bytearray()
    append = out.append
    for letter, count in zip(letters, counts):
        if len(count) == 1:
            out += _EXP1[letter][count[0] - 48]
        else:
            _SINGLE = bytes([letter])
            out += _SINGLE * int(count)
    return bytes(out)


def main() -> None:
    input_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR") or "/input")
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    if not input_dir.is_dir():
        return
    for in_path in sorted(input_dir.glob("*.in")):
        out_path = output_dir / (in_path.stem + ".out")
        out_path.write_bytes(decode(in_path.read_bytes()) + b"\n")


if __name__ == "__main__":
    main()
