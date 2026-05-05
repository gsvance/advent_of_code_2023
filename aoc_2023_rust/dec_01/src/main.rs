use std::fs;

const INPUT_FILE_NAME: &'static str = "dec_01/input.txt";

fn read_calibration_document(file_name: &'static str) -> String {
    fs::read_to_string(file_name).expect("should be able to read the input file")
}

mod part_one {
    fn find_first_and_last_digits(improved_line: &str) -> Option<(char, char)> {
        let mut digits = improved_line.chars().filter(char::is_ascii_digit);
        let first = digits.next()?;
        match digits.last() {
            Some(last) => Some((first, last)),
            None => Some((first, first)),
        }
    }

    fn construct_calibration_value(first: char, last: char) -> Option<u32> {
        let tens = first.to_digit(10)?;
        let ones = last.to_digit(10)?;
        Some(tens * 10 + ones)
    }

    pub fn get_calibration_value(improved_line: &str) -> u32 {
        let (first, last) = match find_first_and_last_digits(improved_line) {
            Some(first_and_last) => first_and_last,
            None => panic!("line contains no digits: {:?}", improved_line),
        };
        match construct_calibration_value(first, last) {
            Some(value) => value,
            None => panic!("failed to parse digits: {:?}", (first, last)),
        }
    }
}

mod part_two {
    const DIGIT_MAPPING: [(&'static str, u32); 19] = [
        ("0", 0),
        ("1", 1),
        ("2", 2),
        ("3", 3),
        ("4", 4),
        ("5", 5),
        ("6", 6),
        ("7", 7),
        ("8", 8),
        ("9", 9),
        ("one", 1),
        ("two", 2),
        ("three", 3),
        ("four", 4),
        ("five", 5),
        ("six", 6),
        ("seven", 7),
        ("eight", 8),
        ("nine", 9),
    ];

    fn recognize_digit_at_start(slice: &str) -> Option<u32> {
        for (digit_string, digit_value) in DIGIT_MAPPING {
            if slice.starts_with(digit_string) {
                return Some(digit_value);
            }
        }
        return None;
    }

    fn find_first_and_last_digits(improved_line: &str) -> Option<(u32, u32)> {
        let mut first_and_last = None;
        for (index, _) in improved_line.char_indices() {
            let slice = &improved_line[index..];
            if let Some(digit) = recognize_digit_at_start(slice) {
                first_and_last = match first_and_last {
                    None => Some((digit, digit)),
                    Some((first, _)) => Some((first, digit)),
                };
            }
        }
        first_and_last
    }

    pub fn get_calibration_value(improved_line: &str) -> u32 {
        let (first, last) = match find_first_and_last_digits(improved_line) {
            Some(first_and_last) => first_and_last,
            None => panic!("line contains no digits: {:?}", improved_line),
        };
        let (tens, ones) = (first, last);
        tens * 10 + ones
    }
}

fn main() {
    let calibration_document = read_calibration_document(INPUT_FILE_NAME);

    let calibration_values = calibration_document
        .lines()
        .map(part_one::get_calibration_value);
    println!("{}", calibration_values.sum::<u32>());

    let calibration_values = calibration_document
        .lines()
        .map(part_two::get_calibration_value);
    println!("{}", calibration_values.sum::<u32>());
}
