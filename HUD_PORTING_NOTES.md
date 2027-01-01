# Split-screen HUD porting notes (RE5 / RE6)

Reference implementation: RE Revelations 2 v1.0.2, v0.4. The project owner gave positive feedback on 2027-01-01. No detailed hardware validation report is available; complete gameplay coverage is not established.

## Reusable approach
- Identify each title/version/Build ID and hash the user's own source NSO. Never reuse absolute offsets or class tables between titles.
- Map the native camera rectangles, player ownership, GUI object, original authoring width/height, projection and scissor. Preserve each player's input/camera/weapon logic.
- Distinguish shared menus, per-player overlays and world-projected markers. Ordinary GUI coordinates and dynamic reticle coordinates are not interchangeable.
- Fit the actual authored canvas to the owning player's viewport; add the relative viewport origin. Center reticle canvas while retaining the native dynamic offsets and scale. Do not freeze coordinates or modify projectile mechanics.
- Anchor ammo, health and resources within the owning pane. Update the clip/scissor consistently with HUD draw transforms; allow a containing full-screen draw context, not an unrelated viewport.
- Suppress only the unwanted damage-screen red overlay, not health, hit detection or native gameplay. Validate black door fades and inventory interactions separately.
- Fail closed for invalid ownership, dimensions, and unexpected versions. Keep original layout as fallback and a reversible toggle.
- Test both layouts at handheld and docked sizes, all supported characters, ammo/health ownership, item prompts, inventory, aiming at multiple distances and screen points, moving reticle/weapon sway, fades, menus, pause, transitions, subtitles, and launch/rollback. No console proof comes from emulator checks alone.

## RE Revelations 2 evidence
- v0.3 used an assumed 800x360 source canvas; v0.3.1 bypassed reticle transforms. Real-console feedback found the reticle displaced from the bullet impact and some resource indicators on the wrong side.
- v0.4 reads the identified native GUI layout dimensions and player owner, uses the relevant camera rectangle and maintains original animation; it synchronizes HUD and scissor transforms.
- 4,168 isolated ARM64 tests covered supported HUD classes, two players, both layouts, resolutions, compatible vs unrelated draw contexts, invalid inputs, native draw preservation and damage overlay suppression. The public generator reproduced the tested file byte-for-byte locally.
- Tested main SHA-256: fc60231104035fcfa0eb8b90cb6eb329e01f2aeaaee996b6e2c6c7226abe7c24.
- The RE5/RE6 versions are not yet analyzed or tested. Apply this methodology independently; don't carry over Rev2 addresses.

## Regression gates discovered after v0.4

- Stock [RE5 and RE6 already support offline split-screen on Switch](https://www.nintendo.com/jp/topics/article/3f5e3c88-e59c-11e9-b641-063b7ac45a6d). Start with an unmodified capture of the same scene, display mode, character pair and resolution; the objective is improved presentation, not adding P2 or changing network modes.
- Only transform player-owned HUD elements. Leave shared or unclassified screens in their native placement until their actual render context and ownership have been verified.
- Explicit transition test A: gameplay → death/continue → loading → gameplay. The entire death text and loading hint must be readable at normal proportions.
- Explicit transition test B: gameplay → weapon upgrade/workbench → child panel or weapon selection → gameplay. Menus must fit the screen and controls must remain usable.
- After each return to gameplay, recheck moving reticle/impact correspondence and the ownership of ammunition/health indicators. Test both split orientations and handheld/docked output separately.
- Owner feedback on v0.4 identified clipped death, loading and workbench screens. The cumulative local v0.4.2 candidate excludes 17 shared screen classes from the HUD transform, preserving other v0.4 instructions. 5,392 isolated ARM64 scenarios passed; on-console verification of v0.4.2 remains pending. Earlier screenshots refer to the old build, not a confirmed v0.4.2 failure.

The repository contains only mod source/generator and patch-related documentation. Do not publish original or replacement executables, game assets, keys, saves or ROM dumps.
