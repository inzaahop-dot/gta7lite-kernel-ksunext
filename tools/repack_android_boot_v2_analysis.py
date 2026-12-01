#!/usr/bin/env python3
"""Target-specific structural Android boot v2 repacker. Never signs or flashes.

Replaces only the gzip kernel, preserves stock ramdisk and base-DTB container,
recomputes the Android boot ID, and removes stale AVB metadata. Output is
STRUCTURAL_ANALYSIS_ONLY_NOT_FLASHABLE until Samsung boot-chain policy and
a verified recovery path are established.
"""
import argparse,gzip,hashlib,json,struct,sys
from pathlib import Path
BOOT_SHA="cd658fa18f82f209c08d1a0fe8c10146691a3af002fe600886c6c478e5a7eea6"
DTBO_SHA="e796b381c63ab3fde925155221517b8625315ce689e639d79d2ba6e9cd9932db"
DT_MAGIC,FDT_MAGIC=0xD7B7AB1E,0xD00DFEED
VBMETA_SHA="dca0a0e647b715f405b71271251940d9f7d5cd2f01638f0ec8e97302d6c91852"
def boot_hash_descriptor(vbmeta):
    if len(vbmeta)<256 or vbmeta[:4]!=b"AVB0": raise ValueError("stock vbmeta: invalid AVB0 header")
    auth=struct.unpack_from(">Q",vbmeta,12)[0]; aux=struct.unpack_from(">Q",vbmeta,20)[0]
    desc_off=struct.unpack_from(">Q",vbmeta,96)[0]; desc_size=struct.unpack_from(">Q",vbmeta,104)[0]
    aux_base=256+auth; aux_end=aux_base+aux
    start=aux_base+desc_off; end=start+desc_size
    if auth>len(vbmeta) or aux_end>len(vbmeta) or start<aux_base or end>aux_end:
        raise ValueError("stock vbmeta: authentication/auxiliary descriptor bounds invalid")
    pos=start; found=[]
    while pos<end:
        if pos+16>end: raise ValueError("stock vbmeta: truncated descriptor header")
        tag,n=struct.unpack_from(">QQ",vbmeta,pos); body_start=pos+16; body_end=body_start+n
        if body_end>end: raise ValueError("stock vbmeta: descriptor exceeds descriptor block")
        body=vbmeta[body_start:body_end]
        if tag==2:
            if len(body)<116: raise ValueError("stock vbmeta: truncated hash descriptor")
            image_size=struct.unpack_from(">Q",body,0)[0]
            algorithm=body[8:40].split(b"\0",1)[0].decode("ascii",errors="strict")
            pn,sn,dn,flags=struct.unpack_from(">IIII",body,40)
            if 116+pn+sn+dn>len(body): raise ValueError("stock vbmeta: hash descriptor variable fields truncated")
            name=body[116:116+pn].decode("utf-8",errors="strict")
            if name=="boot":
                salt=body[116+pn:116+pn+sn]; digest=body[116+pn+sn:116+pn+sn+dn]
                found.append({"image_size":image_size,"algorithm":algorithm,"salt":salt,"digest":digest,"flags":flags})
        pos=body_end
    if pos!=end or len(found)!=1: raise ValueError(f"stock vbmeta: expected one boot hash descriptor, found {len(found)}")
    d=found[0]
    if d["algorithm"]!="sha256" or len(d["digest"])!=32: raise ValueError("stock vbmeta: unsupported boot hash algorithm/digest size")
    return d
def verify_vbmeta_signature(vbmeta):
    """Check AVB header/aux digest and RSA signature against the embedded key.

    This establishes internal consistency only; it does not prove that a
    particular device bootloader trusts the embedded public key.
    """
    if len(vbmeta) < 256 or vbmeta[:4] != b"AVB0":
        raise ValueError("stock vbmeta: invalid AVB0 header")
    major, minor = struct.unpack_from(">II", vbmeta, 4)
    auth_size, aux_size = struct.unpack_from(">QQ", vbmeta, 12)
    algorithm_type = struct.unpack_from(">I", vbmeta, 28)[0]
    algorithms = {
        1: ("sha256", 2048, bytes.fromhex("3031300d060960864801650304020105000420")),
        2: ("sha256", 4096, bytes.fromhex("3031300d060960864801650304020105000420")),
        3: ("sha256", 8192, bytes.fromhex("3031300d060960864801650304020105000420")),
        4: ("sha512", 2048, bytes.fromhex("3051300d060960864801650304020305000440")),
        5: ("sha512", 4096, bytes.fromhex("3051300d060960864801650304020305000440")),
        6: ("sha512", 8192, bytes.fromhex("3051300d060960864801650304020305000440")),
    }
    if major != 1 or algorithm_type not in algorithms:
        raise ValueError("stock vbmeta: unsupported AVB version or signature algorithm")
    hash_name, key_bits, digest_info = algorithms[algorithm_type]
    auth_base, aux_base = 256, 256 + auth_size
    if aux_base + aux_size > len(vbmeta):
        raise ValueError("stock vbmeta: authentication/auxiliary blocks exceed image")
    hash_off, hash_size, sig_off, sig_size, key_off, key_size = struct.unpack_from(">6Q", vbmeta, 32)
    if hash_off + hash_size > auth_size or sig_off + sig_size > auth_size:
        raise ValueError("stock vbmeta: signature/authentication block bounds invalid")
    if key_off + key_size > aux_size:
        raise ValueError("stock vbmeta: public key bounds invalid")
    key_bytes = key_bits // 8
    expected_hash_size = 32 if hash_name == "sha256" else 64
    if hash_size != expected_hash_size or sig_size != key_bytes or key_size != 8 + 2 * key_bytes:
        raise ValueError("stock vbmeta: signature/hash/public-key sizes do not match algorithm")
    aux_blob = vbmeta[aux_base:aux_base + aux_size]
    public_key = aux_blob[key_off:key_off + key_size]
    num_bits, n0inv = struct.unpack_from(">II", public_key, 0)
    if num_bits != key_bits:
        raise ValueError("stock vbmeta: embedded RSA key bit count does not match algorithm")
    modulus = int.from_bytes(public_key[8:8 + key_bytes], "big")
    rr = int.from_bytes(public_key[8 + key_bytes:8 + 2 * key_bytes], "big")
    if modulus <= 0 or modulus % 2 == 0:
        raise ValueError("stock vbmeta: invalid embedded RSA modulus")
    if n0inv != (-pow(modulus & 0xFFFFFFFF, -1, 2 ** 32)) % (2 ** 32):
        raise ValueError("stock vbmeta: embedded RSA n0inv is invalid")
    if rr != pow(2, key_bits * 2, modulus):
        raise ValueError("stock vbmeta: embedded RSA rr is invalid")
    stored_hash = vbmeta[auth_base + hash_off:auth_base + hash_off + hash_size]
    signature = vbmeta[auth_base + sig_off:auth_base + sig_off + sig_size]
    digest = hashlib.new(hash_name, vbmeta[:256] + aux_blob).digest()
    if digest != stored_hash:
        raise ValueError("stock vbmeta: authenticated header/auxiliary digest mismatch")
    padding_size = key_bytes - len(digest_info) - len(digest) - 3
    if padding_size < 8:
        raise ValueError("stock vbmeta: RSA PKCS#1 padding is too short")
    encoded = b"\0\x01" + b"\xff" * padding_size + b"\0" + digest_info + digest
    signature_int = int.from_bytes(signature, "big")
    if signature_int >= modulus or pow(signature_int, 65537, modulus).to_bytes(key_bytes, "big") != encoded:
        raise ValueError("stock vbmeta: RSA signature does not match embedded public key")
    return {
        "algorithm": f"{hash_name.upper()}_RSA{key_bits}",
        "avb_required_version": f"{major}.{minor}",
        "embedded_public_key_sha256": sha(public_key),
        "embedded_signature_valid": True,
        "device_root_of_trust_verified": False,
    }


def verify_boot_descriptor(vbmeta, stock_boot, candidate_boot=None, verify_signature=True):
    """Verify the AVB boot hash against stock and optionally a candidate."""
    desc = boot_hash_descriptor(vbmeta)
    image_size = desc["image_size"]
    if image_size <= 0 or image_size > len(stock_boot):
        raise ValueError("stock vbmeta: boot descriptor image_size is outside the stock boot image")
    stock_digest = hashlib.sha256(desc["salt"] + stock_boot[:image_size]).digest()
    if stock_digest != desc["digest"]:
        raise ValueError("stock vbmeta boot hash descriptor does not match the supplied stock boot image")
    signature_check = verify_vbmeta_signature(vbmeta) if verify_signature else None
    result = {
        "descriptor_partition": "boot",
        "algorithm": desc["algorithm"],
        "descriptor_image_size": image_size,
        "salt": desc["salt"].hex(),
        "expected_digest": desc["digest"].hex(),
        "stock_boot_digest_matches": True,
        "candidate_digest": None,
        "candidate_digest_matches": False,
        "vbmeta_signature": signature_check,
    }
    if candidate_boot is not None:
        if image_size > len(candidate_boot):
            raise ValueError("candidate boot image is shorter than the stock vbmeta descriptor image_size")
        candidate_digest = hashlib.sha256(desc["salt"] + candidate_boot[:image_size]).digest()
        result["candidate_digest"] = candidate_digest.hex()
        result["candidate_digest_matches"] = candidate_digest == desc["digest"]
    return result


def candidate_fits_descriptor(payload_end, descriptor_image_size):
    return 0 <= payload_end <= descriptor_image_size


def sha(b): return hashlib.sha256(b).hexdigest()
def al(n,p): return (n+p-1)//p*p
def u32(b,o): return struct.unpack_from("<I",b,o)[0]
def table(b,label):
    if len(b)<32: raise ValueError(label+": truncated table")
    magic,total,hs,es,count,eo,page,ver=struct.unpack_from(">8I",b)
    if magic!=DT_MAGIC or hs<32 or es<32 or total>len(b) or total<hs or eo+count*es>total:
        raise ValueError(label+": invalid DT table header/bounds")
    entries=[]
    for i in range(count):
        size,off,ident,rev=struct.unpack_from(">4I",b,eo+i*es)
        if not size or off<hs or off+size>total: raise ValueError(label+": entry out of bounds")
        blob=b[off:off+size]
        if len(blob)<40 or struct.unpack_from(">I",blob)[0]!=FDT_MAGIC:
            raise ValueError(label+": entry is not FDT")
        fsize=struct.unpack_from(">I",blob,4)[0]
        if fsize<40 or fsize>len(blob): raise ValueError(label+": invalid FDT size")
        entries.append({"index":i,"size":size,"offset":off,"id":ident,"rev":rev,"sha256":sha(blob),"fdt_size":fsize})
    return {"total_size":total,"header_size":hs,"entry_size":es,"count":count,"entries":entries}
def bootid(k,r,d):
    chunks=[]
    for x in (k,r,b"",b"",d): chunks.extend((x,struct.pack("<I",len(x))))
    return hashlib.sha1(b"".join(chunks)).digest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stock-boot",required=True,type=Path); p.add_argument("--kernel-gz",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path); p.add_argument("--report",required=True,type=Path)
    p.add_argument("--stock-dtbo",type=Path); p.add_argument("--build-overlay",type=Path); p.add_argument("--stock-vbmeta",type=Path)
    a=p.parse_args()
    if bool(a.stock_dtbo)!=bool(a.build_overlay): raise ValueError("stock-dtbo and build-overlay must be paired")
    s=a.stock_boot.read_bytes(); k=a.kernel_gz.read_bytes()
    if sha(s)!=BOOT_SHA: raise ValueError("stock boot SHA-256 is not the pinned BEYE4 image")
    if s[:8]!=b"ANDROID!" or len(s)<1660: raise ValueError("invalid Android boot image")
    if not k.startswith(b"\x1f\x8b"): raise ValueError("kernel is not gzip")
    im=gzip.decompress(k)
    if len(im)<64 or im[56:60]!=b"ARM\x64": raise ValueError("decompressed kernel lacks ARM64 Image magic")
    page,ver,hs=u32(s,36),u32(s,40),u32(s,1644)
    if (page,ver,hs)!=(2048,2,1660): raise ValueError("unexpected Android boot header")
    ks,rs,ss=u32(s,8),u32(s,16),u32(s,24); rcs=u32(s,1632); rco=struct.unpack_from("<Q",s,1636)[0]
    ds=u32(s,1648)
    if ss or rcs or rco or not ds: raise ValueError("unexpected second/recovery component or missing stock DTB")
    ko=page; ro=al(ko+ks,page); so=al(ro+rs,page); rto=al(so+ss,page); dto=al(rto+rcs,page); end=dto+ds
    if end>len(s): raise ValueError("stock components exceed image")
    f=s[-64:]
    if f[:4]!=b"AVBf": raise ValueError("stock AVB footer missing")
    maj,minr,orig,vbo,vbs=struct.unpack_from(">IIQQQ",f,4)
    if (maj,minr)!=(1,0) or not(end<=orig<=vbo<len(s)): raise ValueError("invalid AVB footer fields")
    if vbo+vbs>len(s)-64 or s[vbo:vbo+4]!=b"AVB0": raise ValueError("embedded vbmeta invalid")
    old_kernel=s[ko:ko+ks]
    ram=s[ro:ro+rs]; dtb=s[dto:dto+ds]; trailer=s[end:orig]
    if len(old_kernel)!=ks or len(ram)!=rs or len(dtb)!=ds or len(trailer)!=orig-end:
        raise ValueError("truncated stock component")
    if s[576:596]!=bootid(old_kernel,ram,dtb):
        raise ValueError("stock Android boot header ID does not match its original components")
    if b"__overlay__" in dtb or b"fragment@" in dtb:
        raise ValueError("stock boot DTB slot contains an overlay instead of a base-DTB container")
    base_table=table(dtb,"stock boot DTB")
    if base_table["count"]!=1:
        raise ValueError("pinned BEYE4 boot DTB container must contain exactly one base FDT entry")
    overlay_info=None
    if a.stock_dtbo:
        dtbo=a.stock_dtbo.read_bytes(); overlay=a.build_overlay.read_bytes()
        if sha(dtbo)!=DTBO_SHA: raise ValueError("stock DTBO SHA-256 is not pinned BEYE4 input")
        t=table(dtbo,"stock dtbo.img")
        matches=[e for e in t["entries"] if dtbo[e["offset"]:e["offset"]+e["size"]]==overlay]
        if len(matches)!=1: raise ValueError("build overlay does not uniquely match stock DTBO entry")
        overlay_info={"stock_dtbo_sha256":sha(dtbo),"table":t,"overlay_sha256":sha(overlay),"exact_entry_match":True,
                      "note":"Verified DTBO overlay; not substituted for the boot base-DTB container."}
    avb_info=None
    if a.stock_vbmeta:
        vbmeta=a.stock_vbmeta.read_bytes()
        if sha(vbmeta)!=VBMETA_SHA: raise ValueError("stock vbmeta SHA-256 is not the pinned BEYE4 input")
        avb_info=verify_boot_descriptor(vbmeta,s)
        avb_info["stock_vbmeta_sha256"]=sha(vbmeta)
        avb_info["candidate_payload_end"]=None
        avb_info["candidate_payload_fits_descriptor"]=False
    nko=page; nro=al(nko+len(k),page); ndo=al(nro+len(ram),page); nend=ndo+len(dtb); norig=nend+len(trailer)
    if norig>=len(s)-64: raise ValueError("new payload exceeds partition capacity")
    out=bytearray(len(s)); out[:page]=s[:page]; struct.pack_into("<I",out,8,len(k))
    out[nko:nko+len(k)]=k; out[nro:nro+len(ram)]=ram; out[ndo:ndo+len(dtb)]=dtb
    out[nend:norig]=trailer; bid=bootid(k,ram,dtb); out[576:608]=bid+bytes(12)
    result=bytes(out)
    if result[-64:]!=bytes(64) or result.find(b"AVB0",norig)>=0: raise ValueError("stale AVB metadata remains")
    if result[576:596]!=bid or result[nko:nko+len(k)]!=k or result[nro:nro+rs]!=ram or result[ndo:ndo+ds]!=dtb or result[nend:norig]!=trailer:
        raise ValueError("candidate read-back verification failed")
    if avb_info is not None:
        candidate_check=verify_boot_descriptor(vbmeta,s,result)
        avb_info.update(candidate_check)
        avb_info["stock_vbmeta_sha256"]=sha(vbmeta)
        avb_info["candidate_payload_end"]=norig
        avb_info["candidate_payload_fits_descriptor"]=candidate_fits_descriptor(norig,avb_info["descriptor_image_size"])
    a.output.parent.mkdir(parents=True,exist_ok=True); a.output.write_bytes(result)
    report={"status":"STRUCTURAL_ANALYSIS_ONLY_NOT_FLASHABLE","target":"SM-T225 LTE / T225XXSBEYE4 / CSC SKZ",
      "stock":{"sha256":sha(s),"size":len(s),"boot_id_verified":True,"ramdisk_sha256":sha(ram),"ramdisk_size":rs,
        "base_dtb_sha256":sha(dtb),"base_dtb_offset":dto,"base_dtb_size":ds,"trailing_metadata_size":len(trailer),
        "avb_version":f"{maj}.{minr}","avb_original_image_size":orig,"embedded_vbmeta_offset":vbo,"embedded_vbmeta_size":vbs},
      "kernel":{"sha256":sha(k),"gzip_size":len(k),"uncompressed_size":len(im),"arm64_magic":im[56:60].decode()},
      "candidate":{"sha256":sha(result),"size":len(result),"kernel_offset":nko,"ramdisk_offset":nro,"base_dtb_offset":ndo,
        "payload_end_with_trailer":norig,"bytes_past_original_vbmeta_offset":max(0,norig-vbo),
        "boot_id_sha1":bid.hex(),"avb_footer_present":False,"embedded_vbmeta_present":False},
      "checks":{"pinned_stock_boot":True,"stock_boot_id_verified":True,"boot_v2_header":True,"gzip_arm64_kernel":True,"ramdisk_exact":True,
        "base_dtb_container_exact":True,"trailer_exact":True,"boot_id_recomputed":True,
        "stale_avb_removed":True,"overlay_matches_stock_dtbo":overlay_info is not None},
      "stock_base_dtb_table":base_table,"dtbo_overlay":overlay_info,"stock_vbmeta_boot_descriptor":avb_info,
      "avb_status":"Stock vbmeta boot descriptor is parsed and verified against stock boot." if avb_info else "UNRESOLVED: stock vbmeta.img was not supplied to this analysis.",
      "release_gate":"HOLD — DO NOT FLASH. Structural research artifact only.",
      "reasons":["The modified candidate is not authenticated by the stock AVB boot descriptor." if avb_info and not avb_info["candidate_digest_matches"] else "A replacement AVB signature has not been produced or validated.",
        "Candidate component payload exceeds the stock AVB descriptor image_size." if avb_info and not avb_info["candidate_payload_fits_descriptor"] else "No trusted Samsung OEM signing key is available.",
        "Exact BEYE4 bootloader policy is unverified.","No verified recovery/restore or device runtime test exists."]}
    a.report.parent.mkdir(parents=True,exist_ok=True); a.report.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))
if __name__=="__main__":
    try: main()
    except (OSError,ValueError,struct.error) as e: print("repack error:",e,file=sys.stderr); sys.exit(2)
