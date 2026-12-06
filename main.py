# This is the main file. It prepares the corpus and starts the menus.

import os
from text_processing import clean_speech_files
from tfidf import build_tfidf_matrix, transpose_matrix
from menu import analysis_menu, chatbot_menu


# Get the path of the folder where main.py is saved.
BASE_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
SPEECHES_DIRECTORY = os.path.join(BASE_DIRECTORY, "speeches")
CLEANED_DIRECTORY = os.path.join(BASE_DIRECTORY, "cleaned")


def main():
    # This function prepares the speech files and launches the application.

    if not os.path.exists(SPEECHES_DIRECTORY):
        print("The speeches folder was not found.")
        return

    print("Preparing the presidential speeches...")

    cleaned_files = clean_speech_files(
        SPEECHES_DIRECTORY,
        CLEANED_DIRECTORY
    )

    if not cleaned_files:
        print("No speech files were found.")
        return

    filenames, vocabulary, word_matrix, idf_scores = build_tfidf_matrix(
        CLEANED_DIRECTORY, words_as_rows=True
    )
    document_matrix = transpose_matrix(word_matrix)

    print("{} speech files loaded.".format(len(filenames)))
    print("{} unique words found.".format(len(vocabulary)))

    choice = ""

    while choice != "0":
        print("\nMY PRESIDENTIAL SPEECH CHATBOT")
        print("1. Part I - Corpus analysis")
        print("2. Part II - Ask the chatbot")
        print("0. Exit")

        choice = input("Your choice: ")

        if choice == "1":
            analysis_menu(
                SPEECHES_DIRECTORY,
                CLEANED_DIRECTORY,
                vocabulary,
                word_matrix,
                idf_scores
            )

        elif choice == "2":
            chatbot_menu(
                SPEECHES_DIRECTORY,
                filenames,
                vocabulary,
                document_matrix,
                idf_scores
            )

        elif choice == "0":
            print("Goodbye!")

        else:
            print("Invalid choice. Please try again.")


# Run main() only when this file is executed directly.
if __name__ == "__main__":
    main()
