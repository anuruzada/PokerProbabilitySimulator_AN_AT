"""Display the poker table and handle card selection."""

import tkinter as tk
from tkinter import ttk
from pathlib import Path

from PIL import Image, ImageTk, ImageOps


ASSETS = Path(__file__).resolve().parent / "assets"

SYMBOLS = {
    "spades": "♠",
    "hearts": "♥",
    "clubs": "♣",
    "diamonds": "♦"
}


class PokerTable:
    """Create an interactive poker table."""

    def __init__(self, parent, ranks, suits):
        """Initialize the table and card slots."""
        self.ranks = ranks
        self.suits = suits
        self.images = []
        self.slots = []

        self.canvas = tk.Canvas(
            parent,
            width=570,
            height=380,
            bg="#181d1a",
            highlightthickness=0
        )

        self.canvas.pack(pady=10)

        # Create seven card slots.
        for i in range(7):
            rank = tk.StringVar()
            suit = tk.StringVar()

            self.slots.append((rank, suit))

            rank.trace_add("write", self.draw_table)
            suit.trace_add("write", self.draw_table)

        self.player_cards = self.slots[:2]
        self.community_cards = self.slots[2:]

        self.canvas.bind("<Configure>", self.draw_table)

    def load_image(self, path, width, height, cover=False):
        """Load and resize an image if it exists."""
        if not path.exists():
            return None

        with Image.open(path) as source:
            image = source.convert("RGBA")

        if cover:
            image = ImageOps.fit(image, (width, height))
        else:
            image = ImageOps.contain(image, (width, height))

        return ImageTk.PhotoImage(image)

    def card_image_path(self, rank, suit):
        """Find the image file for a selected card."""
        if not rank or not suit:
            return ASSETS / "cards" / "empty_card.png"

        rank_number = self.ranks.index(rank) + 2
        filename = f"{rank_number}_{suit}.png"

        return ASSETS / "cards" / filename

    def draw_table(self, *args):
        """Draw the poker table and position the cards."""
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        if width < 100 or height < 100:
            return

        self.canvas.delete("all")
        self.images = []

        center = width / 2

        table_image = self.load_image(
            ASSETS / "table" / "poker_table.png",
            width,
            height
        )

        if table_image is not None:
            self.images.append(table_image)

            self.canvas.create_image(
                center,
                height / 2,
                image=table_image
            )

        else:
            self.canvas.create_oval(
                8, 8,
                width - 8, height - 8,
                fill="#176044",
                outline="#8b6946",
                width=5
            )

        self.canvas.create_text(
            center, height * 0.15,
            text="COMMUNITY CARDS",
            fill="white",
            font=("Arial", 12, "bold")
        )

        labels = ["Flop 1", "Flop 2", "Flop 3", "Turn", "River"]

        for i in range(5):
            x = center + (i - 2) * 74

            self.draw_card(
                i + 2, x, height * 0.32,
                58, 81, labels[i]
            )

        self.canvas.create_text(
            center, height * 0.56,
            text="YOUR HAND",
            fill="white",
            font=("Arial", 12, "bold")
        )

        self.draw_card(
            0, center - 42, height * 0.73, 65, 91, ""
        )

        self.draw_card(
            1, center + 42, height * 0.73, 65, 91, ""
        )


    def draw_card(self, index, x, y, width, height, label):
        """Draw an individual clickable card."""
        rank_var, suit_var = self.slots[index]

        rank = rank_var.get()
        suit = suit_var.get()

        tag = f"card_{index}"

        path = self.card_image_path(rank, suit)
        photo = self.load_image(path, width, height)

        if photo is not None:
            self.images.append(photo)

            self.canvas.create_image(
                x, y, image=photo, tags=tag
            )

        else:
            selected = bool(rank and suit)
            background = "#fffdf5" if selected else "#287653"

            self.canvas.create_rectangle(
                x - width / 2,
                y - height / 2,
                x + width / 2,
                y + height / 2,
                fill=background,
                outline="#b6c8bd",
                width=2,
                tags=tag
            )

            if selected:
                color = "red" if suit in (
                    "hearts", "diamonds"
                ) else "black"

                self.canvas.create_text(
                    x, y,
                    text=f"{rank}\n{SYMBOLS[suit]}",
                    fill=color,
                    font=("Arial", 23, "bold"),
                    tags=tag
                )

            else:
                self.canvas.create_text(
                    x, y,
                    text="+",
                    fill="white",
                    font=("Arial", 28),
                    tags=tag
                )

        if label:
            self.canvas.create_text(
                x, y + height / 2 + 12,
                text=label,
                fill="white",
                font=("Arial", 10)
            )

        self.canvas.tag_bind(
            tag,
            "<Button-1>",
            lambda event: self.choose_card(index)
        )

    def choose_card(self, index):
        """Open a window displaying all available card images."""
        window = tk.Toplevel(self.canvas)
        window.withdraw()
        window.title("Select a Card")
        window.resizable(False, False)
        window.transient(self.canvas.winfo_toplevel())

        window.images = []

        ttk.Label(
            window,
            text="Choose a playing card",
            font=("Arial", 16, "bold")
        ).grid(row=0, column=0, columnspan=13, pady=15)

        used_cards = []

        for i, (rank, suit) in enumerate(self.slots):
            if i != index:
                used_cards.append((rank.get(), suit.get()))

        for row, suit in enumerate(self.suits):
            for column, rank in enumerate(self.ranks):

                path = self.card_image_path(rank, suit)
                photo = self.load_image(path, 44, 62)

                button = ttk.Button(
                    window,
                    text=f"{rank}{SYMBOLS[suit]}",
                    command=lambda r=rank, s=suit:
                    self.select_card(index, r, s, window)
                )

                if photo is not None:
                    window.images.append(photo)
                    button.configure(image=photo, text="")

                button.grid(
                    row=row + 1,
                    column=column,
                    padx=2,
                    pady=4
                )

                if (rank, suit) in used_cards:
                    button.config(state="disabled")

        ttk.Button(
            window,
            text="Clear Card",
            command=lambda:
            self.select_card(index, "", "", window)
        ).grid(
            row=5,
            column=0,
            columnspan=13,
            pady=15
        )

        # Center the card selection window on the screen.
        window.update_idletasks()

        width = window.winfo_reqwidth()
        height = window.winfo_reqheight()

        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()

        x = max(0, (screen_width - width) // 2)
        y = max(0, (screen_height - height) // 2)

        window.geometry(f"+{x}+{y}")
        window.deiconify()
        window.grab_set()

    def select_card(self, index, rank, suit, window):
        """Store the selected card and close the window."""
        rank_var, suit_var = self.slots[index]

        rank_var.set(rank)
        suit_var.set(suit)

        window.destroy()
