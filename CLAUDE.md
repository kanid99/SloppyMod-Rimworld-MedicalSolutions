# Working on this repo

Same rules as the other SloppyMods repositories:

- **The default branch is the release.** RimSort clones `main` into the Mods folder, so every commit pushed to `main`
  is what the game loads next. Each commit must load and play as-is.
- **Snapshot every build on its own branch.** Build numbers are `0.9.<commit count>`. Push each commit to both:

      git push origin HEAD:main HEAD:refs/heads/build/0.9.N

  Never move or delete a build branch.
- **Change notes with every update** in `Changelog/0.9.N.bbcode` (Steam BBCode, written for players), in the same commit.
- **Stamp the build number before every commit:** `<modVersion>` in `About/About.xml` and the `Build x.y` line in its description.
- Once there is C#, commit the compiled `Assemblies/MedicalSolutions.dll` in the same commit as any code change.
- Keep `packageId` (`sloppymod.medicalsolutions`) unchanged. Def names are prefixed `MedSol_`; the namespace is `MedicalSolutions`.

## Notes and progress (the owner's standing instruction)

- `claude/` holds the ideas with their status, where the project is, what's next and a log. Read `claude/README.md` first in a new session.
- Keep it up to date without being asked: write down the owner's ideas and answers in the same turn, and update STATUS.md and LOG.md before finishing. Push,
  because the workspace can disappear. The repository is public: nothing personal goes in.

## This mod

- Read `docs/DESIGN.md` first, and keep it true: it says what the owner decided and what was only proposed.
- There is no code yet, and no release workflow; add the workflow (copy Crash Landing Expansion's) with the first machine.
- Art is rendered from `Source/Art/` (see its README). Nothing in there is loaded by the game; finished sprites go to `Textures/`.
- Nothing here has automated tests. Say plainly when a change compiles but has not been run in game.

## Standing preferences

- Licence is CC0 for every SloppyMods mod.
- Replies to the owner: concise summaries, no zips. For art changes, show before/after comparisons.
