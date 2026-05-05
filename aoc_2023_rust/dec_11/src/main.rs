use std::collections::HashSet;
use std::fs;
use std::ops;

const INPUT_FILE_NAME: &'static str = "dec_11/input.txt";

fn read_raw_image(file_name: &'static str) -> String {
    fs::read_to_string(file_name).expect("should be able to read the input file")
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Pixel {
    EmptySpace,
    Galaxy,
}

impl Pixel {
    fn parse(c: char) -> Self {
        match c {
            '.' => Self::EmptySpace,
            '#' => Self::Galaxy,
            _ => panic!("invalid pixel char: {:?}", c),
        }
    }
}

#[derive(Debug, Clone)]
struct Row {
    pixels: Vec<Pixel>,
}

impl Row {
    fn parse(s: &str) -> Self {
        let pixels: Vec<_> = s.chars().map(Pixel::parse).collect();
        assert_ne!(pixels.len(), 0);
        Self { pixels }
    }

    fn len(&self) -> i16 {
        self.pixels.len().try_into().unwrap()
    }
}

#[derive(Debug)]
struct Image {
    rows: Vec<Row>,
}

impl Image {
    fn parse(s: &str) -> Self {
        let rows: Vec<_> = s.lines().map(Row::parse).collect();
        assert_ne!(rows.len(), 0);
        for r in 1..rows.len() {
            assert_eq!(rows[0].len(), rows[r].len());
        }
        Self { rows }
    }

    fn nx(&self) -> i16 {
        self.rows[0].len()
    }

    fn ny(&self) -> i16 {
        self.rows.len().try_into().unwrap()
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct Point {
    x: i16,
    y: i16,
}

impl Point {
    fn new(x: i16, y: i16) -> Self {
        Self { x, y }
    }
}

impl ops::Index<i16> for Row {
    type Output = Pixel;

    fn index(&self, index: i16) -> &Self::Output {
        let i: usize = index.try_into().unwrap();
        &self.pixels[i]
    }
}

impl ops::Index<Point> for Image {
    type Output = Pixel;

    fn index(&self, index: Point) -> &Self::Output {
        let i: usize = index.y.try_into().unwrap();
        &self.rows[i][index.x]
    }
}

impl Image {
    fn galaxies(&self) -> Vec<Point> {
        let mut galaxies = Vec::new();
        for y in 0..self.ny() {
            for x in 0..self.nx() {
                let p = Point::new(x, y);
                if self[p] == Pixel::Galaxy {
                    galaxies.push(p);
                }
            }
        }
        galaxies
    }

    fn expand_space(&mut self) {
        let galaxies = self.galaxies();
        let galaxy_cols: HashSet<_> = galaxies.iter().map(|p| p.x).collect();
        let galaxy_rows: HashSet<_> = galaxies.iter().map(|p| p.y).collect();

        let all_cols: HashSet<_> = (0..self.nx()).collect();
        let empty_cols: HashSet<_> = all_cols.difference(&galaxy_cols).cloned().collect();
        println!("empty cols: {:?}", empty_cols);

        let all_rows: HashSet<_> = (0..self.ny()).collect();
        let empty_rows: HashSet<_> = all_rows.difference(&galaxy_rows).cloned().collect();
        println!("empty rows: {:?}", empty_rows);

        let mut expand_cols: Vec<_> = empty_cols.into_iter().collect();
        expand_cols.sort();

        let mut expand_rows: Vec<_> = empty_rows.into_iter().collect();
        expand_rows.sort();

        for x in expand_cols.into_iter().rev() {
            let x: usize = x.try_into().unwrap();
            for y in 0..self.ny() {
                let y: usize = y.try_into().unwrap();
                self.rows[y].pixels.insert(x + 1, Pixel::EmptySpace);
            }
        }

        for y in expand_rows.into_iter().rev() {
            let y: usize = y.try_into().unwrap();
            let new_row = self.rows[y].clone();
            self.rows.insert(y + 1, new_row);
        }
    }
}

impl Point {
    fn distance(&self, other: &Self) -> i16 {
        let dx = self.x - other.x;
        let dy = self.y - other.y;
        dx.abs() + dy.abs()
    }
}

fn main() {
    let raw_image = read_raw_image(INPUT_FILE_NAME);
    let mut image = Image::parse(&raw_image);
    image.expand_space();
    let galaxies = image.galaxies();
    let mut distances_sum: u64 = 0;
    for i in 0..(galaxies.len() - 1) {
        let galaxy_i = galaxies[i];
        for j in (i + 1)..galaxies.len() {
            let galaxy_j = galaxies[j];
            let distance = galaxy_i.distance(&galaxy_j);
            distances_sum += u64::try_from(distance).unwrap();
        }
    }
    println!("{:?}", distances_sum);
}
