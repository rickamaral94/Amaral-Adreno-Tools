### Summary

On Adreno 740 (KGSL), Turnip hangs the GPU since a51bb292f1b "tu: Count occlusion queries outside of render passes around each tile" (!45904). Reverting that commit alone on top of 34e5db8952f1 makes the hang go away in our tests.

### Environment

- GPU: Adreno 740 (a7xx gen2), AYN Odin 2 Portal, Android, KGSL.
- Driver: Turnip from Mesa 34e5db8952f1 with a downstream patch series ([Amaral Adreno Tools](https://github.com/rickamaral94/Amaral-Adreno-Tools)). None of those patches touch occlusion queries or the autotuner's sample counting.
- App: Eden (Switch emulator) running Red Dead Redemption. The hang happens during the menu and loading, within about 76 s of launch.

### Symptom

- The GPU hangs, and the game closes in nearly every run.
- For the Turnip context, the kernel reports KGSL hang status `00E30405` in most reports, with `00C20405`, `00E30485` and `00800005` a few times.
- The same build on Mesa 8e0f6be did not hang in 0 of 5 runs, over several rounds.

### Bisect

We bisected the 613 upstream commits between 8e0f6be and 34e5db8952f1 that touch `src/freedreno`, `src/vulkan`, `src/compiler`, `src/util` or `include`. Each point applied the same downstream series.

- Point 325 (27a7e30175b): 5 of 5 runs clean.
- Point 344 (c0eb605afdf): hangs.
- In between, the runtime changes for a7xx are 0dd04efaaf4, a788d2fe94e and a51bb292f1b.

On top of 34e5db8952f1:

| Change | Result |
| --- | --- |
| revert only a51bb292f1b | 5 of 5 runs clean, 0 faults |
| revert a51bb292f1b and a788d2fe94e | 5 of 5 runs clean, 0 faults; 12 other Eden games also clean up to the title screen |
| revert only 0dd04efaaf4 | hangs |
| `FD_DEV_FEATURES=has_event_write_sample_count=0`, no revert | hangs |
| `TU_DEBUG=syncdraw`, `flushall`, `sysmem`, `nolrz` or `nocb`, no revert | hangs |

### Notes

- Disabling the accumulating sample-count event does not avoid the hang. So the placement or nesting of the new ZPASS_DONE pairs looks more likely than the accumulation itself. This is unconfirmed.
- With a query begun outside of a render pass, a51bb292f1b emits those pairs in three places:
  - around `draw_cs` in each tile, nested inside the autotuner's per-tile pair from 0dd04efaaf4;
  - around `draw_cs` in SYSMEM;
  - for secondaries, in a zeroed slot that is added back with `CP_MEM_TO_MEM` after `tu7_wait_for_rb_done`.
- We have not isolated which of these paths hangs.
- For now, our downstream release reverts a51bb292f1b and a788d2fe94e.

### What we can do on request

We can build and run test builds with each of the three paths disabled separately. We can also capture a cmdstream dump of the hanging submit, through whatever channel you prefer. We won't attach it here, because it comes from a commercial game.

---
This report was written with an LLM assistant (Claude Code). The tests ran on real hardware, and the bisect and the tables come from those runs.
