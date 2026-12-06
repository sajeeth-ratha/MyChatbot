# This file calculates IDF scores and builds the TF-IDF matrix.

import os
import math
from file_management import list_of_files
from word_analysis import count_words


def calculate_idf(directory):
    # Calculates IDF for every word in all documents.
    filenames = list_of_files(directory)
    document_frequency = {}

    for filename in filenames:
        path = os.path.join(directory, filename)

        with open(path, "r", encoding="utf-8") as file:
            text = file.read()

        words_in_document = count_words(text)

        for word in words_in_document:
            if word in document_frequency:
                document_frequency[word] += 1
            else:
                document_frequency[word] = 1

    number_of_documents = len(filenames)
    idf_scores = {}

    for word in document_frequency:
        frequency = document_frequency[word]
        idf_scores[word] = math.log10(number_of_documents / frequency)

    return idf_scores


def transpose_matrix(matrix):
    # Transposes a 2D list without using external libraries (Part I requirement).
    if len(matrix) == 0:
        return []

    rows = len(matrix)
    cols = len(matrix[0])
    transposed = []

    for col in range(cols):
        new_row = []
        for row in range(rows):
            new_row.append(matrix[row][col])
        transposed.append(new_row)

    return transposed


def build_tfidf_matrix(directory, *, words_as_rows=False):
    # Part I uses words as rows. Part II uses documents as rows.
    filenames = list_of_files(directory)
    idf_scores = calculate_idf(directory)

    vocabulary = sorted(idf_scores.keys())
    matrix = []

    for filename in filenames:
        path = os.path.join(directory, filename)

        with open(path, "r", encoding="utf-8") as file:
            text = file.read()

        word_counts = count_words(text)
        row = []

        for word in vocabulary:
            tf = word_counts.get(word, 0)
            tfidf = tf * idf_scores[word]
            row.append(tfidf)

        matrix.append(row)

    if words_as_rows:
        matrix = transpose_matrix(matrix)

    return filenames, vocabulary, matrix, idf_scores


def least_important_words(vocabulary, idf_scores):
    # Finds words whose TF-IDF score is 0 in every document (IDF == 0).
    result = []

    for word in vocabulary:
        if idf_scores.get(word, 0) == 0:
            result.append(word)

    return result


def highest_tfidf_words(vocabulary, matrix, *, words_as_rows=False):
    # Find the maximum score for each word, then keep every tied word.
    word_rows = matrix if words_as_rows else transpose_matrix(matrix)
    word_scores = [max(row) for row in word_rows]
    if not word_scores:
        return 0, []

    highest_score = max(word_scores)
    highest_words = [
        word for word, score in zip(vocabulary, word_scores)
        if score == highest_score
    ]
    return highest_score, highest_words
