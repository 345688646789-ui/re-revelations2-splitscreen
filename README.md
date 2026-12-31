# Resident Evil: Revelations 2 — Split-screen

Custom local co-op layouts for the Nintendo Switch version of Resident Evil: Revelations 2 (game version **1.0.2**).

- Title ID: `010095300212A000`
- Main NSO Build ID: `D69BCA484713BAA11285CF91DF0C0368`

## v0.1 — Fixed layouts

[Download the IPS patch archive](./RE-Revelations2-1.0.2-SplitScreen-v0.1.zip). It contains two alternatives:

| Layout | At 1280×720 | Status |
|---|---|---|
| Top/bottom | Two 1280×360 viewports | Confirmed on Switch 2 by the project owner |
| Left/right | Two 640×720 viewports | Statically checked; console test pending |

Copy **one** layout's `kaihen` folder to the SD root if your existing loader supports [Build-ID IPS mods](https://github.com/ouncebrew/kaihen/blob/main/layeredfs/README.md). Fully close and relaunch the game. Keep the other variant disabled. To revert, remove or rename the installed patch's `.ips` extension to `.ips.off` and relaunch.

## v0.2 — Experimental live toggle

This is a local patch generator, not a distributed executable. It requires your **own already-extracted original NSO0 main** from 1.0.2. It checks the exact SHA-256 before patching and refuses to overwrite the original.

```sh
python3 -m pip install lz4
python3 make_dynamic.py ./main ./main-modified
```

Disable both v0.1 IPS variants first. Install the generated file as the game-local `exefs/main` using your compatible mod manager. Completely relaunch the game once. In local co-op press **L + R + Minus** on player 1's controller and release between presses:

Original → Top/bottom → Left/right → Original.

The selection lasts until the game closes. This build changes viewport setup and requests the native camera update on button edges. The new machine code passed 13 mocked input cases and 18 isolated layout checks in ARM64 emulation. **On-console live switching, actual input behavior, FOV, HUD and rendering remain unverified.** Remove the replacement main to roll back. Single Joy-Con controls are not supported by this combination.

## Русский

Мод для Resident Evil Revelations 2 на Switch, версия 1.0.2. Верх/низ проверен на Switch 2; лево/право пока проверен статически. В архиве v0.1 выбери только одну папку. v0.2 — экспериментальный локальный генератор, нужен собственный уже извлечённый `main`. Переключение: L + R + минус. Не совмещай v0.1 и v0.2. Для отката отключи IPS или убери заменённый `exefs/main`.

## Credits and scope

The PC [ThirteenAG Fusion Fix](https://github.com/ThirteenAG/WidescreenFixesPack/blob/master/source/ResidentEvilRevelations2.FusionFix/SplitScreen.ixx) was a reference for split-screen behavior. The Switch coordinates were independently located in the locally supplied executable.

No copyrighted game executable, archive, voice files, keys, or third-party assets are included. No firmware, save files, or original game files need to be modified. Use only with your own legally obtained game. This is an unofficial fan mod, not affiliated with Capcom or Nintendo.
