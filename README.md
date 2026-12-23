# lanternreach-render

Renders the Lanternreach castle video on up to 20 GitHub machines at once.

- `kits/` holds one render kit per part of the video, exactly as approved. Nothing in a kit is changed here.
- **Actions > Render > Run workflow** starts it. `test` renders one piece. `full` renders everything, joins it with the soundtrack and puts the video under **Releases**.
- Uploading files never starts a render.

(c) 2026 Oddesiafilms. All rights reserved.
