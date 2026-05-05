use std::fs;

const INPUT_FILE_NAME: &'static str = "dec_10/input.txt";

fn read_sketch(file_name: &'static str) -> String {
    fs::read_to_string(file_name).expect("should be able to read the input file")
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Tile {
    VerticalPipe,
    HorizontalPipe,
    NorthEastBend,
    NorthWestBend,
    SouthWestBend,
    SouthEastBend,
    Ground,
    StartingPosition,
}

impl Tile {
    fn parse(symbol: char) -> Self {
        match symbol {
            '|' => Self::VerticalPipe,
            '-' => Self::HorizontalPipe,
            'L' => Self::NorthEastBend,
            'J' => Self::NorthWestBend,
            '7' => Self::SouthWestBend,
            'F' => Self::SouthEastBend,
            '.' => Self::Ground,
            'S' => Self::StartingPosition,
            _ => panic!("invalid tile symbol: {:?}", symbol),
        }
    }
}

#[derive(Debug)]
struct RowOfTiles {
    tiles: Vec<Tile>,
}

impl RowOfTiles {
    fn parse(line: &str) -> Self {
        let tiles: Vec<_> = line.chars().map(Tile::parse).collect();
        assert_ne!(tiles.len(), 0);
        Self { tiles }
    }

    fn len(&self) -> i16 {
        self.tiles.len().try_into().unwrap()
    }
}

#[derive(Debug)]
struct GridOfTiles {
    rows: Vec<RowOfTiles>,
}

impl GridOfTiles {
    fn parse(sketch: &str) -> Self {
        let rows: Vec<_> = sketch.lines().map(RowOfTiles::parse).collect();
        assert_ne!(rows.len(), 0);
        for i in 1..rows.len() {
            assert_eq!(rows[0].len(), rows[i].len());
        }
        Self { rows }
    }

    fn xlen(&self) -> i16 {
        self.rows[0].len()
    }

    fn ylen(&self) -> i16 {
        self.rows.len().try_into().unwrap()
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct Position {
    x: i16,
    y: i16,
}

impl Position {
    fn new(x: i16, y: i16) -> Self {
        Self { x, y }
    }
}

impl RowOfTiles {
    fn get(&self, x: i16) -> Option<Tile> {
        if x < 0 || x >= self.len() {
            None
        } else {
            let x: usize = x.try_into().unwrap();
            Some(self.tiles[x])
        }
    }
}

impl GridOfTiles {
    fn get(&self, position: Position) -> Option<Tile> {
        if position.y < 0 || position.y >= self.ylen() {
            None
        } else {
            let y: usize = position.y.try_into().unwrap();
            self.rows[y].get(position.x)
        }
    }

    fn starting_position(&self) -> Position {
        let mut positions = Vec::new();
        for y in 0..self.ylen() {
            for x in 0..self.xlen() {
                let position = Position::new(x, y);
                if let Some(Tile::StartingPosition) = self.get(position) {
                    positions.push(position);
                }
            }
        }
        assert_eq!(positions.len(), 1);
        positions[0]
    }
}

impl Position {
    fn east(&self) -> Self {
        Self {
            x: self.x + 1,
            y: self.y,
        }
    }

    fn west(&self) -> Self {
        Self {
            x: self.x - 1,
            y: self.y,
        }
    }

    fn north(&self) -> Self {
        Self {
            x: self.x,
            y: self.y - 1,
        }
    }

    fn south(&self) -> Self {
        Self {
            x: self.x,
            y: self.y + 1,
        }
    }
}

const CONNECTS_NORTH: [Tile; 4] = [
    Tile::VerticalPipe,
    Tile::NorthEastBend,
    Tile::NorthWestBend,
    Tile::StartingPosition,
];
const CONNECTS_SOUTH: [Tile; 4] = [
    Tile::VerticalPipe,
    Tile::SouthEastBend,
    Tile::SouthWestBend,
    Tile::StartingPosition,
];
const CONNECTS_EAST: [Tile; 4] = [
    Tile::HorizontalPipe,
    Tile::NorthEastBend,
    Tile::SouthEastBend,
    Tile::StartingPosition,
];
const CONNECTS_WEST: [Tile; 4] = [
    Tile::HorizontalPipe,
    Tile::NorthWestBend,
    Tile::SouthWestBend,
    Tile::StartingPosition,
];

impl GridOfTiles {
    fn neighbors(&self, position: Position) -> (Position, Position) {
        let tile = self.get(position).unwrap();
        let east = self.get(position.east());
        let west = self.get(position.west());
        let north = self.get(position.north());
        let south = self.get(position.south());
        match tile {
            Tile::VerticalPipe => {
                assert!(CONNECTS_SOUTH.contains(&north.unwrap()));
                assert!(CONNECTS_NORTH.contains(&south.unwrap()));
                (position.north(), position.south())
            }
            Tile::HorizontalPipe => {
                assert!(CONNECTS_WEST.contains(&east.unwrap()));
                assert!(CONNECTS_EAST.contains(&west.unwrap()));
                (position.east(), position.west())
            }
            Tile::NorthEastBend => {
                assert!(CONNECTS_SOUTH.contains(&north.unwrap()));
                assert!(CONNECTS_WEST.contains(&east.unwrap()));
                (position.north(), position.east())
            }
            Tile::NorthWestBend => {
                assert!(CONNECTS_SOUTH.contains(&north.unwrap()));
                assert!(CONNECTS_EAST.contains(&west.unwrap()));
                (position.north(), position.west())
            }
            Tile::SouthEastBend => {
                assert!(CONNECTS_NORTH.contains(&south.unwrap()));
                assert!(CONNECTS_WEST.contains(&east.unwrap()));
                (position.south(), position.east())
            }
            Tile::SouthWestBend => {
                assert!(CONNECTS_NORTH.contains(&south.unwrap()));
                assert!(CONNECTS_EAST.contains(&west.unwrap()));
                (position.south(), position.west())
            }
            Tile::Ground => panic!("ground tiles have no neighbors"),
            Tile::StartingPosition => {
                let mut positions = Vec::new();
                if south.is_some() && CONNECTS_NORTH.contains(&south.unwrap()) {
                    positions.push(position.south());
                }
                if north.is_some() && CONNECTS_SOUTH.contains(&north.unwrap()) {
                    positions.push(position.north());
                }
                if west.is_some() && CONNECTS_EAST.contains(&west.unwrap()) {
                    positions.push(position.west());
                }
                if east.is_some() && CONNECTS_WEST.contains(&east.unwrap()) {
                    positions.push(position.east());
                }
                let positions: [Position; 2] = positions.try_into().unwrap();
                positions.into()
            }
        }
    }
}

fn main() {
    let sketch = read_sketch(INPUT_FILE_NAME);
    let grid = GridOfTiles::parse(&sketch);
    let start = grid.starting_position();
    let mut current_positions = grid.neighbors(start);
    let mut previous_positions = (start, start);
    let mut steps: u32 = 1;
    while current_positions.0 != current_positions.1 {
        let (current_0, current_1) = current_positions;
        let (previous_0, previous_1) = previous_positions;
        let neighbors_0 = grid.neighbors(current_0);
        let neighbors_1 = grid.neighbors(current_1);
        let next_0 = if neighbors_0.0 == previous_0 {
            neighbors_0.1
        } else {
            neighbors_0.0
        };
        let next_1 = if neighbors_1.0 == previous_1 {
            neighbors_1.1
        } else {
            neighbors_1.0
        };
        current_positions = (next_0, next_1);
        previous_positions = (current_0, current_1);
        steps += 1;
    }
    println!("{:?}", steps);
}
