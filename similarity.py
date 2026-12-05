# This file contains the mathematical functions for cosine similarity.
import math


def dot_product(vector_a, vector_b):
    # This function multiplies corresponding values and adds the results.
    result = 0

    for index in range(len(vector_a)):
        result += vector_a[index] * vector_b[index]

    return result


def vector_norm(vector):
    # This function calculates the length of a vector.
    total = 0

    for value in vector:
        total += value * value

    return math.sqrt(total)


def cosine_similarity(vector_a, vector_b):
    # This function measures similarity between two vectors.
    numerator = dot_product(vector_a, vector_b)
    denominator = vector_norm(vector_a) * vector_norm(vector_b)

    if denominator == 0:
        return 0

    return numerator / denominator


def most_relevant_document(matrix, question_vector, filenames):
    # This function returns the document with the highest similarity score.
    best_filename = ""
    best_score = -1

    for index in range(len(matrix)):
        score = cosine_similarity(question_vector, matrix[index])

        if score > best_score:
            best_score = score
            best_filename = filenames[index]

    return best_filename, best_score
