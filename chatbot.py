# This file contains functions used to answer the user's questions.

import os
from text_processing import tokenize
from similarity import most_relevant_document
from word_analysis import count_words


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
    # Keep each matching term once, in the order it occurs in the question.
    return list(dict.fromkeys(word for word in tokenize(question) if word in vocabulary))


def question_tfidf_vector(question, vocabulary, idf_scores):
    # Use raw term counts and the IDF values calculated from the speeches.
    question_counts = count_words(question)
    return [question_counts.get(word, 0) * idf_scores[word] for word in vocabulary]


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


def find_first_sentence(text, keyword):
    for sentence in split_into_sentences(text):
        if keyword in tokenize(sentence):
            return sentence
    return ""


def original_speech_path(speeches_directory, cleaned_filename):
    # Cleaning keeps the source file's name, including any speech number.
    return os.path.join(speeches_directory, cleaned_filename)


def refine_response(sentence):
    # Cleans formatting, capitalises the first letter, and adds a full stop.
    sentence = sentence.strip()

    # Remove leading bullet dashes before capitalising the sentence.
    sentence = sentence.lstrip("- ").strip()
    if not sentence:
        return ""

    # Capitalise the first letter.
    sentence = sentence[0].upper() + sentence[1:]

    # Add a full stop if necessary.
    if sentence[-1] not in "!?.":
        sentence += "."

    return sentence


def generate_answer(question, speeches_directory, filenames,
                    vocabulary, matrix, idf_scores):
    question_words = find_question_words(question, idf_scores)
    if not question_words:
        return "Aucun mot de cette question ne figure dans les discours."

    question_vector = question_tfidf_vector(question, vocabulary, idf_scores)
    keyword = highest_tfidf_question_word(question_vector, vocabulary)
    if not keyword:
        return "Les mots reconnus sont communs à tous les discours. Essaie une question plus précise."

    best_filename, best_score = most_relevant_document(matrix, question_vector, filenames)
    if not best_filename or best_score <= 0:
        return "Aucun discours pertinent n'a été trouvé."

    speech_path = original_speech_path(speeches_directory, best_filename)
    with open(speech_path, "r", encoding="utf-8") as file:
        original_text = file.read()

    sentence = find_first_sentence(original_text, keyword)
    if not sentence:
        # A match on several other words can win the cosine comparison.
        # In that case use the strongest question word present in that speech.
        speech_words = set(tokenize(original_text))
        matching_vector = [
            score if word in speech_words else 0
            for word, score in zip(vocabulary, question_vector)
        ]
        keyword = highest_tfidf_question_word(matching_vector, vocabulary)
        sentence = find_first_sentence(original_text, keyword)

    if not sentence:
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
        sentence, keyword, best_filename, best_score
    )
