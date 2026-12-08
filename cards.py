"""Classes for representing playing cards and a standard deck."""

import random


class Card:
    """Represent an individual playing card."""

    def __init__(self, rank, suit):
        """Initialize a card with a rank and suit."""

        if not isinstance(rank, int) or rank not in range(2, 15):
            raise ValueError("Invalid card rank.")

        if suit not in ["hearts", "diamonds", "clubs", "spades"]:
            raise ValueError("Invalid card suit.")

        self.rank = rank
        self.suit = suit

    def __str__(self):
        """Return the card as a readable string."""

        names = {
            11: "Jack",
            12: "Queen",
            13: "King",
            14: "Ace"
        }

        rank_name = names.get(self.rank, str(self.rank))

        return f"{rank_name} of {self.suit}"

    def __eq__(self, other):
        """Check whether two cards have the same rank and suit."""

        if not isinstance(other, Card):
            return NotImplemented

        return self.rank == other.rank and self.suit == other.suit

