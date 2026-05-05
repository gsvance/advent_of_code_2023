use std::collections::HashMap;
use std::fs;
use std::str;

const INPUT_FILE_NAME: &'static str = "dec_02/input.txt";

fn read_record_of_games(file_name: &'static str) -> String {
    fs::read_to_string(file_name).expect("should be able to read the input file")
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
enum CubeColor {
    Red,
    Green,
    Blue,
}

impl str::FromStr for CubeColor {
    type Err = String;

    fn from_str(s: &str) -> Result<Self, Self::Err> {
        match s {
            "red" => Ok(Self::Red),
            "green" => Ok(Self::Green),
            "blue" => Ok(Self::Blue),
            _ => Err(format!("invalid color string: {:?}", s)),
        }
    }
}

#[derive(Debug)]
struct CubeSet {
    cubes: HashMap<CubeColor, u32>,
}

impl CubeSet {
    fn new() -> Self {
        Self {
            cubes: HashMap::new(),
        }
    }

    fn with(red: u32, green: u32, blue: u32) -> Self {
        let mut cube_set = Self::new();

        cube_set
            .insert(CubeColor::Red, red)
            .expect("set should not yet contain a red value");
        cube_set
            .insert(CubeColor::Green, green)
            .expect("set should not yet contain a green value");
        cube_set
            .insert(CubeColor::Blue, blue)
            .expect("set should not yet contain a blue value");

        cube_set
    }

    fn insert(&mut self, color: CubeColor, number: u32) -> Result<(), String> {
        match self.cubes.get(&color) {
            None => {
                self.cubes.insert(color, number);
                Ok(())
            }
            Some(_) => Err(format!("repeated color in cube set: {:?}", color)),
        }
    }

    fn get(&self, color: CubeColor) -> u32 {
        let r = self.cubes.get(&color).unwrap_or(&0);
        *r
    }

    fn is_subset_of(&self, other: &CubeSet) -> bool {
        for color in [CubeColor::Red, CubeColor::Green, CubeColor::Blue] {
            if other.get(color) < self.get(color) {
                return false;
            }
        }
        return true;
    }
}

impl str::FromStr for CubeSet {
    type Err = String;

    fn from_str(s: &str) -> Result<Self, Self::Err> {
        let mut cube_set = Self::new();

        for cube_count in s.split(", ") {
            let mut count_parts = cube_count.split(' ');

            let number = match count_parts.next() {
                Some(number) => number,
                None => {
                    return Err(format!("cube count number missing: {:?}", cube_count));
                }
            };
            let number = match number.parse() {
                Ok(number) => number,
                Err(_) => {
                    return Err(format!("failed parsing cube count number: {:?}", number));
                }
            };
            if number == 0 {
                return Err(format!("cube count with zero cubes: {:?}", cube_count));
            }

            let color = match count_parts.next() {
                Some(color) => color,
                None => {
                    return Err(format!("cube count color missing: {:?}", cube_count));
                }
            };
            let color = match color.parse() {
                Ok(color) => color,
                Err(_) => {
                    return Err(format!("failed parsing cube count color: {:?}", color));
                }
            };

            if let Some(_) = count_parts.next() {
                return Err(format!("too many cube count parts: {:?}", cube_count));
            }

            cube_set.insert(color, number)?;
        }

        Ok(cube_set)
    }
}

#[derive(Debug)]
struct Game {
    id: u32,
    handfuls: Vec<CubeSet>,
}

impl Game {
    fn new(id: u32, handfuls: Vec<CubeSet>) -> Result<Self, String> {
        if handfuls.len() < 1 {
            Err("cannot have a game with zero handfuls".to_owned())
        } else {
            Ok(Self { id, handfuls })
        }
    }

    fn is_possible_with(&self, bag: &CubeSet) -> bool {
        for handful in self.handfuls.iter() {
            if !handful.is_subset_of(bag) {
                return false;
            }
        }
        return true;
    }
}

impl str::FromStr for Game {
    type Err = String;

    fn from_str(s: &str) -> Result<Self, Self::Err> {
        let mut game_parts = s.split(": ");

        let id_part = match game_parts.next() {
            Some(id_part) => id_part,
            None => {
                return Err(format!("game id part missing: {:?}", s));
            }
        };
        let mut id_part_parts = id_part.split(' ');
        match id_part_parts.next() {
            Some("Game") => {}
            _ => {
                return Err(format!("game label 'Game' missing: {:?}", id_part));
            }
        }
        let id = match id_part_parts.next() {
            Some(id) => id,
            None => {
                return Err(format!("game id number missing: {:?}", id_part));
            }
        };
        let id = match id.parse() {
            Ok(id) => id,
            Err(_) => {
                return Err(format!("failed parsing game id number: {:?}", id));
            }
        };

        let mut handfuls = Vec::new();
        match game_parts.next() {
            Some(handfuls_part) => {
                for handful_part in handfuls_part.split("; ") {
                    let handful = handful_part.parse()?;
                    handfuls.push(handful);
                }
            }
            None => {
                return Err(format!("game handfuls part missing: {:?}", s));
            }
        }

        if let Some(_) = game_parts.next() {
            return Err(format!("too many game parts: {:?}", s));
        }

        Self::new(id, handfuls)
    }
}

// Code for part two

impl CubeSet {
    fn update(&mut self, color: CubeColor, number: u32) {
        if number == 0 {
            self.cubes.remove(&color);
        } else {
            self.cubes.insert(color, number);
        }
    }

    fn merge_in(&mut self, other: &CubeSet) {
        for color in [CubeColor::Red, CubeColor::Green, CubeColor::Blue] {
            let other_number = other.get(color);
            if other_number > self.get(color) {
                self.update(color, other_number);
            }
        }
    }

    fn power(&self) -> u64 {
        let mut power = 1;
        power *= u64::from(self.get(CubeColor::Red));
        power *= u64::from(self.get(CubeColor::Green));
        power *= u64::from(self.get(CubeColor::Blue));
        power
    }
}

impl Game {
    fn minimum_set_of_cubes(&self) -> CubeSet {
        let mut minimum_set = CubeSet::new();
        for handful in self.handfuls.iter() {
            minimum_set.merge_in(handful);
        }
        minimum_set
    }
}

fn main() {
    let record_of_games = read_record_of_games(INPUT_FILE_NAME);
    let games: Vec<Game> = record_of_games
        .lines()
        .map(|line| line.parse().unwrap())
        .collect();

    let (red, green, blue) = (12, 13, 14);
    let bag = CubeSet::with(red, green, blue);
    let possible_game_ids = games
        .iter()
        .filter(|game| game.is_possible_with(&bag))
        .map(|game| game.id);
    println!("{}", possible_game_ids.sum::<u32>());

    let minimum_set_powers = games
        .iter()
        .map(|game| game.minimum_set_of_cubes())
        .map(|minimum_set| minimum_set.power());
    println!("{}", minimum_set_powers.sum::<u64>());
}
