# This file contains functions for working with the speech files.
import os


# This dictionary associates each president's surname with their first name.
FIRST_NAMES = {
    "Chirac": "Jacques",
    "Giscard dEstaing": "Valéry",
    "Hollande": "François",
    "Macron": "Emmanuel",
    "Mitterrand": "François",
    "Sarkozy": "Nicolas"
}


def list_of_files(directory, extension=".txt"):
    # This function returns the names of all files with the requested extension.
    files_names = []

    for filename in os.listdir(directory):
        if filename.endswith(extension):
            files_names.append(filename)

    return sorted(files_names)


def extract_president_name(filename):
    # This function extracts the president's surname from a speech filename.
    name = filename.replace("Nomination_", "")
    name = name.replace(".txt", "")

    # Some presidents have more than one speech, identified by a number.
    while len(name) > 0 and name[-1].isdigit():
        name = name[:-1]

    # "Giscard_dEstaing" and "Giscard dEstaing" must give the same surname.
    return name.replace("_", " ").strip()


def get_first_name(president):
    # This function returns the first name associated with a surname.
    if president in FIRST_NAMES:
        return FIRST_NAMES[president]
    return "Unknown"


def get_presidents(directory):
    # This function returns the list of presidents without duplicates.
    presidents = []

    for filename in list_of_files(directory):
        president = extract_president_name(filename)

        if president not in presidents:
            presidents.append(president)

    return presidents


def display_presidents(directory):
    # This function displays the first name and surname of each president.
    presidents = get_presidents(directory)

    print("\nPresidents in the corpus:")

    for president in presidents:
        surname = "Giscard d’Estaing" if president == "Giscard dEstaing" else president
        print("{} {}".format(get_first_name(president), surname))

    return presidents


def create_directory(directory):
    # This function creates a directory only if it does not already exist.
    if not os.path.exists(directory):
        os.mkdir(directory)
