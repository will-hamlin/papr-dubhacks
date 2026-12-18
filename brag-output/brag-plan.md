# papr brag plan

Made with `/brag-slim` (latent-spaces/brag). Two cuts of the same edit, 30 fps, 21.6 s (648 frames): `brag.mp4` at 5:4 (1350×1080) and `brag-8x5.mp4` at 8:5 (1728×1080). The 8:5 cut is re-laid out for the wider frame, not cropped.

## Rubric

- **What is it?** papr is proof-based purchasing: an employee (or their AI agent) asks for something in plain English, papr compiles the ask into formal requirements, and a Z3 solver proves which product listings actually meet them.
- **Who is it for?** Finance teams and companies that want agents to buy routine things without trusting them blindly.
- **What sets it apart?** Every accept or reject is a formal proof bound to the requirements and the source snapshot, with a receipt.
- **Funniest true thing:** in the project's own demo, a request for a 65W charger gets three listings back, and one is a stapler. Z3 rejects it for "Product identity, Category".
- **Visual hook:** big serif type on white paper, straight from the pitch deck: "AI agents can buy things now. Make them prove it."
- **Real UI shown:** the employee demo's request dialog and verification dialog (real markup and stylesheet from `demo/public`, captured from the running demo stack).
- **Tone:** `deadpan`, with polished craft. The project's own voice is dry and academic.
- **Share caption:** see `share-copy.txt`.

## Identity

- Pitch deck brand: paper white, navy `#111F31`, light blue `#BEDDFF`.
- Logo: the real `¬papr` SVG wordmark and `¬p` mark from `papr-pitch/assets`.
- Type: Times-style serif for statements (as in the deck), sans for kickers.
- Motion: the deck's own `paper-in`, `ink-in` and `logo-in` animations.
- App scenes: the demo's own `styles.css`, untouched apart from staging (see notes).

## Music

100 BPM, 4/4, key of A major. One beat = 0.6 s = 18 frames. 36 beats = 9 bars. Every cut is on a bar line; every reveal is on a beat or an eighth.

## Storyboard

| Beats | Time | Scene | On screen | Sound |
|---|---|---|---|---|
| 0–4 | 0.0–2.4 | Hook | "AI agents can buy things now." then, at beat 1.5, "Make them prove it." on a light-blue highlight | Ticking pulse, low A; stab on 1.5 |
| 4–8 | 2.4–4.8 | Reveal | `¬papr` logo wipes in on light blue. "Proof-based purchasing for AI agents." | Paper swish, Dmaj9, bell motif |
| 8–12 | 4.8–7.2 | 01 / Request | Real request dialog. "65W USB-C charger under $40" types in, cursor clicks Send request. Caption: "Ask in plain English." | Groove enters; key ticks; click |
| 12–16 | 7.2–9.6 | 02 / Formalize | Real verification dialog: Queued, then the requirements card. Chips "power ≥ 65 W" and "connector = USB-C" pop in. Caption: "It compiles into formal requirements." | Chip plucks |
| 16–24 | 9.6–14.4 | 03 / Verify | Listings judged one per two beats: DEMO-CH65 proven, DEMO-CH30 "Does not meet: Power.", Stapler "Does not meet: Product identity, Category." Counters tick to 1 / 2 / 0. Captions: "Z3 proves which listings qualify." then "The stapler did not." | Chime, two low rejects; drums drop out on the stapler |
| 24–28 | 14.4–16.8 | 04 / Record | The stapler's "Proof & source record" opens: solver, hashes, proof receipt. Caption: "Every decision leaves a proof receipt." | Click, soft ting |
| 28–36 | 16.8–21.6 | Outro | Logo, "agentic efficiency, academic accuracy", "Bring us your next purchase order.", repo URL, DubHacks 2026 | Amaj9 resolves and rings out |

## Notes on what is real and what is staged

- All UI text comes from the running demo. The supplier listings are the demo's own fictional catalog, labelled as simulated in the UI.
- Employee "Alex Morgan" at "Northstar Industries" is one of the demo's fictional profiles.
- Staging only: reveals are timed to the beat, the counters row is pinned while the listings scroll, the textarea is shortened, and three developer rows are hidden in the request dialog (JSON preview, local service URL, request history). Raw payload panels are emptied.
- Left out on purpose: team member names, the deck's lines naming a real mathematician and another company, and the deck's projected cost and time figures.

## Delivery

- Poster: the settled hook frame (t = 2.2 s), saved as `brag.jpg` / `brag-8x5.jpg` and baked in as frame 0 of each video.
- Rebuild: `node work/snapshot.mjs` (with the demo stack running), `node work/render.mjs frames` (add `--w=1728 --out=frames-8x5` for 8:5), `python work/score.py work/music.wav`, then encode with ffmpeg.
