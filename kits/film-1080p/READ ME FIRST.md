# Lanternreach, the whole film in the realistic look, 1080p

Draws the pieces of the full film on up to 20 GitHub machines. Used once, from the branch `film-render`; nothing on `main` depends on it.

- `prepare.sh` rebuilds the textures (Poly Haven, CC0) and paintings (National Gallery of Art, open access), builds the programs and packs them for the other machines.
- `pieces.sh` draws one run of pictures.
- The render starts only when the file `GO` changes on the branch `film-render`: `test` draws a few pictures from each scene, `full` draws everything listed in the workflow.
- The finished pieces are kept for 5 days under the run, and are joined with the soundtrack afterwards.
