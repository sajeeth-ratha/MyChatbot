
# This file contains functions for counting and analysing words.

import os
from file_management import list_of_files, extract_president_name
from text_processing import tokenize


# Common French words excluded from the Chirac word-frequency result.
STOP_WORDS = [
    "a", "au", "aux", "avec", "ce", "ces", "dans", "de", "des", "du",
    "elle", "en", "et", "eux", "il", "ils", "je", "la", "le", "les",
    "leur", "lui", "ma", "mais", "me", "mes", "mon", "ne", "nos",
    "notre", "nous", "on", "ou", "par", "pas", "pour", "que", "qui",
    "sa", "se", "ses", "son", "sur", "ta", "te", "tes", "toi", "ton",
    "tu", "un", "une", "vos", "votre", "vous", "y",
    "est", "sont", "etre", "ete", "ont", "avoir", "plus", "tous", "tout",
    "cette", "ces", "comme", "si", "d", "l", "j", "n", "s", "c", "qu", "doit"
]


def count_words(text):
    # This function counts how many times each word appears in a text.
    words = tokenize(text)
    counts = {}

    for word in words:
        if word in counts:
            counts[word] = counts[word] + 1
        else:
            counts[word] = 1

    return counts


def read_documents(directory):
    # This function reads the cleaned files and returns their names and texts.
    documents = []

    for filename in list_of_files(directory):
        path = os.path.join(directory, filename)

        with open(path, "r", encoding="utf-8") as file:
            text = file.read()

        documents.append((filename, text))

    return documents


def most_frequent_words_for_chirac(directory, number_of_words=None):
    # This function counts meaningful words in all Chirac speeches.
    total_counts = {}

    for filename, text in read_documents(directory):
        president = extract_president_name(filename)

        if president == "Chirac":
            for word, count in count_words(text).items():

                if word not in STOP_WORDS and len(word) > 1:
                    if word in total_counts:
                        total_counts[word] += count
                    else:
                        total_counts[word] = count

    # Sort words by frequency, from highest to lowest.
    sorted_words = sorted(
        total_counts.items(),
        key=lambda item: item[1],
        reverse=True
    )

    if number_of_words is not None:
        return sorted_words[:number_of_words]
    if not sorted_words:
        return []

    highest_count = sorted_words[0][1]
    return [(word, count) for word, count in sorted_words if count == highest_count]


def nation_usage_by_president(directory):
    # This function counts occurrences of the exact word "nation".
    totals = {}

    for filename, text in read_documents(directory):
        president = extract_president_name(filename)
        counts = count_words(text)

        if president not in totals:
            totals[president] = 0

        totals[president] += counts.get("nation", 0)

    return totals


def climate_ecology_by_president(directory):
    # This function checks whether each president mentions climate or ecology.

    climate_words = [
        "climat", "climats", "climatique", "climatiques"
    ]

    ecology_words = [
        "ecologie", "ecologies",
        "ecologique", "ecologiques",
        "environnement", "environnements",
        "environnemental", "environnementale",
        "environnementaux", "environnementales"
    ]

    results = {}

    for filename, text in read_documents(directory):
        president = extract_president_name(filename)
        words = tokenize(text)

        if president not in results:
            results[president] = {
                "climate": False,
                "ecology": False
            }

        for word in words:
            if word in climate_words:
                results[president]["climate"] = True

            if word in ecology_words:
                results[president]["ecology"] = True

    return results
