# Flashing DeeOS

Prerequisites: laptop with cmf-watch-utils (Python 3.12 via uv), firmware `.bin` + rollback `.bin` with verified SHA-256 from the release notes.

Checklist:
- [ ] Watch battery full / stable power, watch near laptop
- [ ] Phone Bluetooth off (do not open Nothing X / Gadgetbridge)
- [ ] Verify SHA-256 of both `.bin` files against the release notes
- [ ] Rollback package ready

Commands (Windows PowerShell):

    cd "$HOME\cmf-watch-utils"
    Get-FileHash .\JX402_V1.0.0.73.vi-ui-slim-v9411-EMULATOR-ONLY.bin -Algorithm SHA256
    uv run --python 3.12 fwkit verify .\JX402_V1.0.0.73.vi-ui-slim-v9411-EMULATOR-ONLY.bin
    uv run --python 3.12 python tools/cmf_watch.py pair
    uv run --python 3.12 python tools/cmf_watch.py info
    uv run --python 3.12 python tools/ota_client.py --image .\JX402_V1.0.0.73.vi-ui-slim-v9411-EMULATOR-ONLY.bin -v

After flashing: test emoji (💢🔥) and a 200-character notification. Only run the loader/apps installer if Custom Apps is empty.
