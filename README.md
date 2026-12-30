# TAEKWONDO: SPIRIT ARENA — V6

An original browser-based 3D taekwondo fighting game.

**Play:** https://taekwondo-spirit-arena.vercel.app/

## Features

* Side-on 3D anime fighters, male/female characters, uniform colors and variants.
* Four attack categories, randomized leg and target level, timing-based dodge, auto-block, knockdowns and side switching.
* Hold attack buttons for energy-gated combos; career, training, online 1v1 and live spectators.
* Keyboard and touch controls; adaptive portrait/landscape layout.

## Local development

Node.js is required. No external dependencies are needed.

```sh
npm test
npm run dev -- --port 3000
```

Open http://127.0.0.1:3000/. The static local preview supports offline play. The production Vercel client uses the existing remote multiplayer backend. The backend source and D1 migration are included in `server/` and `drizzle/`; `npm run build` bundles the separate Worker into `dist/server/index.js`. Deploy that worker separately with its D1 binding named DB and the included SQL migration. The Vercel deployment serves the static game only.

## Controls

A/D or arrows to move; J basic kick, K power, L spin, I punch; Space dodge; Q side switch. Hold attacks to charge combos when sufficient Spirit is available.

## Assets

See `dist/ASSET-CREDITS.txt` and `dist/THREE-LICENSE.txt`. The runtime models are included. The Blender generator references its original local source models; those raw inputs are not part of this repository. The animation is procedural rather than motion capture.

V6: original sculpted geometry using the CC0 skeleton, low-latency authoritative input acknowledgements, visual prediction and optional WebRTC input-preview data channel. WebRTC connectivity depends on NAT/firewalls; HTTP remains the authoritative fallback.

## V8 Championship
Original compact stadium background and selectable Moonlit Dojang; compact broadcast-style HUD and high-contrast controls; six generated foley cues (whoosh, kick, punch, block, fall, dodge), and lightweight impact animations. Default two athlete assets load first; legacy styles load on demand. Network/scoring protocol unchanged.

## V9 Elite Pro
New competition models with licensed CC0 detailed faces, original fitted dobok, segmented chest plates, open-face headguards, wrist and shin protection. Optimized meshes and textures; existing rig, combat, and multiplayer scoring retained.
