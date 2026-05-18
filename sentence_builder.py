class SentenceBuilder:
    def __init__(self, cooldown=10, max_length=15):
        self.cooldown = cooldown
        self.max_length = max_length
        self.reset()

    def add(self, word):
        if word is None:
            return None

        if word == self.last_word:
            self.counter += 1
        else:
            self.last_word = word
            self.counter = 1

        if self.counter >= self.cooldown:
            if not self.words or self.words[-1] != word:
                self.words.append(word)

            if len(self.words) > self.max_length:
                self.words.pop(0)

            self.counter = 0
            return self.get_sentence()

        return None

    def get_sentence(self):
        return " ".join(self.words)

    def reset(self):
        self.words = []
        self.last_word = None
        self.counter = 0

    