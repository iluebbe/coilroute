//! Runs many cases in one process, for tests/differential.py.
//!
//! A case is a start, a goal, a number of places, and for each the number of its edges and each edge's place and cost.
//! Costs have eight bytes and other numbers four, lowest first. An answer is 1 and the route, or just 0, and then the
//! costs to all places, where 1 comes before each cost and 0 stands for none. A route is its cost,
//! its number of places, and these. Costs in answers have 16 bytes.

use std::io::{self, Read, Write};

use coilroute::{Edge, costs, route};

fn number(input: &[u8], at: &mut usize) -> usize {
    let bytes = [input[*at], input[*at + 1], input[*at + 2], input[*at + 3]];
    *at += 4;
    u32::from_le_bytes(bytes) as usize
}

fn put_cost(output: &mut Vec<u8>, cost: Option<u128>) {
    match cost {
        Some(cost) => {
            output.push(1);
            output.extend_from_slice(&cost.to_le_bytes());
        }
        None => output.push(0),
    }
}

fn main() {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).unwrap();

    let mut output: Vec<u8> = Vec::new();
    let mut at = 0;
    while at < input.len() {
        let start = number(&input, &mut at);
        let goal = number(&input, &mut at);
        let mut graph = Vec::new();
        for _ in 0..number(&input, &mut at) {
            let mut edges = Vec::new();
            for _ in 0..number(&input, &mut at) {
                let to = number(&input, &mut at);
                let low = number(&input, &mut at) as u64;
                let high = number(&input, &mut at) as u64;
                edges.push(Edge { to, cost: high << 32 | low });
            }
            graph.push(edges);
        }
        match route(&graph, start, goal) {
            Some(route) => {
                put_cost(&mut output, Some(route.cost));
                output.extend_from_slice(&(route.places.len() as u32).to_le_bytes());
                for place in route.places {
                    output.extend_from_slice(&(place as u32).to_le_bytes());
                }
            }
            None => output.push(0),
        }
        for cost in costs(&graph, start) {
            put_cost(&mut output, cost);
        }
    }
    io::stdout().write_all(&output).unwrap();
}
