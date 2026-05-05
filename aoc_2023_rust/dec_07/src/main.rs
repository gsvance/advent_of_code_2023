use std::cmp;
use std::fs;

const INPUT_FILE_NAME: &'static str = "dec_07/input.txt";

fn read_hands_and_bids(file_name: &'static str) -> String {
    fs::read_to_string(file_name).expect("should be able to read the input file")
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum Card {
    Two = 2,
    Three = 3,
    Four = 4,
    Five = 5,
    Six = 6,
    Seven = 7,
    Eight = 8,
    Nine = 9,
    Ten = 10,
    Jack = 11,
    Queen = 12,
    King = 13,
    Ace = 14,
}

const HAND_SIZE: usize = 5;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct Hand {
    cards: [Card; HAND_SIZE],
}

fn parse_hands_and_bids(raw_input: &str) -> Vec<(Hand, u64)> {
    let mut hands_and_bids = Vec::new();
    for line in raw_input.lines() {
        let (raw_hand, raw_bid) = line.split_once(" ").unwrap();
        assert_eq!(raw_hand.chars().count(), HAND_SIZE);
        let hand = Hand {
            cards: raw_hand
                .chars()
                .map(|letter| match letter {
                    '2' => Card::Two,
                    '3' => Card::Three,
                    '4' => Card::Four,
                    '5' => Card::Five,
                    '6' => Card::Six,
                    '7' => Card::Seven,
                    '8' => Card::Eight,
                    '9' => Card::Nine,
                    'T' => Card::Ten,
                    'J' => Card::Jack,
                    'Q' => Card::Queen,
                    'K' => Card::King,
                    'A' => Card::Ace,
                    x => panic!("invalid card character: {:?}", x),
                })
                .collect::<Vec<Card>>()
                .try_into()
                .unwrap(),
        };
        let bid = raw_bid.parse().unwrap();
        hands_and_bids.push((hand, bid));
    }
    assert!(hands_and_bids.len() > 0);
    hands_and_bids
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum HandType {
    HighCard = 0,
    OnePair = 1,
    TwoPair = 2,
    ThreeOfAKind = 3,
    FullHouse = 4,
    FourOfAKind = 5,
    FiveOfAKind = 6,
}

impl HandType {
    fn new(hand: Hand) -> HandType {
        let mut num_equal: u8 = 0;
        for i in 0..(HAND_SIZE - 1) {
            for j in (i + 1)..HAND_SIZE {
                if hand.cards[i] == hand.cards[j] {
                    num_equal += 1;
                }
            }
        }
        match num_equal {
            0 => HandType::HighCard,
            1 => HandType::OnePair,
            2 => HandType::TwoPair,
            3 => HandType::ThreeOfAKind,
            4 => HandType::FullHouse,
            6 => HandType::FourOfAKind,
            10 => HandType::FiveOfAKind,
            _ => panic!("hand with {} equalities: {:?}", num_equal, hand),
        }
    }
}

impl Ord for Hand {
    fn cmp(&self, other: &Self) -> cmp::Ordering {
        let self_type = HandType::new(*self);
        let other_type = HandType::new(*other);
        if let cmp::Ordering::Equal = self_type.cmp(&other_type) {
            self.cards.cmp(&other.cards)
        } else {
            self_type.cmp(&other_type)
        }
    }
}

impl PartialOrd for Hand {
    fn partial_cmp(&self, other: &Self) -> Option<cmp::Ordering> {
        Some(self.cmp(other))
    }
}

// Code for part two

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
enum CardWithJoker {
    Joker = 0,
    Two = 2,
    Three = 3,
    Four = 4,
    Five = 5,
    Six = 6,
    Seven = 7,
    Eight = 8,
    Nine = 9,
    Ten = 10,
    Queen = 12,
    King = 13,
    Ace = 14,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct HandWithJoker {
    cards: [CardWithJoker; HAND_SIZE],
}

impl HandWithJoker {
    fn new(hand: Hand) -> Self {
        Self {
            cards: hand
                .cards
                .into_iter()
                .map(|card| match card {
                    Card::Two => CardWithJoker::Two,
                    Card::Three => CardWithJoker::Three,
                    Card::Four => CardWithJoker::Four,
                    Card::Five => CardWithJoker::Five,
                    Card::Six => CardWithJoker::Six,
                    Card::Seven => CardWithJoker::Seven,
                    Card::Eight => CardWithJoker::Eight,
                    Card::Nine => CardWithJoker::Nine,
                    Card::Ten => CardWithJoker::Ten,
                    Card::Jack => CardWithJoker::Joker,
                    Card::Queen => CardWithJoker::Queen,
                    Card::King => CardWithJoker::King,
                    Card::Ace => CardWithJoker::Ace,
                })
                .collect::<Vec<CardWithJoker>>()
                .try_into()
                .unwrap(),
        }
    }
}

fn cartesian_product<T: Copy>(vecs: &[Vec<T>]) -> Vec<Vec<T>> {
    if vecs.len() == 0 {
        return vec![vec![]];
    }
    let lesser = cartesian_product(&vecs[1..]);
    let mut product = vec![];
    for x in vecs[0].iter() {
        for less in lesser.iter() {
            let mut p = vec![*x];
            p.extend(less);
            product.push(p);
        }
    }
    product
}

impl HandWithJoker {
    fn expand_jokers(&self) -> Vec<Self> {
        let mut joker_indices = vec![];
        let mut non_joker_cards = vec![];
        for (index, card) in self.cards.iter().enumerate() {
            match *card {
                CardWithJoker::Joker => joker_indices.push(index),
                non_joker if !non_joker_cards.contains(&non_joker) => {
                    non_joker_cards.push(non_joker)
                }
                _ => {}
            }
        }
        if joker_indices.len() == 0 {
            return vec![*self];
        }
        if non_joker_cards.len() == 0 {
            return vec![Self {
                cards: [CardWithJoker::Two; HAND_SIZE],
            }];
        }

        let options: Vec<_> = joker_indices
            .iter()
            .map(|_index| non_joker_cards.clone())
            .collect();
        let product = cartesian_product(&options);

        let mut expanded = vec![];
        for item in product.into_iter() {
            let mut copy = *self;
            for (index, card) in joker_indices.iter().zip(item.iter()) {
                copy.cards[*index] = *card;
            }
            expanded.push(copy);
        }
        expanded
    }
}

impl HandType {
    fn new_with_joker(hand: HandWithJoker) -> HandType {
        let max_num_equal = hand
            .expand_jokers()
            .into_iter()
            .map(|hand| {
                let mut num_equal: u8 = 0;
                for i in 0..(HAND_SIZE - 1) {
                    assert_ne!(hand.cards[i], CardWithJoker::Joker);
                    for j in (i + 1)..HAND_SIZE {
                        assert_ne!(hand.cards[j], CardWithJoker::Joker);
                        if hand.cards[i] == hand.cards[j] {
                            num_equal += 1;
                        }
                    }
                }
                num_equal
            })
            .max()
            .unwrap();
        match max_num_equal {
            0 => HandType::HighCard,
            1 => HandType::OnePair,
            2 => HandType::TwoPair,
            3 => HandType::ThreeOfAKind,
            4 => HandType::FullHouse,
            6 => HandType::FourOfAKind,
            10 => HandType::FiveOfAKind,
            _ => panic!("hand with max {} equalities: {:?}", max_num_equal, hand),
        }
    }
}

impl Ord for HandWithJoker {
    fn cmp(&self, other: &Self) -> cmp::Ordering {
        let self_type = HandType::new_with_joker(*self);
        let other_type = HandType::new_with_joker(*other);
        if let cmp::Ordering::Equal = self_type.cmp(&other_type) {
            self.cards.cmp(&other.cards)
        } else {
            self_type.cmp(&other_type)
        }
    }
}

impl PartialOrd for HandWithJoker {
    fn partial_cmp(&self, other: &Self) -> Option<cmp::Ordering> {
        Some(self.cmp(other))
    }
}

fn main() {
    let raw_hands_and_bids = read_hands_and_bids(INPUT_FILE_NAME);
    let mut hands_and_bids = parse_hands_and_bids(&raw_hands_and_bids);

    hands_and_bids.sort_by_key(|(hand, _bid)| *hand);
    let total_winnings: u64 = hands_and_bids
        .iter()
        .map(|(_hand, bid)| bid)
        .zip(1..=hands_and_bids.len())
        .map(|(bid, rank)| bid * rank as u64)
        .sum();
    println!("{}", total_winnings);

    let mut hands_and_bids: Vec<_> = hands_and_bids
        .into_iter()
        .map(|(hand, bid)| (HandWithJoker::new(hand), bid))
        .collect();
    hands_and_bids.sort_by_key(|(hand, _bid)| *hand);
    let total_winnings: u64 = hands_and_bids
        .iter()
        .map(|(_hand, bid)| bid)
        .zip(1..=hands_and_bids.len())
        .map(|(bid, rank)| bid * rank as u64)
        .sum();
    println!("{}", total_winnings);
}
