class SentenceBuilder {
  List<String> words = [];
  String lastWord = "";
  int count = 0;

  String add(String word) {
    if (word == lastWord) {
      count++;
    } else {
      lastWord = word;
      count = 1;
    }

    if (count >= 3) {
      words.add(word);
      count = 0;
      return words.join(" ");
    }

    return "";
  }
}