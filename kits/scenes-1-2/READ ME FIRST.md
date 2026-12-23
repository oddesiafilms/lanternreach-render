# Lanternreach, scenes 1 and 2: 1080p render

A 39-second single shot (1171 frames, 30 fps). The look is finished and approved. The job is only to render it at 1920x1080. Please don't redesign or change anything.

## What to do
1. Unzip into the workspace (not the uploads folder) and run `bash render.sh`.
2. It needs g++, ffmpeg, python3 with numpy and opencv. On two CPU cores it takes roughly two hours.
3. Run it in the background with the longest time limit allowed, and keep checking on it in the same reply until it prints FINISHED. Programs left running are stopped soon after a reply ends, so don't end the reply while it is working.
4. If it stops for any reason, run the same command again. Finished pieces are kept in `out/parts`, and it carries on from there.
5. At the end, look at a few frames, compare them with `small-preview-for-comparison.mp4`, and send `out/Lanternreach scenes 1 and 2 1080p.mp4`.

## Good to know
- Frame count must be 1171. `join.py` checks this and stops if it's wrong.
- Scene 1 is `src`, scene 2 (the hall) is `src/hall`. The soundtrack is already mixed in `sound/soundtrack.flac`.
- The last 3 seconds (the stone corridor) will be replaced later, when scene 3 is joined on.
- Keep the `out/parts` folder if you can: a zip of it lets later scenes be joined without rendering again.
