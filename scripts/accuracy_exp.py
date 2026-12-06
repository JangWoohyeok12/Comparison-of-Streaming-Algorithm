from load_stream import load_stream
from bloom_filter import BloomFilter
from count_min import CountMinSketch
from ground_truth import ground_truth
import argparse
from statistics import mean, median

def bloom_acc(bloom, seen_pages):
    false_positive = 0
    tested = 0
    index = 0

    while tested < 10_000:
        title = f"__absent_page_{index}__"
        index += 1

        if title in seen_pages:
            continue

        if bloom.contains(title):
            false_positive += 1
        
        tested += 1

    return false_positive, tested 

def cms_acc(cms, page_counts):
    relative_errors = []

    for title, exact_count in page_counts.items():
        estimate = cms.estimate(title)
        error = abs(estimate - exact_count) / exact_count * 100
        relative_errors.append(error)

    return mean(relative_errors), median(relative_errors)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file_path", help="TSV 파일 경로")
    args = parser.parse_args()

    seen_pages, page_counts = ground_truth(args.file_path)

    bloom = BloomFilter(size=1_000_000, num_hashes=5)
    cms = CountMinSketch(width=20_000, depth=4)

    for curr, count in load_stream(args.file_path):
        bloom.add(curr)
        cms.update(curr, count)

    false_positives, tested = bloom_acc(bloom, seen_pages)
    mean_error, median_error = cms_acc(cms, page_counts)

    print(f"Bloom Filter False Positive : {false_positives:,}/{tested:,} "
          f"({false_positives / tested:.2%})")
    print(f"Count-Min Sketch 평균 상대오차 : {mean_error:,.2f}%")
    print(f"Count-Min Sketch 중앙값 상대오차 : {median_error:,.2f}%")

if __name__ == "__main__":
    main()