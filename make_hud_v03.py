#!/usr/bin/env python3
"""Produce HUD v0.3 from your own already-extracted, exact Switch 1.0.2 NSO0 main.
Requires Python 3 and lz4. Does not extract, decrypt or distribute game files.
"""
import argparse
import hashlib
import struct
from pathlib import Path
import lz4.block
import make_dynamic as previous

HOOK = 0xa4cb90
DRAW = 0xa4c98c
CAVE = 0xf90770
PAYLOAD_SHA = "fd03582041d3d5a10d8794705946142d8706290057e07bd08f1959770eb762c6"
# Author-created ARM64 HUD hooks and class table, assembled from hud03.s.
PAYLOAD = bytes.fromhex(
    'ff4303d1e00700ade20f01ade41702ade61f03ade92b08a9eb3309a9ed3b0aa9ef430ba9f16300f911423bd5f16700f989fe'
    'ff100aee80d22a1fa0f229010acb0a3497d2ca3ca0f22b696ab87f050071600000547f090071410d00545f0301710b0d0054'
    '7f030171cb0c00545f0b40718c0c00547f0b40714c0c00540af080d26a3ca0f22a696af8ca0b00b44a0140f98a0b00b44c9d'
    '4db99f090071210b0054ab1205916c3540a94ea10191cf4140a99f010feb61000054bf0110ebe00000544e210891cf4140a9'
    '9f010feba1090054bf0110eb610900548b0240f96b0109cb6efd60d3ee0800b58c0e00108d4540b88d080034ae7100127f01'
    '0e6b81ffff54ad7d1d53ed0700340821201ead0700542821201e6d07005484164e2d8820201e0d070054a820201ecd060054'
    '6003221e4103221e0e648052c201221e0e2d8052c301221e0618221e2718231ebf09007160000054c658271ec740201e4280'
    '061f6384071f00102c1ebf110071e0000054bf0d0071c0000054bf150071800000544208201e02000014e203271ebf150071'
    '400000546308201e8408261ea508271e8618291ea718281ee002271e0103271e0208061f230c071f5700261e7800261e8940'
    '201ea840201e6003221e4103221e0610201ec018201ec118211e2140211e8408201ea508211e06103e1e4218001f06102e1e'
    '6318011f0415002d020d012df16740f911421bd5f16340f9ef434ba9ed3b4aa9eb3349a9e92b48a9e61f43ade41742ade20f'
    '41ade00740adff430391a89e40b97cf0ea17ffc300d1e92b00a9eb3301a90c423bd5ec1300f9a9edff100aee80d22a1fa0f2'
    '29010acb0a0040f94a0109cb0b0f91d24b3ba0f25f010beb800100540b5991d24b3ba0f25f010beb00010054ec1340f90c42'
    '1bd5eb3341a9e92b40a9ffc30091ff0302d1e1efea17ec1340f90c421bd5eb3341a9e92b40a9ffc30091c0035fd61810da21'
    '5812da214015da218019da21b01cda21201fda218021da21d023da21b02ada21c832da21005ada21985dda21e85fda21f062'
    'da216065da210869da21406dda212870da21d872da215075da211078da21207bda21e87dda213880da219882da21f884da21'
    '488dda21588fda21a891da211898da21689ada21a89cda21f89eda2148a1da2158a3da4118adda2168afda21e8b1da2138b4'
    'da2118b8da21a8c1daa138c4daa1a8c6daa118c9daa188cbdaa1b8cdda21f8cfda2168d2daa1d8d4daa108d7da6148d9da21'
    '10e1da2168ecda2188efda21f8f1da81c0f5da21b8f9da2108fcda21e0feda213001db218003db216806db61d808db61900d'
    'db610010db619812db61e014db612817db617019db61e01bdb61281edb619820db61b822db61d824db61f826db611829db61'
    '382bdb61e02ddb61d834db212837db21e839db21183cdb61483edb21e840db211843db212845db218847db21c849db21084c'
    'db21504edb218050db21b052db215055db21a057db21f059db21405cdb21e060db21f062db215065db21e067db21506adb21'
    'a06cdb21f06edb214071db212074db217076db21c078db21207bdb21a87ddb210880db215882db21b884db212887db218889'
    'db21988bdb21c88ddb214890db21b092db21c094db21c0b5db2190badb2108bedb2120c0db21a8f6db21f8f8db2138fbdb21'
    '88fddb2198ffdb210002dc216804dc21b806dc21c00bdc217032de21983ddf21603fdf216841df2100000000'
)

def require(condition, message):
    if not condition:
        raise ValueError(message)

def unpack(source):
    result = []
    for i in range(3):
        file_offset, va, size = struct.unpack_from("<III", source, 16+16*i)
        compressed_size = struct.unpack_from("<I", source, 0x60+4*i)[0]
        data = bytearray(lz4.block.decompress(source[file_offset:file_offset+compressed_size], uncompressed_size=size))
        require(hashlib.sha256(data).digest()==source[0xa0+32*i:0xc0+32*i], "Segment hash mismatch")
        result.append((va,data))
    return result

def branch(address, target):
    require((target-address)%4==0 and -(1<<27)<=target-address<(1<<27), "Invalid branch")
    return 0x14000000 | (((target-address)//4)&0x3ffffff)

def patch(source):
    require(hashlib.sha256(PAYLOAD).hexdigest()==PAYLOAD_SHA and len(PAYLOAD)==1244, "Payload damaged")
    dynamic=previous.patch(source)
    ss=unpack(dynamic)
    text=ss[0][1]
    require(len(text)<=CAVE and CAVE+len(PAYLOAD)<=0xf91000, "Text layout mismatch")
    require(struct.unpack_from("<I",text,HOOK)[0]==0xb9409ea8, "Unexpected HUD hook")
    require(struct.unpack_from("<I",text,DRAW)[0]==0xd10203ff, "Unexpected draw hook")
    struct.pack_into("<I",text,HOOK,branch(HOOK,CAVE))
    struct.pack_into("<I",text,DRAW,branch(DRAW,CAVE+568))
    text.extend(bytes(CAVE-len(text)))
    text.extend(PAYLOAD)
    header=bytearray(dynamic[:0x100])
    output=bytearray(dynamic[0x100:0x101])
    for i,(va,data) in enumerate(ss):
        compressed=lz4.block.compress(bytes(data),store_size=False)
        struct.pack_into("<III",header,16+16*i,len(output)+0x100,va,len(data))
        struct.pack_into("<I",header,0x60+4*i,len(compressed))
        header[0xa0+32*i:0xc0+32*i]=hashlib.sha256(data).digest()
        output.extend(compressed)
    result=bytes(header+output)
    require(unpack(result)==ss,"Round-trip verification failed")
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path,help="Your own original extracted NSO0 main")
    parser.add_argument("output",type=Path,help="Path to a new exefs/main; must not exist")
    args=parser.parse_args()
    require(args.source.resolve()!=args.output.resolve() and not args.output.exists(),"Refusing to overwrite any file")
    result=patch(args.source.read_bytes())
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open("xb") as f:
        f.write(result)
    print("Created:",args.output)
    print("SHA-256:",hashlib.sha256(result).hexdigest())

if __name__=="__main__":
    main()
