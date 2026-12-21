import os
import random
import time
from SNARS_P10 import louvain, calc_mod

DATA_DIR = "competition"
GROUP = "PIOTR"

def read_graph(path):
    rows = [line.strip().split(",") for line in open(path) if line.strip()]

    if not rows[0][-1].strip().replace(".", "").isdigit():
        rows = [row[1:] for row in rows[1:]]

    graph = {i + 1: set() for i in range(len(rows))}
    for i, row in enumerate(rows):
        for j, value in enumerate(row):
            if float(value) != 0 and i != j:
                graph[i + 1].add(j + 1)
                graph[j + 1].add(i + 1)
    return graph


def main():
    out_dir = os.path.join("results", GROUP)
    os.makedirs(out_dir, exist_ok=True)
    lines = []

    for name in sorted(os.listdir(DATA_DIR)):
        # Louvain is an algorithm for an unknown number of communities
        if "UNC" not in name:
            continue
        graph = read_graph(os.path.join(DATA_DIR, name))

        start = time.time()
        community = louvain(graph)
        elapsed = time.time() - start

        # add 1 because the competition requires communities numbered from 1
        with open(os.path.join(out_dir, name), "w") as f:
            for v in sorted(community):
                f.write(f"{v}, {community[v] + 1}\n")

        lines.append(f"{name}, {elapsed:.4f}")
        print(name, len(set(community.values())), "communities", f"{elapsed:.2f} s")

    with open(os.path.join(out_dir, "description.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()