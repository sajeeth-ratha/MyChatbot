# This file contains functions for cleaning and tokenising text.
import os
import re
from file_management import list_of_files, create_directory


def remove_accents(text):
    # This function replaces French accented letters with normal letters.
    text = text.replace("é", "e")
    text = text.replace("è", "e")
    text = text.replace("ê", "e")
    text = text.replace("ë", "e")

    text = text.replace("à", "a")
    text = text.replace("â", "a")

    text = text.replace("ù", "u")
    text = text.replace("û", "u")
    text = text.replace("ü", "u")

    text = text.replace("ô", "o")
    text = text.replace("ö", "o")

    text = text.replace("î", "i")
    text = text.replace("ï", "i")

    text = text.replace("ç", "c")

    return text


def expand_contractions(text):
    # Expand common French contractions only at the start of a word (\b),
    # so words like "quelqu'un" are not split in the middle.
    text = re.sub(r"\bl['’]", "le ", text)
    text = re.sub(r"\bqu['’]", "que ", text)
    return text


def clean_text(text):
    # This function converts text to lowercase and removes punctuation.
    text = text.lower()

    # Remove accents.
    text = remove_accents(text)

    # Expand French contractions.
    text = expand_contractions(text)

    # Remove apostrophes, hyphens, underscores, backticks, and all punctuation.
    text = re.sub(r"[^a-z0-9\s]", " ", text)

    # Replace repeated spaces, tabs and line breaks with one space.
    text = re.sub(r"\s+", " ", text)

    return text.strip()


def tokenize(text):
    # This function cleans text and returns a list containing its words.
    cleaned_text = clean_text(text)

    if cleaned_text == "":
        return []

    return cleaned_text.split(" ")


def clean_speech_files(speeches_directory, cleaned_directory):
    # This function reads every speech, cleans it and saves a copy in cleaned/.
    create_directory(cleaned_directory)
    filenames = list_of_files(speeches_directory)

    for filename in filenames:
        source_path = os.path.join(speeches_directory, filename)
        destination_path = os.path.join(cleaned_directory, filename)

        with open(source_path, "r", encoding="utf-8") as file:
            text = file.read()

        text = clean_text(text)

        with open(destination_path, "w", encoding="utf-8") as file:
            file.write(text)

    return filenames