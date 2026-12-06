from load_stream import load_stream

def ground_truth(file_path):
    seen_pages = set()
    page_counts = {}

    for curr, count in load_stream(file_path):
        seen_pages.add(curr)
        page_counts[curr] = page_counts.get(curr, 0) + count

    return seen_pages, page_counts