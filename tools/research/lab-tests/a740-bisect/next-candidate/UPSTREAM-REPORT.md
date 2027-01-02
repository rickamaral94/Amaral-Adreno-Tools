# Draft: GPU hang on Adreno 740 after a51bb292f1b (MR 45904)

The culprit is a51bb292f1b alone; a788d2fe94e is the no-functional-change preparation.

**Status:** draft. Not posted. Posting outside this repository needs Rick's decision.

**Title:** turnip: GPU hang on A740 (KGSL) since "tu: Count occlusion queries outside of render passes around each tile"

**Environment**
- GPU: Adreno 740 (a7xx gen2), AYN Odin 2 Portal, Android, KGSL.
- Driver: Turnip built from Mesa 34e5db8952f1 with a downstream patch series. The series does not touch the query
  code.
- App: Eden (Switch emulator) running Red Dead Redemption. The hang happens during menu and loading, about 76 s into
  each run.

**Symptom**
- The GPU hangs and the kernel reports GPU faults.
- The game closes in nearly every run.
- The kernel reports KGSL hang status `00E30405` for the Turnip context in most of the reports. `00C20405`,
  `00E30485` and `00800005` appear a few times.
- The same build based on Mesa 8e0f6be never hangs (0 of 5 runs, several rounds).

**Bisect**
- The 613 upstream commits between 8e0f6be and 34e5db8 that touch `src/freedreno`, `src/vulkan`, `src/compiler`,
  `src/util` or `include` were bisected. At each point the tree was the upstream one plus the same series.
- Commit 325 of 613 is clean, with 5 of 5 runs OK. Commit 344 hangs.
- On top of 34e5db8:

| Change | Result |
| --- | --- |
| revert only a51bb292f1b | 5 of 5 runs clean, 0 faults |
| revert a51bb292f1b and a788d2fe94e | 5 of 5 runs clean, 0 faults |
| revert only 0dd04efaaf4 | hangs |
| `FD_DEV_FEATURES=has_event_write_sample_count=0`, no revert | hangs |
| `TU_DEBUG=syncdraw`, `flushall`, `sysmem` or `nolrz` | hangs |

**Reading of the change** (unconfirmed)
- With a query begun outside of a render pass, a51bb292f1b emits a ZPASS_DONE pair in three places:
  - around `draw_cs` in each tile, nested inside the autotuner's per-tile pair from 0dd04efaaf4;
  - around `draw_cs` in SYSMEM;
  - for secondaries, a zeroed slot of their own that is added back with `CP_MEM_TO_MEM` after
    `tu7_wait_for_rb_done`.
- Disabling the accumulating sample-count event does not avoid the hang. So the placement or the nesting of the pairs
  looks more likely than the accumulation itself.
- We have not yet isolated which of the three paths hangs.

**What we can run on request**
- Builds with each of the three paths disabled on its own.
- A cmdstream dump of the hanging submit. It would go through the maintainers' usual channel, not pasted here, because
  it comes from a commercial game.
