#!/usr/bin/env python3
"""Checks the built program's routes, and compares costs with an algorithm that tries every edge again and again.

The proofs are about MIR, and the front end that writes MIR is trusted. So this tests the executable.
"""

import argparse
import itertools
import random
import struct
import subprocess
import sys


def wanted_costs(graph, start):
    """The algorithm of Bellman and Ford, with None for places that can't be reached."""
    costs = [None] * len(graph)
    if start < len(graph):
        costs[start] = 0
    for _ in graph:
        for at, edges in enumerate(graph):
            for to, cost in edges:
                if costs[at] is not None and to < len(graph) and (costs[to] is None or costs[at] + cost < costs[to]):
                    costs[to] = costs[at] + cost
    return costs


def is_route(graph, start, places, goal, cost):
    """Whether no place comes twice, and edges lead from place to place with this cost, if each is the cheapest."""
    if len({start, *places}) != len(places) + 1:
        return False
    at = start
    for place in places:
        steps = [step for to, step in graph[at] if to == place]
        if not steps:
            return False
        cost -= min(steps)
        at = place
    return at == goal and cost == 0


class Answer:
    def __init__(self, output):
        self.output = output
        self.at = 0

    def take(self, form):
        (value,) = struct.unpack_from(form, self.output, self.at)
        self.at += struct.calcsize(form)
        return value

    def cost(self):
        if not self.take("<B"):
            return None
        low = self.take("<Q")
        return low | self.take("<Q") << 64

    def places(self):
        return [self.take("<I") for _ in range(self.take("<I"))]


def fixed_cases():
    """All graphs with three places where each edge is missing, free or costs 1."""
    pairs = [(a, b) for a in range(3) for b in range(3) if a != b]
    for costs in itertools.product((None, 0, 1), repeat=len(pairs)):
        graph = [[], [], []]
        for (a, b), cost in zip(pairs, costs):
            if cost is not None:
                graph[a].append((b, cost))
        yield graph, 0, 2
    yield [], 0, 0
    yield [[(0, 0)]], 0, 0
    yield [[(5, 1)]], 0, 5
    line = [[(place + 1, 2**64 - 1)] for place in range(50)]
    yield line, 0, 49


def random_cases(source, count):
    for _ in range(count):
        size = source.randrange(1, 12)
        most = source.choice([1, 3, 100, 2**64 - 1])
        graph = [[] for _ in range(size)]
        for _ in range(source.randrange(size * 4)):
            graph[source.randrange(size)].append((source.randrange(size + (source.randrange(9) == 0)), source.randint(0, most)))
        yield graph, source.randrange(size + (source.randrange(20) == 0)), source.randrange(size + (source.randrange(20) == 0))


def encoded(graph, start, goal):
    parts = [struct.pack("<III", start, goal, len(graph))]
    for edges in graph:
        parts.append(struct.pack("<I", len(edges)))
        parts += [struct.pack("<IQ", to, cost) for to, cost in edges]
    return b"".join(parts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program")
    parser.add_argument("--cases", type=int, default=20000, help="how many random graphs")
    parser.add_argument("--seed", type=int, default=random.randrange(2**32))
    options = parser.parse_args()
    print(f"seed {options.seed}")

    cases = [*fixed_cases(), *random_cases(random.Random(options.seed), options.cases)]
    message = b"".join(encoded(*case) for case in cases)
    answer = Answer(subprocess.run([options.program], input=message, stdout=subprocess.PIPE, check=True).stdout)
    for graph, start, goal in cases:
        wanted = wanted_costs(graph, start)
        cost = answer.cost()
        if cost != (wanted[goal] if goal < len(graph) else None):
            sys.exit(f"the route from {start} to {goal} in {graph} costs {cost}, and all costs are {wanted}")
        if cost is not None:
            places = answer.places()
            if not is_route(graph, start, places, goal, cost):
                sys.exit(f"{places} isn't a route from {start} to {goal} in {graph} with the cost {cost}")
        given = [answer.cost() for _ in graph]
        if given != wanted:
            sys.exit(f"the costs from {start} in {graph} are {given} and not {wanted}")
    if answer.at != len(answer.output):
        sys.exit(f"{len(answer.output) - answer.at} bytes too many")
    print(f"{len(cases)} graphs have the cheapest routes")


if __name__ == "__main__":
    main()
