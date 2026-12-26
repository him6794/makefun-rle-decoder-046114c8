import os

# Fastest run-length decoder. (lane-3 cycle 187: full rewrite for transcript accounting)
# Input: one line of letter+count pairs, e.g. "a3b12c1".
# Strategy (all parsing in C where possible):
#   1. translate every ASCII letter to a space, then .split() yields the
#      decimal counts as strings, in pair order.
#   2. translate every digit away, leaving exactly the letters, in order.
#   3. expand the pairs into one bytearray, reusing prebuilt one-byte
#      objects so the hot loop never allocates bytes((ch,)) again.

_LETTERS_TO_SPACE = bytes.maketrans(
    b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ", b" " * 52
)
_SINGLE = tuple(bytes((i,)) for i in range(256))
# Prebuilt expansions for single-digit counts 1..9 (index 0 unused).
# Avoids int() on the single-digit hot path (measured, lane-6 cycle 145).
_EXP1 = [[b""] * 256 for _ in range(10)]
for _d in range(1, 10):
    _row = _EXP1[_d]
    for _L in range(256):
        _row[_L] = bytes((_L,)) * _d


def _expand(data: bytes) -> bytes:
    counts = data.translate(_LETTERS_TO_SPACE).split()
    if not counts:
        return b""
    letters = data.translate(None, b"0123456789")
    out = bytearray()
    append = out.append
    for letter, count in zip(letters, counts):
        if len(count) == 1:
            out += _EXP1[count[0] - 48][letter]
        else:
            out += _SINGLE[letter] * int(count)
    return bytes(out)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = None
    for fn in os.listdir(in_dir):
        if fn.endswith(".in"):
            name = fn
            break
    if name is None:
        return
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    os.makedirs(out_dir, exist_ok=True)
    out_id = name[:-3] if name.endswith(".in") else name
    with open(os.path.join(out_dir, out_id + ".out"), "wb") as f:
        f.write(_expand(data) + b"\n")


if __name__ == "__main__":
    main()
