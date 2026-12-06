import hashlib

class CountMinSketch:
    def __init__(self, width, depth):
        self.width = width
        self.depth = depth

        if width <= 0 or depth <= 0:
            raise ValueError("width와 depth는 양수여야 합니다.")

        self.table = [[0] * width for _ in range(depth)]

    def countmin_hash(self, item, seed):
        data = f"{seed}:{item}".encode()
        ## hashlib를 사용해 시드 기반의 결정적 해시 생성
        hex_digest = hashlib.sha256(data).hexdigest()
        hash_num = int(hex_digest, 16)

        return hash_num % self.width

    def update(self, item, count=1):
        for seed in range(self.depth):
            index = self.countmin_hash(item, seed)
            self.table[seed][index] += count

    def estimate(self, item):
        estimates = []
        for seed in range(self.depth):
            index = self.countmin_hash(item, seed)
            estimates.append(self.table[seed][index])

        return min(estimates)