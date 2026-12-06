My First Chatbot
Python for Databases

Run the project
---------------
1. Install Python 3 if it is not already available.
2. Keep the eight supplied .txt files in speeches/ beside main.py.
3. Open a terminal in the project directory and run python3 main.py.
   On Windows, run py -3 main.py. No packages need to be installed.

The program creates or refreshes the cleaned/ copies when it starts.
The original speeches remain in speeches/ and provide the answer excerpts.

Using the menus
---------------
1. Corpus analysis. Choose options 1-6 to list the six presidents, find
   words whose TF-IDF scores are all zero, find the highest-scoring
   words, find Chirac's most frequent meaningful words, count exact
   mentions of "nation", or identify climate and ecology mentions.
   Enter 0 to return to the main menu.
2. Chatbot. Ask a question in French, for example "Que dit Macron au
   sujet du climat ?" The answer includes an excerpt, its keyword,
   the source filename and the cosine similarity. Enter back to return.
0. Exit.

Programs
--------
main.py             Prepares the corpus, builds both matrix layouts and
                    starts the main menu.
menu.py             Runs the corpus analysis and chatbot menus.
file_management.py  Lists files and identifies presidents from filenames.
text_processing.py  Cleans the speeches and tokenises text consistently.
word_analysis.py    Counts words and implements the president-specific
                    analyses.
tfidf.py            Computes IDF and TF-IDF matrices and analyses scores.
similarity.py       Calculates dot products, vector norms and cosine
                    similarity, then identifies the most relevant speech.
chatbot.py          Builds the question vector, finds an excerpt in the
                    original speech and formats the answer.

How answers are selected
------------------------
TF is the raw count of a word. IDF is log10(number of speeches / number
of speeches containing the word). Cleaning includes lowercase conversion,
punctuation removal, accent folding and expansion of common contractions.
The vocabulary size is calculated from the cleaned files. The supplied
corpus yields 1,645 terms after accent folding, contraction expansion and
punctuation splitting. The brief's 1,681 is a reference count. Part I uses
one row per term. Part II uses one row per speech.

The chatbot counts every question term found in the corpus. It uses
cosine similarity to select a speech and returns the first full-stop-
delimited passage that contains the highest-weight question term. If
that term is absent from the selected speech, it uses the highest-weight
question term present there. If all recognized terms have zero weight,
ask again with a more specific term. The excerpts come from the supplied
speeches, so questions outside their subject matter can have poor matches.
