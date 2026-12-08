# Poker Visual Assets

## Overview

The assets in this directory were developed to provide a consistent and interactive visual experience for the Texas Hold'em Poker Probability Simulator. The collection includes a complete deck of playing cards, a face-down card, an empty card selection slot, and a poker table background.

The design combines traditional playing card features with a clean, modern appearance. The off-white card faces, distinct suit colors, and textured green poker table were chosen to maintain readability and contrast within the graphical user interface.

## Asset Structure

| Asset | Quantity | Dimensions | Format |
|---|---:|---|---|
| Playing cards | 52 | 200 × 280 px | RGBA PNG |
| Card back | 1 | 200 × 280 px | RGBA PNG |
| Empty card slot | 1 | 200 × 280 px | RGBA PNG |
| Poker table | 1 | 1200 × 800 px | RGB PNG |

The directory contains 55 PNG images and occupies approximately 1.3 MB, including the generation script and supporting files.

The assets are organized as follows:

    assets/
    ├── cards/
    │   ├── 2_hearts.png
    │   ├── ...
    │   ├── 14_spades.png
    │   ├── card_back.png
    │   └── empty_card.png
    ├── table/
    │   └── poker_table.png
    ├── generate_assets.py
    └── README.md

## Card Naming Convention

Each playing card follows the filename convention `{rank}_{suit}.png`, which corresponds directly to the Card class defined in `cards.py`.

Numerical ranks range from 2 to 14, with the following representations for face cards and aces:

| Rank | Card |
|---:|---|
| 11 | Jack (J) |
| 12 | Queen (Q) |
| 13 | King (K) |
| 14 | Ace (A) |

The four suits are represented as `hearts`, `diamonds`, `clubs`, and `spades`.

For example, the ace of spades is stored as `14_spades.png`, while the king of hearts is stored as `13_hearts.png`. This convention allows the GUI to retrieve the corresponding image directly from a Card object:

    filename = f"{card.rank}_{card.suit}.png"

The card back represents an unknown card, while the empty card image indicates an available selection slot. The poker table background is intentionally free of cards, labels, and controls to allow flexibility in the GUI layout.

## Asset Development

All visual assets were generated programmatically using Python and Pillow. Rather than designing each card individually, a reusable generation script was developed to maintain consistent dimensions, spacing, colors, typography, and suit placement across the entire deck.

The card faces use transparent rounded corners, traditional suit arrangements, and custom lettering. The poker table was created using layered geometric shapes and a procedurally generated felt texture.

The generation script makes the assets reproducible and allows future design adjustments without manually modifying individual images.

To generate the assets, install Pillow in your Python environment and run the following command from the project directory:

    python -m pip install Pillow
    python assets/generate_assets.py

The script prevents existing PNG files from being overwritten. Back up the existing artwork before attempting to regenerate the assets.

Pillow is used for asset generation and validation only. The finished images can be loaded directly through Tkinter's PhotoImage class without requiring Pillow at runtime. Image references should be retained while they are displayed in the GUI.

## Testing and Validation

The assets were tested to ensure that they match the backend card representation and can be displayed correctly within Tkinter.

Validation included checking filenames, image dimensions, PNG formats, transparency, and duplicate images. A complete deck contact sheet and a scaled poker table preview were also generated to review visual consistency and readability.

### Test Results

Testing was completed on December 8, 2026.

| Validation | Result |
|---|---|
| Card naming compatibility | 52/52 passed |
| PNG asset validation | 55/55 passed |
| Tkinter image loading | 55/55 passed |
| Card and Deck unit tests | 13/13 passed |
| Hand evaluation unit tests | 21/21 passed |
| Monte Carlo simulation unit tests | 18/18 passed |
| Total project unit tests | 52/52 passed |

All 52 project unit tests passed in 0.298 seconds, with no failures or errors. The addition of the visual assets did not affect the existing backend functionality covered by these tests.

Final integration with the redesigned GUI is tested separately.

To validate the existing assets, run:

    python -B -c "from assets.generate_assets import validate_assets; validate_assets()"

To generate temporary visual previews, run:

    python -B -c "from assets.generate_assets import create_previews; create_previews()"

To execute the project regression tests, run:

    python -B -m unittest discover -s tests -v

## Credits and Attribution

Visual asset development: Arun Tailor

The artwork was created specifically for this project using procedural geometry, custom-drawn lettering, and AI-assisted Python development. No third-party playing card artwork, commercial game textures, external fonts, or stock images were incorporated.

Pillow was used as the image generation and validation tool. Distribution of the generated artwork follows the licensing terms agreed upon by the project authors.
