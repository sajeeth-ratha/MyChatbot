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


def build_tfidf_matrix(directory):
    # Builds a matrix with one row per document and one column per word (N x M).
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

    return filenames, vocabulary, matrix, idf_scores


def least_important_words(vocabulary, idf_scores):
    # Finds words whose TF-IDF score is 0 in every document (IDF == 0).
    result = []

    for word in vocabulary:
        if idf_scores.get(word, 0) == 0:
            result.append(word)

    return result


def highest_tfidf_words(vocabulary, matrix):
    # Finds the word(s) with the highest TF-IDF value across the entire matrix.
    highest_score = 0
    highest_words = []

    for row in matrix:
        for index in range(len(row)):
            score = row[index]

            if score > highest_score:
                highest_score = score
                highest_words = [vocabulary[index]]

            elif score == highest_score and score > 0:
                if vocabulary[index] not in highest_words:
                    highest_words.append(vocabulary[index])

    return highest_score, highest_words