from load_stream import load_stream
from bloom_filter import BloomFilter
from count_min import CountMinSketch
import argparse
from time import perf_counter

def bloom_time_measure(file_path):
    bloom = BloomFilter(size=1_000_000, num_hashes=5)
    row_count = 0
    start = perf_counter()
    
    for curr, _ in load_stream(file_path):
        bloom.add(curr)
        row_count += 1
    
    return row_count, perf_counter() - start

def cms_time_measure(file_path):
    cms = CountMinSketch(width=20_000, depth=4)
    row_count = 0
    start = perf_counter()

    for curr, count in load_stream(file_path):
        cms.update(curr, count)
        row_count += 1

    return row_count, perf_counter() - start

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file_path", help="TSV 파일 경로")
    args = parser.parse_args()

    bloom_rows, bloom_elapsed = bloom_time_measure(args.file_path)
    cms_rows, cms_elapsed = cms_time_measure(args.file_path)

    print(f"Bloom Filter : {bloom_rows:,}행, {bloom_elapsed:.3f}초, "
          f"{bloom_rows / bloom_elapsed:,.0f}행/초")
    print(f"Count-Min Sketch : {cms_rows:,}행, {cms_elapsed:.3f}초, "
          f"{cms_rows / cms_elapsed:,.0f}행/초")

if __name__ == "__main__":
    main()