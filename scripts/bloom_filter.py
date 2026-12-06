import hashlib

class BloomFilter:
    def __init__(self, size, num_hashes):
        if size <= 0 or num_hashes <= 0:
            raise ValueError("size와 num_hashes는 양수여야 합니다.")

        self.size = size
        self.num_hashes = num_hashes
        ## 바이트 배열 생성
        self.bits = bytearray((size + 7) // 8)

    def bloom_hash(self, item, seed):
        data = f"{seed}:{item}".encode()
        ## hashlib를 사용해 시드 기반의 결정적 해시 생성
        hex_digest = hashlib.sha256(data).hexdigest()
        hash_num = int(hex_digest, 16)

        return hash_num % self.size

    def add(self, item):
        for seed in range(self.num_hashes):
            index = self.bloom_hash(item, seed)
            byte_index = index // 8
            bit_index = index % 8
            ## 마스킹을 통한 값 변경
            self.bits[byte_index] |= 1 << bit_index

    def contains(self, item):
        for seed in range(self.num_hashes):
            index = self.bloom_hash(item, seed)
            byte_index = index // 8
            bit_index = index % 8
            mask = 1 << bit_index

            if (self.bits[byte_index] & mask) == 0:
                return False
            
        return True