
# search_algorithms.py
from typing import List

def kmp_search(text: str, pattern: str) -> int:
    if pattern == "":
        return 0
    # Build lps (longest prefix-suffix) array
    lps = [0] * len(pattern)
    i, j = 1, 0
    while i < len(pattern):
        if pattern[i] == pattern[j]:
            j += 1
            lps[i] = j
            i += 1
        else:
            if j != 0:
                j = lps[j-1]
            else:
                lps[i] = 0
                i += 1
    # Search
    i = j = 0
    while i < len(text):
        if text[i] == pattern[j]:
            i += 1
            j += 1
            if j == len(pattern):
                return i - j
        else:
            if j != 0:
                j = lps[j-1]
            else:
                i += 1
    return -1

def rk_search(text: str, pattern: str, base: int = 256, mod: int = 10**9+7) -> int:
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    if m > n:
        return -1
    # Precompute base^(m-1) % mod
    high = pow(base, m-1, mod)
    # Initial hashes
    htext = 0
    hpat = 0
    for i in range(m):
        htext = (htext * base + ord(text[i])) % mod
        hpat = (hpat * base + ord(pattern[i])) % mod
    # Slide
    for i in range(n - m + 1):
        if htext == hpat:
            if text[i:i+m] == pattern:
                return i
        if i < n - m:
            htext = (htext - ord(text[i]) * high) % mod
            htext = (htext * base + ord(text[i+m])) % mod
            if htext < 0:
                htext += mod
    return -1

def bm_horspool_search(text: str, pattern: str) -> int:
    # Boyer–Moore–Horspool variant (commonly accepted as Boyer–Moore family)
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    if m > n:
        return -1
    # Build shift table (bad character rule variant)
    shift = {c: m for c in set(text)}
    for i in range(m - 1):
        shift[pattern[i]] = m - 1 - i
    i = 0
    while i <= n - m:
        # Compare from end
        j = m - 1
        while j >= 0 and text[i + j] == pattern[j]:
            j -= 1
        if j < 0:
            return i
        i += shift.get(text[i + m - 1], m)
    return -1
