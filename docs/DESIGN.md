# Design

**Decided** means the owner asked for it or agreed to it. **Proposed** means it was suggested and not yet confirmed.
No code has been written.

## Rules for the whole mod

- If a machine helps a patient who stays in bed, it links to the bed. If the patient visits for a session, it stands alone.
- No new illnesses or illness stages (decided). The one new condition agreed to is Bionic Implant Feedback.
- Proposed: linked machines draw full power only while someone is connected; numbers go in the mod settings; no
  automatic doctor pod, since it would make doctors pointless.

| Machine | Kind | Tiles | What it does (proposed) | Art |
|---|---|---|---|---|
| MRI | standalone | 2x4 | see below | modelled, animated |
| CT scanner | standalone | about 2x3 | see below | picture only |
| Biobed | bed | 2x3 | see below | picture only |
| Radiotherapy | standalone | 3x3 | shrinks tumours over several sessions; leaves the patient sick and tired | modelled, animated |
| Hyperbaric chamber | standalone | 2x3 | faster healing of burns, infections and frostbite | modelled, animated |
| Rehab station | standalone | 2x3 | helps people adjust to new limbs, slowly works off old scars and bad backs | modelled, animated |
| Vaccine lab | workbench | 3x2 | study a sick patient, then make shots for everyone else | modelled, animated |
| Life support | linked, 1 bed | 2x1 | keeps a patient alive when an organ fails, for as long as there is power | modelled, animated |
| Dialysis | linked, 1 bed | 1x1 | does the work of failed kidneys and clears toxins | modelled, animated |
| Surgical robot | linked | 2x1 | better surgery odds in that bed; a doctor still operates | modelled, animated |
| Sterilizer | linked, whole room | 2x1 | lower infection risk | modelled, animated |
| Defibrillator | linked | 1x1 | a short window to bring back someone whose heart has just stopped | modelled, animated |
| Incubator | linked to a crib | 1x1 | for weak newborns (Biotech) | modelled, animated |

## MRI

**Decided**

- A scan is ordered as a medical bill, like surgery, but the patient walks in on their own; no doctor carries it out.
- The patient lies on the table and slides in, with lights showing that it is working. Any pawn can be drawn in it.
- A per-person on/off toggle for routine checks on the Health tab.
- It finds hidden threats. When it finds a metalhorror it reports it, with a chance that the creature notices and bursts out.
- It should reveal hidden conditions from other mods too (for example an alien gestating in someone).
- For a while after a scan, medicine works better, most of all on bone and organ injuries.
- Operations that install or remove body parts go about 2x better after a scan.
- It is a future MRI and "just works" on people with bionics, but leaves **Bionic Implant Feedback** on those parts:
  33% less effective for a short time.

**Proposed**

- Treatment, 3 days after a scan: internal injuries 1.5x, surface wounds 1.1x, diseases 1.2x. It raises the medicine's
  quality cap for internal injuries, covers only wounds the patient had when scanned, and lets those already tended be
  tended once more.
- Surgery, same 3 days: full bonus for installing or removing parts, about a quarter fewer failures for the rest.
- Feedback: 8 hours, a true 33% of the part's efficiency, restarts rather than stacks, not tendable, goes with the part.
- Which parts get feedback: spacer-tech replacement parts. Industrial prosthetics, wooden parts and archotech do not.
  A modded part with no tech level counts as a bionic if it is marked better than natural; a list handles exceptions.
- Hidden conditions: reveal any that are harmful or that surgical inspection finds; report other hidden ones only as
  "an anomaly the machine can't identify"; ignore known bookkeeping by a list. Metalhorrors still need their samples studied first.
- Power: 150 W standby, 2,500 W scanning, one hour a scan. If power fails the patient slides out and the bill stays.
- Routine scans: once a season (15 days) from the last scan, off by default, one person at a time, quiet when clean; an
  "all colonists" button on the machine; the toggle is hidden while there is no MRI.
- Downed people are carried in, prisoners are brought by a warden, no animals at first. A queued scan goes before
  a queued operation; someone bleeding badly is treated first. Right-click the MRI to send someone straight in.

**Open**

- Surgery bonus: **A**, double the success chance, or **B**, half the failures (suggested, because A reaches the game's
  98% cap for any middling surgeon).
- Show the bonus as a "Recently Scanned" condition with a countdown (simpler), or track it out of sight?
- Is 8 hours of feedback right?

## CT scanner

Idea agreed in outline: "some other type of imaging machine" in place of a compact MRI. All of this is proposed:
about 15 minutes a scan; best for bones, gunshots and limb surgery, while the MRI keeps organs, disease and implants;
spots only a nearly grown creature; adds a little toxic buildup each time; no effect on bionics.

## Biobed

**Decided:** an ultratech replacement for the hospital bed, with a lot of bonuses for its tech.

**Proposed**

| | Hospital bed | With vitals monitor | Biobed |
|---|---|---|---|
| Treatment quality | +10% | +17% | +25% |
| Immunity gain | 1.11x | 1.13x | 1.25x |
| Surgery success | 1.1x | 1.15x | 1.3x |
| Extra healing a day | 10 | 10 | 20 |
| Power | none | 80 W | about 400 W |

- Vitals monitor built in (so it does not link to one); life support and dialysis can still link.
- The ring scans the patient when they lie down and once a day: finds hidden threats, 1.2x treatment. It also warns when
  someone is getting worse.
- About 150 plasteel, 6 advanced components and some gold, late research after the MRI. Without power it is a hospital bed.
- The game takes a bed's width as its number of sleepers, so a 2-wide bed for one needs code.

## Notes from the game's code (1.7)

- A medical bill normally sends the patient to bed to wait for a doctor; the scan bill needs a small patch so doctors
  ignore it. Gene extractors and growth vats have the jobs for walking in and being carried in.
- `IThingHolderWithDrawnPawn` is how the game draws a pawn held inside a machine.
- A condition with a stage that is not `becomeVisible` is hidden; the game can be told to make it visible.
- Surgery success is capped at 98%; inspired surgery is a 2x factor in the same place.
- A condition's `partEfficiencyOffset` is a flat amount, so a true 33% needs a little code.
