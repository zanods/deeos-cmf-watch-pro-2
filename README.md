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

### Boot animation

![boot animation contact sheet](docs/images/boot-animation-contact-sheet.png)

![boot v82 contact sheet](docs/images/boot-v82-contact-sheet.png)

![boot v941 frames](docs/images/boot-v941-frames.png)

![boot final frame](docs/images/boot-final-frame.png)

### Watchfaces & backgrounds

![watchface lonely cat](docs/images/watchface-lonely-cat.png)

![watchface bears](docs/images/watchface-bears.png)

![watchface glass star](docs/images/watchface-glass-star.png)

![watchface money](docs/images/watchface-money.png)

![carousel lonely cat](docs/images/carousel-lonely-cat.png)

![carousel bears](docs/images/carousel-bears.png)

![carousel glass star](docs/images/carousel-glass-star.png)

![carousel money](docs/images/carousel-money.png)

![watchfaces contact sheet](docs/images/watchfaces-contact-sheet.png)

![music background streetlight](docs/images/music-background-streetlight.png)

### Menu & quick settings

![menu gas station](docs/images/menu-gas-station.png)

![menu stock layout](docs/images/menu-stock-layout.png)

![menu stock glass](docs/images/menu-stock-glass.png)

![quick settings](docs/images/quick-settings.png)

![custom apps](docs/images/custom-apps.png)

### Music

![music player](docs/images/music-player.png)

![music card](docs/images/music-card.png)

### Notifications

![notification long popup](docs/images/notification-long-popup.png)

![notification long scroll](docs/images/notification-long-scroll.png)

![notification list](docs/images/notification-list.png)

![notification detail](docs/images/notification-detail.png)

![notification transparency demo](docs/images/notification-transparency-demo.png)

![paired popup](docs/images/paired-popup.png)

### Emoji & Vietnamese font

![emoji 1413 glyphs](docs/images/emoji-1413-glyphs.png)

![vietnamese font preview](docs/images/vietnamese-font-preview.png)

![font compare](docs/images/font-compare.png)

### Weather

![weather daklak sunny](docs/images/weather-daklak-sunny.png)

![weather hochiminh rain](docs/images/weather-hochiminh-rain.png)

### Settings & system

![settings about deeos](docs/images/settings-about-deeos.png)

![settings 1](docs/images/settings-1.png)

![settings 2](docs/images/settings-2.png)

![settings 3](docs/images/settings-3.png)

![settings haptic levels](docs/images/settings-haptic-levels.png)

![power dialog](docs/images/power-dialog.png)

![language picker](docs/images/language-picker.png)

### OTA update

![ota updating](docs/images/ota-updating.png)
