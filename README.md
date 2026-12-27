# 🐾 pixel-pet

Zwierzak w README, którego emocje zależą od Twojej publicznej aktywności na GitHubie. Wszystko ustawiasz w linku.

## Dodaj do swojego README
```markdown
![pixel-pet](https://TWOJA-DOMENA.vercel.app/api/pet?user=TWOJ_LOGIN&species=fox&theme=neon&name=Bajt)
```

| Parametr | Wartości | Domyślnie |
|---|---|---|
| `user` | login GitHub (wymagany) | |
| `species` | cat, dog, fox, panda, frog, blob, ghost, robot, dragon | cat |
| `theme` | dark, light, neon | dark |
| `lang` | pl, en | pl |
| `name` | do 16 znaków | Bajt |
| `color` | hex bez #, np. ff8800 | kolor gatunku |

## Zwierzaki
| cat | dog | fox |
|---|---|---|
| ![cat](examples/pet-cat.svg) | ![dog](examples/pet-dog.svg) | ![fox](examples/pet-fox.svg) |
| panda | frog | blob |
|---|---|---|
| ![panda](examples/pet-panda.svg) | ![frog](examples/pet-frog.svg) | ![blob](examples/pet-blob.svg) |
| ghost | robot | dragon |
|---|---|---|
| ![ghost](examples/pet-ghost.svg) | ![robot](examples/pet-robot.svg) | ![dragon](examples/pet-dragon.svg) |

## Emocje
Liczba publicznych zdarzeń z 7 dni: 40+ excited, 15+ happy, 6+ ok, 3+ bored, 1+ sad, 0 sleep.

| excited | happy | ok |
|---|---|---|
| ![excited](examples/mood-excited.svg) | ![happy](examples/mood-happy.svg) | ![ok](examples/mood-ok.svg) |
| bored | sad | sleep |
|---|---|---|
| ![bored](examples/mood-bored.svg) | ![sad](examples/mood-sad.svg) | ![sleep](examples/mood-sleep.svg) |

XP, poziom i seria liczone są z maksymalnie 300 ostatnich publicznych zdarzeń, więc mogą spadać.

## Własny hosting
1. Zaimportuj to repo w [Vercel](https://vercel.com/new).
2. Dodaj zmienną `GITHUB_TOKEN` (token tylko do odczytu publicznych danych), aby mieć wyższy limit API.
3. Kliknij Deploy i użyj swojej domeny w linku.

## Rozwój
```bash
python -m unittest discover
python -m pixelpet
```
