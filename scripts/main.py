from load_stream import load_stream
from bloom_filter import BloomFilter
from count_min import CountMinSketch
from ground_truth import ground_truth
import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file_path", help="TSV 파일 경로")
    parser.add_argument("--title", default="문화방송", help="조회할 문서명")
    args = parser.parse_args()

    seen_pages, page_counts = ground_truth(args.file_path)

    bloom = BloomFilter(size=1_000_000, num_hashes=5)
    cms = CountMinSketch(width=10_000, depth=4)

    for curr, count in load_stream(args.file_path):
        bloom.add(curr)
        cms.update(curr, count)

    title = args.title
    print(f"조회할 문서 : {title}")
    print("Bloom Filter", title in seen_pages, bloom.contains(title))
    print("CountMin Sketch", page_counts.get(title, 0), cms.estimate(title))

if __name__ == "__main__":
    main()