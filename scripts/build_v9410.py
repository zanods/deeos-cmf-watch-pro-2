#!/usr/bin/env python3
"""DeeOS v9.4.10 build SKELETON. EMULATOR ONLY, NO physical flash.

v9.4.10 = v9.4.9 (files/...vi-ui-slim-v949-EMULATOR-ONLY.bin,
SHA-256 50e2f2ad...b6647708e) + long-notification patch (NOT YET
WRITTEN -- see apply_notification_patch placeholder below; this
script refuses to build a candidate until that hook is filled in
from RE evidence) + label 9.4.9 -> 9.4.10. Nothing else may change:
res/fonts/res_e/sdfs_k payloads byte-identical to 9.4.9 (asserted),
single-pulse haptics asserted, Vietnamese UI / emoji 1024 kept.

Version discipline (same +2/+1 ladder as 9.4.8 -> 9.4.9):
  v9.4.9            res 0x60 / fonts 0x51 / res_e 29 / sdfs_k 0x34
  rollback-for-949  res 0x61 / fonts 0x52 / res_e 30 / sdfs_k 0x35
                    (already shipped; candidate MUST be above it,
                    else a watch that took that rollback rejects it)
  v9.4.10 candidate res 0x62 / fonts 0x53 / res_e 31 / sdfs_k 0x36
  rollback-to-949   res 0x63 / fonts 0x54 / res_e 32 / sdfs_k 0x37
                    (= v9.4.9 payload byte-identical, label stays
                    'DeeOS 9.4.9', app differs only vtable+ACTH)
Chain: 9.4.9 -> 9.4.10 -> rollback 9.4.9. After rollback, 9.4.10
cannot be re-flashed (lower version); build a newer version instead.
Installer: deeos-loader-installer-windows-v949.zip re-zipped as
-v9410 (entry names + install.ps1/README 9.4.9 -> 9.4.10 only;
loader + 5 apps byte-identical, NO Vibration Lab/v9-lab/Markets/
Orbit), same as build_v949.build_installer.

App partition: patched in place on the decompressed app image from
fwkit Image.app_image(), repacked by b944.finish_variant()
(pack vtable -> b.fix_acth -> b.replace_app rewrites TEMP.bin
ota.xml app.bin size/crc + fix_crcs -> set_xml_versions -> finish
= img.save + TEMP/outer CRC fix + fwkit verify). Resource payloads
only change if img.set_decompressed() is called -- this skeleton
never calls it. App appends are allowed (v9.4.9 appended its
256B emoji overlay at 0x10263068); v9.4.9 app ends at 0x10263168
(len 0x263168, 8-aligned), so a new overlay starts there.

Usage:
  build_v9410.py --check   validate inputs/versions/label room/
                           installer source; writes NOTHING
  build_v9410.py           full build (candidate first; fails at
                           the patch placeholder until implemented,
                           before any output file is written)"""
import hashlib, importlib.util, json, struct, sys, zipfile
from pathlib import Path
ROOT = Path.home() / "workspace/goals/cmf-watch-pro-2-safe-mod-and-vietnamese-font"
HERE = Path(__file__).parent; FILES = ROOT / "files"
def _load(name, rel):
    s = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
b949 = _load("build_v949", "hidden_files/v949/build_v949.py")
b947 = b949.b947; b944 = b949.b944; b = b949.b  # build_v942 machinery
sys.path[:0] = [str(ROOT / "hidden_files/cmf-watch-utils/tooling/src")]
from fwkit.image import Image
VTABLE = b944.VTABLE
def sha(x): return hashlib.sha256(x).hexdigest()

V949 = FILES / "JX402_V1.0.0.73.vi-ui-slim-v949-EMULATOR-ONLY.bin"
V949_SHA = "50e2f2ad63a9a41b987e967150ce5c701778cfde2619ff8d52f3bc9b6647708e"
CAND = FILES / "JX402_V1.0.0.73.vi-ui-slim-v9410-EMULATOR-ONLY.bin"
RB = FILES / "JX402_V1.0.0.73.rollback-v949stable-for-v9410-EMULATOR-ONLY.bin"
# v9.4.9 candidate + its shipped rollback (candidate must exceed both)
V949_V, V949_VT = b947.V(0x60, 0x51, 29, 0x34), b947.VT(0x60, 0x51, 29, 0x34)
RB949_VT = b947.VT(0x61, 0x52, 30, 0x35)
CAND_V, CAND_VT = b947.V(0x62, 0x53, 31, 0x36), b947.VT(0x62, 0x53, 31, 0x36)
RB_V, RB_VT = b947.V(0x63, 0x54, 32, 0x37), b947.VT(0x63, 0x54, 32, 0x37)
assert V949_VT == b949.CAND_VT and RB949_VT == b949.RB_VT
OVERLAY_BASE = 0x10263168  # v9.4.9 app end (0x10000000 + 0x263168)
LABEL_OLD = "DeeOS 9.4.9\nrebuild từ 1.0.0.73-wp2.14"
LABEL_NEW = "DeeOS 9.4.10\nrebuild từ 1.0.0.73-wp2.14"  # +1 byte vs old

# ================================================================
# TODO(v9.4.10 PATCH): implement the long-notification patch here.
# DO NOT invent sites/bytes: fill in only from RE evidence, in the
# same style as build_v949.SITES / build_v942.notify_code:
#   - assert the exact original bytes at every patch site against
#     app_before before overwriting (thumb_bl via b.thumb_bl);
#   - appended code goes at OVERLAY_BASE (pad app to 8 first --
#     v9.4.9 app is already 8-aligned; assert before appending);
#   - trampolines/helpers must preserve r12+lr around calls
#     (push.w/pop.w {r12, lr}): omitting this hung the v9.4.9
#     notify popup in the gate emulator (ACK fail) -- see
#     files/v949-notes.txt;
#   - known starting points (verify, do not assume): stock record
#     body[181] / insert user_insert_new_msg 0x100C45A4, capture
#     hook 0x100D4E8E -> capture_wrap (v9.4.2, buffer 0x3807EF00,
#     body <=254B, popup-only; list/detail still 181B record),
#     popup hook 0x1006A9FE -> popup_wrap, heap shrink
#     0x10188632 mov.w r2,#0x17c00 (hidden_files/v942/build_v942.py
#     notify_code + files/v942-notes.txt; audit in
#     hidden_files/v8-boot-anim/notify-battery/REPORT.md).
# Contract: mutate `app` (bytearray, label already bumped) in
# place / by appending; return (patch_log_dict, allowed_ranges)
# where allowed_ranges = [(start_off, end_off), ...] covering
# every in-place byte changed vs app_before (appended bytes are
# audited separately). Resource payloads must stay identical;
# if the real patch needs a resource change, extend build_9410()
# asserts + manifest explicitly instead of silently dropping them.
# ================================================================
def apply_notification_patch(app, app_before):
    """P1-P4 from hidden_files/v9410-notify-re/REPORT.md.
    Root cause: v9.4.2 capture+popup_wrap override ran in layout
    op0x19, then scene bind at 0x1006aa0e re-set body label from
    the 181B record -- override never reached first frame.
    P1/P2: hook bind call -> overlay bind-then-popup_wrap.
    P3: msgbox dur 5s -> 20s. P4: detail body dot -> scroll-circ."""
    def off(va): return va - 0x10000000
    # Overlay at app end. post_bind_wrap: bind first, then existing
    # popup_wrap (0x10262af2: crown flag + label 720 + sanitize/
    # strip + set_text capture) overwrites record text. r4/sb/r6
    # callee-saved across bind; preserve bind return r0.
    # capture_clear: invalidate capture magic before capture_wrap
    # so an oversize/invalid insert cannot resurrect stale capture
    # (emu 255B case showed previous 220B capture tail).
    src = """
post_bind_wrap:
push {r5, lr}
bl #0x101adfce
mov r5, r0
bl #0x10262af2
mov r0, r5
pop {r5, pc}
capture_clear:
push {r0, r1, r2, r3, lr}
movw r0, #0xef00
movt r0, #0x3807
movs r1, #0
str r1, [r0, #8]
pop {r0, r1, r2, r3, lr}
b.w #0x10262a98
detail_wrap:
push {r4, r5, r6, r7, r8, r9, r12, lr}
mov r4, r0
mov r5, r1
cmp r5, #0
beq d_fallback
movw r8, #0xef10
movt r8, #0x3807
ldr r0, [r8, #-8]
movw r1, #0x5bd2
movt r1, #0xdee0
cmp r0, r1
bne d_fallback
movs r6, #0
d_rlen:
ldrb r0, [r5, r6]
cmp r0, #0
beq d_rlen_done
adds r6, r6, #1
cmp r6, #255
blo d_rlen
b d_fallback
d_rlen_done:
movs r7, #0
d_clen:
ldrb r0, [r8, r7]
cmp r0, #0
beq d_clen_done
adds r7, r7, #1
cmp r7, #255
blo d_clen
b d_fallback
d_clen_done:
cmp r7, r6
bls d_fallback
cmp r6, #3
blo d_matchlen
add r0, r5, r6
ldrb r1, [r0, #-1]
cmp r1, #0x2e
bne d_matchlen
ldrb r1, [r0, #-2]
cmp r1, #0x2e
bne d_matchlen
ldrb r1, [r0, #-3]
cmp r1, #0x2e
bne d_matchlen
subs r6, r6, #3
d_matchlen:
cmp r6, #32
bls d_cmp_setup
movs r6, #32
d_cmp_setup:
cmp r6, #0
beq d_fallback
mov r0, r5
mov r1, r8
mov r2, r6
d_cmp:
ldrb r3, [r0], #1
ldrb r12, [r1], #1
cmp r3, r12
bne d_fallback
subs r2, r2, #1
bne d_cmp
sub sp, #8
movs r0, #0
str r0, [sp]
mov r0, r8
mov r1, r8
mov.w r2, #256
movs r3, #1
bl #0x100cb56c
add sp, #8
mov r6, r8
mov r7, r8
d_strip:
ldrb r0, [r6]
cmp r0, #0
beq d_strip_done
cmp r0, #0xef
bne d_chk_zwj
ldrb r1, [r6, #1]
cmp r1, #0xb8
bne d_keep
ldrb r1, [r6, #2]
cmp r1, #0x8f
bne d_keep
add r6, r6, #3
b d_strip
d_chk_zwj:
cmp r0, #0xe2
bne d_chk_skin
ldrb r1, [r6, #1]
cmp r1, #0x80
bne d_keep
ldrb r1, [r6, #2]
cmp r1, #0x8d
bne d_keep
add r6, r6, #3
b d_strip
d_chk_skin:
cmp r0, #0xf0
bne d_keep
ldrb r1, [r6, #1]
cmp r1, #0x9f
bne d_keep
ldrb r1, [r6, #2]
cmp r1, #0x8f
bne d_keep
ldrb r1, [r6, #3]
subs r1, r1, #0xbb
cmp r1, #4
bhi d_keep
add r6, r6, #4
b d_strip
d_keep:
strb r0, [r7], #1
add r6, r6, #1
b d_strip
d_strip_done:
movs r0, #0
strb r0, [r7]
mov r0, r4
mov r1, r8
bl #0x1005b63c
pop {r4, r5, r6, r7, r8, r9, r12, pc}
d_fallback:
mov r0, r4
mov r1, r5
bl #0x1005b5c8
pop {r4, r5, r6, r7, r8, r9, r12, pc}
"""
    code = b._fix_bls(b.b81.assemble(src, OVERLAY_BASE), OVERLAY_BASE, src)
    first = src.split("capture_clear:")[0]
    clear_va = OVERLAY_BASE + len(b.b81.assemble(first, OVERLAY_BASE))
    first2 = src.split("detail_wrap:")[0]
    detail_va = OVERLAY_BASE + len(b.b81.assemble(first2, OVERLAY_BASE))
    sites = [
        ("P0 capture-clear hook", 0x100D4E8E, "8df103fe",
         b.thumb_bl(0x100D4E8E, clear_va)),
        ("P1 bind hook", 0x1006AA0E, "43f1defa",
         b.thumb_bl(0x1006AA0E, OVERLAY_BASE)),
        ("P3 dur 5->20s", 0x101F4BF4, "05", bytes([20])),
        ("P4 detail mode4->6", 0x100727BC, "5946",
         bytes.fromhex("0621")),
        ("P5 detail override hook", 0x100727E6, "e8f7effe",
         b.thumb_bl(0x100727E6, detail_va)),
    ]
    allowed = []
    for name, va, old_hex, new in sites:
        o = off(va); old = bytes.fromhex(old_hex)
        assert app_before[o:o + len(old)] == old, (name, app_before[o:o+len(old)].hex())
        assert len(new) == len(old), name
        app[o:o + len(new)] = new
        allowed.append((o, o + len(new)))
    assert len(app) == off(OVERLAY_BASE), (len(app), hex(off(OVERLAY_BASE)))
    app += code
    while len(app) % 8:
        app += b"\x00"
    log = {
        "root_cause": "popup_wrap override overwritten by scene bind 0x101adfce at 0x1006aa0e (record 181B text re-set after layout); capture <=254B existed since v9.4.2 but never reached frame",
        "P1_P2": "hook 0x1006aa0e bl bind -> overlay post_bind_wrap@0x10263168: bind, then popup_wrap 0x10262af2 (crown flag 0xC0000000, label 720, sanitize cap256, strip modifiers, set_text capture<=254B); bind return preserved; op0x1c refresh re-applies, idempotent",
        "P0": f"capture-clear hook 0x100d4e8e -> overlay {hex(clear_va)}: magic=0 then capture_wrap; oversize/invalid insert cannot show stale capture",
        "P3": "msgbox cfg 0x101f4bf4 dur 5 -> 20s",
        "P4": "detail body 0x100727bc mov r1,fp(4 dot) -> movs r1,#6 scroll-circ",
        "P5": f"detail override hook 0x100727e6 -> overlay {hex(detail_va)}: capture magic+prefix-match(32B)+longer guard, sanitize/strip, set_text capture; else stock static record text",
        "overlay_bytes": len(code),
        "overlay_va": hex(OVERLAY_BASE),
        "phone_cap_caveat": "photo body 129B ends below all FW caps: Nothing X likely truncates ~128B phone-side; FW cannot recover tail never sent",
    }
    return log, allowed

def _assert_haptics(app):
    # single-pulse haptics inherited intact (same asserts as v9.4.9)
    pats = {i: struct.unpack_from("<HHII", app, b947.PAT_TABLE_OFF + i * 12)
            for i in range(10)}
    for i in b947.PAT_PATCH:
        assert pats[i] == b947.PAT_TICK, (i, pats[i])
    for i in (3, 5, 9):
        assert pats[i] == b947.PAT_BEFORE[i], i
    assert struct.unpack_from('<I', app, b947.PROP27_PTR_OFF)[0] == b947.PLAY_GUARD

def check_inputs():
    """Validate everything that does not depend on the patch.
    Writes nothing; safe to run before the patch exists."""
    assert sha(V949.read_bytes()) == V949_SHA
    img = Image.open(str(V949))
    app = img.app_image()
    assert struct.unpack_from("<10I", app, VTABLE) == V949_VT
    assert 0x10000000 + len(app) == OVERLAY_BASE, hex(len(app))
    assert len(app) % 8 == 0
    _assert_haptics(bytearray(app))
    # label bump +1 byte: set_label needs that many NULs after old
    old_b, new_b = LABEL_OLD.encode(), LABEL_NEW.encode()
    assert app.count(old_b) == 1
    i = app.find(old_b); extra = len(new_b) - len(old_b)
    assert extra == 1 and app[i + len(old_b):i + len(old_b) + 8] == b"\x00" * 8
    # version ladder strictly increasing component-wise
    for lo, hi in ((V949_VT, RB949_VT), (RB949_VT, CAND_VT), (CAND_VT, RB_VT)):
        # VT = (10, res, 12, fonts, 11, 1, 14, res_e, 20, sdfs_k)
        assert all(hi[i] > lo[i] for i in (1, 3, 7, 9)), (lo, hi)
    src = FILES / "deeos-loader-installer-windows-v949.zip"
    names = zipfile.ZipFile(src).namelist()
    assert not any(x in n.lower() for n in names
                   for x in ("v9-lab", "markets", "orbit", "vibration")), names
    info = {"v949": str(V949), "v949_sha256": V949_SHA,
            "app_bytes": len(app), "app_end_va": hex(OVERLAY_BASE),
            "label_off": hex(i), "label_nul_room": 8,
            "versions": {"v949": V949_V, "candidate_v9410": CAND_V,
                         "rollback_to_v949": RB_V},
            "installer_src": str(src), "installer_entries": names,
            "patch": "NOT IMPLEMENTED (placeholder raises)"}
    print(json.dumps(info, indent=2, ensure_ascii=False))
    return info

def build_9410():
    assert sha(V949.read_bytes()) == V949_SHA
    img = Image.open(str(V949))
    before = {n: sha(img.decompressed(n)) for n in img.names}
    app = bytearray(img.app_image()); app_before = bytes(app)
    assert struct.unpack_from("<10I", app, VTABLE) == V949_VT
    assert 0x10000000 + len(app) == OVERLAY_BASE, hex(len(app))
    _assert_haptics(app)
    b944.set_label(app, LABEL_OLD, LABEL_NEW)
    # --- long-notification patch (placeholder until RE lands) ---
    patch_log, allowed_ranges = apply_notification_patch(app, app_before)
    info = b944.finish_variant(img, app, CAND_V, CAND_VT, CAND, LABEL_NEW)
    for n in ("res.bin", "fonts.bin", "res_e.bin", "sdfs_k.bin"):
        assert info["payload_sha256"][n] == before[n], n
    fin = bytes(Image.open(str(CAND)).app_image())
    assert len(fin) >= len(app_before)
    diffs = [i for i in range(len(app_before)) if fin[i] != app_before[i]]
    allowed = set(range(VTABLE, VTABLE + 40)) | set(range(0x18, 0x24))
    lab = app_before.find(b"DeeOS 9.4.9")
    allowed |= set(range(lab, lab + len(LABEL_NEW.encode())))
    for lo, hi in allowed_ranges:
        allowed |= set(range(lo, hi))
    extra = [hex(i) for i in diffs if i not in allowed]
    assert not extra, extra[:20]
    info["app_diff_count_vs_v949_inplace"] = len(diffs)
    info["app_appended_bytes"] = len(fin) - len(app_before)
    info["patch_log"] = {
        "label": "DeeOS 9.4.9 -> 9.4.10 (rebuild tu 1.0.0.73-wp2.14)",
        "notification": patch_log,
        "haptics_inherited": "v9.4.7 pattern table asserted: 0,1,2,4,6,7,8,9 Tick; 3/5 exceptions kept"}
    return info

def build_rollback():
    """Rollback = v9.4.9 payload byte-identical, versions above
    the v9.4.10 candidate. Label stays 'DeeOS 9.4.9'."""
    assert sha(V949.read_bytes()) == V949_SHA
    img = Image.open(str(V949))
    before = {n: sha(img.decompressed(n)) for n in img.names}
    app = bytearray(img.app_image()); app_before = bytes(app)
    assert struct.unpack_from("<10I", app, VTABLE) == V949_VT
    info = b944.finish_variant(img, app, RB_V, RB_VT, RB, "DeeOS 9.4.9")
    for n in ("res.bin", "fonts.bin", "res_e.bin", "sdfs_k.bin"):
        assert info["payload_sha256"][n] == before[n], n
    fin = bytes(Image.open(str(RB)).app_image())
    assert len(fin) == len(app_before)
    diffs = {i for i in range(len(fin)) if fin[i] != app_before[i]}
    allowed = set(range(VTABLE, VTABLE + 40)) | set(range(0x18, 0x24))
    assert diffs <= allowed, [hex(i) for i in sorted(diffs - allowed)][:20]
    info["note"] = ("v9.4.9 payloads byte-identical to the v9.4.9 candidate; "
                    "app differs only vtable+ACTH; label DeeOS 9.4.9")
    return info

def build_installer():
    src = FILES / "deeos-loader-installer-windows-v949.zip"
    out = FILES / "deeos-loader-installer-windows-v9410.zip"
    zin = zipfile.ZipFile(src); names = zin.namelist()
    assert not any(x in n.lower() for n in names
                   for x in ("v9-lab", "markets", "orbit", "vibration")), names
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for n in names:
            data = zin.read(n); new = n.replace("v949", "v9410")
            if n.endswith(("install.ps1", "README.txt")):
                data = data.decode().replace("9.4.9", "9.4.10").encode()
            zout.writestr(new, data)
    z = zipfile.ZipFile(out)
    assert z.testzip() is None
    sums = {}
    for line in z.read("deeos-loader-installer-windows-v9410/SHA256SUMS.txt").decode().splitlines():
        h, pth = line.split(None, 1); sums[pth.strip()] = h
    assert sorted(sums) == ["apps/calendar.wp2app", "apps/loader.wp2app",
                            "apps/reminders.wp2app", "apps/storage.wp2app",
                            "apps/vela-nav.wp2app", "apps/weather.wp2app"], sorted(sums)
    for pth, h in sums.items():
        assert sha(z.read("deeos-loader-installer-windows-v9410/" + pth)) == h, pth
    return {"path": str(out), "bytes": out.stat().st_size,
            "sha256": sha(out.read_bytes()), "entries": z.namelist(),
            "apps_verified": sorted(sums), "zip_crc_ok": True}

if __name__ == "__main__":
    if "--check" in sys.argv[1:]:
        check_inputs(); print("CHECK OK (no files written)")
    else:
        # candidate first: placeholder raises before rollback/
        # installer/manifest are written, so no half-bundle ships
        manifest = {"v9410": build_9410(), "rollback": build_rollback(),
                    "installer": build_installer(),
                    "flash": "NO - emulator/offline only"}
        (HERE / "v9410-manifest.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False, default=str) + "\n")
        for k in ("v9410", "rollback", "installer"):
            m = manifest[k]
            print(k, m.get("bytes") or m.get("size"), m.get("sha256"))
