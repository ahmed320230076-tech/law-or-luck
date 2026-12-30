// Plays the story of the page in a headless browser and writes demo.gif.
// Run with: node web/record.mjs   (PYTHON picks a Python that has Pillow)
import { spawnSync } from "node:child_process";
import { mkdtempSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { click, close, errors, go, open, picture, run, until, view } from "./browser.mjs";

const OUT = fileURLToPath(new URL("./demo.gif", import.meta.url));
// Identical frames become one longer frame; all frames share one palette of 48 colours.
const BUILD = `
import sys
from pathlib import Path
from PIL import Image, ImageChops
folder, out = Path(sys.argv[1]), sys.argv[2]
frames, times = [], []
for line in (folder / "times.txt").read_text().split():
    name, time = line.split(":")
    frame = Image.open(folder / name).convert("RGB")
    if frames and ImageChops.difference(frame, frames[-1]).getbbox() is None:
        continue
    frames.append(frame)
    times.append(int(time))
times.append(int(sys.argv[3]))
picks = [frames[0], frames[len(frames) // 3], frames[len(frames) // 2], frames[-1]]
sample = Image.new("RGB", (frames[0].width, frames[0].height * len(picks)))
for row, frame in enumerate(picks):
    sample.paste(frame, (0, row * frame.height))
palette = sample.quantize(48, method=Image.Quantize.MEDIANCUT)
small = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
durations = [max(20, b - a) for a, b in zip(times, times[1:])]
small[0].save(out, save_all=True, append_images=small[1:], duration=durations, loop=0, optimize=True)
print(len(small), "frames,", sum(durations) / 1000, "seconds")
`;

const folder = mkdtempSync(join(tmpdir(), "law-frames-"));
const times = [];
let clip;
let clock = 0;

/* One picture that stays for so many milliseconds. */
async function frame(hold) {
  const name = `${String(times.length).padStart(4, "0")}.png`;
  writeFileSync(join(folder, name), await picture(clip));
  times.push(`${name}:${clock}`);
  clock += hold;
}

const judged = () => until(`document.querySelectorAll("#bars li").length > 0`);
const set = (id, value, event) => run(`{ const c = document.getElementById("${id}"); c.value = "${value}";
  c.dispatchEvent(new Event("${event}")); }`);

async function known(count, hold) {
  await set("known", count, "input");
  await judged();
  await frame(hold);
}

try {
  await open();
  await view(720, { height: 1100 });
  await go("#numbers=titius&known=6");
  await judged();
  // The longest words are shown once before, to see how much room they take: then the chart does not jump.
  await click("#later");
  const room = await run(`document.getElementById("story").offsetHeight`);
  await run(`document.getElementById("story").style.minHeight = "${room}px"`);
  await run(`document.documentElement.scrollTop = 0`);
  const [top, bottom] = await run(`[document.querySelector(".controls").getBoundingClientRect().top,
    document.getElementById("chart").getBoundingClientRect().bottom].map((y) => y + scrollY)`);
  clip = { x: 0, y: Math.floor(top) - 8, width: 720, height: Math.ceil(bottom - top) + 16, scale: 1 };
  for (const count of [3, 4, 5]) await known(count, 900);
  await known(6, 2200);
  await click("#later");
  await run(`document.activeElement.blur()`);
  await frame(3400);
  await set("exhibit", "balmer", "change");
  await judged();
  await known(3, 1600);
  await known(4, 2000);
  await click("#later");
  await run(`document.activeElement.blur()`);
  await frame(3600);
  if (errors.length) throw new Error(errors.join("\n"));
  writeFileSync(join(folder, "times.txt"), times.join("\n"));
  const built = spawnSync(process.env.PYTHON ?? "python", ["-c", BUILD, folder, OUT, String(clock)], { encoding: "utf8" });
  if (built.status !== 0) throw new Error(built.stderr || String(built.error));
  console.log(`${built.stdout.trim()}, ${clip.width} x ${clip.height}, ${statSync(OUT).size} bytes`);
} finally {
  await close();
  rmSync(folder, { recursive: true, force: true });
}
