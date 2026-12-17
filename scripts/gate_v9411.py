#!/usr/bin/env python3
"""Virtual OTA gate chain v9.4.11: base v9.4.9 -> v9.4.11 ->
rollback v9.4.9. Adapted from gate_v949.py (same flow/checks).
Captures OTA progress frames during each transfer (running firmware
draws the screen: BOTH phases must show English 'Updating...' --
phase1 drawn by running v9.4.9, phase2 by running v9.4.11).
Copies one mid-progress frame from the v9.4.11 phase to
files/v9411-emu-ota-updating.png (verify visually).
Boot-phase notify ACK uses gate.py stock Vietnamese content
(title 19B / body 106B) -- ACK/boot proof only, NOT long-body
proof; long-body (>181B) popup/list/detail proof is
emu_long_notify_v9411.py. Emulator only, NO physical flash.
Usage: gate_v9411.py [start_step]  (0=full chain, 1=rollback only,
base becomes STEPS[start-1])"""
import hashlib, importlib.util, io, json, shutil, threading, time, traceback
from pathlib import Path
ROOT = Path.home() / "workspace/goals/cmf-watch-pro-2-safe-mod-and-vietnamese-font"
HERE = Path(__file__).parent; FILES = ROOT / "files"
import os as _os
_libs = ":".join(str(ROOT / "hidden_files/emulator-v2" / d)
                 for d in ("libs/usr/lib/x86_64-linux-gnu",
                           "gdbroot/usr/lib/x86_64-linux-gnu"))
if _libs not in _os.environ.get("LD_LIBRARY_PATH", ""):
    _os.environ["LD_LIBRARY_PATH"] = _libs + ":" + _os.environ.get("LD_LIBRARY_PATH", "")
def _load(name, rel):
    s = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
g = _load("gate_v81", "hidden_files/v81-text-disc/gate_v81.py")
gv942 = _load("gate_v942", "hidden_files/v942/gate_v942.py")
from PIL import Image as PIL

BASE = FILES / "JX402_V1.0.0.73.vi-ui-slim-v949-EMULATOR-ONLY.bin"
STEPS = [
    ("v9411", FILES / "JX402_V1.0.0.73.vi-ui-slim-v9411-EMULATOR-ONLY.bin"),
    ("rollback", FILES / "JX402_V1.0.0.73.rollback-v949stable-for-v9411-EMULATOR-ONLY.bin"),
]
OTA_DELIVERABLE = FILES / "v9411-emu-ota-updating.png"
# NOTE: keep gate boot notify emoji-free. Emoji-content notify
# hangs QEMU on unimplemented MMIO 0x4006c020 during colour-glyph
# composite (v949 emu-emoji-rootcause.md) -- emulator limitation,
# not firmware. Long-body cases in emu_long_notify_v9411.py are
# pure Vietnamese for the same reason.

def frame_poll(boot, outdir, stop):
    outdir.mkdir(parents=True, exist_ok=True)
    ppm = boot.phase_dir / "frame.ppm"
    manifest, last = [], None
    t0 = time.monotonic()
    while not stop.is_set():
        try:
            if ppm.is_file() and ppm.stat().st_size == g.PPM_SIZE:
                data = ppm.read_bytes()
                if len(data) == g.PPM_SIZE and data[:2] == b"P6":
                    h = hashlib.sha256(data).hexdigest()
                    if h != last:
                        last = h
                        t_ms = int((time.monotonic() - t0) * 1000)
                        name = f"ota-frame-{len(manifest):03d}-t{t_ms:06d}.png"
                        PIL.open(io.BytesIO(data)).convert("RGB").save(outdir / name)
                        manifest.append({"file": name, "t_ms": t_ms, "sha256": h})
        except OSError:
            pass
        time.sleep(0.05)
    (outdir / "ota-frames-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest

def pick_ota_frame(frames_dir):
    """Pick a mid-progress 'Updating...' frame for the deliverable copy.

    OTA progress frames form the longest run of dark frames whose mean
    luminance rises slowly with the progress bar (v9.4.8 gate evidence:
    run of 83 frames, mean 7.5->11.4, bright frac 0.008->0.024, between
    boot frames and the post-reboot boot frames). Pick ~35% through
    that run. Fallback: frame at 43% of the manifest (where the
    manually chosen v9.4.8 deliverable sat). Heuristic only -- the
    copied frame must be eyeballed before use; all frames are kept.
    Returns (path, info dict) or (None, info)."""
    manifest_path = frames_dir / "ota-frames-manifest.json"
    if not manifest_path.is_file():
        return None, {"error": f"no manifest in {frames_dir}"}
    manifest = json.loads(manifest_path.read_text())
    if not manifest:
        return None, {"error": "empty OTA frame manifest"}
    stats = []
    for e in manifest:
        try:
            hist = PIL.open(frames_dir / e["file"]).convert("L").histogram()
        except OSError:
            stats.append((None, None)); continue
        total = sum(hist)
        mean = sum(i * c for i, c in enumerate(hist)) / total
        bright = sum(hist[171:]) / total
        stats.append((mean, bright))
    ok = [m is not None and 7 <= m <= 13 and 0.005 <= b <= 0.03
          for m, b in stats]
    best, start = (0, 0), None
    for i, v in enumerate(ok + [False]):
        if v and start is None:
            start = i
        if not v and start is not None:
            if i - start > best[1] - best[0]:
                best = (start, i)
            start = None
    run_start, run_end = best
    if run_end - run_start >= 20:
        idx = run_start + int(round(0.35 * (run_end - run_start - 1)))
        method = "longest-dark-run 35%"
    else:
        idx = int(round(0.43 * (len(manifest) - 1)))
        method = "fallback manifest 43%"
    info = {"method": method, "frame_index": idx,
            "frame_count": len(manifest),
            "dark_run": [run_start, run_end],
            "frame_file": manifest[idx]["file"],
            "frame_t_ms": manifest[idx]["t_ms"],
            "frame_sha256": manifest[idx]["sha256"],
            "mean_luminance": round(stats[idx][0], 2)
                              if stats[idx][0] is not None else None}
    return frames_dir / manifest[idx]["file"], info

def ota_phase_capture(output, phase, nor, nand, package, label, events):
    snapshot = output / f"nand-after-{label}.bin"
    boot = g.gate.Boot(output, phase, nor, nand, events, snapshot=snapshot).start()
    stop = threading.Event(); holder = {}
    def poll():
        holder["frames"] = frame_poll(boot, output / f"ota-frames-{label}", stop)
    th = threading.Thread(target=poll, daemon=True); th.start()
    try:
        result = g.run_ota_unblocked(boot, events, label, package)
        snap_ok = boot.wait_snapshot(240)
        boot.wait_boots(2, 120)
        time.sleep(3)
        boot.capture(f"after-{label}-reboot")
        boots = boot.boot_count()
    finally:
        stop.set(); th.join(timeout=10)
        g.safe_finish(boot, export_nor_to=output / f"nor-after-{label}.bin")
    validation = g.gate.validate_nand(snapshot, package, label) if snapshot.is_file() else None
    if validation:
        (output / f"nand-validation-{label}.json").write_text(
            json.dumps(validation, indent=2, default=str) + "\n")
        validation = {"all_resource_partitions_match":
                      validation["all_resource_partitions_match"]}
    uart_path = output / phase / "uart0.log"
    uart = uart_path.read_text(errors="replace") if uart_path.exists() else ""
    progress = [ln.strip() for ln in uart.splitlines() if "OTA upgrade progress" in ln]
    return {"ota": {k: v for k, v in result.items() if k != "request_ranges"},
            "snapshot": snap_ok, "boots": boots, "nand_validation": validation,
            "snapshot_path": str(snapshot),
            "ota_frames": len(holder.get("frames", [])),
            "ota_progress_lines": progress[::max(1, len(progress)//10)][:12]}

def main():
    import sys
    start = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    base_pkg = BASE if start == 0 else STEPS[start-1][1]
    steps = STEPS[start:]
    for _, p in [("base", base_pkg)] + steps:
        assert p.is_file(), p
    output = HERE / f"gate-v9411-{time.strftime('%Y%m%d-%H%M%S')}"
    output.mkdir(parents=True)
    events = []
    summary = {"task": "v949->v9411->rollback-v949 OTA chain gate",
               "output": str(output), "base": str(base_pkg), "base_sha256": g.sha(base_pkg),
               "steps": {label: {"package": str(p), "sha256": g.sha(p),
                                 "app_sha256": gv942.app_sha(p)} for label, p in steps},
               "verdict": "RUNNING"}
    def save():
        summary["events"] = events
        (output / "summary.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2, default=str) + "\n")
        print("SUMMARY SAVED", output, flush=True)
    try:
        save()
        nand = g.t6.provision(base_pkg, output / "provision-base")
        nor = g.staged_nor(base_pkg, output / "nor-base.bin"); save()
        checks = {}
        for label, package in steps:
            summary[f"ota_{label}"] = ota_phase_capture(
                output, f"ota-{label}", nor, nand, package, label, events); save()
            if label == "v9411":
                # English 'Updating...' drawn by running v9.4.9.
                # Copy failure must not fail the gate verdict.
                try:
                    src, info = pick_ota_frame(output / "ota-frames-v9411")
                    if src is not None and src.is_file():
                        shutil.copyfile(src, OTA_DELIVERABLE)
                        info["copied_to"] = str(OTA_DELIVERABLE)
                    summary["ota_deliverable"] = info
                except Exception:
                    summary["ota_deliverable"] = \
                        {"error": traceback.format_exc()}
                save()
                print("OTA DELIVERABLE", summary["ota_deliverable"], flush=True)
            nor, install = gv942.install_with_fallback(
                output, label, output / f"nor-after-{label}.bin",
                Path(summary[f"ota_{label}"]["snapshot_path"]), package,
                summary["steps"][label]["app_sha256"], events)
            summary[f"install_{label}"] = install
            summary[f"install_{label}_app_ok"] = \
                install.get("app_sha256") == summary["steps"][label]["app_sha256"]; save()
            summary[f"boot_{label}"] = g.boot_phase(
                output, f"boot-{label}", nor,
                Path(summary[f"ota_{label}"]["snapshot_path"]), events, label); save()
            nand = Path(summary[f"ota_{label}"]["snapshot_path"])
            oc = gv942.ota_checks(summary[f"ota_{label}"])
            bc = gv942.boot_checks(output, f"boot-{label}",
                                   summary[f"boot_{label}"], events, label)
            checks[label] = {"ota": oc, "boot": bc,
                             "install_app_ok": summary[f"install_{label}_app_ok"],
                             "ota_frames": summary[f"ota_{label}"]["ota_frames"]}
            summary["checks"] = checks; save()
            print(label, json.dumps(checks[label], default=str), flush=True)
        def ok(c):
            o, b = c["ota"], c["boot"]
            return (o["accepted"] and o["end_sent"] and o["status_a041_01"]
                    and o["snapshot"] and o["boots"] >= 2 and c["install_app_ok"]
                    and b["booted"] and b["no_safemode"] and b["ack_reply"]
                    and b["assertions"] == 0 and not b["hard_fault"])
        summary["verdict"] = "PASS" if all(ok(c) for c in checks.values()) else "FAIL"
    except Exception:
        summary["verdict"] = "FAIL"; summary["error"] = traceback.format_exc()
        print(summary["error"], flush=True)
    finally:
        save()
    print("OUTPUT", output); print("VERDICT", summary["verdict"])
    return 0 if summary["verdict"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
