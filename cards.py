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



class Deck:
    """Represent a standard deck of 52 playing cards."""

    def __init__(self):
        """Create a deck containing all 52 cards."""

        self.cards = []

        suits = ["hearts", "diamonds", "clubs", "spades"]

        for suit in suits:
            for rank in range(2, 15):
                self.cards.append(Card(rank, suit))

    def shuffle(self):
        """Shuffle the cards in the deck."""

        random.shuffle(self.cards)

    def deal(self, num_cards=1):
        """Remove and return the requested number of cards as a list."""

        if not isinstance(num_cards, int) or num_cards <= 0:
            raise ValueError("Enter a positive integer.")

        if num_cards > len(self.cards):
            raise ValueError("Not enough cards in the deck.")

        dealt_cards = []

        for i in range(num_cards):
            dealt_cards.append(self.cards.pop())

        return dealt_cards

    def remove_card(self, card):
        """Remove a specific card from the deck."""

        if card not in self.cards:
            raise ValueError("Card is not in the deck.")

        self.cards.remove(card)