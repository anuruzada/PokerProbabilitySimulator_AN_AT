"""Unit tests for the poker hand evaluation functions."""

import unittest

from cards import Card
from hand_evaluator import evaluate_five_cards, evaluate_hand


def make_hand(ranks, suits):
    """Create a list of Card objects for testing."""
    suit_names = {
        "s": "spades",
        "h": "hearts",
        "d": "diamonds",
        "c": "clubs"
    }

    cards = []

    for i in range(len(ranks)):
        cards.append(Card(ranks[i], suit_names[suits[i]]))

    return cards


class TestHands(unittest.TestCase):
    """Test poker hand rankings and comparisons."""

    def test_high_card(self):
        """Check high card detection."""
        hand = make_hand([14, 11, 8, 5, 2], "shdcs")

        self.assertEqual(
            evaluate_five_cards(hand), (0, 14, 11, 8, 5, 2)
        )

    def test_one_pair(self):
        """Check one pair detection."""
        hand = make_hand([14, 14, 13, 9, 5], "shdcs")

        self.assertEqual(
            evaluate_five_cards(hand), (1, 14, 13, 9, 5)
        )

    def test_two_pair(self):
        """Check two pair detection."""
        hand = make_hand([13, 13, 7, 7, 4], "shdcs")

        self.assertEqual(
            evaluate_five_cards(hand), (2, 13, 7, 4)
        )

    def test_three_of_a_kind(self):
        """Check three of a kind detection."""
        hand = make_hand([12, 12, 12, 8, 4], "shdcs")

        self.assertEqual(
            evaluate_five_cards(hand), (3, 12, 8, 4)
        )

    def test_straight(self):
        """Check straight detection."""
        hand = make_hand([9, 8, 7, 6, 5], "shdcs")

        self.assertEqual(evaluate_five_cards(hand), (4, 9))

    def test_flush(self):
        """Check flush detection."""
        hand = make_hand([14, 11, 8, 5, 2], "hhhhh")

        self.assertEqual(
            evaluate_five_cards(hand), (5, 14, 11, 8, 5, 2)
        )

    def test_full_house(self):
        """Check full house detection."""
        hand = make_hand([13, 13, 13, 7, 7], "shdcs")

        self.assertEqual(
            evaluate_five_cards(hand), (6, 13, 7)
        )

    def test_four_of_a_kind(self):
        """Check four of a kind detection."""
        hand = make_hand([14, 14, 14, 14, 7], "shdcs")

        self.assertEqual(
            evaluate_five_cards(hand), (7, 14, 7)
        )

    def test_straight_flush(self):
        """Check straight flush detection."""
        hand = make_hand([9, 8, 7, 6, 5], "sssss")

        self.assertEqual(evaluate_five_cards(hand), (8, 9))

    def test_royal_flush(self):
        """Check royal flush detection."""
        hand = make_hand([14, 13, 12, 11, 10], "sssss")

        self.assertEqual(evaluate_five_cards(hand), (8, 14))

    def test_ace_low_straight(self):
        """Check that an ace can act as a low card."""
        hand = make_hand([14, 2, 3, 4, 5], "shdcs")

        self.assertEqual(evaluate_five_cards(hand), (4, 5))

    def test_hand_ranking(self):
        """Check that a full house beats a flush."""
        full_house = make_hand([13, 13, 13, 7, 7], "shdcs")
        flush = make_hand([14, 11, 8, 5, 2], "hhhhh")

        self.assertGreater(
            evaluate_hand(full_house), evaluate_hand(flush)
        )

    def test_pair_comparison(self):
        """Check that a pair of aces beats a pair of kings."""
        hand1 = make_hand([14, 14, 10, 7, 3], "shdcs")
        hand2 = make_hand([13, 13, 10, 7, 3], "shdcs")

        self.assertGreater(
            evaluate_hand(hand1), evaluate_hand(hand2)
        )

    def test_kicker(self):
        """Check tie-breaking using the highest remaining card."""
        hand1 = make_hand([14, 14, 13, 9, 5], "shdcs")
        hand2 = make_hand([14, 14, 12, 9, 5], "shdcs")

        self.assertGreater(
            evaluate_hand(hand1), evaluate_hand(hand2)
        )

    def test_two_pair_kicker(self):
        """Check the kicker when both pairs are equal."""
        hand1 = make_hand([13, 13, 7, 7, 14], "shdcs")
        hand2 = make_hand([13, 13, 7, 7, 12], "shdcs")

        self.assertGreater(
            evaluate_hand(hand1), evaluate_hand(hand2)
        )

    def test_tied_hands(self):
        """Check that suits do not break a tie."""
        hand1 = make_hand([14, 13, 9, 5, 2], "shdcs")
        hand2 = make_hand([14, 13, 9, 5, 2], "hdcsh")

        self.assertEqual(
            evaluate_hand(hand1), evaluate_hand(hand2)
        )

    def test_best_of_six(self):
        """Check the best five-card hand from six cards."""
        hand = make_hand([14, 13, 12, 11, 10, 2], "sssss h".replace(" ", ""))

        self.assertEqual(evaluate_hand(hand), (8, 14))

    def test_best_of_seven(self):
        """Check the best full house when two triples exist."""
        hand = make_hand(
            [14, 14, 14, 13, 13, 13, 2], "shdshdc"
        )

        self.assertEqual(evaluate_hand(hand), (6, 14, 13))

    def test_invalid_card_count(self):
        """Check that fewer than five cards raise an error."""
        hand = make_hand([14, 13, 12, 11], "shdc")

        with self.assertRaises(ValueError):
            evaluate_hand(hand)

    def test_duplicate_cards(self):
        """Check that duplicate cards raise an error."""
        hand = make_hand([14, 14, 13, 9, 5], "ssdch")

        with self.assertRaises(ValueError):
            evaluate_hand(hand)

    def test_invalid_card_object(self):
        """Check that invalid card objects raise an error."""
        hand = make_hand([14, 13, 12, 11], "shdc")
        hand.append("invalid card")

        with self.assertRaises(ValueError):
            evaluate_hand(hand)


if __name__ == "__main__":
    unittest.main()
