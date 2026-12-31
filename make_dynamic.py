#!/usr/bin/env python3
"""Create the experimental dynamic split-screen replacement from your own extracted NSO0 main.
Requires Python 3 and lz4 (python3 -m pip install lz4). Does not extract or decrypt game files.
"""
import argparse
import hashlib
import struct
from pathlib import Path
import lz4.block

ORIGINAL_SHA = "6d081717157d65b160dcf1f1c52c28107f40a40cef4f136dc1c2083357394752"
BUILD_ID = bytes.fromhex("d69bca484713baa11285cf91df0c0368")
STUB = bytes.fromhex("ff8303d1e00700a9e20f01a9e41702a9e61f03a9e82704a9ea2f05a9ec3706a9ee3f07a9f04708a9f27b09a968724db91f09007181050054ffd300b9e0430391baf9ff97a000003508048052e8d300b9e0430391b5f9ff97ff7f0aa9ff7f0ba9ff7f0ca9e803002ae0830291e143039188000037a8001037c80008371a0000144afdff97040000144cfdff970200001456fdff97e8c340b968020036e8ab40b9091881520801090a1f01096bc1010054d07600f010822691080640b9a8010035080240b9080500111f0d0071e803881a080200b928008052080600b99402003204000014d07600f0108226911f0600b9e00740a9e20f41a9e41742a9e61f43a9e82744a9ea2f45a9ec3746a9ee3f47a9f04748a9f27b49a9ff83039168964db97ffec417d07600f011a249b9710000340a008052020000140a00381e18ffc417d07600f011a249b93f060071a00000543f0a0071a000005448810c1104000014480114110200001448010a111cffc417d07600f011a249b93f0a0071600000544108291e020000144140201e1bffc417d07600f011a249b9f10000343f0a007160000054140080520400001414508052020000145401381e1fffc417d07600f011a249b93f060071a00000543f0a0071a000005488820c1104000014880214110200001488020a112affc417d07600f011a249b93f0a0071600000547900381e02000014190080522cffc417")
PATCHES = {
    0xD0078: 0x143B013A, 0xD02F8: 0x143B00E3,
    0xD0338: 0x143B00DA, 0xD0354: 0x143B00DF,
    0xD0390: 0x143B00D8, 0xD03EC: 0x143B00CC, 0xD0414: 0x143B00CE,
}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def patch(source):
    require(hashlib.sha256(source).hexdigest() == ORIGINAL_SHA,
            "Unsupported main: expected the exact original Switch v1.0.2 NSO dump.")
    require(source[:4] == b"NSO0" and source[0x40:0x50] == BUILD_ID, "Build ID mismatch")
    require(len(STUB) == 524 and hashlib.sha256(STUB).hexdigest() ==
            "ae9334f5c1c4131089a8e2f28de7fc47943dbd1530f655ff3d549a3af51883c6",
            "Patch payload damaged")
    hdr = bytearray(source[:0x100])
    segments = []
    for i, offset in enumerate((16, 32, 48)):
        file_offset, va, size = struct.unpack_from("<III", source, offset)
        compressed_size = struct.unpack_from("<I", source, 0x60 + i * 4)[0]
        segment = bytearray(lz4.block.decompress(source[file_offset:file_offset+compressed_size], uncompressed_size=size))
        require(hashlib.sha256(segment).digest() == source[0xA0+i*32:0xC0+i*32], "Segment checksum mismatch")
        segments.append((va, segment))
    (text_va, text), (ro_va, rodata), (data_va, data) = segments
    require((text_va, ro_va, data_va) == (0, 0xF91000, 0x1B8D000), "Unknown layout")
    text_start = (len(text) + 15) & ~15
    state = (data_va + len(data) + 15) & ~15
    require(text_start == 0xF90560 and state == 0x1E6B9A0, "Unexpected padding")
    end = data_va + len(data) + struct.unpack_from("<I", source, 0x3C)[0]
    for address, value in PATCHES.items():
        struct.pack_into("<I", text, address, value)
    text.extend(b"\0" * (text_start-len(text)))
    text.extend(STUB)
    data.extend(b"\0" * (state-data_va-len(data)+8))
    require(len(text) <= ro_va and data_va+len(data) <= 0x1E6C000, "Section overlap")
    payload = bytearray(source[0x100:0x101])
    cursor = 0x101
    for i, (va, segment) in enumerate(segments):
        c = lz4.block.compress(bytes(segment), store_size=False)
        struct.pack_into("<III", hdr, 16 + i*16, cursor, va, len(segment))
        struct.pack_into("<I", hdr, 0x60+i*4, len(c))
        hdr[0xA0+i*32:0xC0+i*32] = hashlib.sha256(segment).digest()
        payload.extend(c)
        cursor += len(c)
    struct.pack_into("<I", hdr, 0x3C, end-(data_va+len(data)))
    result = bytes(hdr+payload)
    for i, o in enumerate((16,32,48)):
        f, va, size = struct.unpack_from("<III",result,o)
        c = struct.unpack_from("<I",result,0x60+i*4)[0]
        require(lz4.block.decompress(result[f:f+c],uncompressed_size=size)==segments[i][1], "Round-trip failed")
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Your own original extracted main")
    parser.add_argument("output", type=Path, help="New output main, which must not exist")
    args=parser.parse_args()
    require(not args.output.exists(), "Output already exists; refusing to overwrite")
    result=patch(args.source.read_bytes())
    with args.output.open("xb") as f:
        f.write(result)
    print("Created:",args.output)
    print("SHA-256:",hashlib.sha256(result).hexdigest())

if __name__=="__main__":
    main()
