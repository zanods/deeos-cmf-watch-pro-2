#!/usr/bin/env python3
"""DeeOS v9.4.9. EMULATOR ONLY, NO physical flash.
v9.4.9 = v9.4.8 (flashed OK by Thanh 2026-12-11) + emoji routing fix
+ emoji font 512 -> 1024 glyphs. Nothing else changes:
res/res_e/sdfs_k payloads byte-identical to 9.4.8 (streetlamp music,
gas menu), single-pulse haptics asserted, Vietnamese UI kept.

Root cause of 'Em box': stock routing threshold cp > 0x1F2FF sends only
astral emoji to the emoji font; 223/512 glyphs in the expanded font
(BMP hearts/sparkles/star/coffee/check + low astral) were unreachable
and fell to the text font -> tofu box. Fix: appended helper
is_emoji(cp in r12) -> flags HI=yes / LS=no, preserving r0-r11:
  cp > 0x1F2FF -> yes (stock behaviour, incl. skin tones/ZWJ/VS16
  sequences degrade as before); cp < 0x203C -> no; else binary-search
  the live emoji font table (global struct 0x380436F8, opened flag
  +0x48 == 1, entries +0x30, count +0x34, stride 16, cp at +0 --
  same layout as stock lookup 0x101D73B6). Font not opened -> no.
6 trampolines replace the 6 stock cmp-vs-0x1F2FF sites (alloc count,
draw store, bitmap, descriptor, image, line-break class).
Overlay appended at app end 0x10263068, 200 B total.

Font: existing 512 glyphs byte-identical, +512 new from Noto Color
Emoji (emoji-expand/build_emoji.py noto_glyph/parse_stock/RANGES),
priority missing common/commerce/transport/faces first, then range
order; no new skin tones/ZWJ/VS16/regional indicators.
fonts.bin: emoji28.font only, other entries identical, < 12 MiB.

Versions candidate res 0x60/fonts 0x51/res_e 29/sdfs_k 0x34 (above
9.4.8 0x5e/0x4f/27/0x32 and rollback-for-948 0x5f/0x50/28/0x33).
Rollback = v9.4.8 payload byte-identical, label 'DeeOS 9.4.8',
versions 0x61/0x52/30/0x35. Installer loader+5 apps, NO Vibration
Lab/v9-lab/Markets/Orbit. Chain 9.4.8 -> 9.4.9 -> rollback 9.4.8.
Phase2 (list-card / title modifier strip) NOT included: sites
0x10072540/0x100725A0 are lv_label_set_long_mode(4) calls and
0x100D4E8E is the notify capture_wrap hook; no emoji-enable flag
found there. List rendering to be proven by emulator instead."""
import hashlib, importlib.util, json, struct, sys, zipfile
from pathlib import Path
ROOT = Path.home() / "workspace/goals/cmf-watch-pro-2-safe-mod-and-vietnamese-font"
HERE = Path(__file__).parent; FILES = ROOT / "files"
def _load(name, rel):
    s = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
b948 = _load("build_v948", "hidden_files/v948/build_v948.py")
b947 = b948.b947; b944 = b948.b944; b = b944.b  # build_v942 machinery
emoji = _load("build_emoji", "hidden_files/emoji-expand/build_emoji.py")
b81 = emoji.b81
sys.path[:0] = [str(ROOT / "hidden_files/cmf-watch-utils/tooling/src")]
from fwkit.image import Image
from fwkit import sdfs
VTABLE = b944.VTABLE
def sha(x): return hashlib.sha256(x).hexdigest()

V948 = FILES / "JX402_V1.0.0.73.vi-ui-slim-v948-EMULATOR-ONLY.bin"
V948_SHA = "d1285b20251b0ae07065eedd2af4efeb0a3d97a6b1c35c4ee68cee72b07fb0cd"
CAND = FILES / "JX402_V1.0.0.73.vi-ui-slim-v949-EMULATOR-ONLY.bin"
RB = FILES / "JX402_V1.0.0.73.rollback-v948stable-for-v949-EMULATOR-ONLY.bin"
CAND_V, CAND_VT = b947.V(0x60, 0x51, 29, 0x34), b947.VT(0x60, 0x51, 29, 0x34)
RB_V, RB_VT = b947.V(0x61, 0x52, 30, 0x35), b947.VT(0x61, 0x52, 30, 0x35)
OVERLAY_BASE = 0x10263068
OVERLAY_SIZE = 256

# ---------------------------------------------------------------- overlay
HELPER_ASM = """
is_emoji:
push {r0, r1, r2, r3, r4}
movw r0, #0x2fff
movt r0, #0x1
cmp r12, r0
bhi yes
movw r0, #0x203c
cmp r12, r0
blo no
movw r0, #0x36f8
movt r0, #0x3804
ldr r1, [r0, #0x48]
cmp r1, #1
bne no
ldr r2, [r0, #0x30]
ldr r3, [r0, #0x34]
movs r1, #0
loop:
cmp r1, r3
bhs no
adds r4, r1, r3
lsrs r4, r4, #1
lsls r0, r4, #4
add r0, r0, r2
ldr r0, [r0]
cmp r12, r0
beq yes
blo lower
adds r1, r4, #1
b loop
lower:
mov r3, r4
b loop
yes:
cmp r0, #0
pop {r0, r1, r2, r3, r4}
bx lr
no:
cmp r0, r0
pop {r0, r1, r2, r3, r4}
bx lr
"""
# (name, site VA, orig bytes, trampoline asm template with {H}=helper VA)
SITES = [
    ("alloc", 0x1005B204, "434584bf0136b6b2",
     "push.w {r12, lr}\nmov r12, r3\nbl #{H}\npop.w {r12, lr}\nitt hi\naddhi r6, #1\n"
     "uxthhi r6, r6\nbx lr\n"),
    ("draw", 0x10058C08, "934219d8",
     "push.w {r12, lr}\nmov r12, r3\nbl #{H}\npop.w {r12, lr}\nbls Llo\nb #0x10058c40\nLlo:\nb #0x10058c0c\n"),
    ("bitmap", 0x10185918, "9a4207d9",
     "push.w {r12, lr}\nmov r12, r2\nbl #{H}\npop.w {r12, lr}\nbhi Lhi\nb #0x1018592c\nLhi:\nb #0x1018591c\n"),
    ("dsc", 0x101859B8, "9a4205d9",
     "push.w {r12, lr}\nmov r12, r2\nbl #{H}\npop.w {r12, lr}\nbhi Lhi\nb #0x101859c8\nLhi:\nb #0x101859bc\n"),
    ("img", 0x10185B12, "99420ad8",
     "push.w {r12, lr}\nmov r12, r1\nbl #{H}\npop.w {r12, lr}\nbls Llo\nb #0x10185b2c\nLlo:\nb #0x10185b16\n"),
    ("break", 0x1013B68E, "9e42a7d8",
     "push.w {r12, lr}\nmov r12, r6\nbl #{H}\npop.w {r12, lr}\nbls Llo\nb #0x1013b5e2\nLlo:\nb #0x1013b692\n"),
]

def build_overlay():
    """Helper first, then trampolines; pad to OVERLAY_SIZE.
    Returns (overlay_bytes, {name: tramp_va}, helper_va)."""
    helper = b81.assemble(HELPER_ASM, OVERLAY_BASE)
    code = bytearray(helper)
    tramps = {}
    for name, site, orig, tmpl in SITES:
        while len(code) % 2:
            code.append(0)
        va = OVERLAY_BASE + len(code)
        tramps[name] = va
        code += b81.assemble(tmpl.replace("{H}", hex(OVERLAY_BASE)), va)
    assert len(code) <= OVERLAY_SIZE, len(code)
    real = len(code)
    code += b"\x00" * (OVERLAY_SIZE - len(code))
    return bytes(code), tramps, OVERLAY_BASE, real

# ---------------------------------------------------------------- font
# Priority additions: the verified-missing common set first, then
# commerce/transport/faces/hands/objects people actually receive.
PRIORITY_NEW = [
    0x1F44E, 0x1F4AF, 0x1F355, 0x1F381, 0x1F680, 0x1F697, 0x1F3B5,
    0x1F4F1, 0x1F6D2, 0x1F4E6, 0x1F69A, 0x1F4B8, 0x1F9FE, 0x1F642,
    0x1F60C, 0x1F62E, 0x1F92B, 0x1F92D, 0x1F97A, 0x1F911, 0x1F92A,
    0x1F928,
    # commerce / money / delivery / tech
    0x1F6D1, 0x1F6D5, 0x1F6D6, 0x1F6D7, 0x1F6DC, 0x1F6DD, 0x1F6DE,
    0x1F4B0, 0x1F4B1, 0x1F4B2, 0x1F4B3, 0x1F4B4, 0x1F4B5, 0x1F4B6,
    0x1F4B7, 0x1F4B9, 0x1F4BA, 0x1F4BB, 0x1F4BD, 0x1F4BE, 0x1F4BF,
    0x1F4C0, 0x1F4C1, 0x1F4C2, 0x1F4C3, 0x1F4C4, 0x1F4C5, 0x1F4C6,
    0x1F4C7, 0x1F4C8, 0x1F4C9, 0x1F4CA, 0x1F4CB, 0x1F4CC, 0x1F4CD,
    0x1F4CE, 0x1F4CF, 0x1F4D0, 0x1F4D1, 0x1F4D2, 0x1F4D3, 0x1F4D4,
    0x1F4D5, 0x1F4D6, 0x1F4D7, 0x1F4D8, 0x1F4D9, 0x1F4DA, 0x1F4DB,
    0x1F4DC, 0x1F4DD, 0x1F4DE, 0x1F4DF, 0x1F4E0, 0x1F4E1, 0x1F4E2,
    0x1F4E3, 0x1F4E4, 0x1F4E5, 0x1F4E7, 0x1F4E8, 0x1F4E9, 0x1F4EA,
    0x1F4EB, 0x1F4EC, 0x1F4ED, 0x1F4EE, 0x1F4EF, 0x1F4F0, 0x1F4F2,
    0x1F4F3, 0x1F4F4, 0x1F4F5, 0x1F4F6, 0x1F4F7, 0x1F4F8, 0x1F4F9,
    0x1F4FA, 0x1F4FB, 0x1F4FC, 0x1F4FD, 0x1F4FE, 0x1F4FF,
    # transport
    0x1F680, 0x1F681, 0x1F682, 0x1F683, 0x1F684, 0x1F685, 0x1F686,
    0x1F687, 0x1F688, 0x1F689, 0x1F68A, 0x1F68B, 0x1F68C, 0x1F68D,
    0x1F68E, 0x1F68F, 0x1F690, 0x1F691, 0x1F692, 0x1F693, 0x1F694,
    0x1F695, 0x1F696, 0x1F698, 0x1F699, 0x1F69B, 0x1F69C, 0x1F69D,
    0x1F69E, 0x1F69F, 0x1F6A0, 0x1F6A1, 0x1F6A2, 0x1F6A3, 0x1F6A4,
    0x1F6A5, 0x1F6A6, 0x1F6A7, 0x1F6A8, 0x1F6A9, 0x1F6AA, 0x1F6AB,
    0x1F6AC, 0x1F6AD, 0x1F6AE, 0x1F6AF, 0x1F6B0, 0x1F6B1, 0x1F6B2,
    0x1F6B3, 0x1F6B4, 0x1F6B5, 0x1F6B6, 0x1F6B7, 0x1F6B8, 0x1F6B9,
    0x1F6BA, 0x1F6BB, 0x1F6BC, 0x1F6BD, 0x1F6BE, 0x1F6BF, 0x1F6C0,
    0x1F6C1, 0x1F6C2, 0x1F6C3, 0x1F6C4, 0x1F6C5, 0x1F6C6, 0x1F6C7,
    0x1F6C8, 0x1F6C9, 0x1F6CA, 0x1F6CB, 0x1F6CC, 0x1F6CD, 0x1F6CE,
    0x1F6CF, 0x1F6D0, 0x1F6D3, 0x1F6D4, 0x1F6D8, 0x1F6D9, 0x1F6DA,
    0x1F6DB, 0x1F6E0, 0x1F6E1, 0x1F6E2, 0x1F6E3, 0x1F6E4, 0x1F6E5,
    0x1F6E9, 0x1F6EB, 0x1F6EC, 0x1F6F0, 0x1F6F1, 0x1F6F2, 0x1F6F3,
    0x1F6F4, 0x1F6F5, 0x1F6F6, 0x1F6F7, 0x1F6F8, 0x1F6F9, 0x1F6FA,
    0x1F6FB, 0x1F6FC, 0x1F6FD, 0x1F6FE, 0x1F6FF,
    # faces / people / hands not yet in
    0x1F600, 0x1F601, 0x1F602, 0x1F603, 0x1F604, 0x1F605, 0x1F606,
    0x1F607, 0x1F608, 0x1F609, 0x1F60A, 0x1F60B, 0x1F60D, 0x1F60E,
    0x1F60F, 0x1F610, 0x1F611, 0x1F612, 0x1F613, 0x1F614, 0x1F615,
    0x1F616, 0x1F617, 0x1F618, 0x1F619, 0x1F61A, 0x1F61B, 0x1F61C,
    0x1F61D, 0x1F61E, 0x1F61F, 0x1F620, 0x1F621, 0x1F622, 0x1F623,
    0x1F624, 0x1F625, 0x1F626, 0x1F627, 0x1F628, 0x1F629, 0x1F62A,
    0x1F62B, 0x1F62C, 0x1F62D, 0x1F62E, 0x1F62F, 0x1F630, 0x1F631,
    0x1F632, 0x1F633, 0x1F634, 0x1F635, 0x1F636, 0x1F637, 0x1F638,
    0x1F639, 0x1F63A, 0x1F63B, 0x1F63C, 0x1F63D, 0x1F63E, 0x1F63F,
    0x1F640, 0x1F641, 0x1F642, 0x1F643, 0x1F644, 0x1F645, 0x1F646,
    0x1F647, 0x1F648, 0x1F649, 0x1F64A, 0x1F64B, 0x1F64C, 0x1F64D,
    0x1F64E, 0x1F64F,
    0x1F90C, 0x1F90D, 0x1F90E, 0x1F90F, 0x1F918, 0x1F919, 0x1F91A,
    0x1F91B, 0x1F91C, 0x1F91D, 0x1F91E, 0x1F91F, 0x1F926, 0x1F927,
    0x1F930, 0x1F931, 0x1F932, 0x1F933, 0x1F934, 0x1F935, 0x1F936,
    0x1F937, 0x1F938, 0x1F939, 0x1F93A, 0x1F93B, 0x1F93C, 0x1F93D,
    0x1F93E, 0x1F93F, 0x1F940, 0x1F941, 0x1F942, 0x1F943, 0x1F944,
    0x1F945, 0x1F946, 0x1F947, 0x1F948, 0x1F949, 0x1F94A, 0x1F94B,
    0x1F94C, 0x1F94D, 0x1F94E, 0x1F94F, 0x1F950, 0x1F951, 0x1F952,
    0x1F953, 0x1F954, 0x1F955, 0x1F956, 0x1F957, 0x1F958, 0x1F959,
    0x1F95A, 0x1F95B, 0x1F95C, 0x1F95D, 0x1F95E, 0x1F95F, 0x1F960,
    0x1F961, 0x1F962, 0x1F963, 0x1F964, 0x1F965, 0x1F966, 0x1F967,
    0x1F968, 0x1F969, 0x1F96A, 0x1F96B, 0x1F96C, 0x1F96D, 0x1F96E,
    0x1F96F, 0x1F970, 0x1F971, 0x1F972, 0x1F973, 0x1F974, 0x1F975,
    0x1F976, 0x1F977, 0x1F978, 0x1F979, 0x1F97A, 0x1F97B, 0x1F97C,
    0x1F97D, 0x1F97E, 0x1F97F, 0x1F980, 0x1F981, 0x1F982, 0x1F983,
    0x1F984, 0x1F985, 0x1F986, 0x1F987, 0x1F988, 0x1F989, 0x1F98A,
    0x1F98B, 0x1F98C, 0x1F98D, 0x1F98E, 0x1F98F, 0x1F990, 0x1F991,
    0x1F992, 0x1F993, 0x1F994, 0x1F995, 0x1F996, 0x1F997, 0x1F998,
    0x1F999, 0x1F99A, 0x1F99B, 0x1F99C, 0x1F99D, 0x1F99E, 0x1F99F,
    0x1F9A0, 0x1F9A1, 0x1F9A2, 0x1F9A3, 0x1F9A4, 0x1F9A5, 0x1F9A6,
    0x1F9A7, 0x1F9A8, 0x1F9A9, 0x1F9AA, 0x1F9AB, 0x1F9AC, 0x1F9AD,
    0x1F9AE, 0x1F9AF, 0x1F9B0, 0x1F9B1, 0x1F9B2, 0x1F9B3, 0x1F9B4,
    0x1F9B5, 0x1F9B6, 0x1F9B7, 0x1F9B8, 0x1F9B9, 0x1F9BA, 0x1F9BB,
    0x1F9BC, 0x1F9BD, 0x1F9BE, 0x1F9BF, 0x1F9C0, 0x1F9C1, 0x1F9C2,
    0x1F9C3, 0x1F9C4, 0x1F9C5, 0x1F9C6, 0x1F9C7, 0x1F9C8, 0x1F9C9,
    0x1F9CA, 0x1F9CB, 0x1F9CC, 0x1F9CD, 0x1F9CE, 0x1F9CF, 0x1F9D0,
    0x1F9D1, 0x1F9D2, 0x1F9D3, 0x1F9D4, 0x1F9D5, 0x1F9D6, 0x1F9D7,
    0x1F9D8, 0x1F9D9, 0x1F9DA, 0x1F9DB, 0x1F9DC, 0x1F9DD, 0x1F9DE,
    0x1F9DF, 0x1F9E0, 0x1F9E1, 0x1F9E2, 0x1F9E3, 0x1F9E4, 0x1F9E5,
    0x1F9E6, 0x1F9E7, 0x1F9E8, 0x1F9E9, 0x1F9EA, 0x1F9EB, 0x1F9EC,
    0x1F9ED, 0x1F9EE, 0x1F9EF, 0x1F9F0, 0x1F9F1, 0x1F9F2, 0x1F9F3,
    0x1F9F4, 0x1F9F5, 0x1F9F6, 0x1F9F7, 0x1F9F8, 0x1F9F9, 0x1F9FA,
    0x1F9FB, 0x1F9FC, 0x1F9FD, 0x1F9FE, 0x1F9FF,
]
TARGET = 1024

def build_font(old_em):
    from fontTools.ttLib import TTFont
    old = dict(emoji.parse_stock(old_em))
    assert len(old) == 512, len(old)
    font = TTFont('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf')
    cmap = font.getBestCmap()
    def ok(cp):
        return (cp in cmap and cp not in old
                and not (0x1F3FB <= cp <= 0x1F3FF)      # skin tones
                and cp not in (0x200D, 0xFE0F)          # ZWJ / VS16
                and not (0x1F1E6 <= cp <= 0x1F1FF))     # regional ind.
    pri = [c for c in dict.fromkeys(PRIORITY_NEW) if ok(c)]
    cand = []
    for a, bb in emoji.RANGES:
        for cp in range(a, bb + 1):
            if ok(cp):
                cand.append(cp)
    ordered = pri + [c for c in cand if c not in set(pri)]
    glyphs = dict(old)
    added = []
    for cp in ordered:
        if len(glyphs) >= TARGET:
            break
        data = emoji.noto_glyph(font, cp)
        if data and len(data) == 2700:
            glyphs[cp] = data
            added.append(cp)
    assert len(glyphs) == TARGET, len(glyphs)
    # the verified-missing common set must all be in
    must = [0x1F44E, 0x1F4AF, 0x1F355, 0x1F381, 0x1F680, 0x1F697,
            0x1F3B5, 0x1F4F1, 0x1F6D2, 0x1F4E6, 0x1F69A, 0x1F4B8,
            0x1F9FE, 0x1F642, 0x1F60C, 0x1F62E, 0x1F92B, 0x1F92D,
            0x1F97A, 0x1F911, 0x1F92A, 0x1F928]
    missing = [hex(c) for c in must if c not in glyphs]
    assert not missing, missing
    cps = sorted(glyphs)
    header = struct.pack('<IIII', 0, len(cps), 0, 0)
    table = bytearray(); body = bytearray()
    base = 16 + len(cps) * 16
    for cp in cps:
        table += struct.pack('<IHHIHH', cp, 30, 30, base + len(body), 33, 7)
        body += glyphs[cp]
    new_em = header + bytes(table) + bytes(body)
    # existing 512 glyphs byte-identical in the new font
    chk = dict(emoji.parse_stock(new_em))
    assert len(chk) == TARGET
    for cp, data in old.items():
        assert chk[cp] == data, hex(cp)
    return new_em, cps, sorted(old), added

def build_949():
    assert sha(V948.read_bytes()) == V948_SHA
    img = Image.open(str(V948))
    before = {n: sha(img.decompressed(n)) for n in img.names}
    app = bytearray(img.app_image()); app_before = bytes(app)
    assert struct.unpack_from("<10I", app, VTABLE) == b948.CAND_VT
    assert 0x10000000 + len(app) == 0x10263064, hex(len(app))
    # single-pulse haptics inherited intact
    pats = {i: struct.unpack_from("<HHII", app, b947.PAT_TABLE_OFF + i * 12)
            for i in range(10)}
    for i in b947.PAT_PATCH:
        assert pats[i] == b947.PAT_TICK, (i, pats[i])
    for i in (3, 5, 9):
        assert pats[i] == b947.PAT_BEFORE[i], i
    assert struct.unpack_from('<I', app, b947.PROP27_PTR_OFF)[0] == b947.PLAY_GUARD
    b944.set_label(app, "DeeOS 9.4.8\nrebuild từ 1.0.0.73-wp2.14",
                   "DeeOS 9.4.9\nrebuild từ 1.0.0.73-wp2.14")
    # --- overlay + trampolines ---
    overlay, tramps, helper_va, real = build_overlay()
    while len(app) % 8:
        app.append(0)
    assert 0x10000000 + len(app) == OVERLAY_BASE
    app += overlay
    site_log = {}
    for name, site, orig, _tmpl in SITES:
        off = site - 0x10000000
        orig_b = bytes.fromhex(orig)
        assert bytes(app_before[off:off + len(orig_b)]) == orig_b, name
        patch = b.thumb_bl(site, tramps[name])
        if len(orig_b) == 8:      # alloc: bl + nop + nop
            patch += b"\x00\xbf\x00\xbf"
        assert len(patch) == len(orig_b), name
        app[off:off + len(patch)] = patch
        site_log[name] = {"site": hex(site), "orig": orig,
                          "patch": patch.hex(), "tramp": hex(tramps[name])}
    # --- fonts.bin: emoji28.font only ---
    raw = img.decompressed("fonts.bin")
    files = [(e.name, e.data(raw)) for e in sdfs.parse(raw)]
    fmap = dict(files)
    new_em, cps, old_cps, added = build_font(fmap["emoji28.font"])
    (HERE / "emoji28-v949-1024.font").write_bytes(new_em)
    new_files = [(n, new_em if n == "emoji28.font" else d) for n, d in files]
    new_raw = sdfs.pack(new_files)
    assert all(sdfs.verify(new_raw, e) for e in sdfs.parse(new_raw))
    assert [e.name for e in sdfs.parse(new_raw)] == [n for n, _ in files]
    for (n, d), (_, d2) in zip(files, new_files):
        if n != "emoji28.font":
            assert d == d2, n
    assert len(new_raw) < 12 * 1024 * 1024, len(new_raw)
    img.set_decompressed("fonts.bin", new_raw)
    info = b944.finish_variant(img, app, CAND_V, CAND_VT, CAND,
                               "DeeOS 9.4.9\nrebuild từ 1.0.0.73-wp2.14")
    for n in ("res.bin", "res_e.bin", "sdfs_k.bin"):
        assert info["payload_sha256"][n] == before[n], n
    fin = bytes(Image.open(str(CAND)).app_image())
    assert len(fin) == len(app_before) + 4 + OVERLAY_SIZE, len(fin)
    diffs = [i for i in range(len(app_before)) if fin[i] != app_before[i]]
    allowed = set(range(VTABLE, VTABLE + 40)) | set(range(0x18, 0x24))
    for name, site, orig, _t in SITES:
        allowed |= set(range(site - 0x10000000,
                             site - 0x10000000 + len(bytes.fromhex(orig))))
    lab = app_before.find("DeeOS 9.4.8".encode())
    allowed |= set(range(lab, lab + 16))
    extra = [hex(i) for i in diffs if i not in allowed]
    assert not extra, extra[:20]
    info["app_diff_count_vs_v948_inplace"] = len(diffs)
    info["app_appended_bytes"] = len(fin) - len(app_before)
    info["patch_log"] = {
        "label": "DeeOS 9.4.8 -> 9.4.9 (rebuild tu 1.0.0.73-wp2.14)",
        "emoji_routing": {
            "helper_va": hex(helper_va), "overlay_base": hex(OVERLAY_BASE),
            "overlay_bytes": OVERLAY_SIZE, "overlay_code_bytes": real,
            "overlay_sha256": sha(overlay),
            "contract": "cp in r12, flags HI=yes/LS=no, preserves r0-r11; "
                          "trampolines preserve r12+lr (push.w/pop.w) around helper; "
                          "non-leaf functions, lr saved in prologue)",
            "sites": site_log},
        "emoji_font": {
            "before_count": len(old_cps), "after_count": len(cps),
            "added_count": len(added),
            "added_codepoints": [hex(c) for c in added],
            "existing_512_byte_identical": True,
            "emoji_font_before_bytes": len(fmap["emoji28.font"]),
            "emoji_font_after_bytes": len(new_em),
            "fonts_raw_before": len(raw), "fonts_raw_after": len(new_raw),
            "fonts_reservation": 12 * 1024 * 1024},
        "haptics_inherited": "v9.4.7 pattern table asserted: 0,1,2,4,6,7,8,9 Tick; 3/5 exceptions kept",
        "phase2": "not included: 0x10072540/0x100725a0 = lv_label_set_long_mode(4); "
                  "0x100d4e8e = notify capture_wrap hook; no emoji-enable flag there"}
    return info

def build_rollback():
    assert sha(V948.read_bytes()) == V948_SHA
    img = Image.open(str(V948))
    before = {n: sha(img.decompressed(n)) for n in img.names}
    app = bytearray(img.app_image())
    assert struct.unpack_from("<10I", app, VTABLE) == b948.CAND_VT
    info = b944.finish_variant(img, app, RB_V, RB_VT, RB, "DeeOS 9.4.8")
    for n in ("res.bin", "fonts.bin", "res_e.bin", "sdfs_k.bin"):
        assert info["payload_sha256"][n] == before[n], n
    info["note"] = ("v9.4.8 payloads byte-identical to the flashed v9.4.8; "
                    "app differs only vtable+ACTH; label DeeOS 9.4.8")
    return info

def build_installer():
    src = FILES / "deeos-loader-installer-windows-v948.zip"
    out = FILES / "deeos-loader-installer-windows-v949.zip"
    zin = zipfile.ZipFile(src); names = zin.namelist()
    assert not any(x in n.lower() for n in names
                   for x in ("v9-lab", "markets", "orbit", "vibration")), names
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for n in names:
            data = zin.read(n); new = n.replace("v948", "v949")
            if n.endswith(("install.ps1", "README.txt")):
                data = data.decode().replace("9.4.8", "9.4.9").encode()
            zout.writestr(new, data)
    z = zipfile.ZipFile(out)
    assert z.testzip() is None
    sums = {}
    for line in z.read("deeos-loader-installer-windows-v949/SHA256SUMS.txt").decode().splitlines():
        h, pth = line.split(None, 1); sums[pth.strip()] = h
    assert sorted(sums) == ["apps/calendar.wp2app", "apps/loader.wp2app",
                            "apps/reminders.wp2app", "apps/storage.wp2app",
                            "apps/vela-nav.wp2app", "apps/weather.wp2app"], sorted(sums)
    for pth, h in sums.items():
        assert sha(z.read("deeos-loader-installer-windows-v949/" + pth)) == h, pth
    return {"path": str(out), "bytes": out.stat().st_size,
            "sha256": sha(out.read_bytes()), "entries": z.namelist(),
            "apps_verified": sorted(sums), "zip_crc_ok": True}

if __name__ == "__main__":
    manifest = {"v949": build_949(), "rollback": build_rollback(),
                "installer": build_installer(),
                "flash": "NO - emulator/offline only"}
    (HERE / "v949-manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False, default=str) + "\n")
    for k in ("v949", "rollback", "installer"):
        m = manifest[k]
        print(k, m.get("bytes") or m.get("size"), m.get("sha256"))
    print("overlay", manifest["v949"]["patch_log"]["emoji_routing"])
    print("font", {k: v for k, v in
                   manifest["v949"]["patch_log"]["emoji_font"].items()
                   if k != "added_codepoints"})
