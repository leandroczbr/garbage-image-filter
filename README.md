# Image Filter GUI

This small Python project provides a graphical tool for analyzing and
sorting images based on simple color statistics. It was originally
developed as a classifier to separate "rich" vs "garbage" images using
a mix of color dominance, color variety (CQ), and brightness thresholds.

<img width="982" height="622" alt="image" src="https://github.com/user-attachments/assets/f3537523-0f58-441e-85a3-eed78b19b161" />
(Image filtering by brightness factors. Through research, I found out that photos' average colors are grouped in the middle of the color spectrum)

### The GUI lets you:

- Import two sets of images (e.g. representative "rich" and
  "garbage" folders).
- Compute summary statistics per image:
  - **VODC**: variance of dominant color counts (how much a single color
    dominates an image).
  - **CQ**: number of distinct colors returned by `PIL.Image.getcolors`.
  - **Brightness**: average pixel brightness.
- Plot frequency histograms for the chosen metrics and interactively adjust
  threshold lines.
- Automatically suggest classification rules by comparing the two sets.
- Apply the filters to a new batch of images, moving files to rich,
  garbage, or analysis directories.

## Project Structure

```
garbage-image-filter/
├── main.py        # program entrypoint and image-processing logic
├── gui.py         # DearPyGui UI definitions and callbacks
```

## Requirements

- Python 3.8+
- [Pillow](https://python-pillow.org/) (PIL image processing)
- [DearPyGui](https://github.com/hoffstadt/DearPyGui)

Install dependencies with pip:

```bash
pip install pillow dearpygui
```

> On Windows you may need to install the Visual C++ redistributable if
> not already present; DearPyGui bundles its own libraries.

## Usage

1. Clone the repository or copy the workspace to your machine.
2. Install the dependencies as shown above.
3. From the project root, run:

```bash
python main.py
```

4. The GUI window will open. Use the **Testing** tab to load a set of
   "rich" and "garbage" example images and adjust threshold lines.
5. The plots will show frequency distributions; text summaries appear
   below the plots.
6. Switch to the **Filtering** tab to point at a folder of images to
   classify. Set the action for each 3D category (rich/garbage/analysis) and
   optionally choose a destination folder for rich images.
7. Click **Run filter** to process images; files are moved according to
   rules.

## Notes

- The thresholds are stored in the GUI and used by both test and filter
  routines.
- The classification matrix has 8 cells (binary buckets for each of the
  three metrics), making the grid easy to review manually.

## License
