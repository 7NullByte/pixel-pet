# 🐾 pixel-pet

A pet for your README whose mood depends on your public GitHub activity. Everything is set in the link.

## Add it to your README
```markdown
![pixel-pet](https://7petpixel.vercel.app/api/pet?user=YOUR_USERNAME&species=fox&theme=neon&name=Byte)
```

| Parameter | Values | Default |
|---|---|---|
| `user` | GitHub username (required) | |
| `species` | cat, dog, fox, panda, frog, blob, ghost, robot, dragon | cat |
| `theme` | dark, light, neon | dark |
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

## Moods
Public events in the last 7 days: 40+ excited, 15+ happy, 6+ calm, 3+ bored, 1+ sad, 0 sleeping.

| excited | happy | ok |
|---|---|---|
| ![excited](examples/mood-excited.svg) | ![happy](examples/mood-happy.svg) | ![ok](examples/mood-ok.svg) |

| bored | sad | sleep |
|---|---|---|
| ![bored](examples/mood-bored.svg) | ![sad](examples/mood-sad.svg) | ![sleep](examples/mood-sleep.svg) |

XP, level and streak are based on up to 300 recent public events, so they can go down.

## Development
```bash
python -m unittest discover
python -m pixelpet
```
