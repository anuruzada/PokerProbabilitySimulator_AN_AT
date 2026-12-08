"""Functions for evaluating and comparing poker hands."""


from itertools import combinations
from cards import Card


HAND_NAMES = {
    0: "High card",
    1: "One pair",
    2: "Two pair",
    3: "Three of a kind",
    4: "Straight",
    5: "Flush",
    6: "Full house",
    7: "Four of a kind",
    8: "Straight flush"
}


def validate_cards(cards, allowed_sizes):
    """Check the number, type and uniqueness of the cards."""

    if len(cards) not in allowed_sizes:
        raise ValueError("Invalid number of cards.")

    seen_cards = []

    for card in cards:
        if not isinstance(card, Card):
            raise ValueError("Invalid card object.")

        if card in seen_cards:
            raise ValueError("Duplicate cards detected.")

        seen_cards.append(card)


def count_ranks(cards):
    """Count how many times each card rank appears."""

    rank_counts = {}

    for card in cards:
        rank = card.rank

        if rank in rank_counts:
            rank_counts[rank] += 1
        else:
            rank_counts[rank] = 1

    return rank_counts


def find_straight(ranks):
    """Return the highest rank of a straight, or zero."""

    unique_ranks = sorted(set(ranks), reverse=True)

    # Special case where the ace acts as a low card.
    if unique_ranks == [14, 5, 4, 3, 2]:
        return 5

    if len(unique_ranks) == 5:
        if unique_ranks[0] - unique_ranks[-1] == 4:
            return unique_ranks[0]

    return 0


def evaluate_five_cards(cards):
    """Evaluate five cards and return their poker hand score."""

    validate_cards(cards, (5,))

    ranks = []
    suits = []

    for card in cards:
        ranks.append(card.rank)
        suits.append(card.suit)

    ranks.sort(reverse=True)

    rank_counts = count_ranks(cards)

    is_flush = suits.count(suits[0]) == 5
    straight_high = find_straight(ranks)

    pairs = []
    triples = []
    fours = []
    singles = []

    # Group card ranks according to their occurrences.
    for rank in sorted(rank_counts, reverse=True):
        count = rank_counts[rank]

        if count == 4:
            fours.append(rank)
        elif count == 3:
            triples.append(rank)
        elif count == 2:
            pairs.append(rank)
        else:
            singles.append(rank)

    # Straight flush
    if is_flush and straight_high:
        return (8, straight_high)

    # Four of a kind
    if fours:
        return (7, fours[0], singles[0])

    # Full house
    if triples and pairs:
        return (6, triples[0], pairs[0])

    # Flush
    if is_flush:
        return (5,) + tuple(ranks)

    # Straight
    if straight_high:
        return (4, straight_high)

    # Three of a kind
    if triples:
        return (3, triples[0]) + tuple(singles)

    # Two pair
    if len(pairs) == 2:
        return (2, pairs[0], pairs[1], singles[0])

    # One pair
    if len(pairs) == 1:
        return (1, pairs[0]) + tuple(singles)

    # High card
    return (0,) + tuple(ranks)

def evaluate_hand(cards):
    """Find the strongest five-card hand from five to seven cards."""

    validate_cards(cards, (5, 6, 7))

    best_score = None

    for hand in combinations(cards, 5):
        score = evaluate_five_cards(hand)

        if best_score is None or score > best_score:
            best_score = score

    return best_score