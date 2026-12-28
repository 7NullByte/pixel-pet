<div align="center">

![pixel-pet](docs/banner.svg)

<img src="examples/stage-legend.svg" alt="Example pet card" width="380">

[![tests](https://github.com/7NullByte/pixel-pet/actions/workflows/tests.yml/badge.svg)](https://github.com/7NullByte/pixel-pet/actions)
![license](https://img.shields.io/badge/license-MIT-green)
![python](https://img.shields.io/badge/python-3-blue)

[**Open the pet builder**](https://7petpixel.vercel.app) · [Quick start](#quick-start) · [Parameters](#parameters) · [Pet World](#pet-world) · [Self-hosting](#self-hosting) · [FAQ](#faq)

</div>

<a id="quick-start"></a>

## ![Quick start](docs/title-quick-start.svg)

No fork, no token, no setup.

1. Open your profile repository (the one named like your username).
2. Paste this into its `README.md`.
3. Replace `YOUR_USERNAME`.

```markdown
![pixel-pet](https://7petpixel.vercel.app/api/pet?user=YOUR_USERNAME&species=fox&theme=neon&name=Byte)
```

Prefer clicking? The [pet builder](https://7petpixel.vercel.app) writes this line for you and lets you draw your own pet.

<a id="how-it-works"></a>

## ![How it works](docs/title-how-it-works.svg)

![how it works](docs/how-it-works.svg)

<a id="features"></a>

## ![Features](docs/title-features.svg)

- 26 species, 9 themes, 23 accessories
- 9 excited faces for your own pet
- evolution and mood preview in the builder, SVG download
- 6 animated moods driven by your last 7 days
- XP, levels, evolution and day streaks
- pixel art only: every accessory is its own SVG in `assets/accessories/`
- draw your own pet pixel by pixel in the builder
- compact mode with `stats=off`

<a id="parameters"></a>

## ![Parameters](docs/title-parameters.svg)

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

<a id="pet-world"></a>

## ![Pet World](docs/title-pet-world.svg)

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

<a id="self-hosting"></a>

## ![Self-hosting](docs/title-self-hosting.svg)

### GitHub Action

Renders the card in your own repository, without the hosted server. Save this as `.github/workflows/pet.yml` in your profile repository:

```yaml
name: pixel-pet
on:
  schedule:
    - cron: "0 */6 * * *"
  workflow_dispatch:
permissions:
  contents: write
jobs:
  pet:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: 7NullByte/pixel-pet@main
        with:
          query: user=YOUR_USERNAME&species=auto
          output: pet.svg
      - run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add pet.svg
          git diff --cached --quiet || git commit -m "Update pet"
          git push
```

Then add `![pixel-pet](pet.svg)` to your profile `README.md`.

### Server settings

| Environment variable | What it does |
|---|---|
| `GITHUB_TOKEN` | Uses the contribution calendar for mood, weekly activity and streak |
| `UPSTASH_REDIS_REST_URL`, `UPSTASH_REDIS_REST_TOKEN` | Saves pet progress; required for Pet World |
| `GITHUB_CLIENT_ID`, `GITHUB_CLIENT_SECRET` | GitHub OAuth app for Pet World login |
| `SESSION_SECRET` | Long random string that signs Pet World sessions |

For Pet World, set the OAuth app's callback URL to `https://YOUR_DOMAIN/api/game`.

**Time zone:** taken from the profile location, then the profile's local time, otherwise UTC+1.

<a id="pets"></a>

## ![Pets](docs/title-pets.svg)

![all pets, changing every 2 seconds](docs/slideshow.svg)

<a id="accessories"></a>

## ![Accessories](docs/title-accessories.svg)

<details>
<summary>See all accessories</summary>

![accessories](docs/accessories.svg)

</details>

<a id="moods"></a>

## ![Moods](docs/title-moods.svg)

Activity in the last 7 days (public events, or contributions if the server has a `GITHUB_TOKEN`): 40+ excited, 15+ happy, 6+ calm, 3+ bored, 1+ sad, 0 sleeping.

<table>
<tr><td align="center"><img src="examples/mood-excited.svg" alt="excited" width="260"><br>excited</td><td align="center"><img src="examples/mood-happy.svg" alt="happy" width="260"><br>happy</td><td align="center"><img src="examples/mood-ok.svg" alt="ok" width="260"><br>ok</td></tr>
<tr><td align="center"><img src="examples/mood-bored.svg" alt="bored" width="260"><br>bored</td><td align="center"><img src="examples/mood-sad.svg" alt="sad" width="260"><br>sad</td><td align="center"><img src="examples/mood-sleep.svg" alt="sleep" width="260"><br>sleep</td></tr>
</table>

<a id="growth"></a>

## ![Growth](docs/title-growth.svg)

| Stage | Level | Look |
|---|---|---|
| Egg | 1 | waiting to hatch |
| Baby | 2 | small pet |
| Adult | 5 | bow tie |
| Legend | 10 | crown |

**XP per event:** release 40, pull request 25, review 15, push 10, issue 8, new branch or repo 5, comment 3, other 1.

<a id="faq"></a>

## ![FAQ](docs/title-faq.svg)

**Why did my level drop?** XP comes from public events, and GitHub only returns recent ones. A server with Redis saves your progress (until the card goes unrequested for 180 days); without it, XP is recalculated each time and can go down.

**Why is the image outdated?** Responses are cached for up to an hour, and GitHub caches images too.

**Are private contributions counted?** XP counts public events only. With a `GITHUB_TOKEN`, mood, weekly activity and streak follow the contribution calendar, which may include private contributions if your profile shows them.

<a id="project-layout"></a>

## ![Project layout](docs/title-project-layout.svg)

```
api/pet.py        HTTP endpoint
pixelpet/         game logic, sprites, SVG renderer
index.html        pet builder page
game.html         multiplayer game page (served as /game)
api/game.py       game endpoint: login, positions, chat, pet sprite
tools/make_map.py draws the game map
assets/           builder styles and script
tests/            unit tests
docs/             README graphics (generated)
examples/         sample cards (generated)
action.yml        GitHub Action
```

<a id="development"></a>

## ![Development](docs/title-development.svg)

Requires Python 3.11 or newer.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -v
python -m pixelpet   # regenerates docs/, examples/ and assets/sprites.js
```

See [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request.

<a id="license"></a>

## ![License](docs/title-license.svg)

[MIT](LICENSE)

