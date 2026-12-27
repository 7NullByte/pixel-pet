<div align="center">

![pixel-pet](docs/banner.svg)

<img src="examples/stage-legend.svg" alt="Example pet card" width="380">

[![tests](https://github.com/7NullByte/pixel-pet/actions/workflows/tests.yml/badge.svg)](https://github.com/7NullByte/pixel-pet/actions)
![license](https://img.shields.io/badge/license-MIT-green)
![python](https://img.shields.io/badge/python-3-blue)

[**Open the pet builder**](https://7petpixel.vercel.app) · [Quick start](#quick-start) · [Parameters](#parameters) · [FAQ](#faq)

</div>

## Quick start

No fork, no token, no setup.

1. Open your profile repository (the one named like your username).
2. Paste this into its `README.md`.
3. Replace `YOUR_USERNAME`.

```markdown
![pixel-pet](https://7petpixel.vercel.app/api/pet?user=YOUR_USERNAME&species=fox&theme=neon&name=Byte)
```

Prefer clicking? The [pet builder](https://7petpixel.vercel.app) writes this line for you and lets you draw your own pet.

## How it works

![how it works](docs/how-it-works.svg)

## Features

- 26 species, 9 themes, 23 accessories
- 9 excited faces for your own pet
- evolution and mood preview in the builder, SVG download
- 6 animated moods driven by your last 7 days
- XP, levels, evolution and day streaks
- pixel art only: every accessory is its own SVG in `assets/accessories/`
- draw your own pet pixel by pixel in the builder
- compact mode with `stats=off`

## Parameters

| Parameter | Values | Default |
|---|---|---|
| `user` | GitHub username (required) | |
| `species` | cat, dog, fox, panda, frog, blob, ghost, robot, rabbit, penguin, owl, bear, pig, koala, mouse, lion, unicorn, alien, hamster, dragon, duck, cow, monkey, bee, turtle, octopus, custom | cat |
| `theme` | dark, light, neon, ocean, forest, transparent, sunset, candy, retro | dark |
| `accessory` | auto, none, bow, crown, glasses, tophat, headphones, flower, halo, scarf, partyhat, cap, monocle, wizard, santa, shades, eyepatch, chef, graduate, cowboy, viking, antenna, tie, medal, mustache | auto |
| `name` | up to 16 characters | Byte |

<details>
<summary>All other parameters</summary>

| Parameter | Values | Default |
|---|---|---|
| `demo` | egg, baby, adult, legend: sample card marked DEMO, no username needed | |
| `mood` | excited, happy, ok, bored, sad, sleep (only with `demo`) | happy |
| `stats` | on, off | on |
| `pet` | 140-character drawing code, used with `species=custom` | |
| `face` | on, off (animated face on custom pets) | on |
| `excited` | classic, wink, stars, love, tongue, bigeyes, cool, grin, shock (custom pets only) | classic |
| `hide` | comma list: name, mood, level, xp, streak, week, effects, season | |
| `species=auto` | picks a pet from your most used language | |
| `vs` | second username, shows a battle card | |
| `team` | `ORG` or `OWNER/REPO`, one shared pet (instead of `user`) | |
| `color` | hex without #, e.g. ff8800 | species color |

</details>

## Self-hosting and GitHub Action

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

## Pets

<details>
<summary>See all pets</summary>

![all pets, changing every 2 seconds](docs/slideshow.svg)

</details>

## Accessories

<details>
<summary>See all accessories</summary>

![accessories](docs/accessories.svg)

</details>

## Moods

Public events in the last 7 days: 40+ excited, 15+ happy, 6+ calm, 3+ bored, 1+ sad, 0 sleeping.

<table>
<tr><td align="center"><img src="examples/mood-excited.svg" alt="excited" width="260"><br>excited</td><td align="center"><img src="examples/mood-happy.svg" alt="happy" width="260"><br>happy</td><td align="center"><img src="examples/mood-ok.svg" alt="ok" width="260"><br>ok</td></tr>
<tr><td align="center"><img src="examples/mood-bored.svg" alt="bored" width="260"><br>bored</td><td align="center"><img src="examples/mood-sad.svg" alt="sad" width="260"><br>sad</td><td align="center"><img src="examples/mood-sleep.svg" alt="sleep" width="260"><br>sleep</td></tr>
</table>

## Growth

| Stage | Level | Look |
|---|---|---|
| Egg | 1 | waiting to hatch |
| Baby | 2 | small pet |
| Adult | 5 | bow tie |
| Legend | 10 | crown |

**XP per event:** release 40, pull request 25, review 15, push 10, issue 8, new branch or repo 5, comment 3, other 1.

## FAQ

**Why did my level drop?** XP is based on up to 300 recent public events. Nothing is stored.

**Why is the image outdated?** Responses are cached for up to an hour, and GitHub caches images too.

**Are private contributions counted?** No, only public events.

## Project layout

```
api/pet.py        HTTP endpoint
pixelpet/         game logic, sprites, SVG renderer
index.html        pet builder page
game.html         multiplayer game page (served as /game)
api/game.py       game endpoint: login, positions, chat, pet sprite
tools/make_map.py draws the game map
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

## Pet World (multiplayer)

Walk around a shared village with your own pet and chat with other players: **[7petpixel.vercel.app/game](https://7petpixel.vercel.app/game)**

### How to join

1. Add your pet to your profile README (the repository named after your login). The link must contain your own login:

   ```markdown
   ![pixel-pet](https://7petpixel.vercel.app/api/pet?user=YOUR_LOGIN&species=fox&name=Byte)
   ```

2. Open the game and choose **Log in with GitHub**.
3. Your pet appears on the map with the species, color, accessory, custom drawing and name from that link. Log in again after you change them.

### Controls

| Action | Input |
| --- | --- |
| Walk | WASD, arrow keys, or click / tap on the map |
| Write a message | Enter |
| Send | Enter or the Send button |
| Leave the chat box | Esc |

### The world

The map fills the browser window and the camera follows your pet. You can walk on the roads, the plaza, the bridge, the market square and the pier.

Messages are limited to 120 characters, one every 2 seconds. Links and profanity are filtered.

### Data

Positions and chat are deleted automatically after 90 seconds with nobody in the game. Your game pet is kept for 7 days after login. The XP of your README pet is not affected.

### Server setup

1. Create a GitHub OAuth App (Settings → Developer settings → OAuth Apps) with the callback URL `https://YOUR_DOMAIN/api/game`.
2. Add these environment variables in Vercel:

   | Variable | Value |
   | --- | --- |
   | `GITHUB_CLIENT_ID` | OAuth App client ID |
   | `GITHUB_CLIENT_SECRET` | OAuth App client secret |
   | `SESSION_SECRET` | long random text |
   | `UPSTASH_REDIS_REST_URL` | Upstash REST URL, starts with `https://` |
   | `UPSTASH_REDIS_REST_TOKEN` | Upstash REST token (not the read-only one) |

3. Redeploy.

To redraw the map after editing `tools/make_map.py`, install Pillow and run `python tools/make_map.py`.
