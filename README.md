# One Image: A Friendly Robot Trying to Bake Bread

A tiny, earnest kitchen robot — dusted head-to-toe in flour — proudly
holds a comically crooked sourdough loaf overhead in a sunny kitchen.

## How it works

`main.py` uses only the Python standard library. It draws the scene
programmatically into an RGB pixel buffer with simple shape fills
(rectangles, rounded rectangles, circles, ellipses, a rotated ellipse
for the tilted loaf, thick lines and arcs), then encodes a 1024x1024
PNG by hand using `zlib` and `struct`. No image assets, no third-party
dependencies, and the output is deterministic: every run produces
byte-identical `entry.png`.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

The image is written to `$MAKEFUN_OUTPUT_DIR/entry.png`
(default `/output/entry.png`).
