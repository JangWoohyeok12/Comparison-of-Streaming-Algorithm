import argparse

def load_stream(file_path):
    with open(file_path, encoding="utf-8") as file:
        for line in file:
            prev, curr, transition_type, n = line.rstrip("\n").split("\t")
            yield curr, int(n)