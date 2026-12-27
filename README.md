<div align="center">

![pixel-pet](docs/banner.svg)

**A tiny pixel companion for your GitHub profile. It lives on your activity.**

[![tests](https://github.com/7NullByte/pixel-pet/actions/workflows/tests.yml/badge.svg)](https://github.com/7NullByte/pixel-pet/actions)
![license](https://img.shields.io/badge/license-MIT-green)
![python](https://img.shields.io/badge/python-3-blue)

[**Open the pet builder →**](https://7petpixel.vercel.app)

</div>

![Quick start](docs/title-quick-start.svg)

No fork, no token, no setup. Paste this into your profile README and change the username:

```markdown
![pixel-pet](https://7petpixel.vercel.app/api/pet?user=YOUR_USERNAME&species=fox&theme=neon&name=Byte)
```

![How it works](docs/title-how-it-works.svg)

![how it works](docs/how-it-works.svg)

![Features](docs/title-features.svg)

- 20 species, 6 themes, 11 accessories
- 6 animated moods driven by your last 7 days
- XP, levels, evolution, day streaks and achievements
- draw your own pet pixel by pixel in the builder
- compact mode with `stats=off`

![Parameters](docs/title-parameters.svg)

| Parameter | Values | Default |
|---|---|---|
| `user` | GitHub username (required) | |
| `species` | cat, dog, fox, panda, frog, blob, ghost, robot, rabbit, penguin, owl, bear, pig, koala, mouse, lion, unicorn, alien, hamster, dragon, custom | cat |
| `theme` | dark, light, neon, ocean, forest, transparent | dark |
| `accessory` | auto, none, bow, crown, glasses, tophat, headphones, flower, halo, scarf, partyhat, cap, monocle | auto |
| `stats` | on, off | on |
| `name` | up to 16 characters | Byte |
| `pet` | 140-character drawing code, used with `species=custom` | |
| `face` | on, off (animated face on custom pets) | on |
| `hide` | comma list: name, mood, level, xp, streak, week, achievements, progress, effects, season | |
| `species=auto` | pet picked from your most used language | |
| `vs` | second username, shows a battle card | |
| `team` | `ORG` or `OWNER/REPO`, one shared pet (instead of `user`) | |
| `color` | hex without #, e.g. ff8800 | species color |

**GitHub Action** (no dependency on the hosted server):

```yaml
- uses: 7NullByte/pixel-pet@main
  with:
    query: user=YOUR_USERNAME&species=auto
    output: pet.svg
```

Commit the generated file in a later step.

**Saved progress (self-hosting):** set `UPSTASH_REDIS_REST_URL` and `UPSTASH_REDIS_REST_TOKEN`.

**Accurate activity and streak:** set `GITHUB_TOKEN` on the server to use the contribution calendar. Without it only recent public events are counted.

**Time zone:** taken from the profile location, then the profile's local time, otherwise UTC+1.

![Pets](docs/title-pets.svg)

![all pets, changing every 2 seconds](docs/slideshow.svg)

![Accessories](docs/title-accessories.svg)

![accessories](docs/accessories.svg)

![Moods](docs/title-moods.svg)

Public events in the last 7 days: 40+ excited, 15+ happy, 6+ calm, 3+ bored, 1+ sad, 0 sleeping.

| excited | happy | ok |
|---|---|---|
| ![excited](examples/mood-excited.svg) | ![happy](examples/mood-happy.svg) | ![ok](examples/mood-ok.svg) |

| bored | sad | sleep |
|---|---|---|
| ![bored](examples/mood-bored.svg) | ![sad](examples/mood-sad.svg) | ![sleep](examples/mood-sleep.svg) |

![Growth](docs/title-growth.svg)

| Stage | Level | Look |
|---|---|---|
| Egg | 1 | waiting to hatch |
| Baby | 2 | small pet |
| Adult | 5 | bow tie |
| Legend | 10 | crown |

**XP per event:** release 40, pull request 25, review 15, push 10, issue 8, new branch or repo 5, comment 3, other 1.

**Achievements:** 🐣 level 2 · 🔥 7-day streak · ☄️ 30-day streak · 💎 1000 XP · 🚀 first release

![FAQ](docs/title-faq.svg)

**Why did my level drop?** XP is based on up to 300 recent public events. Nothing is stored.

**Why is the image outdated?** Responses are cached for up to an hour, and GitHub caches images too.

**Are private contributions counted?** No, only public events.

![Project layout](docs/title-project-layout.svg)

```
api/pet.py        HTTP endpoint
pixelpet/         game logic, sprites, SVG renderer
index.html        pet builder page
assets/           builder styles and script
tests/            unit tests
```

![Development](docs/title-development.svg)

```bash
python -m unittest discover
python -m pixelpet
```

![License](docs/title-license.svg)

[MIT](LICENSE)
