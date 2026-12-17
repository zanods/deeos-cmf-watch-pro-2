#!/usr/bin/env python3
"""DeeOS v9.4.11 = v9.4.10 (long-notification fix, NOT yet flashed)
+ full single-codepoint color emoji. Existing 1024 glyphs byte-identical;
add every missing codepoint in emoji-expand RANGES present in Noto Color
Emoji cmap, excluding skin tones / regional indicators / ZWJ / VS16.
No flags/skin-tone/family/ZWJ sequences. Rollback = v9.4.9 stable payload.
Versions: 9410 62/53/31/36, rb-for-9410 63/54/32/37,
candidate 64/55/33/38, rollback-to-949 65/56/34/39.
EMULATOR ONLY, no flash."""
import hashlib, importlib.util, json, struct, sys, zipfile
from pathlib import Path
ROOT = Path.home() / "workspace/goals/cmf-watch-pro-2-safe-mod-and-vietnamese-font"
HERE = Path(__file__).parent; FILES = ROOT / "files"
def _load(name, rel):
    s = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
b9410 = _load("build_v9410", "hidden_files/v9410/build_v9410.py")
b949 = b9410.b949; b947 = b949.b947; b944 = b949.b944; emoji = b949.emoji
sys.path[:0] = [str(ROOT / "hidden_files/cmf-watch-utils/tooling/src")]
from fwkit.image import Image
from fwkit import sdfs
VTABLE = b944.VTABLE
def sha(x): return hashlib.sha256(x).hexdigest()

V9410 = FILES / "JX402_V1.0.0.73.vi-ui-slim-v9410-EMULATOR-ONLY.bin"
V9410_SHA = "d74b1744c07f079b2be9deafb688d859eb7a04b96348cf5331e4423bc04f9a08"
V949 = FILES / "JX402_V1.0.0.73.vi-ui-slim-v949-EMULATOR-ONLY.bin"
V949_SHA = "50e2f2ad63a9a41b987e967150ce5c701778cfde2619ff8d52f3bc9b6647708e"
CAND = FILES / "JX402_V1.0.0.73.vi-ui-slim-v9411-EMULATOR-ONLY.bin"
RB = FILES / "JX402_V1.0.0.73.rollback-v949stable-for-v9411-EMULATOR-ONLY.bin"
CAND_V, CAND_VT = b947.V(0x64, 0x55, 33, 0x38), b947.VT(0x64, 0x55, 33, 0x38)
RB_V, RB_VT = b947.V(0x65, 0x56, 34, 0x39), b947.VT(0x65, 0x56, 34, 0x39)
LABEL_OLD = "DeeOS 9.4.10\nrebuild từ 1.0.0.73-wp2.14"
LABEL_NEW = "DeeOS 9.4.11\nrebuild từ 1.0.0.73-wp2.14"

def build_font(old_em):
    from fontTools.ttLib import TTFont
    old = dict(emoji.parse_stock(old_em))
    assert len(old) == 1024, len(old)
    font = TTFont('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf')
    cmap = font.getBestCmap()
    def ok(cp):
        return (cp in cmap and cp not in old
                and not (0x1F3FB <= cp <= 0x1F3FF)
                and cp not in (0x200D, 0xFE0F, 0x20E3)
                and not (0x1F1E6 <= cp <= 0x1F1FF))
    cand = []
    extra_ranges = [(0x2328,0x2328),(0x23CF,0x23CF),(0x26A7,0x26A7),
                    (0x1F7E0,0x1F7EB),(0x1F7F0,0x1F7F0)]
    for a, bb in list(emoji.RANGES) + extra_ranges:
        for cp in range(a, bb + 1):
            if ok(cp):
                cand.append(cp)
    glyphs = dict(old); added = []; skipped = []
    for cp in cand:
        data = emoji.noto_glyph(font, cp)
        if data and len(data) == 2700 and any(data):
            glyphs[cp] = data; added.append(cp)
        else:
            skipped.append(cp)
    assert 0x1F4A2 in glyphs, "anger symbol missing"
    assert not skipped, [hex(c) for c in skipped]
    cps = sorted(glyphs)
    header = struct.pack('<IIII', 0, len(cps), 0, 0)
    table = bytearray(); body = bytearray()
    base = 16 + len(cps) * 16
    for cp in cps:
        table += struct.pack('<IHHIHH', cp, 30, 30, base + len(body), 33, 7)
        body += glyphs[cp]
    new_em = header + bytes(table) + bytes(body)
    chk = dict(emoji.parse_stock(new_em))
    assert len(chk) == len(cps) and cps == sorted(chk)
    for cp, data in old.items():
        assert chk[cp] == data, hex(cp)
    return new_em, cps, sorted(old), added

def build_9411():
    assert sha(V9410.read_bytes()) == V9410_SHA
    img = Image.open(str(V9410))
    before = {n: sha(img.decompressed(n)) for n in img.names}
    app = bytearray(img.app_image()); app_before = bytes(app)
    assert struct.unpack_from("<10I", app, VTABLE) == b9410.CAND_VT
    b9410._assert_haptics(app)
    b944.set_label(app, LABEL_OLD, LABEL_NEW)
    raw = img.decompressed("fonts.bin")
    files = [(e.name, e.data(raw)) for e in sdfs.parse(raw)]
    fmap = dict(files)
    new_em, cps, old_cps, added = build_font(fmap["emoji28.font"])
    (HERE / "emoji28-v9411-full.font").write_bytes(new_em)
    new_files = [(n, new_em if n == "emoji28.font" else d) for n, d in files]
    new_raw = sdfs.pack(new_files)
    assert all(sdfs.verify(new_raw, e) for e in sdfs.parse(new_raw))
    assert [e.name for e in sdfs.parse(new_raw)] == [n for n, _ in files]
    for (n, d), (_, d2) in zip(files, new_files):
        if n != "emoji28.font":
            assert d == d2, n
    assert len(new_raw) < 12 * 1024 * 1024, len(new_raw)
    img.set_decompressed("fonts.bin", new_raw)
    info = b944.finish_variant(img, app, CAND_V, CAND_VT, CAND, LABEL_NEW)
    for n in ("res.bin", "res_e.bin", "sdfs_k.bin"):
        assert info["payload_sha256"][n] == before[n], n
    fin = bytes(Image.open(str(CAND)).app_image())
    assert len(fin) == len(app_before)
    diffs = [i for i in range(len(app_before)) if fin[i] != app_before[i]]
    allowed = set(range(VTABLE, VTABLE + 40)) | set(range(0x18, 0x24))
    lab = app_before.find(b"DeeOS 9.4.10")
    allowed |= set(range(lab, lab + len(LABEL_NEW.encode())))
    extra = [hex(i) for i in diffs if i not in allowed]
    assert not extra, extra[:20]
    info["app_diff_count_vs_v9410"] = len(diffs)
    info["patch_log"] = {
        "label": "DeeOS 9.4.10 -> 9.4.11",
        "base": "v9.4.10 incl long-notification fix (user not flashed 9410)",
        "emoji_font": {
            "before_count": len(old_cps), "after_count": len(cps),
            "added_count": len(added),
            "added_codepoints": [hex(c) for c in added],
            "anger_1F4A2_included": 0x1F4A2 in cps,
            "existing_1024_byte_identical": True,
            "emoji_font_before_bytes": len(fmap["emoji28.font"]),
            "emoji_font_after_bytes": len(new_em),
            "fonts_raw_before": len(raw), "fonts_raw_after": len(new_raw),
            "fonts_reservation": 12 * 1024 * 1024},
        "haptics_inherited": "single-pulse Tick asserted",
        "excluded": "flags/skin tones/family/ZWJ/keycap sequences degrade"}
    return info

def build_rollback():
    assert sha(V949.read_bytes()) == V949_SHA
    img = Image.open(str(V949))
    before = {n: sha(img.decompressed(n)) for n in img.names}
    app = bytearray(img.app_image()); app_before = bytes(app)
    assert struct.unpack_from("<10I", app, VTABLE) == b949.CAND_VT
    info = b944.finish_variant(img, app, RB_V, RB_VT, RB, "DeeOS 9.4.9")
    for n in ("res.bin", "fonts.bin", "res_e.bin", "sdfs_k.bin"):
        assert info["payload_sha256"][n] == before[n], n
    fin = bytes(Image.open(str(RB)).app_image())
    diffs = {i for i in range(len(fin)) if fin[i] != app_before[i]}
    allowed = set(range(VTABLE, VTABLE + 40)) | set(range(0x18, 0x24))
    assert diffs <= allowed
    info["note"] = "v9.4.9 stable payload byte-identical; versions above 9411"
    return info

def build_installer():
    src = FILES / "deeos-loader-installer-windows-v9410.zip"
    out = FILES / "deeos-loader-installer-windows-v9411.zip"
    zin = zipfile.ZipFile(src); names = zin.namelist()
    assert not any(x in n.lower() for n in names
                   for x in ("v9-lab", "markets", "orbit", "vibration")), names
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for n in names:
            data = zin.read(n); new = n.replace("v9410", "v9411")
            if n.endswith(("install.ps1", "README.txt")):
                data = data.decode().replace("9.4.10", "9.4.11").encode()
            zout.writestr(new, data)
    z = zipfile.ZipFile(out)
    assert z.testzip() is None
    sums = {}
    for line in z.read("deeos-loader-installer-windows-v9411/SHA256SUMS.txt").decode().splitlines():
        h, pth = line.split(None, 1); sums[pth.strip()] = h
    for pth, h in sums.items():
        assert sha(z.read("deeos-loader-installer-windows-v9411/" + pth)) == h, pth
    return {"path": str(out), "bytes": out.stat().st_size,
            "sha256": sha(out.read_bytes()), "entries": z.namelist(),
            "apps_verified": sorted(sums), "zip_crc_ok": True}

if __name__ == "__main__":
    manifest = {"v9411": build_9411(), "rollback": build_rollback(),
                "installer": build_installer(), "flash": "NO - emulator only"}
    (HERE / "v9411-manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, default=str) + "\n")
    for k in ("v9411", "rollback", "installer"):
        m = manifest[k]
        print(k, m.get("bytes") or m.get("size"), m.get("sha256"))
    print("font", {k: v for k, v in
          manifest["v9411"]["patch_log"]["emoji_font"].items()
          if k != "added_codepoints"})
