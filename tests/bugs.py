"""Bugs that the tests and the proofs have to find: a file, what it has once, and what to put there."""

BUGS = [
    ("search.rt", "if goal >= graph.len()", "if goal > graph.len()"),
    ("search.rt", "if start >= graph.len()", "if start > graph.len()"),
    ("search.rt", "if edge.to >= table.len()", "if edge.to > table.len()"),
    ("search.rt", "search(graph, start, graph.len())", "search(graph, start, 0)"),
    ("search.rt", "if place.is_found { Some", "if place.steps > 0 { Some"),
    ("search.rt", "cost: 0, from: start, steps: 0 }", "cost: 1, from: start, steps: 0 }"),
    ("search.rt", "for index in 0..graph[at].len()", "for index in 1..graph[at].len()"),
    ("search.rt", "heap.push(Reverse((cost, edge.to)))", "heap.push(Reverse((edge.cost as u128, edge.to)))"),
    ("search.rt", "old.is_found && old.cost <= cost", "old.is_found"),
    ("search.rt", "let cost = last.cost + edge.cost as u128;", "let cost = last.cost + edge.cost as u128 + 1;"),
    ("search.rt", "let cost = last.cost + edge.cost as u128;", "let cost = edge.cost as u128;"),
    ("search.rt", "steps: last.steps + 1 }", "steps: last.steps }"),
    ("search.rt", "    places.reverse();\n", ""),
    (
        "search.rt",
        "    let places = places_to(&table, goal);\n",
        "    let mut places = places_to(&table, goal);\n"
        "    if graph[goal].len() > 0 && graph[goal][0].to == goal && graph[goal][0].cost == 0 {\n"
        "        places.push(goal);\n    }\n",
    ),
    ("search.rt", "at = table[at].from;", "at = table[table[at].from].from;"),
]
