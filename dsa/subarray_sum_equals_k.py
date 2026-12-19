# Title: Subarray Sum Equals K
# Topic: Arrays & Hashing
# Difficulty: Moderate
# Date: 2026-12-20
# URL: https://leetcode.com/problems/subarray-sum-equals-k/

"""
Core Idea:
- Track running prefix_sum and store counts in a hashmap (initialized with {0: 1}).
- At each element, if (prefix_sum - k) was seen before, those subarrays sum to k.
- Time: O(N), Space: O(N).
"""


def subarray_sum(nums: list[int], k: int) -> int:
    # write your solution here
    pass


if __name__ == "__main__":
    assert subarray_sum([1, 1, 1], 2) == 2
    assert subarray_sum([1, 2, 3], 3) == 2
    assert subarray_sum([1, -1, 0], 0) == 3
    assert subarray_sum([0, 0, 0], 0) == 6
    print("All tests passed!")
