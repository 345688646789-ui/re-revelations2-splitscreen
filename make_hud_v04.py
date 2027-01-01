#!/usr/bin/env python3
"""Produce HUD v0.4 from your own already-extracted, exact Switch 1.0.2 NSO0 main.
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
PAYLOAD_SHA = "8fc0af27770ba2d33fcdb738de34356c2bd99ba6ebe964fa873a065edcfa4bc0"
# Author-created ARM64 HUD hooks and class table, assembled from hud04.s.
PAYLOAD = bytes.fromhex(
    'ff4303d1e00700ade20f01ade41702ade61f03ade92b08a9eb3309a9ed3b0aa9ef430ba9f16300f911423bd5f16700f989fe'
    'ff100aee80d22a1fa0f229010acb0a3497d2ca3ca0f22b696ab87f050071600000547f090071e11400545f030171ab140054'
    '7f0301716b1400545f0b40712c1400547f0b4071ec1300540af080d26a3ca0f22a696af86a1300b44a0140f92a1300b44c9d'
    '4db99f090071c11200548b0240f96b0109cb6efd60d34e1200b5ec1700108d4540b8ed110034ae7100127f010e6b81ffff54'
    'ad7d1d534d1100340821201e0d1100542821201ecd10005484164e2d8820201e6d100054a820201e2d100054bf1900716205'
    '0054ab1205916c3940a94fa10191f04540a99f0110eb61000054df0111ebe00000544f210891f04540a99f0110eb610e0054'
    'df0111eb210e00546003221e4103221e0e648052c201221e0e2d8052c301221e0618221e2718231ebf09007160000054c658'
    '271ec740201e4280061f6384071f00102c1ebf110071e0000054bf0d0071c0000054bf150071800000544208201e02000014'
    'e203271ebf150071a00700546308201e3b0000148e3243b9df050071480a00544ca101914e0000344c2108918e3d40299045'
    '4129a912059129294029ab3205916b314029df01096beb080054ff010a6bab0800541f020b6b6c0800543f020c6b2c080054'
    '10020e4b31020f4bce01094bef010a4b1f0201716b0700543f0201712b0700548c8240f9ec0600b4892950293f0101718b06'
    '00545f0101714b0600543f0940710c0600545f094071cc0500540002221e2102221e2201221e4301221e0618221e2718231e'
    'c658271ec740201e4280061f6384071fbf1d00718100005400102c1e4208201e6308201ec001221ee101221e4228201e6328'
    '211e8408261ea508271e8618291ea718281ee002271e0103271e0208061f230c071f5700261e7800261e8940201ea840201e'
    '6003221e4103221e0610201ec018201ec118211e2140211e8408201ea508211e06103e1e4218001f06102e1e6318011f0415'
    '002d020d012df16740f911421bd5f16340f9ef434ba9ed3b4aa9eb3349a9e92b48a9e61f43ade41742ade20f41ade00740ad'
    'ff430391a89e40b93ff0ea17ffc300d1e92b00a9eb3301a90c423bd5ec1300f909e6ff100aee80d22a1fa0f229010acb0a00'
    '40f94a0109cb0b0f91d24b3ba0f25f010beb800100540b5991d24b3ba0f25f010beb00010054ec1340f90c421bd5eb3341a9'
    'e92b40a9ffc30091ff0302d1a4efea17ec1340f90c421bd5eb3341a9e92b40a9ffc30091c0035fd61810da215812da214015'
    'da218019da21b01cda21201fda218021da21d023da21b02ada21c832da21005ada21985dda21e85fda21f062da216065da21'
    '0869da21406dda212870da21d872da215075da211078da21207bda21e87dda213880da219882da21f884da21488dda21588f'
    'da21a891da211898da21689ada21a89cda21f89eda2148a1da2158a3da4118adda2168afda21e8b1da2138b4da2118b8da21'
    'a8c1dac138c4dac1a8c6dac118c9dac188cbdac1b8cdda21f8cfda2168d2dac1d8d4dac108d7da6148d9da2110e1dac168ec'
    'da2188efda21f8f1da81c0f5da21b8f9da2108fcda21e0feda213001db218003db216806db61d808db61900ddb610010db61'
    '9812db61e014db612817db617019db61e01bdb61281edb619820db61b822db61d824db61f826db611829db61382bdb61e02d'
    'db61d834db212837db21e839db21183cdb61483edb21e840db211843db212845db218847db21c849db21084cdb21504edb21'
    '8050db21b052db215055db21a057db21f059db21405cdb21e060db21f062db215065db21e067db21506adb21a06cdb21f06e'
    'db214071db212074db217076db21c078db21207bdb21a87ddb210880db215882db21b884db212887db218889db21988bdbe1'
    'c88ddbe14890dbe1b092dbe1c094dbe1c0b5db2190badb2108bedb2120c0db21a8f6db21f8f8db2138fbdb2188fddb2198ff'
    'db210002dc216804dc21b806dc21c00bdc217032de21983ddf21603fdf216841df2100000000'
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
    require(hashlib.sha256(PAYLOAD).hexdigest()==PAYLOAD_SHA and len(PAYLOAD)==1488, "Payload damaged")
    dynamic=previous.patch(source)
    ss=unpack(dynamic)
    text=ss[0][1]
    require(len(text)<=CAVE and CAVE+len(PAYLOAD)<=0xf91000, "Text layout mismatch")
    require(struct.unpack_from("<I",text,HOOK)[0]==0xb9409ea8, "Unexpected HUD hook")
    require(struct.unpack_from("<I",text,DRAW)[0]==0xd10203ff, "Unexpected draw hook")
    struct.pack_into("<I",text,HOOK,branch(HOOK,CAVE))
    struct.pack_into("<I",text,DRAW,branch(DRAW,CAVE+812))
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
