# lttm - london terminal train map

an interactable terminal based map of london's rapid transit system.

written in python and uses [TfL's free apis](https://api-portal.tfl.gov.uk/apis) for data such as statuses for nearly every station.

currently covers areas such as the tube lines, liz line, overground, dlr and tramlink
## usage

1. download [uv](https://docs.astral.sh/uv/)
2. `uv sync`
3. activate venv (linux: `source .venv/bin/activate` | binbows: `.venv/scripts/activate`)
4. run main.py
5. get and set api keys in .env
6. run main.py again

use the following primary and secondary api keys if you are testing or are too lazy to make an account. if I am ratelimited i will not be happy

```
PRIMARY_API_KEY=fc37a24f7fc44374b8aea2c3379d73ab
SECONDARY_API_KEY=98744cbbd2834560a76ac0043e7e264d
```
## milestones

[x] ability to pull data from open apis

[x] show map

[x] sync data to map

[ ] cursor/crosshair/selection to expand for description | show expandable with ○ and ●

[ ] more fun data on footer

[x] zoom function

[~] cleanup and be user friendly

[ ] fix usage and publish

### ai usage disclosures
deepseek ai (~ 4/10/26) and gpt-6 luna (~ 29/11/26) was used to aid map production