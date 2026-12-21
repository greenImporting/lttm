# lttm - london terminal train map

an interactable terminal based map of london's rapid transit system.

written in python and uses [TfL's free apis](https://api-portal.tfl.gov.uk/apis) for data such as statuses for nearly every station.

covers most train lines in greater london!

<img src="lttm.gif" alt="showcase" width="600">

## usage
### downloading from releases
1. download [latest release](https://github.com/greenImporting/lttm/releases)
2. extract archive somewhere
3. run executable from terminal (linux: `./lttm` | windoughs: `.\lttm.exe`)
4. get and set api keys in .env
5. run it again

### clone + venv
1. download [uv](https://docs.astral.sh/uv/)
2. `uv sync`
3. activate venv (linux: `source .venv/bin/activate` | binbows: `.venv\scripts\activate` (in powershell))
4. run main.py
5. get and set api keys in .env
6. run main.py again

use the following primary and secondary api keys if you are testing or are too lazy to make an account. if I am ratelimited i will not be happy

```
PRIMARY_API_KEY=fc37a24f7fc44374b8aea2c3379d73ab
SECONDARY_API_KEY=98744cbbd2834560a76ac0043e7e264d
```

### tips, tricks and notices.

if you want to 'customise' the map, such as each station's card size or movement speed, check out `config.toml` 

currently there is no filtering for specific lines (in the works i promise), but if you are familiar with the shape of greater london then you should hopefully find your way around (as stations are built around the real life latitudes and longitudes of stations).

note that this is supposed to be just a fun showcase of data from TfL's api. personally i would put all eggs in one basket and be completely dependant on this project for my london travels, but yknow its up to you :P

(untested on macos)

## milestones


[?] cursor/crosshair/selection to expand for description | show expandable with ○ and ●

[x] zoom function

[x] cleanup and be user friendly

[~] fix usage and publish

[ ] way to show one line specifically

### ai usage disclosures
deepseek ai (~ 4/10/26) and gpt-6 luna (~ 29/11/26, 20/12/26) was used to aid map production and release.yml :/