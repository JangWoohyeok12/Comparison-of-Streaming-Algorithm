from load_stream import load_stream
from bloom_filter import BloomFilter
from count_min import CountMinSketch
import argparse
import tracemalloc

def bloom_mem_measure(file_path):
    tracemalloc.start()
    try:
        bloom = BloomFilter(size=1_000_000, num_hashes=5)
        for curr, _ in load_stream(file_path):
            bloom.add(curr)

        _, peak_bytes = tracemalloc.get_traced_memory()
        return peak_bytes

    finally:
        tracemalloc.stop()

def cms_mem_measure(file_path):
    tracemalloc.start()
    try:
        cms = CountMinSketch(width=20_000, depth=4)
        for curr, count in load_stream(file_path):
            cms.update(curr, count)

        _, peak_bytes = tracemalloc.get_traced_memory()
        return peak_bytes

    finally:
        tracemalloc.stop()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file_path", help="TSV 파일 경로")
    args = parser.parse_args()

    bloom_peak = bloom_mem_measure(args.file_path)
    cms_peak = cms_mem_measure(args.file_path)

    print(f"Bloom Filter 최대 메모리 : {bloom_peak / 1024:,.2f} KiB")
    print(f"Count-Min Sketch 최대 메모리 : {cms_peak / 1024:,.2f} KiB")

if __name__ == "__main__":
    main()