import sys


def parse_card(line):
    card = {}
    id_part, nums_part = line.split(': ')
    card['id'] = int(id_part.split()[1])
    winners_part, havers_part = nums_part.split(' | ')
    card['winners'] = {int(w) for w in winners_part.split()}
    card['havers'] = [int(h) for h in havers_part.split()]
    return card


def n_matches(card):
    return sum(int(haver in card['winners']) for haver in card['havers'])


def point_value(card):
    n = n_matches(card)
    if n > 0:
        return 2 ** (n - 1)
    return 0


def main(file_name):
    with open(file_name, 'r', encoding='ascii') as f:
        cards = [parse_card(line) for line in f]
    points = sum(point_value(card) for card in cards)
    print('part 1:', points)

    cards.sort(key=lambda card: card['id'])
    for card in cards:
        card['copies'] = 1
    for i, card in enumerate(cards):
        n = n_matches(card)
        for j in range(n):
            cards[i + 1 + j]['copies'] += card['copies']
    total_cards = sum(card['copies'] for card in cards)
    print('part 2:', total_cards)


if __name__ == "__main__":
    main(sys.argv[1])
