# Members Image Generator

> Part of [ViktorKav's open AI base](https://github.com/viktorkav/ia) (in Portuguese): prompts, skills and whole projects to use as a starting point.

This project generates a clean 4K member credits image from CSV exports. It merges platform and external supporter lists, calculates loyalty badge tiers from membership age, and renders a ready-to-use `members_final.jpg`.

## What it does

- Reads member data from local CSV files.
- Preserves emoji and complex Unicode names.
- Assigns badge levels automatically from membership duration.
- Adjusts columns and font sizes to fit different member counts.

## Expected local files

- `membros_old.csv` for the main platform export.
- `external_members.csv` for optional extra supporters.
- `book1.png` to `book12.png` for optional badge artwork.

These files are intentionally not included in the repository.

## Run

1. Create and activate a virtual environment.
2. Install dependencies with `pip install pandas python-dateutil pillow`.
3. Place your CSV files and optional badge images in the project root.
4. Run `python3 generate_image.py` or double-click `GenerateMembersImage.command` on macOS.
