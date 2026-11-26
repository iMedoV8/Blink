# Blink: let's start 🚗👁️

The plan is ready and merged on GitHub: https://github.com/iMedoV8/Blink

## What we are building

A laptop app that watches a driver through the webcam and warns when they are **drowsy, distracted, on the phone, eating or drinking**. R calculates every rule the app uses, and we prove how accurate it is on people it never saw.

At the end we will have four things:

1. **The live app:** a window with the video, the current state, a warning banner with sound, and a list of events.
2. **The dashboard (R Shiny):** live view, the brief's analyses, and a "Black Box" that explains any warning.
3. **The paper:** how often Blink is right, tested fairly, with every number rebuilt from the data.
4. **The demo:** a live run, plus the professor trying to fool it.

## The four jobs


| Job | In one line | Guide |
|---|---|---|
| 👁️ **Vision lead** | **Sees**: camera → numbers (eyes, head, hands, phone and cup), using ready-made AI. No training. | `docs/guide/vision-lead.md` |
| 🖥️ **App lead** | **Runs**: the live window, warnings, sound, saving to the database | `docs/guide/app-lead.md` |
| 🧠 **Model lead** | **Decides**: trains the model in R and writes the rules file the app uses | `docs/guide/model-lead.md` |
| 📊 **Analysis lead** | **Explains**: charts, the dashboard and the paper | `docs/guide/analysis-lead.md` |

Every step in the guides has code to copy, tests to run, a ✅ "done when" line, and ☕ comparisons with Java and Spring Boot.

## Who does what

| Job | Name |
|---|---|
| 👁️ Vision lead | Ammar |
| 🖥️ App lead | Yasmine |
| 🧠 Model lead | Ahmed |
| 📊 Analysis lead | Omar |
| ⭐ Team lead and Reviews | Ahmed |

**Review partners** (optional: who to ask when you want a second look; nobody has to wait for a review):

| Pair | Names | Why this pair |
|---|---|---|
| 🖥️ App ↔ 🧠 Model | Yasmine ↔ Ahmed | They share the params file: the Model writes it, the App reads it |
| 👁️ Vision ↔ 🧠 Model | Ammar ↔ Ahmed | The Model's features are built from the Vision measurements |
| 📊 Analysis ↔ 🧠 Model | Omar ↔ Ahmed | Both write R in the same package |

For a pull request that changes a hand-off (`FrameFeatures` or the params file), it's worth asking the other side to look: Vision ↔ App for `FrameFeatures`.


## First, everyone

1. Read `docs/guide/start-here.md`.
2. Set up your laptop (section 3) until `make check` passes.
3. Practice pull request: put your name next to your role in `docs/team-plan.md`, open a PR, and merge it yourself when the checks are green.
4. Open your role's guide in `docs/guide/`.

**At the first meeting:** pick the demo laptop and go through the open questions in `docs/00-open-questions.md`.

## Who waits for whom

Nobody has to wait at the start, because everyone works against **stand-ins** until the real piece arrives:

- The App lead uses **fake camera records** until the Vision lead delivers the real ones.
- The App lead uses **`params_v0`**, a rules file built from simulated data, until real data exists.
- The Model and Analysis leads use the **simulator's fake drivers** until real sessions exist.

The things that cannot slip are the **hand-offs** (🤝), where one person's output becomes another person's input. They happen in this order:

| Order | 🤝 Hand-off | From → to | If it is late |
|---|---|---|---|
| 1 | `params_v0.json`, the first rules file | 🧠 Model → 🖥️ App | The App lead cannot test the detector with real numbers |
| 2 | `FrameFeatures`, the camera numbers | 👁️ Vision → 🖥️ App | The app cannot run on a real camera |
| 3 | The whole app works end to end | 🖥️ App → everyone | The pilot cannot start |
| 4 | Study screens + trial orders, then the **pilot** (2 test sessions) | 👁️ Vision + 🧠 Model → 🖥️ App and 📊 Analysis | The real sessions are held up |
| 5 | 🔒 **App frozen + analysis plan tagged** (`prereg-v1.0`) | 🖥️ App, 🧠 Model + 📊 Analysis | **Hard rule:** no volunteer before this is done |
| 6 | Study sessions, two of us at each | Everyone | Fewer volunteers means wider intervals |
| 7 | `params_v1`, the real model trained on volunteers | 🧠 Model → 🖥️ App | The demo runs on fake-data rules |
| 8 | Accuracy results → the Results tab and the paper | 🧠 Model → 📊 Analysis | The paper has no results |
| 9 | Rehearsals and the demo | Everyone | — |

**The three that matter most:**

- **`params_v0`** from the Model lead (the App lead needs it).
- **`FrameFeatures`** from the Vision lead (the App lead needs it).
- **Freeze and tag before the first volunteer.** This is what makes our accuracy number honest, and it cannot be redone afterwards.

The **App lead** sits in the middle: they receive from Vision and Model and feed everyone else. If someone is going to fall behind, it hurts most there, so we check on them at every meeting.

## How we support each other

1. **Agree the two "contracts" before writing code.** Vision and App sit together on the `FrameFeatures` record; Model and App do the same for the params file. ☕ It's like agreeing the DTO and API contract between two Spring services before either is built. After that, nobody changes a contract without telling the other side first.
2. **How merging works.** Open a pull request; when the automatic checks are green, **merge it yourself**. A review is optional: Ahmed reviews whenever possible, and anyone can ask a review partner for a second look. Work never stops waiting for a review.
3. **A short regular meeting** where each of us answers three questions: what did I finish, what am I blocked on, and who am I owing a hand-off to? Then we decide one open question.
4. **Stuck? Ask in the group early.** Your guide's step shows the expected result (✅), so you can say exactly where yours differs.
5. **Help whoever is behind.**
   - Once the camera part is done, the Vision lead's work gets lighter: they help the App lead.
   - The Analysis lead helps the Model lead with the accuracy code, since both work in R.
6. **Shared jobs:** each of us recruits about 3 volunteers (not team members) and runs about 3 study sessions.

## Rules we never break

- **Python measures, R decides.** No hand-picked numbers in Python; they all come from the rules file R writes.
- **A missing face is `Unknown`, never `Normal`.**
- **No video, no names.** Volunteers are `P01`, `P02`…; the database never goes on GitHub.
- **Test on people the model never saw.**
- **Never invent results.** If something isn't measured yet, we say so.
- **Seated only. Blink is a student prototype, not a safety device.**

The full rules are in `RULES.md`.
