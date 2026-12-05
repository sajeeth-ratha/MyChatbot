# This file contains functions used to answer the user's questions.

import os
from text_processing import tokenize
from similarity import most_relevant_document


# Common French words and conversational filler that do not describe the main topic.
QUESTION_STOP_WORDS = [
    "que", "qui", "quoi", "comment", "pourquoi", "quand", "ou",
    "le", "la", "les", "un", "une", "des", "du", "de", "a", "au", "aux",
    "en", "et", "est", "sont", "etre", "ete", "avoir", "ont",
    "ce", "ces", "cette", "se", "sa", "son", "ses", "me", "te", "moi",
    "dans", "sur", "pour", "par", "avec", "contre", "peut", "peux", "tu",
    "doit", "doivent", "faut", "fait", "faire", "plus", "tout", "tous",
    "dit", "dire", "disait", "disent",
    "parler", "parlez", "parle", "parlent",
    "on", "pense", "penser",
    "president", "presidents", "discours",
    "propos", "quel", "quelle", "quels", "quelles", "vous", "nous",
    "il", "elle", "ils", "elles", "je", "j", "l", "d", "qu", "n", "s", "c", "m", "t"
]

PRESIDENT_NAMES = [
    "chirac", "giscard", "estaing", "hollande",
    "macron", "mitterrand", "sarkozy"
]


# Question openings mapped to the beginning of the answer (Part II, step 7).
QUESTION_STARTERS = {
    "peux-tu": "Oui, bien sûr ! ",
    "peux tu": "Oui, bien sûr ! ",
    "pouvez-vous": "Oui, bien sûr ! ",
    "pouvez vous": "Oui, bien sûr ! ",
    "comment": "Après analyse des discours, ",
    "pourquoi": "Parce que ",
    "qu'est-ce que": "Voici ce que j'ai trouvé : ",
    "qu’est-ce que": "Voici ce que j'ai trouvé : ",
    "quel": "Voici ce que j'ai trouvé : ",
    "quelle": "Voici ce que j'ai trouvé : ",
}


def find_starter(question):
    # Returns the answer opening that matches the way the question starts.
    lowered = question.lower().strip()
    for opening in QUESTION_STARTERS:
        if lowered.startswith(opening):
            return QUESTION_STARTERS[opening]
    return ""


def find_question_words(question, vocabulary):
    # Keeps meaningful words from the question that also exist in the speech vocabulary.
    question_tokens = tokenize(question)
    question_words = []

    for word in question_tokens:
        if (word in vocabulary
                and word not in QUESTION_STOP_WORDS
                and word not in question_words):
            question_words.append(word)

    return question_words


def is_off_topic(question, vocabulary):
    # Rejects questions where fewer than half of the non-president content words
    # exist in the corpus (e.g. "Qui a gagné la coupe du monde de football ?").
    content = [
        w for w in tokenize(question)
        if w not in QUESTION_STOP_WORDS and w not in PRESIDENT_NAMES
    ]
    if len(content) == 0:
        return True
    known = [w for w in content if w in vocabulary]
    return len(known) * 2 < len(content)


def question_tfidf_vector(question, vocabulary, idf_scores):
    # Creates a TF-IDF vector for the question using meaningful words only.
    question_counts = {}
    words = tokenize(question)

    for word in words:
        if (word in vocabulary
                and word not in QUESTION_STOP_WORDS):
            if word in question_counts:
                question_counts[word] += 1
            else:
                question_counts[word] = 1

    question_vector = []

    for word in vocabulary:
        tf = question_counts.get(word, 0)
        idf = idf_scores.get(word, 0)
        question_vector.append(tf * idf)

    return question_vector


def highest_tfidf_question_word(question_vector, vocabulary):
    # Returns the word with the highest TF-IDF score in the question vector.
    if len(question_vector) == 0:
        return ""

    best_index = 0
    for index in range(len(question_vector)):
        if question_vector[index] > question_vector[best_index]:
            best_index = index

    if question_vector[best_index] == 0:
        return ""

    return vocabulary[best_index]


def split_into_sentences(text):
    # Splits text on full stops while protecting abbreviations like "M.".
    protected = text.replace("M.", "M_DOT")
    raw_sentences = protected.split(".")
    sentences = []

    for sentence in raw_sentences:
        cleaned = sentence.replace("M_DOT", "M.").strip()
        # Ignore stray punctuation-only fragments (e.g. trailing quote after a period).
        if len(tokenize(cleaned)) > 0:
            sentences.append(cleaned)

    return sentences


def find_best_sentence(text, question_words, idf_scores, keyword=""):
    # Finds the best sentence containing the highest TF-IDF keyword (Part II, step 6),
    # breaking ties using the weighted score of all matched question words.
    sentences = split_into_sentences(text)

    if keyword != "":
        keyword_sentences = [
            s for s in sentences if keyword in tokenize(s)
        ]
        if len(keyword_sentences) > 0:
            sentences = keyword_sentences

    best_sentence = ""
    highest_score = -1
    highest_count = -1

    for sentence in sentences:
        sentence_words = tokenize(sentence)
        sentence_score = 0
        matching_count = 0

        for word in question_words:
            if word in sentence_words:
                sentence_score += idf_scores.get(word, 0) or 0.01
                matching_count += 1

        if (sentence_score > highest_score
                or (sentence_score == highest_score
                    and matching_count > highest_count)):
            highest_score = sentence_score
            highest_count = matching_count
            best_sentence = sentence

    return best_sentence


def refine_response(sentence):
    # Cleans formatting, capitalises the first letter, and adds a full stop.
    sentence = sentence.strip()

    if sentence == "":
        return ""

    # Remove a leading bullet dash if present.
    if sentence.startswith("-"):
        sentence = sentence[1:].strip()

    # Capitalise the first letter.
    sentence = sentence[0].upper() + sentence[1:]

    # Add a full stop if necessary.
    if sentence[-1] not in "!?.":
        sentence += "."

    return sentence


def search_all_speeches(speeches_directory, filenames, question_words,
                        idf_scores, keyword=""):
    # Fallback used when every question word appears in all speeches (IDF = 0):
    # searches across every speech file to find the best matching sentence.
    best_sentence, best_file, best_score = "", "", -1

    for filename in filenames:
        path = os.path.join(speeches_directory, filename)
        with open(path, "r", encoding="utf-8") as file:
            text = file.read()

        candidate = find_best_sentence(text, question_words, idf_scores, keyword)
        if candidate != "":
            words = tokenize(candidate)
            score = sum(
                (idf_scores.get(w, 0) or 0.01)
                for w in question_words if w in words
            )
            if score > best_score:
                best_sentence, best_file, best_score = candidate, filename, score

    return best_sentence.strip(), best_file


def generate_answer(question, speeches_directory, filenames,
                    vocabulary, matrix, idf_scores):
    # Selects the most relevant speech and extracts a relevant sentence.
    question_words = find_question_words(question, vocabulary)

    if len(question_words) == 0:
        return "Je n'ai pas compris : aucun mot important de ta question n'apparaît dans les discours."

    if is_off_topic(question, vocabulary):
        return "Je ne sais pas répondre : ces sujets ne sont pas dans les discours."

    question_vector = question_tfidf_vector(question, vocabulary, idf_scores)
    keyword = highest_tfidf_question_word(question_vector, vocabulary)

    best_filename, best_score = most_relevant_document(
        matrix, question_vector, filenames
    )

    if best_filename == "" or best_score <= 0:
        # All question words appear in all 8 speeches (IDF = 0).
        sentence, best_filename = search_all_speeches(
            speeches_directory, filenames, question_words, idf_scores, keyword
        )
        best_score = 0
    else:
        speech_path = os.path.join(speeches_directory, best_filename)
        with open(speech_path, "r", encoding="utf-8") as file:
            original_text = file.read()
        sentence = find_best_sentence(
            original_text, question_words, idf_scores, keyword
        )

    if sentence == "":
        return "Aucune phrase correspondante n'a été trouvée."

    sentence = " ".join(sentence.split())      # remove line breaks
    sentence = sentence.replace(" - ", " ")    # clean bullet dashes inside merged lines
    sentence = refine_response(sentence)

    starter = find_starter(question)
    if starter:
        # Lowercase the sentence's first letter only when continuing a clause.
        if starter.endswith(", ") or starter == "Parce que ":
            sentence = starter + sentence[0].lower() + sentence[1:]
        else:
            sentence = starter + sentence

    return "{}\nKeyword: {}\nSource speech: {}\nSimilarity: {:.3f}".format(
        sentence, keyword or "-", best_filename, best_score
    )