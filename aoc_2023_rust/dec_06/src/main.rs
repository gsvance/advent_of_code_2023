use std::fs;
use std::ops::{Add, Mul, Neg};

const INPUT_FILE_NAME: &'static str = "dec_06/input.txt";

fn read_puzzle_input(file_name: &'static str) -> String {
    fs::read_to_string(file_name).expect("should be able to read the input file")
}

fn parse_times(line: &str) -> Vec<i64> {
    let mut bits = line.split_whitespace();
    assert_eq!(bits.next().unwrap(), "Time:");
    let times: Vec<i64> = bits.map(|bit| bit.parse().unwrap()).collect();
    assert!(times.len() > 0);
    times
}

fn parse_distances(line: &str) -> Vec<i64> {
    let mut bits = line.split_whitespace();
    assert_eq!(bits.next().unwrap(), "Distance:");
    let distances: Vec<i64> = bits.map(|bit| bit.parse().unwrap()).collect();
    assert!(distances.len() > 0);
    distances
}

// Before I start programming -- algebra!
// t_race = t_hold + t_travel
// a = (1 mm/ms) / (1 ms)
// v = a * t_hold
// d = v * t_travel = (a * t_hold) * (t_race - t_hold) = a * t_race * t_hold - a * t_hold^2
// Delta d = d - d_record
// A quadratic function of t_hold with (A, B, C) = (-a, a * t_race, -d_record)
// Find the f64 roots and round them off to nearby integers

trait GetFromI64 {
    fn get_from_i64(i: i64) -> Self;
}

impl GetFromI64 for i64 {
    fn get_from_i64(i: i64) -> Self {
        i
    }
}

impl GetFromI64 for f64 {
    fn get_from_i64(i: i64) -> Self {
        i as f64
    }
}

trait Number: GetFromI64 + Copy + Neg<Output = Self> + Add<Output = Self> + Mul<Output = Self> {}

impl Number for i64 {}

impl Number for f64 {}

const ACCEL: i64 = 1; // mm/ms^2

fn quadratic_a<T: Number>(a: i64) -> T {
    let qa = -a;
    T::get_from_i64(qa)
}

fn quadratic_b<T: Number>(a: i64, t_race: i64) -> T {
    let qb = a * t_race;
    T::get_from_i64(qb)
}

fn quadratic_c<T: Number>(d_record: i64) -> T {
    let qc = -d_record;
    T::get_from_i64(qc)
}

fn delta_d<T: Number>(t_hold: T, a: i64, t_race: i64, d_record: i64) -> T {
    let qa: T = quadratic_a(a);
    let qb: T = quadratic_b(a, t_race);
    let qc: T = quadratic_c(d_record);

    (qa * t_hold + qb) * t_hold + qc
}

fn delta_d_roots(a: i64, t_race: i64, d_record: i64) -> (f64, f64) {
    let qa: f64 = quadratic_a(a);
    let qb: f64 = quadratic_b(a, t_race);
    let qc: f64 = quadratic_c(d_record);

    let qd = qb * qb - 4.0 * qa * qc;
    if qd <= 0.0 {
        panic!("delta d discriminant is nonpositive");
    }

    let r1 = (-qb - qd.sqrt()) / (2.0 * qa);
    let r2 = (-qb + qd.sqrt()) / (2.0 * qa);
    if r1 <= r2 {
        (r1, r2)
    } else {
        (r2, r1)
    }
}

fn delta_d_limits(a: i64, t_race: i64, d_record: i64) -> (i64, i64) {
    let (r1, r2) = delta_d_roots(a, t_race, d_record);

    let mut lim1 = (r1 as i64) - 1;
    assert!(delta_d(lim1, a, t_race, d_record) < 0);
    while delta_d(lim1, a, t_race, d_record) <= 0 {
        lim1 += 1;
    }

    let mut lim2 = -((-r2) as i64) + 1;
    assert!(delta_d(lim2, a, t_race, d_record) < 0);
    while delta_d(lim2, a, t_race, d_record) <= 0 {
        lim2 -= 1;
    }

    assert!(lim1 <= lim2);
    (lim1, lim2)
}

// Code for part two

fn parse_kerned_time(line: &str) -> i64 {
    let mut bits = line.split_whitespace();
    assert_eq!(bits.next().unwrap(), "Time:");
    bits.collect::<String>().parse().unwrap()
}

fn parse_kerned_distance(line: &str) -> i64 {
    let mut bits = line.split_whitespace();
    assert_eq!(bits.next().unwrap(), "Distance:");
    bits.collect::<String>().parse().unwrap()
}

fn main() {
    let puzzle_input = read_puzzle_input(INPUT_FILE_NAME);

    let mut lines = puzzle_input.lines();
    let times = parse_times(lines.next().unwrap());
    let distances = parse_distances(lines.next().unwrap());
    assert!(lines.next().is_none());
    assert_eq!(times.len(), distances.len());
    let mut num_ways = 1;
    for (time, distance) in times.into_iter().zip(distances.into_iter()) {
        let (lo, hi) = delta_d_limits(ACCEL, time, distance);
        num_ways *= hi - lo + 1;
    }
    println!("{}", num_ways);

    let mut lines = puzzle_input.lines();
    let time = parse_kerned_time(lines.next().unwrap());
    let distance = parse_kerned_distance(lines.next().unwrap());
    assert!(lines.next().is_none());
    let (lo, hi) = delta_d_limits(ACCEL, time, distance);
    let num_ways = hi - lo + 1;
    println!("{}", num_ways);
}
