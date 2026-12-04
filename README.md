# The World Today — Friday 4 December 2026

A newspaper front page summing up the day's
world news in one image, each story with a real photograph of the
event it reports. Entry for the make.fun bounty
[`news-image-20261204`](https://make.fun/bounty/news-image-20261204).

## The stories

1. **Kim heads home** — Kim Jong Un returns to Pyongyang at dawn on
   Friday after his first state visit to China: a 21-gun salute, two
   summits with Xi Jinping, and a pledge of closer ties.
   (Reuters, 4 December)
2. **Nepal names its lost** — Nepal declares 3,915 people missing in
   August's floods officially dead, taking the toll to 5,366.
   (AP / Reuters / CNN, 3 December)
3. **Quake rattles Turkey** — a magnitude 5.5 earthquake strikes
   Çorum province and is felt in Ankara; no deaths reported.
   (Reuters, 3 December)
4. **Sudan peace effort frays** — the UAE quits the four-nation Quad
   trying to end Sudan's war; the UN warns famine is "flashing red"
   across Sudan, South Sudan and Somalia, with a $2.8bn aid gap.
   (Reuters, 2 December)
5. **A $1m prize in question** — an AI-assisted proof of the
   167-year-old Riemann hypothesis is verified by mathematicians;
   the Clay Mathematics Institute has not decided whether the $1m
   Millennium Prize goes to a machine-aided proof.
   (BBC / IEEE Spectrum, 2–3 December)

Each story has its own photograph, cut to the size it is shown at,
and a numbered pin on the dotted world map at the top of the page
shows where it happened: 1 Beijing, 2 Kathmandu, 3 Çorum, 4 Sudan,
5 Providence (USA).

## The photographs

1. **Kim and Xi** — KCNA via KNS via AP: Kim Jong Un shakes hands
   with Xi Jinping at the Great Hall of the People, Beijing,
   1 December 2026.
2. **The flood** — surveillance still of the flood destroying
   Gyirong Port, 26 August 2026, via Wikimedia Commons.
3. **The quake** — VOA (public domain): the wreckage of a collapsed
   building, Diyarbakır, February 2023. A file photo: no photograph
   of the Çorum quake itself was freely available.
4. **The camp** — Goz Al-Salam camp for displaced people, Sudan,
   via Wikimedia Commons.
5. **The blackboard** — David Malone, CC BY 4.0: chalk mathematics
   on a blackboard, Maynooth.

The day was barely an hour old in UTC when this page was drawn, so
the freshest stories are the ones first reported on the 3rd and 4th;
a freshness refresh before submission swaps in anything bigger that
lands later on the 4th.

## How it works

`main.py` is plain Python 3 standard library — no fonts, no network.
It carries its own hand-made 5×7 bitmap typeface and a tiny PNG
writer, draws the masthead, map, headlines and body copy, pastes in
the five photographs (packed beside it as plain `.rgb` files: an
8-byte header, then raw pixels), and writes one PNG to
`$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`).
Two runs produce byte-identical output.

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see `LICENSE`.
