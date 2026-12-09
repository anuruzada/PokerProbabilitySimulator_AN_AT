"""Unit tests for the Card and Deck classes."""

import unittest
from cards import Card, Deck


class TestCard(unittest.TestCase):
    """Test the functionality of individual cards."""

    def test_card_creation(self):
        """Check that rank and suit are stored correctly."""
        card = Card(14, "spades")

        self.assertEqual(card.rank, 14)
        self.assertEqual(card.suit, "spades")

    def test_card_string(self):
        """Check that a card is displayed correctly."""
        card = Card(14, "spades")

        self.assertEqual(str(card), "Ace of spades")

    def test_card_equality(self):
        """Check whether cards are compared correctly."""
        card1 = Card(14, "spades")
        card2 = Card(14, "spades")
        card3 = Card(14, "hearts")

        self.assertEqual(card1, card2)
        self.assertNotEqual(card1, card3)

    def test_invalid_rank(self):
        """Check that invalid ranks raise an error."""
        with self.assertRaises(ValueError):
            Card(15, "spades")

    def test_invalid_suit(self):
        """Check that invalid suits raise an error."""
        with self.assertRaises(ValueError):
            Card(14, "red")


class TestDeck(unittest.TestCase):
    """Test the functionality of a standard deck."""

    def test_deck_creation(self):
        """Check that the deck contains 52 cards."""
        deck = Deck()

        self.assertEqual(len(deck.cards), 52)

    def test_unique_cards(self):
        """Check that the deck contains no duplicate cards."""
        deck = Deck()
        unique_cards = []

        for card in deck.cards:
            if card not in unique_cards:
                unique_cards.append(card)

        self.assertEqual(len(unique_cards), 52)

    def test_shuffle(self):
        """Check that shuffling preserves all cards."""
        deck = Deck()
        original_cards = deck.cards.copy()

        deck.shuffle()

        self.assertEqual(len(deck.cards), 52)

        for card in original_cards:
            self.assertIn(card, deck.cards)

    def test_deal(self):
        """Check that dealing removes cards from the deck."""
        deck = Deck()
        dealt_cards = deck.deal(5)

        self.assertEqual(len(dealt_cards), 5)
        self.assertEqual(len(deck.cards), 47)

        for card in dealt_cards:
            self.assertNotIn(card, deck.cards)

    def test_remove_card(self):
        """Check that a specific card can be removed."""
        deck = Deck()
        card = Card(14, "spades")

        deck.remove_card(card)

        self.assertEqual(len(deck.cards), 51)
        self.assertNotIn(card, deck.cards)

    def test_remove_missing_card(self):
        """Check that removing a missing card raises an error."""
        deck = Deck()
        card = Card(14, "spades")

        deck.remove_card(card)

        with self.assertRaises(ValueError):
            deck.remove_card(card)

    def test_deal_too_many_cards(self):
        """Check that too many cards cannot be dealt."""
        deck = Deck()

        with self.assertRaises(ValueError):
            deck.deal(53)

    def test_deal_zero_cards(self):
        """Check that dealing zero cards raises an error."""
        deck = Deck()

        with self.assertRaises(ValueError):
            deck.deal(0)


if __name__ == "__main__":
    unittest.main()
