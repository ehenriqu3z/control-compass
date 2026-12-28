import re
import json
import math
from functools import cache


def tokenize(text):
    return re.findall(r"[a-z]{2}-\d+(?:\(\d+\))?|[a-z0-9]+", text.lower())


controls = json.load(open("data/controls.json"))
by_id = {control["id"]: control for control in controls}


def get_words(control):
    text = control["id"] + " " + control["title"] + " " + control["statement"]
    return set(tokenize(text))


all_words = [get_words(control) for control in controls]


@cache
def word_weight(word):
    count = sum(word in words for words in all_words)
    if count == 0:
        return 0
    return math.log(len(controls) / count)


def score(question, control):
    words = get_words(control)
    return sum(word_weight(word) for word in tokenize(question) if word in words)


word_lists = [
    tokenize(c["id"] + " " + c["title"] + " " + c["statement"]) for c in controls
]
average_length = sum(len(words) for words in word_lists) / len(word_lists)


def bm25(question, control):
    words = tokenize(
        control["id"] + " " + control["title"] + " " + control["statement"]
    )
    length = 0.25 + 0.75 * len(words) / average_length
    total = 0
    for word in tokenize(question):
        repeats = words.count(word)
        total += word_weight(word) * repeats * 2.5 / (repeats + 1.5 * length)
    return total


def search(question, top=5):
    ranked = sorted(controls, key=lambda c: bm25(question, c), reverse=True)
    return ranked[:top]
