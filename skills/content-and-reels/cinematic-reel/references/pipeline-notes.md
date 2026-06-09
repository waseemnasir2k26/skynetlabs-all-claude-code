# Pipeline notes & gotchas (read before debugging a render)

Each of these cost a render cycle on the first build (a scenic sunset reel).

## Render
- **ONE encode, not N.** Chain every `drawtext` into a single `-filter_complex`. The original v1 did
  one full ffmpeg re-encode per overlay (13×) and died at session-end. `build_cut.py` does it in one pass.
- **NVENC needs driver ≥570 (API 13.x).** Older drivers (e.g. 566.24 / API 12.2) error
  "Driver does not support the required nvenc API version". `build_cut.py` auto-tests nvenc with a
  1-frame encode and falls back to `libx264 -preset veryfast -crf 19`.
- **loudnorm two-pass + looped BGM hangs forever.** A measure pass with `-stream_loop -1` BGM and
  `amix duration=longest` has no duration bound. Use single-pass loudnorm (the ~1 LU drift is inaudible;
  YouTube/IG re-normalize to -14 anyway). Force clean delivery audio with
  `aresample=48000,aformat=channel_layouts=stereo:sample_rates=48000` (loudnorm otherwise emits 192k/mono).
- **drawtext commas** inside the `alpha=if(...)` expr must be escaped `\,` or they split the filter chain.
- **Fonts:** copy TTFs to a project-local fonts dir + use relative paths; ffmpeg runs with cwd=config dir.
  Absolute Windows font paths (`C\:/Windows/...`) are unreliable across ffmpeg builds.
- **Watching a render:** Python buffers stdout when redirected — run `python -u`. Background renders get
  reaped on machine sleep / long idle; for ASAP run foreground + poll file mtime, and kill zombie
  ffmpeg/python before re-running (they fight for CPU).

## Creative QA — verify PIXELS, not agent numbers
A chroma-analysis subagent reported "warm afterglow, never goes dark" — its V−U "warmth index" was
reading the orange warung LAMPS + DJI auto-gain, not the sky. Extracting actual frames showed the real
arc (daylight→sunset→blue hour→night). **Always extract frames at each card timestamp and eyeball them
before trusting numeric analysis.** Card text must match what's on screen.

## Card timing
Snap card `t_in` to the BGM beat grid (tempo via librosa or by ear). Put a card at the VO handoff,
one just before the ~50% drop-off, then ~50-60s cadence. Land the big cards on real visual transitions.
