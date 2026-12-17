# Rollback

Each DeeOS release ships a rollback package returning to the previous stable version, with partition versions higher than the candidate so the watch accepts it.

    uv run --python 3.12 python tools/cmf_watch.py pair
    uv run --python 3.12 python tools/ota_client.py --image .\JX402_V1.0.0.73.rollback-v949stable-for-v9411-EMULATOR-ONLY.bin -v

Notes:
- After rollback you cannot re-flash the same candidate (its version is lower); a new build with higher versions is required.
- Rollback fixes firmware/UI faults. It cannot fix power loss during NAND write or dead bootloader/NAND/BLE.
- Set the Lonely Cat face (dial 273) before rolling back from older builds.
