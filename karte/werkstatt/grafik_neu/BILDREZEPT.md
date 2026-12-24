# Bildrezept für WaveSpeed (Stand 24.12.2026)
Modell `google/nano-banana-3/edit`, 4K, rund **0,11 $ je Bild** (2K billiger). Werkzeuge: `run_model`, dann `get_prediction` mit `id` und `wait_seconds` (30 bis 180 s).
Ergebnis mit curl nach `texturen_neu/blatt_<name>.png` laden, Prompt immer Englisch. Eigene Vorlagen mit `create_upload` hochladen (keine Bilder von Joshuas Gesicht!).
Ein Blatt mit 4 Feldern (2 x 2) kostet so viel wie ein einzelnes Bild und ist scharf genug (2048 je Feld). Durchsichtige Blätter: `"background": "transparent"`.
Stilvorlage ist immer das erste Bild in `images`. Mit get_price vorher den Preis prüfen, jeden Lauf nur einmal absenden.
Damit es warm wird, im Prompt sagen: warm late-morning light, honey, cream, ochre, terracotta and moss tones, cosy 1920s small town. Flächen trotzdem gleichmäßig beleuchtet.

## Beispiele, die gut gelungen sind
```json
{
 "model": "google/nano-banana-3/edit",
 "input": {
  "prompt": "Create a foliage texture atlas for a stylized 3D game, in exactly the same hand-painted style as the grass and clover in the first reference image (crisp painted shapes, visible brush strokes, soft shading, rich natural greens). The second image only shows the look of the game world. Fully transparent background. Square image, exactly four separate foliage pieces in a 2 x 2 arrangement, one centered in each quadrant, each filling about 85 percent of its quadrant. Wide empty transparent gaps between the pieces, nothing touches the image edges or crosses into a neighbouring quadrant.\n\nTop left: a full, roundish spray of linden tree foliage, many overlapping heart-shaped toothed leaves on thin twigs spreading outwards in all directions from the center, irregular leafy outline.\nTop right: a full, roundish spray of apple tree foliage, many overlapping oval leaves on thin twigs spreading in all directions from the center, no fruit.\nBottom left: a dense round clump of small garden shrub leaves, densely filled, irregular leafy outline, for bushes and trimmed hedges.\nBottom right: a hanging curtain of ivy, several vines with dark green three- to five-lobed ivy leaves growing downwards from the top, uneven lower edge.\n\nAll pieces seen flat from the front, evenly lit from above with soft shading only, medium-bright greens with slight yellow-green and blue-green variation between leaves. Leaf edges are crisp and fully opaque. No drop shadows, no glow, no background color, no ground, no pots, no flowers, no text, no frames, no grid lines.",
  "images": [
   "https://d2h7xmz5gqybh9.cloudfront.net/output/202612232117-853689df-c5b0-4bdc-812e-2c467cebc7d6.png",
   "https://d2h7xmz5gqybh9.cloudfront.net/output/202612232049-3e2d59ab-bf51-4e4a-91ce-c3a65517f574.png"
  ],
  "aspect_ratio": "1:1",
  "resolution": "4k",
  "background": "transparent",
  "output_format": "png"
 }
}
```
```json
{
 "model": "google/nano-banana-3/edit",
 "input": {
  "prompt": "Create a texture sheet for a stylized 3D game in exactly the same hand-painted style as the first reference image (a sheet with cobblestones, stone wall, roof tiles and plaster): crisp painted shapes, visible brush strokes, soft worn edges, small chips and cracks. Square image divided into exactly four equal square fields in a 2 x 2 arrangement, edge to edge, no gaps, no borders, no lines between them. Each field is a flat, seamless tileable surface seen exactly straight on, without perspective, evenly lit, no large light or dark patches, no vignette.\n\nTop left: slate roof. Straight horizontal overlapping rows of small blue-grey slate shingles with gently rounded lower edges, 8 shingles across and 8 rows down, every second row shifted by half a shingle, slight color differences between grey, blue-grey and a few violet-grey shingles, thin shadow under every row.\nTop right: old street asphalt of the 1920s. Medium grey, slightly warm, fine rolled grit with tiny stones, a few very thin short cracks, subtle worn patches, very even overall, no big stains.\nBottom left: bark of an old linden tree trunk. Vertical, interlacing grey-brown ridges with deeper dark furrows, a little pale moss in some furrows, the pattern runs from top to bottom.\nBottom right: carved wooden frieze of a half-timbered renaissance house. Keep exactly the layout of the second reference image: the same bands from top to bottom, two identical stacked repeats, and eight identical ornaments evenly spaced in every row. Redraw it as real hand-carved wood: a twisted rope moulding on top, below it a row of eight fan rosettes shaped like half suns with petals, below that a row of small square dentils. Only light cream-grey and mid grey tones, raised carving clearly lighter than the flat grey ground.\n\nNo text, no labels, no people.",
  "images": [
   "https://d2h7xmz5gqybh9.cloudfront.net/output/202612232056-2d485454-254f-440b-a7de-6f2d315c740b.png",
   "https://d2h7xmz5gqybh9.cloudfront.net/media/images/202612240919-08c608c5-c4b5-4f3e-b2b0-0635ab300267.png"
  ],
  "aspect_ratio": "1:1",
  "resolution": "4k",
  "background": "opaque",
  "output_format": "png"
 }
}
```
