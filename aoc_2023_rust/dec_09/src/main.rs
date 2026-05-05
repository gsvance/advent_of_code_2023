use std::fs;

const INPUT_FILE_NAME: &'static str = "dec_09/input.txt";

fn read_report(file_name: &'static str) -> String {
    fs::read_to_string(file_name).expect("should be able to read the input file")
}

fn parse_history(line: &str) -> Vec<i64> {
    let history: Vec<_> = line
        .split_ascii_whitespace()
        .map(|value| value.parse().unwrap())
        .collect();
    assert_ne!(history.len(), 0);
    history
}

fn all_zeros(sequence: &Vec<i64>) -> bool {
    sequence.iter().all(|value| *value == 0)
}

fn differences(sequence: &Vec<i64>) -> Vec<i64> {
    assert_ne!(sequence.len(), 0);
    let mut diffs = Vec::new();
    for i in 0..(sequence.len() - 1) {
        let diff = sequence[i + 1] - sequence[i];
        diffs.push(diff);
    }
    diffs
}

fn extrapolate(sequence: &mut Vec<i64>) {
    if all_zeros(sequence) {
        sequence.push(0);
    } else {
        let mut diffs = differences(sequence);
        extrapolate(&mut diffs);
        let last_value = *sequence.last().unwrap();
        let last_diff = *diffs.last().unwrap();
        sequence.push(last_value + last_diff);
    }
}

// Code for part two

fn extrapolate_backwards(sequence: &mut Vec<i64>) {
    let start = 0;
    if all_zeros(sequence) {
        sequence.insert(start, 0);
    } else {
        let mut diffs = differences(sequence);
        extrapolate_backwards(&mut diffs);
        let first_value = *sequence.first().unwrap();
        let first_diff = *diffs.first().unwrap();
        sequence.insert(start, first_value - first_diff);
    }
}

fn main() {
    let report = read_report(INPUT_FILE_NAME);

    let mut histories: Vec<_> = report.lines().map(parse_history).collect();
    histories.iter_mut().for_each(extrapolate);
    let next_values: Vec<_> = histories
        .iter()
        .map(|history| history.last().unwrap())
        .collect();
    println!("{:?}", next_values.into_iter().sum::<i64>());

    let mut histories: Vec<_> = report.lines().map(parse_history).collect();
    histories.iter_mut().for_each(extrapolate_backwards);
    let previous_values: Vec<_> = histories
        .iter()
        .map(|history| history.first().unwrap())
        .collect();
    println!("{:?}", previous_values.into_iter().sum::<i64>());
}
