#!/usr/bin/env python3
"""Read-only AVB metadata auditor. No signing, modification, or flashing."""
from __future__ import annotations
import argparse, hashlib, json, pathlib, re, struct, subprocess, tarfile

HEADER = 256
ALG = {
    1: ("sha256", 2048, bytes.fromhex("3031300d060960864801650304020105000420")),
    2: ("sha256", 4096, bytes.fromhex("3031300d060960864801650304020105000420")),
    3: ("sha256", 8192, bytes.fromhex("3031300d060960864801650304020105000420")),
    4: ("sha512", 2048, bytes.fromhex("3051300d060960864801650304020305000440")),
    5: ("sha512", 4096, bytes.fromhex("3051300d060960864801650304020305000440")),
    6: ("sha512", 8192, bytes.fromhex("3051300d060960864801650304020305000440")),
}

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def verify_signature(blob: bytes) -> dict:
    if len(blob) < HEADER or blob[:4] != b"AVB0": raise ValueError("not an AVB0 image")
    major, minor = struct.unpack_from(">II", blob, 4)
    auth_size, aux_size = struct.unpack_from(">QQ", blob, 12)
    alg_id = struct.unpack_from(">I", blob, 28)[0]
    if major != 1 or alg_id not in ALG: raise ValueError(f"unsupported AVB version/algorithm: {major}.{minor}/{alg_id}")
    hash_name, bits, digest_info = ALG[alg_id]
    auth_base, aux_base = HEADER, HEADER + auth_size
    if auth_base + auth_size > len(blob) or aux_base + aux_size > len(blob): raise ValueError("AVB blocks exceed image")
    hash_off, hash_size, sig_off, sig_size, key_off, key_size = struct.unpack_from(">6Q", blob, 32)
    if hash_off + hash_size > auth_size or sig_off + sig_size > auth_size or key_off + key_size > aux_size: raise ValueError("AVB field outside its block")
    key_bytes = bits // 8
    expected_hash = 32 if hash_name == "sha256" else 64
    if (hash_size, sig_size, key_size) != (expected_hash, key_bytes, 8 + 2 * key_bytes): raise ValueError("AVB field lengths do not match algorithm")
    aux = blob[aux_base:aux_base + aux_size]; key = aux[key_off:key_off + key_size]
    nbits, n0inv = struct.unpack_from(">II", key, 0)
    modulus = int.from_bytes(key[8:8 + key_bytes], "big")
    rr = int.from_bytes(key[8 + key_bytes:8 + 2 * key_bytes], "big")
    if nbits != bits or modulus <= 0 or modulus % 2 == 0: raise ValueError("invalid embedded RSA key")
    if n0inv != (-pow(modulus & 0xffffffff, -1, 2**32)) % (2**32): raise ValueError("invalid RSA n0inv")
    if rr != pow(2, bits * 2, modulus): raise ValueError("invalid RSA rr")
    digest = hashlib.new(hash_name, blob[:HEADER] + aux).digest()
    if digest != blob[auth_base + hash_off:auth_base + hash_off + hash_size]: raise ValueError("AVB header/auxiliary digest mismatch")
    sig = blob[auth_base + sig_off:auth_base + sig_off + sig_size]
    pad_len = key_bytes - len(digest_info) - len(digest) - 3
    encoded = b"\x00\x01" + b"\xff" * pad_len + b"\x00" + digest_info + digest
    if int.from_bytes(sig, "big") >= modulus or pow(int.from_bytes(sig, "big"), 65537, modulus).to_bytes(key_bytes, "big") != encoded: raise ValueError("AVB RSA signature mismatch")
    return {"algorithm": f"{hash_name.upper()}_RSA{bits}", "version": f"{major}.{minor}", "embedded_signature_valid": True, "public_key_sha256": sha(key)}

def parse_descriptors(blob: bytes) -> list[dict]:
    if len(blob) < HEADER or blob[:4] != b"AVB0": raise ValueError("not an AVB0 image")
    auth_size, aux_size = struct.unpack_from(">QQ", blob, 12)
    desc_off, desc_size = struct.unpack_from(">QQ", blob, 96)
    aux_base = HEADER + auth_size
    if aux_base + aux_size > len(blob) or desc_off + desc_size > aux_size: raise ValueError("descriptor region out of bounds")
    pos, end = aux_base + desc_off, aux_base + desc_off + desc_size
    out=[]
    while pos < end:
        if pos + 16 > end: raise ValueError("truncated descriptor header")
        tag, size = struct.unpack_from(">QQ", blob, pos); start, stop = pos + 16, pos + 16 + size
        if stop > end: raise ValueError("descriptor body exceeds region")
        b=blob[start:stop]; d={"tag":tag,"length":size}
        if tag == 0:
            if len(b)<16: raise ValueError("short property descriptor")
            pn,vn=struct.unpack_from(">QQ",b,0)
            if 16+pn+vn>len(b): raise ValueError("property bounds")
            d.update(type="property",name=b[16:16+pn].decode(),value=b[16+pn:16+pn+vn].decode(errors="replace"))
        elif tag == 1:
            if len(b)<164: raise ValueError("short hashtree descriptor")
            ver=struct.unpack_from(">I",b,0)[0]; image,tree_off,tree_size=struct.unpack_from(">QQQ",b,4)
            db,hb,roots=struct.unpack_from(">III",b,28); fec_off,fec_size=struct.unpack_from(">QQ",b,40)
            alg=b[56:88].split(b"\0",1)[0].decode(); pn,sn,rn,flags=struct.unpack_from(">4I",b,88)
            if 164+pn+sn+rn>len(b): raise ValueError("hashtree variable field bounds")
            name=b[164:164+pn].decode(); salt=b[164+pn:164+pn+sn]; digest=b[164+pn+sn:164+pn+sn+rn]
            if db==0 or hb==0 or image%db or tree_off!=image or len(digest)!=32 or alg!="sha256": raise ValueError(f"invalid hashtree geometry for {name}")
            d.update(type="hashtree",name=name,version=ver,image_size=image,tree_offset=tree_off,tree_size=tree_size,data_block_size=db,hash_block_size=hb,fec_num_roots=roots,fec_offset=fec_off,fec_size=fec_size,algorithm=alg,salt=salt.hex(),root_digest=digest.hex(),flags=flags)
        elif tag == 2:
            if len(b)<116: raise ValueError("short hash descriptor")
            image=struct.unpack_from(">Q",b,0)[0]; alg=b[8:40].split(b"\0",1)[0].decode()
            pn,sn,dn,flags=struct.unpack_from(">4I",b,40)
            if 116+pn+sn+dn>len(b): raise ValueError("hash descriptor variable field bounds")
            name=b[116:116+pn].decode(); salt=b[116+pn:116+pn+sn]; digest=b[116+pn+sn:116+pn+sn+dn]
            d.update(type="hash",name=name,image_size=image,algorithm=alg,salt=salt.hex(),digest=digest.hex(),flags=flags)
        elif tag == 4:
            if len(b)<76: raise ValueError("short chain descriptor")
            rollback,pn,kn,flags=struct.unpack_from(">4I",b,0)
            if 76+pn+kn>len(b): raise ValueError("chain descriptor variable bounds")
            name=b[76:76+pn].decode(); key=b[76+pn:76+pn+kn]
            d.update(type="chain",name=name,rollback_index_location=rollback,public_key_sha256=sha(key),flags=flags)
        else: d["type"]="unknown"
        out.append(d); pos=stop
    if pos != end: raise ValueError("descriptor region did not end exactly")
    return out

def read_image(path: pathlib.Path) -> bytes:
    if path.suffix.lower()==".lz4":
        return subprocess.run(["lz4","-dc",str(path)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
    return path.read_bytes()

def verify_hash_descriptor(desc: dict, image_path: pathlib.Path) -> dict:
    if desc.get("algorithm")!="sha256": raise ValueError(f"unsupported hash algorithm: {desc.get('algorithm')}")
    image=read_image(image_path); size=desc["image_size"]
    if size>len(image): raise ValueError(f"{desc['name']} image shorter than descriptor")
    digest=hashlib.sha256(bytes.fromhex(desc["salt"])+image[:size]).hexdigest()
    return {"partition":desc["name"],"image_size":size,"actual_file_size":len(image),"digest_matches":digest==desc["digest"],"computed_digest":digest}

def inventory_ap(ap_path: pathlib.Path, out_dir: pathlib.Path|None) -> list[dict]:
    hits=[]; pattern=re.compile(r"(?:^|/)(?:prism|optics|vbmeta(?:_[a-z0-9]+)?|bootloader|lk|tee1)(?:\.img)?(?:\.lz4)?$",re.I)
    with tarfile.open(ap_path,mode="r:") as tf:
        for member in tf.getmembers():
            if member.isfile() and pattern.search(member.name):
                row={"member":member.name,"size":member.size}; hits.append(row)
                if out_dir is not None:
                    out_dir.mkdir(parents=True,exist_ok=True); target=out_dir/pathlib.Path(member.name).name
                    stream=tf.extractfile(member)
                    if stream is None: raise ValueError(f"cannot read {member.name}")
                    with target.open("wb") as dst:
                        while chunk:=stream.read(1024*1024): dst.write(chunk)
                    row["extracted_to"]=str(target)
                    if target.suffix.lower()==".lz4":
                        try:
                            image=subprocess.run(["lz4","-dc",str(target)],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
                            unpacked=target.with_suffix(""); unpacked.write_bytes(image)
                            row.update(decompressed_to=str(unpacked),decompressed_size=len(image),avb0_magic=image[:4]==b"AVB0")
                            if image[:4]==b"AVB0": row.update(child_signature=verify_signature(image),child_descriptors=parse_descriptors(image))
                        except FileNotFoundError: row["decompression_note"]="lz4 executable not found; compressed member preserved"
                        except subprocess.CalledProcessError as exc: row["decompression_error"]=exc.stderr.decode(errors="replace")[-500:]
    return hits

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--vbmeta",type=pathlib.Path,required=True); ap.add_argument("--vbmeta-system",type=pathlib.Path)
    ap.add_argument("--boot",type=pathlib.Path); ap.add_argument("--recovery",type=pathlib.Path)
    ap.add_argument("--ap-tar",type=pathlib.Path); ap.add_argument("--extract-dir",type=pathlib.Path); ap.add_argument("--json",type=pathlib.Path)
    args=ap.parse_args(); report={"read_only":True,"vbmeta":{},"vbmeta_system":None,"hash_checks":[],"ap_chain_inventory":[]}
    for key,path in [("vbmeta",args.vbmeta),("vbmeta_system",args.vbmeta_system)]:
        if path is None: continue
        blob=path.read_bytes(); report[key]={"size":len(blob),"sha256":sha(blob),"signature":verify_signature(blob),"descriptors":parse_descriptors(blob)}
    for name,path in [("boot",args.boot),("recovery",args.recovery)]:
        if path is None: continue
        found=[d for d in report["vbmeta"]["descriptors"] if d.get("type")=="hash" and d.get("name")==name]
        if len(found)!=1: raise ValueError(f"expected exactly one {name} descriptor; found {len(found)}")
        report["hash_checks"].append(verify_hash_descriptor(found[0],path))
    if args.ap_tar: report["ap_chain_inventory"]=inventory_ap(args.ap_tar,args.extract_dir)
    if args.json: args.json.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
    if any(not x["digest_matches"] for x in report["hash_checks"]): raise SystemExit(2)
if __name__=="__main__": main()
