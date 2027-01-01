# Resident Evil: Revelations 2 — Split-screen

Custom local co-op layouts for the Nintendo Switch version of Resident Evil: Revelations 2 (game version **1.0.2**).

- Title ID: `010095300212A000`
- Main NSO Build ID: `D69BCA484713BAA11285CF91DF0C0368`


## v0.4 — Owner-aware HUD (latest)

v0.4 fixes the prior misplaced reticle and resource indicators by using the native authored GUI canvas and each player's camera pane. Native targeting and projectile logic are unchanged. The earlier red damage overlay suppression and live layout toggle remain.

```sh
python3 -m pip install lz4
python3 make_hud_v04.py ./main ./RERev2-HUD-v0.4/exefs/main
```

Use your own already-extracted original **1.0.2** main. Disable older IPS and replacements; install only the generated `exefs/main` for this title, then fully relaunch. **L + R + Minus** cycles Original → Top/bottom → Left/right. The generator was verified byte-for-byte against the locally generated build and the hooks passed 4,168 isolated ARM64 checks. The project owner gave positive feedback, but a detailed hardware validation report is not available. Gameplay compatibility is not guaranteed.

[ARM64 source](./hud04.s) · [Reusable HUD porting notes for RE5/RE6](./HUD_PORTING_NOTES.md)

**Русский:** v0.4 — последняя версия, получена положительная обратная связь владельца; детального отчёта о тестировании на консоли пока нет. Изменена привязка визуального прицела и индикаторов к области своего игрока. Стрельба не изменена, красный экран урона отключён. Устанавливай только один `exefs/main`. Для отката убери мод. Полный игровой файл в репозитории не распространяется.

## v0.3 — HUD and damage overlay (historical, superseded by v0.4)

The new local generator keeps v0.2's live layout switching and adapts the GUI to the selected pane. It corrects the position and clipping of supported HUD elements, anchors weapon/ammo and healing indicators towards the lower-right of each pane, and stretches screen fades over the pane. The red GUI damage overlay is intentionally disabled. World-projected indicators remain native.

**Installation** (your own already-extracted original `main`, exact version 1.0.2):

```sh
python3 -m pip install lz4
python3 make_hud_v03.py ./main ./RERev2-HUD-v0.3/exefs/main
```

Disable any old v0.1 IPS and remove the previous v0.2 replacement. Install only the generated `exefs/main` for this title using your compatible mod manager; fully close and relaunch the game. Press **L + R + Minus** on player 1's controller to cycle Original → Top/bottom → Left/right → Original. The selection resets when the game closes. To roll back, remove this replacement and restore your earlier mod or use the original game.

The generator refuses an unsupported original or an existing output path. The included [ARM64 assembly](./hud03.s) documents the HUD hooks; the [generator](./make_hud_v03.py) contains only the authored patch payload, not the game's executable. It was checked against the locally built v0.3 file byte for byte. The runtime changes passed 486 isolated ARM64 test cases, **not an actual Switch 2 gameplay test**. Aim accuracy, all HUD elements, transitions and compatibility on console still require testing.

### v0.3 по-русски

Новая версия исправляет позиционирование и обрезку поддерживаемых элементов интерфейса в обеих раскладках, в том числе индикаторов патронов и лечения, адаптирует затемнение к области игрока и отключает красную рамку урона. Старые IPS и предыдущий `exefs/main` должны быть отключены. Создай новый файл командой выше из собственного оригинального `main` версии 1.0.2. Установи только полученную папку `exefs`, затем запусти игру. L + R + минус переключает три раскладки; выбранный режим действует до закрытия игры. Полноценная проверка на Switch 2 ещё впереди.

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
