# coilroute

Finds shortest paths in [Rattle](https://github.com/anthropics/rattle), with a proof that each path exists and that none is shorter.

```rust
let graph = [vec![Edge { to: 1, cost: 7 }, Edge { to: 2, cost: 2 }], vec![], vec![Edge { to: 1, cost: 3 }]];
let found = route(&graph, 0, 1)?;  // found.places is [2, 1], and found.cost is 5
let all = costs(&graph, 0);        // [Some(0), Some(5), Some(2)]
```

> [!WARNING]
> **Rattle proves every contract here, but Rattle itself is an unaudited research preview with known holes.** Its front end is trusted and not verified, and these specifications have had no independent review.

A graph has a list of edges for each place, and places are numbers from 0.

| Function | Promises |
|---|---|
| `route(graph, start, goal)` | Gives places after the start with an edge from each to the next, and their cost. petgraph's `astar` puts the start into its path too. No route to the goal is cheaper, and no place is on it twice. It gives `None` only if there is no route |
| `costs(graph, start)` | Gives what a cheapest route to each place costs, and `None` exactly where there is no route |

[`Paths.antt`](coilroute/specs/Paths.antt) says this exactly, in about 60 lines. It doesn't mention how the search works.

Neither function panics, and both end, for every graph. An edge may lead to a place that the graph doesn't have, and then it leads nowhere. Edges may be free, double, or go back to their own place. Costs are `u64` and their sums `u128`, so no sum is too large.

It is the algorithm of Dijkstra with the heap of Rattle's standard library. The time grows with the number of edges times its logarithm, but this is not proved.

## To do

- [x] Prove that each step keeps what the search knows ([`SearchLaws`](coilroute/proofs/SearchLaws.antt))
- [x] Prove that the route in the table is a route ([`RouteLaws`](coilroute/proofs/RouteLaws.antt))
- [x] Plant the bugs of [`bugs.py`](tests/bugs.py), and require that the proofs refuse each ([`refused.py`](tests/refused.py))
- [ ] Take a guess of the distance that is left, for A*
- [ ] Take graphs that aren't lists

## Checks

`ci/verify.sh` runs the first four. GitHub [runs all five](.github/workflows/ci.yml) where its machine has enough memory for Rattle, and [`prove_locally.sh`](ci/prove_locally.sh) does on your own, and can show the result at the commit. [`logic.py`](tests/logic.py) needs no Rattle: it takes the contracts out, tests what is left as ordinary Rust, and plants bugs that the tests have to find.

1. [`check_policy.py`](ci/check_policy.py) refuses build files that skip proofs, assume axioms or call foreign code, and proofs that nothing checks.
2. `bazel build //...` checks the proofs.
3. `bazel test //...` runs the unit tests.
4. [`differential.py`](tests/differential.py) compares the executable with the algorithm of Bellman and Ford in Python, for all graphs with three places and few costs and for random ones, and goes along each route. The proofs don't replace this, since Rattle's front end is trusted and not verified.
5. [`refused.py`](tests/refused.py) plants bugs in the source, and fails unless the proofs refuse each. `prove_locally.sh` and GitHub run it after the others, in their own copy, since it changes files.

## Using it

Rattle itself has no package registry. Copy the folder `coilroute/` to your own Bazel workspace, and add `//coilroute` to the `deps` of your crate. The build then checks the proofs on your side too.

## Building

You need x86-64 Linux with AVX2 and 16 GiB of memory.

```sh
ci/install_toolchain.sh ~/rattle   # gets Rattle, its compiler and Bazel, and writes user.bazelrc
ci/verify.sh
```

Rattle has no releases yet, so the compiler is [our build](https://github.com/iluebbe/coilback/releases/tag/toolchain-3237c14) of the commit in [`toolchain/pin.env`](toolchain/pin.env), which also has its hash. To trust nobody, [bootstrap it](https://github.com/anthropics/rattle/blob/main/rattle/README.md#building-from-source) yourself, in hours and with 32 GiB of memory, put it in `~/rattle/rattle/build/rattle`, and write its hash there.

## License

[Apache License 2.0](LICENSE), the same as Rattle. [`NOTICE`](NOTICE) says whose work this is. This project isn't by Anthropic.
