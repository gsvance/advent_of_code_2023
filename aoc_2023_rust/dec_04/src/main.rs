use std::collections::HashMap;
use std::fs;
use std::str;

const INPUT_FILE_NAME: &'static str = "dec_04/input.txt";

fn read_scratch_card_table(file_name: &'static str) -> String {
    fs::read_to_string(file_name).expect("should be able to read the input file")
}

#[derive(Debug)]
struct ScratchCard {
    id: u32,
    winning_numbers: Vec<u32>,
    numbers_you_have: Vec<u32>,
}

impl str::FromStr for ScratchCard {
    type Err = String;

    fn from_str(s: &str) -> Result<Self, Self::Err> {
        let card_parts: Vec<_> = s.split(&[':', '|'][..]).collect();
        if card_parts.len() != 3 {
            return Err(format!("wrong number of card parts: {:?}", s));
        }
        let [card_id_part, card_winning_numbers_part, card_numbers_you_have_part] = card_parts[..]
        else {
            unreachable!();
        };

        let card_id_bits: Vec<_> = card_id_part.trim().split_whitespace().collect();
        if card_id_bits.len() != 2 {
            return Err(format!("wrong number of card id parts: {:?}", card_id_part));
        }
        let [label, id] = card_id_bits[..] else {
            unreachable!();
        };

        if label != "Card" {
            return Err(format!("found bad card label: {:?}", label));
        }
        let id = match id.parse() {
            Ok(id) => id,
            Err(error) => {
                return Err(format!("failed to parse card id: {}", error));
            }
        };

        let mut card = ScratchCard::new(id);

        for winning_number in card_winning_numbers_part.trim().split_whitespace() {
            match winning_number.parse() {
                Ok(number) => card.add_winning_number(number),
                Err(error) => {
                    return Err(format!("failed to parse winning number: {}", error));
                }
            }
        }

        for number_you_have in card_numbers_you_have_part.trim().split_whitespace() {
            match number_you_have.parse() {
                Ok(number) => card.add_number_you_have(number),
                Err(error) => {
                    return Err(format!("failed to parse number you have: {}", error));
                }
            }
        }

        match card.validate() {
            Ok(_) => Ok(card),
            Err(error) => Err(error),
        }
    }
}

impl ScratchCard {
    fn new(id: u32) -> Self {
        Self {
            id,
            winning_numbers: Vec::new(),
            numbers_you_have: Vec::new(),
        }
    }

    fn add_winning_number(&mut self, number: u32) {
        self.winning_numbers.push(number)
    }

    fn add_number_you_have(&mut self, number: u32) {
        self.numbers_you_have.push(number)
    }

    fn validate(&self) -> Result<(), String> {
        if self.winning_numbers.len() < 1 {
            Err("scratch card failed validation: no winning numbers".to_owned())
        } else if self.numbers_you_have.len() < 1 {
            Err("scratch card failed validation: no numbers you have".to_owned())
        } else {
            Ok(())
        }
    }

    fn number_of_matches(&self) -> u32 {
        let mut tally = 0;
        for number_you_have in self.numbers_you_have.iter() {
            if self.winning_numbers.contains(number_you_have) {
                tally += 1;
            }
        }
        tally
    }

    fn point_value(&self) -> u32 {
        let n = self.number_of_matches();
        match n {
            0 => 0,
            1 => 1,
            _ => 2_u32.pow(n - 1),
        }
    }
}

#[derive(Debug)]
struct ScratchCardTable {
    table: HashMap<u32, ScratchCard>,
}

impl str::FromStr for ScratchCardTable {
    type Err = String;

    fn from_str(s: &str) -> Result<Self, Self::Err> {
        let mut card_table = ScratchCardTable::new();

        for line in s.lines() {
            match line.parse() {
                Ok(card) => {
                    if let Err(error) = card_table.add_card(card) {
                        return Err(error);
                    }
                }
                Err(error) => return Err(error),
            }
        }

        match card_table.validate() {
            Ok(_) => Ok(card_table),
            Err(error) => Err(error),
        }
    }
}

impl ScratchCardTable {
    fn new() -> Self {
        Self {
            table: HashMap::new(),
        }
    }

    fn add_card(&mut self, card: ScratchCard) -> Result<(), String> {
        match self.table.insert(card.id, card) {
            None => Ok(()),
            Some(existing_card) => Err(format!("duplicate card with id {}", existing_card.id)),
        }
    }

    fn validate(&self) -> Result<(), String> {
        if self.table.len() < 1 {
            Err("scratch card table failed validation: no scratch cards".to_owned())
        } else {
            Ok(())
        }
    }

    fn cards(&self) -> impl Iterator<Item = &ScratchCard> {
        self.table.values()
    }
}

// Code for part two

impl ScratchCardTable {
    fn sorted_ids(&self) -> Vec<u32> {
        let mut ids: Vec<u32> = self.table.keys().cloned().collect();
        ids.sort();
        ids
    }

    fn number_of_matches(&self, id: u32) -> Option<u32> {
        self.table.get(&id).map(ScratchCard::number_of_matches)
    }
}

#[derive(Debug)]
struct ScratchCardTableWithCopies {
    table: ScratchCardTable,
    copies: HashMap<u32, u64>,
}

impl ScratchCardTableWithCopies {
    fn new(table: ScratchCardTable) -> Self {
        let mut copies = HashMap::new();
        for card in table.cards() {
            copies.insert(card.id, 1);
        }
        Self { table, copies }
    }

    fn win_more_copies(&mut self, id: u32, n_won: u64) -> Result<(), String> {
        match self.copies.get_mut(&id) {
            Some(n_copies) => {
                *n_copies += n_won;
                Ok(())
            }
            None => Err(format!("scratch card with id {} does not exist", id)),
        }
    }

    fn fully_process(&mut self) {
        let card_ids = self.table.sorted_ids();
        let max_id = card_ids.iter().max().unwrap().clone();
        for card_id in card_ids {
            let n_card_copies = self.copies.get(&card_id).unwrap().clone();
            let n_matches = self.table.number_of_matches(card_id).unwrap();
            for id in card_id + 1..=card_id + n_matches {
                match self.win_more_copies(id, n_card_copies) {
                    Ok(_) => {}
                    Err(_) => {
                        assert_eq!(id, max_id + 1);
                        break;
                    }
                }
            }
        }
    }

    fn number_of_total_cards(&self) -> u64 {
        self.copies.values().sum()
    }
}

fn main() {
    let raw_card_table = read_scratch_card_table(INPUT_FILE_NAME);
    let card_table: ScratchCardTable = raw_card_table.parse().unwrap();

    let point_values: Vec<_> = card_table.cards().map(ScratchCard::point_value).collect();
    println!("{}", point_values.iter().sum::<u32>());

    let mut card_table = ScratchCardTableWithCopies::new(card_table);
    card_table.fully_process();
    println!("{}", card_table.number_of_total_cards());
}
