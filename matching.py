from collections import deque


class AhoCorasick:
    def __init__(self, keywords):
        self.goto = [{}]
        self.fail = [0]
        self.output = [set()]
        for keyword in keywords:
            self._insert(keyword)
        self._build_fail_links()

    def _insert(self, keyword):
        node = 0
        for char in keyword:
            if char not in self.goto[node]:
                self.goto.append({})
                self.fail.append(0)
                self.output.append(set())
                self.goto[node][char] = len(self.goto) - 1
            node = self.goto[node][char]
        self.output[node].add(keyword)

    def _build_fail_links(self):
        queue = deque()
        for char, child in self.goto[0].items():
            self.fail[child] = 0
            queue.append(child)

        while queue:
            current = queue.popleft()
            for char, child in self.goto[current].items():
                queue.append(child)
                fallback = self.fail[current]
                while fallback and char not in self.goto[fallback]:
                    fallback = self.fail[fallback]
                self.fail[child] = self.goto[fallback].get(char, 0)
                if self.fail[child] != child:
                    self.output[child] |= self.output[self.fail[child]]

    def search(self, text):
        matches = {}
        node = 0
        for index, char in enumerate(text):
            while node and char not in self.goto[node]:
                node = self.fail[node]
            node = self.goto[node].get(char, 0)
            for keyword in self.output[node]:
                start = index - len(keyword) + 1
                end = index
                before_ok = start == 0 or not text[start - 1].isalnum()
                after_ok = end == len(text) - 1 or not text[end + 1].isalnum()
                if before_ok and after_ok:
                    matches.setdefault(keyword, []).append(start)
        return matches


class BoyerMoore:

    def __init__(self, pattern):
        self.pattern = pattern
        self.last = {char: i for i, char in enumerate(pattern)}

    def search_first(self, text):
        m = len(self.pattern)
        n = len(text)
        if m == 0 or m > n:
            return -1

        i = m - 1
        j = m - 1
        while i < n:
            if text[i] == self.pattern[j]:
                if j == 0:
                    return i
                i -= 1
                j -= 1
            else:
                last_occurrence = self.last.get(text[i], -1)
                i += m - min(j, 1 + last_occurrence)
                j = m - 1
        return -1

    def contains(self, text):
        return self.search_first(text) != -1


def levenshtein_distance(a, b):
    if len(a) < len(b):
        a, b = b, a

    previous_row = list(range(len(b) + 1))
    for i, char_a in enumerate(a, start=1):
        current_row = [i] + [0] * len(b)
        for j, char_b in enumerate(b, start=1):
            if char_a == char_b:
                current_row[j] = previous_row[j - 1]
            else:
                current_row[j] = 1 + min(
                    previous_row[j], current_row[j - 1], previous_row[j - 1]
                )
        previous_row = current_row

    return previous_row[len(b)]


def closest_vocabulary_term(keyword, vocabulary, max_distance=2):
    best_term, best_distance = None, max_distance + 1
    for term in vocabulary:
        if abs(len(term) - len(keyword)) > best_distance:
            continue
        distance = levenshtein_distance(keyword, term)
        if distance < best_distance:
            best_term, best_distance = term, distance
    return best_term if best_distance <= max_distance else None