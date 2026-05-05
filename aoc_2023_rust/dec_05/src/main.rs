use std::fmt::Debug;
use std::fs;

const INPUT_FILE_NAME: &'static str = "dec_05/input.txt";

fn read_raw_almanac(file_name: &'static str) -> String {
    fs::read_to_string(file_name).expect("should be able to read the input file")
}

trait Category: Debug + Clone + Copy + PartialEq + Eq + PartialOrd + Ord {
    fn num_put(num: u64) -> Self;
    fn num_get(&self) -> u64;

    fn cat_name() -> String {
        let cat = Self::num_put(0);
        let debug = format!("{:?}", cat);
        let name = debug.split('(').next().unwrap();
        name.to_lowercase()
    }

    fn num_shift(&self, delta: u64) -> Self {
        Self::num_put(self.num_get() + delta)
    }
}

fn cat_swap<S, D>(src: S) -> D
where
    S: Category,
    D: Category,
{
    let dst = D::num_put(src.num_get());
    dst
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
struct Seed(u64);

impl Category for Seed {
    fn num_put(num: u64) -> Self {
        Self(num)
    }

    fn num_get(&self) -> u64 {
        self.0
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
struct Soil(u64);

impl Category for Soil {
    fn num_put(num: u64) -> Self {
        Self(num)
    }

    fn num_get(&self) -> u64 {
        self.0
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
struct Fertilizer(u64);

impl Category for Fertilizer {
    fn num_put(num: u64) -> Self {
        Self(num)
    }

    fn num_get(&self) -> u64 {
        self.0
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
struct Water(u64);

impl Category for Water {
    fn num_put(num: u64) -> Self {
        Self(num)
    }

    fn num_get(&self) -> u64 {
        self.0
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
struct Light(u64);

impl Category for Light {
    fn num_put(num: u64) -> Self {
        Self(num)
    }

    fn num_get(&self) -> u64 {
        self.0
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
struct Temperature(u64);

impl Category for Temperature {
    fn num_put(num: u64) -> Self {
        Self(num)
    }

    fn num_get(&self) -> u64 {
        self.0
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
struct Humidity(u64);

impl Category for Humidity {
    fn num_put(num: u64) -> Self {
        Self(num)
    }

    fn num_get(&self) -> u64 {
        self.0
    }
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
struct Location(u64);

impl Category for Location {
    fn num_put(num: u64) -> Self {
        Self(num)
    }

    fn num_get(&self) -> u64 {
        self.0
    }
}

fn parse_seed_list(line: &str) -> Vec<Seed> {
    let (label, numbers) = line.split_once(": ").unwrap();
    assert_eq!(label, "seeds");
    let list: Vec<Seed> = numbers
        .split_whitespace()
        .map(|number| number.parse().unwrap())
        .map(|num| Seed::num_put(num))
        .collect();
    assert!(list.len() > 0);
    list
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct MapRange<S, D>
where
    S: Category,
    D: Category,
{
    src_start: S,
    length: u64,
    dst_start: D,
}

impl<S, D> MapRange<S, D>
where
    S: Category,
    D: Category,
{
    fn new(dst_start: D, src_start: S, length: u64) -> Self {
        assert!(length > 0);
        Self {
            src_start,
            length,
            dst_start,
        }
    }

    fn parse(line: &str) -> Self {
        let nums: Vec<u64> = line
            .split_whitespace()
            .map(|number| number.parse().unwrap())
            .collect();
        assert_eq!(nums.len(), 3);
        let dst_start = D::num_put(nums[0]);
        let src_start = S::num_put(nums[1]);
        let length = nums[2];
        Self::new(dst_start, src_start, length)
    }

    fn src_stop(&self) -> S {
        let diff = self.length - 1;
        self.src_start.num_shift(diff)
    }

    fn dst_stop(&self) -> D {
        let diff = self.length - 1;
        self.dst_start.num_shift(diff)
    }

    fn src_contains(&self, src: S) -> bool {
        self.src_start <= src && src <= self.src_stop()
    }

    fn apply_map(&self, src: S) -> D {
        assert!(self.src_contains(src));
        let offset = src.num_get() - self.src_start.num_get();
        let dst = self.dst_start.num_shift(offset);
        dst
    }

    fn src_avoids(&self, other: &Self) -> bool {
        self.src_stop() < other.src_start || self.src_start > other.src_stop()
    }

    fn dst_avoids(&self, other: &Self) -> bool {
        self.dst_stop() < other.dst_start || self.dst_start > other.dst_stop()
    }

    fn overlaps(&self, other: &Self) -> bool {
        !(self.src_avoids(other) && self.dst_avoids(other))
    }
}

#[derive(Debug)]
struct AlmanacMap<S, D>
where
    S: Category,
    D: Category,
{
    ranges: Vec<MapRange<S, D>>,
}

impl<S, D> AlmanacMap<S, D>
where
    S: Category,
    D: Category,
{
    fn new(ranges: Vec<MapRange<S, D>>) -> Self {
        assert!(ranges.len() > 0);
        let mut map = Self { ranges };
        map.validate();
        map.fill_out();
        map.validate();
        map
    }

    fn validate(&self) {
        for (i, range_i) in self.ranges.iter().enumerate() {
            for (j, range_j) in self.ranges.iter().enumerate() {
                if i != j {
                    assert_eq!(range_i.overlaps(range_j), false);
                }
            }
        }
    }

    fn fill_out(&mut self) {
        let sort_key = |range: &MapRange<S, D>| range.src_start;
        self.ranges.sort_by_key(sort_key);
        let mut more_ranges = Vec::new();

        let first_src_start = self.ranges[0].src_start;
        if first_src_start > S::num_put(0) {
            let src_start = S::num_put(0);
            let dst_start = D::num_put(0);
            let length = first_src_start.num_get() - 0;
            more_ranges.push(MapRange::new(dst_start, src_start, length));
        }

        for i in 0..(self.ranges.len() - 1) {
            let j = i + 1;
            let range_i = &self.ranges[i];
            let range_j = &self.ranges[j];
            let diff = range_j.src_start.num_get() - range_i.src_stop().num_get();
            let length = diff - 1;
            if length > 0 {
                let src_start = range_i.src_stop().num_shift(1);
                let dst_start = cat_swap(src_start);
                more_ranges.push(MapRange::new(dst_start, src_start, length));
            }
        }

        let last_src_stop = self.ranges[self.ranges.len() - 1].src_stop();
        if last_src_stop < S::num_put(u64::MAX) {
            let src_start = last_src_stop.num_shift(1);
            let dst_start = cat_swap(src_start);
            let length = u64::MAX - last_src_stop.num_get();
            more_ranges.push(MapRange::new(dst_start, src_start, length));
        }

        self.ranges.append(&mut more_ranges);
        self.ranges.sort_by_key(sort_key);
    }

    fn parse(lines: &str) -> Self {
        let mut lines_iter = lines.lines();
        let label = lines_iter.next().unwrap();
        assert_eq!(
            label,
            format!("{}-to-{} map:", S::cat_name(), D::cat_name())
        );
        let ranges = lines_iter.map(|line| MapRange::parse(line)).collect();
        Self::new(ranges)
    }

    fn find_range(&self, src: S) -> &MapRange<S, D> {
        let mut lo = 0;
        let mut hi = self.ranges.len() - 1;
        while lo <= hi {
            let diff = hi - lo;
            let mid = lo + diff / 2;
            let mid_range = &self.ranges[mid];
            if mid_range.src_contains(src) {
                return mid_range;
            } else if src < mid_range.src_start {
                hi = mid - 1;
            } else if src > mid_range.src_stop() {
                lo = mid + 1;
            } else {
                panic!("find_range impossible else clause");
            }
        }
        panic!("find_range loop exit failure");
    }

    fn apply_map(&self, src: S) -> D {
        self.find_range(src).apply_map(src)
    }
}

// Code for part 2

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct CatRange<T>
where
    T: Category,
{
    start: T,
    length: u64,
}

impl<T> CatRange<T>
where
    T: Category,
{
    fn new(start: T, length: u64) -> Self {
        assert!(length > 0);
        Self { start, length }
    }

    fn stop(&self) -> T {
        let diff = self.length - 1;
        self.start.num_shift(diff)
    }
}

fn parse_seed_ranges(line: &str) -> Vec<CatRange<Seed>> {
    let (label, numbers) = line.split_once(": ").unwrap();
    assert_eq!(label, "seeds");
    let nums: Vec<u64> = numbers
        .split_whitespace()
        .map(|number| number.parse().unwrap())
        .collect();
    assert!(nums.len() > 0);
    assert_eq!(nums.len() % 2, 0);
    let mut ranges = Vec::new();
    for i in 0..(nums.len() / 2) {
        let i2 = 2 * i;
        let start = Seed::num_put(nums[i2]);
        let length = nums[i2 + 1];
        ranges.push(CatRange::new(start, length));
    }
    ranges
}

impl<S, D> AlmanacMap<S, D>
where
    S: Category,
    D: Category,
{
    fn range_map(&self, src_range: CatRange<S>) -> Vec<CatRange<D>> {
        let mut dst_ranges = Vec::new();
        let mut src = src_range.start;
        while src <= src_range.stop() {
            let map_range = self.find_range(src);
            let dst = map_range.apply_map(src);
            let diff1 = map_range.src_stop().num_get() - src.num_get();
            let diff2 = src_range.stop().num_get() - src.num_get();
            let length = if diff1 < diff2 { diff1 + 1 } else { diff2 + 1 };
            let start = dst;
            dst_ranges.push(CatRange::new(start, length));
            src = src.num_shift(length);
        }
        dst_ranges
    }
}

fn main() {
    let raw_almanac = read_raw_almanac(INPUT_FILE_NAME);
    let mut sections = raw_almanac.split("\n\n").into_iter();
    let seeds_line = sections.next().unwrap();
    let seed_to_soil = AlmanacMap::<Seed, Soil>::parse(sections.next().unwrap());
    let soil_to_fert = AlmanacMap::<Soil, Fertilizer>::parse(sections.next().unwrap());
    let fert_to_water = AlmanacMap::<Fertilizer, Water>::parse(sections.next().unwrap());
    let water_to_light = AlmanacMap::<Water, Light>::parse(sections.next().unwrap());
    let light_to_temp = AlmanacMap::<Light, Temperature>::parse(sections.next().unwrap());
    let temp_to_humid = AlmanacMap::<Temperature, Humidity>::parse(sections.next().unwrap());
    let humid_to_loc = AlmanacMap::<Humidity, Location>::parse(sections.next().unwrap());

    let seeds = parse_seed_list(seeds_line);
    let lowest_location_number = seeds
        .into_iter()
        .map(|seed| seed_to_soil.apply_map(seed))
        .map(|soil| soil_to_fert.apply_map(soil))
        .map(|fert| fert_to_water.apply_map(fert))
        .map(|water| water_to_light.apply_map(water))
        .map(|light| light_to_temp.apply_map(light))
        .map(|temp| temp_to_humid.apply_map(temp))
        .map(|humid| humid_to_loc.apply_map(humid))
        .map(|loc| loc.num_get())
        .min()
        .unwrap();
    println!("{}", lowest_location_number);

    let seed_ranges = parse_seed_ranges(seeds_line);
    let lowest_location_number = seed_ranges
        .into_iter()
        .flat_map(|seeds| seed_to_soil.range_map(seeds))
        .flat_map(|soils| soil_to_fert.range_map(soils))
        .flat_map(|ferts| fert_to_water.range_map(ferts))
        .flat_map(|waters| water_to_light.range_map(waters))
        .flat_map(|lights| light_to_temp.range_map(lights))
        .flat_map(|temps| temp_to_humid.range_map(temps))
        .flat_map(|humids| humid_to_loc.range_map(humids))
        .map(|locs| locs.start.num_get())
        .min()
        .unwrap();
    println!("{}", lowest_location_number);
}
