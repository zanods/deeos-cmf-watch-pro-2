# DeeOS for CMF Watch Pro 2

DeeOS is a deep binary/resource patch of the stock CMF Watch Pro 2 firmware (base 1.0.0.73, board JX402), built for full Vietnamese diacritics and a better everyday experience. It is not Wear OS/Android and not a full recompilation: the stock Zephyr kernel, drivers, BLE, health, GPS, and power management remain CMF code. DeeOS patches resources, fonts, strings, version tables, UI behavior, backgrounds, and selected machine-code paths.

## Features

- Full Vietnamese UI with diacritics (Be Vietnam Pro)
- 1413 single-codepoint color emoji glyphs (no flags / skin tones / ZWJ sequences)
- Long notifications: full body up to 254 bytes, crown/touch scroll, 20s popup
- Single-pulse haptics: one 30 ms Tick for ordinary vibration (alarm / incoming call / find-watch excepted)
- Stock CMF menu layout/icons/order with Vietnamese labels
- Custom watchfaces (Lonely Cat, Bears, Glass Star, Money) and backgrounds
- Live weather/location from the phone companion, never baked in

## Status

- v9.4.9: stable on hardware, current rollback target
- v9.4.11: emulator gate PASS, includes the v9.4.10 long-notification fix and full single emoji set; awaiting physical flash test
- Safe mode planned as v9.5 after v9 is stable

## Repository contents

- `scripts/` — build and emulator-gate scripts
- `notes/` — per-version release notes (hashes, checklists, commands)
- `docs/` — flashing and rollback guides
- `CHANGELOG.md` — version history

No stock firmware binaries, pairing keys, or copyrighted assets are included. Firmware packages are distributed separately and must be verified by SHA-256 before flashing.

## Flashing

See [docs/flashing.md](docs/flashing.md) and [docs/rollback.md](docs/rollback.md). Flash only with a verified hash, full battery, phone Bluetooth off, and a rollback package ready.

## Disclaimer

Unofficial project, not affiliated with CMF/Nothing. Flashing modified firmware can brick the watch; power loss during NAND write and dead bootloader/NAND/BLE are not recoverable by rollback. Use at your own risk.

## License

All rights reserved. Personal use only. No permission is granted to copy, modify, or redistribute this project.

## Languages

DeeOS currently supports English and Vietnamese (EN-VI). Want another language? Star the repository and leave a comment requesting it.

## Rollback to stock OS

To return to the original stock OS, flash the stock rollback package for your exact firmware base with the same laptop flashing procedure and hash verification described in [docs/rollback.md](docs/rollback.md). Stock firmware binaries are not redistributed in this repository.

## Demo

![Boot animation](docs/images/boot-animation-contact-sheet.png)

![Lonely Cat watchface](docs/images/watchface-lonely-cat.png)

![Watchfaces](docs/images/watchfaces-contact-sheet.png)

![Menu](docs/images/menu-gas-station.png)

![Music player](docs/images/music-player.png)

![Long notification](docs/images/notification-long-popup.png)

![Emoji glyphs](docs/images/emoji-1413-glyphs.png)

![OTA updating](docs/images/ota-updating.png)
