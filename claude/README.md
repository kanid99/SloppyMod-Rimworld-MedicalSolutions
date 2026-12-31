# Claude's notes: start here

Everything needed to carry on if the chat or the workspace is lost. The game ignores this folder.

| File | What's in it |
|---|---|
| [STATUS.md](STATUS.md) | where the project is now, what's next, what the owner still has to answer |
| [IDEAS.md](IDEAS.md) | every idea and its status |
| [LOG.md](LOG.md) | what happened, newest first |

The design is in [docs/DESIGN.md](../docs/DESIGN.md); the artwork, its models and how to render them in [Source/Art](../Source/Art/README.md).

## Keeping it true
- When the owner says something about an idea, write it down in the same turn: the detail in `docs/DESIGN.md`, its status in IDEAS.md.
- Finish every session by updating STATUS.md and LOG.md, and push.
- "Decided" is only what the owner said or agreed to. Everything else is "proposed".
- This repository is public: no personal details, no paths from the owner's computer, none of the game's or other mods' files.

## Setting up a new workspace
Clone with full history (the build number counts commits). Code will need the game's 1.7 DLLs from the owner's computer; the build, check and publish scripts to start from
are in the Adventures repo, `claude/tools/`. The release workflow to copy is Crash Landing Expansion's. Rendering needs `bpy` (Blender as a Python module).
