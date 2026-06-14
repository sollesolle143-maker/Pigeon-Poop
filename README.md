# Pigeon Poop — Stake Engine game

A 6×5 slot where a pigeon swarm flies over the reels and "poops" wilds and
multiplier wilds onto random cells. In the bonus, poop-hits raise the **Flock
Level**, increasing multiplier chances and sizes. Super Bonus starts at a higher
level; **Sticky Storm** makes poop-wilds sticky and upgrades them on repeat hits.

Built for **Stake Engine** with the required split:

```
pigeon_poop/
├── math/                      ← Python math (Stake Math SDK layout)
│   ├── games/pigeon_poop/
│   │   ├── game_config.py     ← symbols, paytable, reels, flock levels, bet modes
│   │   ├── gamestate.py       ← run_spin / run_freespin, swarm mechanic, events
│   │   ├── optimizer.py       ← reweights lookup tables to target RTP
│   │   └── run.py             ← simulation driver → books / lookup / index.json
│   └── library/               ← generated output (upload these to Stake)
│       ├── books/             ← books_<mode>.jsonl(.zst)
│       ├── lookup_tables/     ← lookUpTable_<mode>_0.csv
│       └── publish_files/     ← index.json
│
├── ui/                        ← Svelte 5 + Vite frontend (Stake "frontend files")
│   ├── src/
│   │   ├── App.svelte         ← board, RGS auth, /play + /end-round, playback
│   │   ├── lib/rgs.ts         ← RGS API client (authenticate / play / end-round)
│   │   ├── lib/player.ts      ← walks RGS events → animations
│   │   └── lib/gameConfig.ts  ← symbol visuals, bet modes, win labels
│   └── dist/                  ← built static bundle (upload this folder)
│
└── pigeon_poop_playable.html  ← self-contained game to play locally / in chat
```

## Modes (cost multipliers → index.json)

| Mode           | Cost  | Feature                                   |
|----------------|-------|-------------------------------------------|
| `base`         | 1×    | Base game; rare natural scatter → bonus   |
| `bonus`        | 100×  | 12 free spins, flock starts at level 1    |
| `super_bonus`  | 250×  | 12 free spins, flock starts at level 3    |
| `sticky_storm` | 500×  | 12 free spins, sticky wilds, start lvl 3  |

All four modes are balanced to **96.5% RTP** by the optimizer.

## 1) Generate & balance the math

```bash
cd math/games/pigeon_poop
python3 run.py
```

This prints the raw RTP per mode, runs the optimizer (locking each mode to
96.5%), and writes everything to `math/library/`. For a production batch set
`compression = True` and bump `num_sim_args` to 100k+ (requires
`pip install zstandard`).

Upload to Stake (ACP → Math files):
`library/publish_files/index.json`, the `books/` and `lookup_tables/` files.

## 2) Build & upload the frontend

```bash
cd ui
npm install
npm run build      # → ui/dist/
```

Upload the **contents of `ui/dist/`** to Stake Engine (ACP → Frontend files).
The game reads `sessionID` and `rgs_url` from the launch URL and calls the RGS
`/wallet/authenticate`, `/wallet/play`, and `/wallet/end-round` endpoints.

## 3) Play locally (no Stake needed)

Open `pigeon_poop_playable.html` in any browser. It embeds the exact game logic
ported from the Python engine and runs every mode (base, bonus, super, sticky
storm) with full animation — ideal for tuning feel before uploading.

> The playable preview shows the *raw* math (~89% base). The uploaded game uses
> the optimized lookup tables, so live RTP on Stake is exactly 96.5% per mode —
> this matches how Stake itself works (the RGS selects pre-computed rounds by
> their optimized weights).

## Event vocabulary (shared math ↔ frontend)

`reveal · poopSwarm · flockLevelUp · boardUpdate · winInfo · setWin ·
scatterTrigger · freeSpinsStart · freeSpinCount · freeSpinsEnd · featureBuy ·
setTotalWin · finalWin`

The math emits these; `ui/src/lib/player.ts` consumes them. Add a new mechanic
by emitting a new event in `gamestate.py` and handling it in `player.ts`.

## Art assets

Real game art lives in `assets/` (symbols, logo, background, meter frames,
flying pigeons). The playable HTML embeds them as base64 (single-file, no
server needed); the Stake `ui/` build serves them from `ui/public/assets/`.

Symbol → art mapping (math symbol IDs are unchanged, so RTP stays balanced):

| Math ID | Art                       |
|---------|---------------------------|
| H1      | glasses + red-cap pigeon  |
| H2      | teal-cap pigeon           |
| H3      | surprised purple pigeon   |
| H4      | newspaper pigeon          |
| H5      | standing pigeon           |
| L1–L4   | K, Q, J, 10               |
| WILD    | poop-splat (real art)     |
| BONUS   | golden seed pot           |

Win screens: NICE WIN (>=5x), BIG WIN (>=12x), SENSATIONAL WIN (>=40x) -
real banner art with the amount shown in the blue display panel.

To rebuild the playable file after changing art, re-run the asset processing
(black→transparent + base64) and `python3 build_playable.py`.
