
# This file displays the menus and calls the analysis/chatbot functions.

from file_management import display_presidents
from word_analysis import (
    most_frequent_words_for_chirac,
    nation_usage_by_president,
    climate_ecology_by_president
)
from tfidf import least_important_words, highest_tfidf_words
from chatbot import generate_answer


def analysis_menu(speeches_directory, cleaned_directory,
                  vocabulary, word_matrix, idf_scores):
    # This function displays the Part I analysis menu.

    choice = ""

    while choice != "0":
        print("\nPART I - CORPUS ANALYSIS")
        print("1. Display presidents")
        print("2. Display least important words")
        print("3. Display word(s) with highest TF-IDF")
        print("4. Most frequent words used by Chirac")
        print("5. Presidents mentioning Nation")
        print("6. Presidents discussing climate or ecology")
        print("0. Return to main menu")

        choice = input("Your choice: ")

        if choice == "1":
            display_presidents(speeches_directory)

        elif choice == "2":
            words = least_important_words(vocabulary, idf_scores)
            print("Least important words: {}".format(words))

        elif choice == "3":
            score, words = highest_tfidf_words(vocabulary, word_matrix, words_as_rows=True)
            print("Highest TF-IDF: {}".format(score))
            print("Word(s): {}".format(words))

        elif choice == "4":
            results = most_frequent_words_for_chirac(cleaned_directory)
            print("Most frequent words in Chirac's speeches:")

            for word, count in results:
                print("{}: {}".format(word, count))

        elif choice == "5":
            results = nation_usage_by_president(cleaned_directory)
            print("Occurrences of 'nation':")

            for president, count in results.items():
                if count:
                    print("{}: {}".format(president, count))

            top = max(results.values(), default=0)
            if top:
                names = [p for p in results if results[p] == top]
                print("Most often: {} ({} times)".format(", ".join(names), top))
            else:
                print("No president used the word 'nation'.")

        elif choice == "6":
            results = climate_ecology_by_president(cleaned_directory)
            print("Climate/ecology mentions:")

            mentions = []
            for president, topics in results.items():
                labels = [topic for topic, mentioned in topics.items() if mentioned]
                if labels:
                    mentions.append("{}: {}".format(president, " and ".join(labels)))
            print("\n".join(mentions) or "No president mentioned climate or ecology.")

        elif choice == "0":
            print("Returning to main menu...")

        else:
            print("Invalid choice. Please try again.")


def chatbot_menu(speeches_directory, filenames, vocabulary,
                 matrix, idf_scores):
    # This function repeatedly asks questions until the user types back.

    print("\nPART II - CHATBOT")
    print("Ask questions about the French presidential speeches.")
    print("Type 'back' to return to the main menu.")

    question = ""

    while question.lower() != "back":
        question = input("\nAsk a question: ").strip()

        if question.lower() == "back":
            print("Returning to main menu...")

        elif question == "":
            print("Please enter a question.")

        else:
            answer = generate_answer(
                question,
                speeches_directory,
                filenames,
                vocabulary,
                matrix,
                idf_scores
            )

            print("\nChatbot: {}".format(answer))
