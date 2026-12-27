<div align="center">

# 🐾 pixel-pet

**A tiny pixel companion for your GitHub profile. It lives on your activity.**

[![tests](https://github.com/7NullByte/pixel-pet/actions/workflows/tests.yml/badge.svg)](https://github.com/7NullByte/pixel-pet/actions)
![license](https://img.shields.io/badge/license-MIT-green)
![python](https://img.shields.io/badge/python-3-blue)

![legend](examples/stage-legend.svg)

[**Open the pet builder →**](https://7petpixel.vercel.app)

</div>

## Quick start
No fork, no token, no setup. Paste this into your profile README and change the username:

```markdown
![pixel-pet](https://7petpixel.vercel.app/api/pet?user=YOUR_USERNAME&species=fox&theme=neon&name=Byte)
```

## Features
- 12 species, 6 themes, 5 accessories
- 6 animated moods driven by your last 7 days
- XP, levels, evolution, day streaks and achievements
- compact mode with `stats=off`

## Parameters
| Parameter | Values | Default |
|---|---|---|
| `user` | GitHub username (required) | |
| `species` | cat, dog, fox, panda, frog, blob, ghost, robot, rabbit, penguin, owl, dragon | cat |
| `theme` | dark, light, neon, ocean, forest, transparent | dark |
| `accessory` | auto, none, bow, crown, glasses, tophat | auto |
| `stats` | on, off | on |
| `name` | up to 16 characters | Byte |
| `color` | hex without #, e.g. ff8800 | species color |

## Pets
| cat | dog | fox |
|---|---|---|
| ![cat](examples/pet-cat.svg) | ![dog](examples/pet-dog.svg) | ![fox](examples/pet-fox.svg) |

| panda | frog | blob |
|---|---|---|
| ![panda](examples/pet-panda.svg) | ![frog](examples/pet-frog.svg) | ![blob](examples/pet-blob.svg) |

| ghost | robot | dragon |
|---|---|---|
| ![ghost](examples/pet-ghost.svg) | ![robot](examples/pet-robot.svg) | ![dragon](examples/pet-dragon.svg) |

| rabbit | penguin | owl |
|---|---|---|
| ![rabbit](examples/pet-rabbit.svg) | ![penguin](examples/pet-penguin.svg) | ![owl](examples/pet-owl.svg) |

## Moods
Public events in the last 7 days: 40+ excited, 15+ happy, 6+ calm, 3+ bored, 1+ sad, 0 sleeping.

| excited | happy | ok |
|---|---|---|
| ![excited](examples/mood-excited.svg) | ![happy](examples/mood-happy.svg) | ![ok](examples/mood-ok.svg) |

| bored | sad | sleep |
|---|---|---|
| ![bored](examples/mood-bored.svg) | ![sad](examples/mood-sad.svg) | ![sleep](examples/mood-sleep.svg) |

## Growth
| Stage | Level | Look |
|---|---|---|
| Egg | 1 | waiting to hatch |
| Baby | 2 | small pet |
| Adult | 5 | bow tie |
| Legend | 10 | crown |

**XP per event:** release 40, pull request 25, review 15, push 10, issue 8, new branch or repo 5, comment 3, other 1.

**Achievements:** 🐣 level 2 · 🔥 7-day streak · ☄️ 30-day streak · 💎 1000 XP · 🚀 first release

## FAQ
**Why did my level drop?** XP is based on up to 300 recent public events. Nothing is stored.

**Why is the image outdated?** Responses are cached for up to an hour, and GitHub caches images too.

**Are private contributions counted?** No, only public events.

## Project layout
```
api/pet.py        HTTP endpoint
pixelpet/         game logic, sprites, SVG renderer
index.html        pet builder page
assets/           builder styles and script
tests/            unit tests
```

## Development
```bash
python -m unittest discover
python -m pixelpet
```

## License
[MIT](LICENSE)
