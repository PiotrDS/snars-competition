# korzystałem z artykułu na wikipedii: https://en.wikipedia.org/wiki/Louvain_method

def louvain(graph):
    
    # Na początku każdy wierzchołek to osobny blok.
    blocks = [{node} for node in graph]

    while True:
        community, changed = phase_one(graph, blocks)
        if not changed:
            break
        blocks = phase_two(blocks, community)

    # Ostatnia faza 1 niczego nie zmieniła, więc bloki to ostateczne społeczności.
    result = {}
    for i in range(len(blocks)):
        for node in blocks[i]:
            result[node] = i
    return result


def phase_one(graph, blocks):
    # sprawdzamy, w którym bloku aktualnie jest każdy oryginalny wierzchołek.
    block_of = {}
    for i in range(len(blocks)):
        for node in blocks[i]:
            block_of[node] = i

    # Na początku każdy blok jest sam w swojej społeczności.
    community = list(range(len(blocks)))
    
    something_changed = False
    moved = True

    while moved:
        moved = False
        for i in range(len(blocks)):
            
            old = community[i]

            # 1. Potencjalni kandydaci to tylko stara społeczność i społeczności sąsiadów bloku.
            candidates = {old}
            for node in blocks[i]:
                # dodajemy społeczności sąsiadów bloku
                for neighbor in graph[node]:
                    candidates.add(community[block_of[neighbor]])

            # 2. Dla każdego kandydata przenosimy bloki i liczymy modularność 
            #    Zaczynamy od starej, żeby przy remisie blok został na miejscu.
            best = old
            best_q = calc_mod(graph, node_communities(block_of, community))
            epsilon = 1e-6  # zabezpieczenie przed błędami numerycznymi i minimalnym zyskiem
            for c in candidates:
                community[i] = c
                q = calc_mod(graph, node_communities(block_of, community))
                if q > best_q + epsilon:
                    best = c
                    best_q = q 

            # 3. Wkładamy blok do najlepszej społeczności.
            community[i] = best
            if best != old:
                moved = True
                something_changed = True

    return community, something_changed


def phase_two(blocks, community):
    # Bloki z tej samej społeczności sklejamy w jeden większy blok.
    # klucz to numer społeczności, a wartość to wszystkie wierzchołki tej społeczności.
    new_blocks = {}

    for block, block_community in zip(blocks, community):
        if block_community not in new_blocks:
            new_blocks[block_community] = set()
        # dorzucamy wszystkie wierzchołki bloku do zbioru jego społeczności
        new_blocks[block_community].update(block)

    # numery społeczności nie są już potrzebne, zostawiamy same zbiory
    return list(new_blocks.values())


def calc_mod(graph, community):
    m = sum(len(graph[node]) for node in graph) / 2
    inside = {}   # krawędzie wewnątrz społeczności (każda policzona dwa razy)
    total = {}    # suma stopni w społeczności
    for u in graph:
        c = community[u]
        total[c] = total.get(c, 0) + len(graph[u])
        for v in graph[u]:
            if community[v] == c:
                inside[c] = inside.get(c, 0) + 1
    Q = 0
    for c in total:
        Q_c = inside.get(c, 0) / (2 * m) - (total[c] / (2 * m)) ** 2    
        Q += Q_c
    return Q

def node_communities(block_of, community):
    # Zamienia "społeczność każdego bloku" na "społeczność każdego wierzchołka",
    return {node: community[block] for node, block in block_of.items()}
