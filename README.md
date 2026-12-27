# Sliplight

**One print. Four futures.** Slide a transparent grid across a picture. Move sideways and an eye looks left and right. Change direction and it follows a different path.

![A brightened preview of the four paths through the eye print](demo.gif)

## Try it in 30 seconds

Download and open **index.html** in a modern desktop browser. Everything runs locally, including photo processing. No build, server, tracking or API keys.

1. Drag the eye sideways, then diagonally. Try **Signal garden** for a second design.
2. Select **Raw print** to inspect the interleaved picture. Switch to **Through grid** and scrub the slider slowly to see the transitions.
3. Choose any thumbnail to replace a frame. Try one neutral selfie, then eight more looking in different directions. Each path shares the same starting frame. Edits last until reload.
4. Choose **Print kit** to download separate PNGs or print both layers.

## Make a physical copy

Use portrait orientation, 100% scale and no headers. Print page one on white paper and page two on compatible transparent film. Both rectangles must measure 144 × 96 mm. For a backlit version, try a translucent base. Keep the printed surfaces close together and check alignment at both ends. Each step is just 0.2 mm along each active axis. Start with the top left corners together, move two steps, then slide back. A straightedge helps.

Only 11.1% of the area is open. Expect a dim image and ghosting between steps. The GIF and Reveal mode magnify the visible samples. The physical print is experimental. Printer scaling, opacity, film thickness and moiré can affect it. The digital mask is tested, the physical print is unverified.

## Why four paths fit

A conventional barrier grid hides alternate strips. Sliplight assigns a different picture to each position in a repeating 3 × 3 tile. Coordinates wrap modulo three. Each tile contributes one pixel to each 240 × 160 frame.

| Slide | Origin | Step one | Step two |
| --- | --- | --- | --- |
| Right | (0,0) | (1,0) | (2,0) |
| Down | (0,0) | (0,1) | (0,2) |
| Down-right | (0,0) | (1,1) | (2,2) |
| Up-right | (0,0) | (1,2) | (2,1) |

The eight nonzero positions occur exactly once. A single mask with a hole at every origin can select all nine frames. The app computes partial overlaps by area. It reads those samples from the woven image. Each 720 × 480 layer exports at 6× nearest-neighbor scale.

Related work includes [Scanimation Studio](https://github.com/Labiless/scanimation) and [scanimatizify](https://github.com/MarieMalarme/scanimatizify). Sliplight explores four branches from one shared image. No priority claim is intended.

## Verify the build

With Python 3.11+ installed, run these commands in the project directory.

~~~sh
python -m pip install playwright pillow numpy pymupdf
python -m playwright install chromium
python test.py
~~~

Set CHROMIUM to an existing Chromium executable to use it instead. The test downloads both PNGs, translates the actual alpha mask through all twelve positions, compares every recovered pixel to its source, and checks PDF placement, photo editing, playback and viewport widths.

[Read the 20 project sketches](IDEAS.md) · OB Solutions
