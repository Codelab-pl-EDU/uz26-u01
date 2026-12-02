# Project – Transit Lab

**Individual Project Brief – Week 6 · u01**

Read the brief before our next meeting and bring your plan. We agree the deadline together.

## The Idea

You measure the light of a star while a planet crosses it. There is no formula for this: the star is a disk of pixels, the planet is a smaller disk that moves across it, and for every moment of the transit the program counts how many star pixels are hidden. The result is a light curve — a table of numbers and a picture — and from the curve you read the two things a telescope actually gives you: how deep the dip is and how long it lasts.

Then you do what a real observation does: add noise, and check that the signal survives it.

This is a simulation, and it is also a measurement. The program does not know the answer in advance; it finds the dip by counting pixels and comparing numbers.

## What It Will Look Like

![Light curve of a transit](example.png)

*The picture below is one possible result: the light curve of one transit, with the dip in the middle and noise visible along the flat parts. Your own curve will have a different depth, a different duration and a different noise.*

## Why This Project Is Yours

You wrote that you are interested in exoplanets, stellar evolution and star classification, that you photograph the sky, and that you play games. A transit is the place where all four meet: it is how exoplanets are found, it is a picture turned into a measurement, and it is a small simulation you can control. The noise part is not decoration — it is the difference between a plot that looks nice and a signal you could defend.

## What You Already Have

- Lists, tuples, indexing and slices — a grid is a list of lists, a light curve is a list of numbers.
- `for` and `while`, conditions, comparison and logical operators.
- `%s`, `%d` and `%.4f` formatting, `len()`.
- Functions with parameters and `return`.
- Files inside `with`, the `csv` module, and PGM images with a header and a grid of values.

## The New Thing

Noise. Find out how to:

1. Which function returns a random number from a normal distribution, and which two parameters describe it.
2. What `random.seed()` guarantees, and what it does not guarantee.
3. Why two runs with the same seed must produce the same file.
4. How the size of the noise affects the smallest dip you can still detect.
5. What happens when the noise is larger than the depth of the transit.
6. Why a simulation without a seed cannot be checked.

**Write it down:** Create `notes.md` under `## The New Thing – random`. Explain in three sentences what a seeded normal distribution gives you, give one example with the numbers you used (mean and standard deviation), and finish with one sentence about the smallest depth your noise still lets you see.

## The Plan

### Milestone 1 – A star made of pixels

Create `grid_lab.py`.

1. Build a 121 by 121 grid, every pixel black.
2. Draw a filled disk of radius `40` in the centre by deciding, for every pixel, whether its distance from the centre is at most the radius.
3. Count the white pixels and print the number.
4. Write `star.pgm` with a `P2` header and open it.

At the end of this step the picture shows a clean white disk and the program prints its area in pixels.

### Milestone 2 – The planet crosses

1. Keep the coordinates of the white star pixels in a list, so that later steps do not scan the whole grid again.
2. Draw a planet disk of radius `4` at a given centre.
3. For 20 positions of the planet along a horizontal line through the star, count how many star pixels are covered by the planet.
4. Print a table: step, planet x, covered pixels, flux, where `flux = (star - covered) / star`.

At the end of this step the table shows `1.0000` outside the disk and a dip in the middle.

### Milestone 3 – The light curve

Create `transit.py`.

1. Move the planet across the whole star in 300 steps.
2. Write `transit.csv` with the header `time,flux`, one row per step.
3. Write `light_curve.pgm`, 600 by 200, with time on the x axis and flux on the y axis, so that the dip is visible in the picture.
4. Print the smallest flux and the step where it happened.

At the end of this step the picture and the CSV tell the same story.

### Milestone 4 – Noise

1. Add noise from a normal distribution to every flux value, with a standard deviation you choose and justify.
2. Set a seed at the start, so that the same run produces the same file.
3. Write the noisy curve to `transit.csv` and to the picture.
4. Run the program twice and compare the files — they must be identical.

At the end of this step the dip is still visible and the file is reproducible.

### Milestone 5 – Measure the signal

1. Compute the depth as `1 - min(flux)`.
2. Compute the duration as the number of steps where the flux is below `1 - depth / 2`, multiplied by the step length.
3. Write `transit.txt` with three lines: `depth`, `duration`, `expected_depth`, where the expected depth is `(r / R) ** 2` for a central transit.
4. Compare the measured depth with the expected one and explain the difference in one sentence.

At the end of this step the measured depth is close to the expected value, and you can say why it is not identical.

### Milestone 6 – Three planets

1. Run the simulation three times: a central transit, a grazing transit with the planet passing near the edge, and a transit of a planet with twice the radius.
2. For every run print the depth and the duration, and draw the curve in its own `light_curve_*.pgm`.
3. Write `report.txt` with a table of the three runs and two sentences about which parameter changed what.
4. Check the grazing case against the central one: the dip must be shallower and shorter.

## Example

```text
star pixels: 5024
step  x    covered  flux
   0  10         0  1.0000
  40  50       112  0.9777
  60  70       198  0.9606
  80  90         0  1.0000

minimum flux: 0.9891 at step 61

transit.txt
depth: 0.0109
duration: 42 steps
expected_depth: 0.0100
```

```text
transit.csv
time,flux
0,1.0003
1,0.9998
...
```

The numbers above come from an example run. Your radii and your seed decide yours.

## Requirements

- One program, `transit.py`, started from the terminal with `python3 transit.py`.
- The star and the planet are drawn by pixel conditions, and the flux is computed by counting covered pixels. Do not use a formula for the overlap area.
- The star pixel coordinates are collected once, not recomputed for every step.
- Every rule lives in a function: the star, the coverage, the flux and the measurement.
- `transit.csv` has the header `time,flux`, at least 300 data rows, and every flux is between `0.8` and `1.2`.
- `transit.txt` has the three lines from Milestone 5, and the reported depth agrees with `1 - min(flux)`.
- `light_curve.pgm` has a correct `P2` header and one row of numbers per line.

## Files

```text
transit_lab/
├── grid_lab.py
├── transit.py
├── transit.csv
├── transit.txt
├── light_curve.pgm
├── light_curve_grazing.pgm
├── light_curve_large.pgm
├── report.txt
└── notes.md
```

Commit the whole directory to your repository and push it.

Run `python3 check.py` in the project directory before you commit. It reads the files your program produced, not your code.

## How It Will Be Checked

- The star area matches the number of pixels inside the radius.
- Flux is `1.0000` outside the disk and below `1.0` inside it.
- `transit.csv` has at least three hundred rows and the same values as the picture.
- The reported depth equals `1 - min(flux)` within `0.005`.
- Two runs with the same seed produce identical files.
- The grazing run has a smaller depth than the central run.
- You can explain why the measured depth differs from `(r / R) ** 2`.

**Hint:** Keep the star pixels in a list once. Then one step of the transit is a loop over that list, not over the whole grid, and three hundred steps stop being slow.

**Additional challenge:** Add limb darkening: make the centre of the star brighter than its edge, so the flux depends on where the planet crosses. Then compare a central and an off-centre transit again and describe the difference.

## Suggested Learning Resources

- [The `random` module – normal distribution and seeds](https://docs.python.org/3/library/random.html)
- [Defining functions – arguments and return values](https://docs.python.org/3/tutorial/controlflow.html#defining-functions)
- [The `csv` module – reading and writing tabular data](https://docs.python.org/3/library/csv.html)
- [Netpbm – description of the PGM format](https://netpbm.sourceforge.net/doc/pgm.html)
- [Methods of detecting exoplanets – transits](https://en.wikipedia.org/wiki/Methods_of_detecting_exoplanets#Transit_method)

**Final goal:** By the end of this project, you should have a simulator that draws a star and a planet as pixels, measures the light curve of a transit, adds reproducible noise, recovers the depth and the duration of the signal, and compares three configurations — using functions, loops, conditions, files and images from the first weeks.
