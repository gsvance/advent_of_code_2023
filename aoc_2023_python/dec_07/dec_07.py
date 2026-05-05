from enum import IntEnum
import sys


CARD_LABELS = list("23456789TJQKA")


class Card(IntEnum):
    TWO = 0
    THREE = 1
    FOUR = 2
    FIVE = 3
    SIX = 4
    SEVEN = 5
    EIGHT = 6
    NINE = 7
    TEN = 8
    JACK = 9
    QUEEN = 10
    KING = 11
    ACE = 12

    @classmethod
    def from_label(cls, label):
        i = CARD_LABELS.index(label)
        return cls(i)


class HandType(IntEnum):
    HIGH_CARD = 0
    ONE_PAIR = 1
    TWO_PAIR = 2
    THREE_KIND = 3
    FULL_HOUSE = 4
    FOUR_KIND = 5
    FIVE_KIND = 6

    @classmethod
    def from_hand(cls, hand):
        counts = {}
        for card in hand:
            try:
                counts[card] += 1
            except KeyError:
                counts[card] = 1
        values = sorted(counts.values(), reverse=True)
        if values == [5]:
            return cls.FIVE_KIND
        if values == [4, 1]:
            return cls.FOUR_KIND
        if values == [3, 2]:
            return cls.FULL_HOUSE
        if values == [3, 1, 1]:
            return cls.THREE_KIND
        if values == [2, 2, 1]:
            return cls.TWO_PAIR
        if values == [2, 1, 1, 1]:
            return cls.ONE_PAIR
        if values == [1, 1, 1, 1, 1]:
            return cls.HIGH_CARD
        assert False, repr((hand, values))


def parse_hand(hand):
    cards = [Card.from_label(c) for c in hand]
    hand_type = HandType.from_hand(cards)
    return tuple([hand_type] + cards)


JOKER_CARD_LABELS = list("J23456789TQKA")


class JokerCard(IntEnum):
    JOKER = 0
    TWO = 1
    THREE = 2
    FOUR = 3
    FIVE = 4
    SIX = 5
    SEVEN = 6
    EIGHT = 7
    NINE = 8
    TEN = 9
    QUEEN = 10
    KING = 11
    ACE = 12

    @classmethod
    def from_label(cls, label):
        i = JOKER_CARD_LABELS.index(label)
        return cls(i)


class JokerHandType(IntEnum):
    HIGH_CARD = 0
    ONE_PAIR = 1
    TWO_PAIR = 2
    THREE_KIND = 3
    FULL_HOUSE = 4
    FOUR_KIND = 5
    FIVE_KIND = 6

    @classmethod
    def from_hand(cls, hand):
        counts = {}
        for card in hand:
            try:
                counts[card] += 1
            except KeyError:
                counts[card] = 1
        if JokerCard.JOKER in counts:
            if len(counts) == 1:
                counts = {JokerCard.ACE: 5}
            else:
                seq = (
                    (card, value) for card, value in counts.items()
                    if card != JokerCard.JOKER
                )
                best = max(seq, key=lambda x: x[1])[0]
                counts[best] += counts[JokerCard.JOKER]
                del counts[JokerCard.JOKER]
        values = sorted(counts.values(), reverse=True)
        if values == [5]:
            return cls.FIVE_KIND
        if values == [4, 1]:
            return cls.FOUR_KIND
        if values == [3, 2]:
            return cls.FULL_HOUSE
        if values == [3, 1, 1]:
            return cls.THREE_KIND
        if values == [2, 2, 1]:
            return cls.TWO_PAIR
        if values == [2, 1, 1, 1]:
            return cls.ONE_PAIR
        if values == [1, 1, 1, 1, 1]:
            return cls.HIGH_CARD
        assert False, repr((hand, values))


def parse_joker_hand(hand):
    cards = [JokerCard.from_label(c) for c in hand]
    hand_type = JokerHandType.from_hand(cards)
    return tuple([hand_type] + cards)


def main(file_name):
    hands, bids = [], []
    with open(file_name, "r", encoding="ascii") as f:
        for line in f:
            hand, bid = line.strip().split()
            hands.append(hand)
            bids.append(int(bid))
    combined = [(parse_hand(hand), bid) for hand, bid in zip(hands, bids)]
    combined.sort(key=lambda x: x[0])
    total_winnings = 0
    for i, (_, bid) in enumerate(combined):
        rank = i + 1
        total_winnings += rank * bid
    print("part 1:", total_winnings)

    joker_combined = [
        (parse_joker_hand(hand), bid) for hand, bid in zip(hands, bids)
    ]
    joker_combined.sort(key=lambda x: x[0])
    new_total_winnings = 0
    for i, (_, bid) in enumerate(joker_combined):
        rank = i + 1
        new_total_winnings += rank * bid
    print("part 2:", new_total_winnings)


if __name__ == "__main__":
    main(sys.argv[1])
