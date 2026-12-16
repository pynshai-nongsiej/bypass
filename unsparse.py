#!/usr/bin/env python3
"""Convert Android sparse images (.img) into raw partition images."""

import os
import struct
import sys

SPARSE_MAGIC = 0xED26FF3A
CHUNK_RAW = 0xCAC1
CHUNK_FILL = 0xCAC2
CHUNK_DONT_CARE = 0xCAC3
CHUNK_CRC32 = 0xCAC4
BUF_SIZE = 4 * 1024 * 1024


def unsparse(src_path, dst_path):
    with open(src_path, "rb") as src:
        hdr = src.read(28)
        if len(hdr) < 28:
            raise RuntimeError(f"{src_path}: file too short")
        magic, _, _, fhs, chs, blksz, total_blks, total_chunks, _ = struct.unpack("<IHHHHIIII", hdr)
        if magic != SPARSE_MAGIC:
            raise RuntimeError(f"{src_path}: not a sparse image (magic={hex(magic)})")

        src.seek(fhs)
        total_size = blksz * total_blks
        print(f"Converting {os.path.basename(src_path)} -> {dst_path} ({total_size / (1024**3):.2f} GB)...")

        with open(dst_path, "wb") as dst:
            dst.truncate(total_size)
            out_pos = 0
            for _ in range(total_chunks):
                ch = src.read(chs)
                ctype, _, cblks, csz = struct.unpack("<HHII", ch[:12])
                data_sz = csz - chs
                out_bytes = cblks * blksz

                if ctype == CHUNK_RAW:
                    remaining = data_sz
                    while remaining > 0:
                        chunk = src.read(min(BUF_SIZE, remaining))
                        if not chunk:
                            raise RuntimeError(f"{src_path}: unexpected EOF in RAW chunk")
                        dst.write(chunk)
                        remaining -= len(chunk)
                    out_pos += out_bytes
                elif ctype == CHUNK_FILL:
                    pattern = src.read(4)
                    if len(pattern) != 4:
                        raise RuntimeError(f"{src_path}: unexpected EOF in FILL chunk")
                    if data_sz > 4:
                        src.seek(data_sz - 4, os.SEEK_CUR)
                    if pattern == b"\x00\x00\x00\x00":
                        out_pos += out_bytes
                        dst.seek(out_pos)
                    else:
                        block = pattern * (BUF_SIZE // 4)
                        remaining = out_bytes
                        while remaining > 0:
                            n = min(len(block), remaining)
                            dst.write(block[:n])
                            remaining -= n
                        out_pos += out_bytes
                elif ctype == CHUNK_DONT_CARE:
                    if data_sz > 0:
                        src.seek(data_sz, os.SEEK_CUR)
                    out_pos += out_bytes
                    dst.seek(out_pos)
                elif ctype == CHUNK_CRC32:
                    if data_sz > 0:
                        src.seek(data_sz, os.SEEK_CUR)
                else:
                    raise RuntimeError(f"{src_path}: unknown chunk type {hex(ctype)}")

        if os.path.getsize(dst_path) != total_size:
            raise RuntimeError(f"{dst_path}: size mismatch")
        print(f"Done: {dst_path}")


def main():
    src_dir = "/Users/pynshainongsiej/Downloads/bypass/oppo_decrypt/extracted_rom"
    dst_dir = "/Users/pynshainongsiej/Downloads/bypass/oppo_decrypt/raw_rom"
    targets = ["cache.img", "opporeserve2.img", "my_custom.img", "super.img", "userdata.img"]

    if len(sys.argv) == 3:
        unsparse(sys.argv[1], sys.argv[2])
        return

    os.makedirs(dst_dir, exist_ok=True)
    for name in targets:
        unsparse(os.path.join(src_dir, name), os.path.join(dst_dir, name))


if __name__ == "__main__":
    main()
