# MyChatbot

A command-line chatbot that answers French-language questions by retrieving passages from eight presidential speeches by six French presidents. The project implements tokenisation, TF-IDF and cosine similarity in Python using only the standard library. It runs offline.

## Quick start

Open a terminal in the folder containing [`main.py`](main.py). Keep the supplied [`speeches/`](speeches/) folder beside it.

```bash
python3 main.py
```

On Windows, use `py -3 main.py`. The program creates or refreshes the normalised copies in [`cleaned/`](cleaned/) each time it starts. It resolves both corpus paths relative to `main.py`, so you can also run the script by its absolute path.

## Menu guide

| Main menu | Action |
| --- | --- |
| `1` | Open the corpus analysis menu. |
| `2` | Ask questions in French. Enter `back` to return to the main menu. |
| `0` | Exit. |

| Analysis option | What it shows | Result with the supplied corpus |
| --- | --- | --- |
| `1` | Presidents identified from filenames | Six unique presidents |
| `2` | Terms with zero TF-IDF in every speech | Includes `france` and `le` |
| `3` | Terms with the highest score anywhere in the TF-IDF matrix | `doit` at about 7.827 |
| `4` | Chirac’s most frequent meaningful terms across his two speeches, after stop-word removal | `france` (15) |
| `5` | Counts of the exact term `nation` by president | Chirac (7), Hollande (3), Macron (2), Mitterrand (1) |
| `6` | Presidents whose speeches contain climate or ecology keywords | Hollande (ecology), Macron (climate), Sarkozy (both) |
| `0` | Return to the main menu | |

## Example conversation

```text
Ask a question: Comment protéger le climat ?

Chatbot: Après analyse des discours, et je songe bien sûr à François Hollande, faisant oeuvre de précurseur avec l'Accord de Paris sur le climat et protégeant les Français dans un monde frappé par le terrorisme.
Keyword: climat
Source speech: Nomination_Macron.txt
Similarity: 0.049
```

The source filename identifies the speaker. In this example, Macron is speaking about Hollande. The similarity score measures word overlap weighted by TF-IDF, so it should be read as a ranking score.

## How retrieval works

```mermaid
flowchart TD
    Source["Original speeches"] --> Clean["Normalised tokens"]
    Clean --> Weights["Corpus vocabulary and TF-IDF"]
    Question["Question tokens"] --> Weights
    Weights --> Match["Rank speeches by cosine similarity"]
    Match --> Answer["Extract the first matching passage"]
    Source --> Answer
```

### 1. Prepare the corpus

The same normalisation applies to speech text and question text. It lowercases letters, folds common French accents, expands selected contractions and splits words at punctuation. For example, `L’écologie, elle-même !` becomes `le ecologie elle meme`. The cleaned corpus contains **1,645 terms** with these rules. The vocabulary and matrix dimensions are computed from the files. The assignment brief cites a reference size of 1,681.

### 2. Weight the terms

For each term, the program computes its raw count in a speech and the number of speeches that contain it.

| Quantity | Formula |
| --- | --- |
| Term frequency (TF) | Number of occurrences of term `t` in document `d` |
| Document frequency (DF) | Number of speeches that contain `t` |
| Inverse document frequency (IDF) | `log10(number of speeches / DF)` |
| Document TF-IDF | `TF(t, d) × IDF(t)` |
| Question TF-IDF | `count(t, question) × IDF(t)` using the corpus IDF |

For example, the exact token `climat` appears twice in Macron’s speech and in one of the eight speeches. Its IDF is `log10(8/1) ≈ 0.903`, its TF-IDF in that speech is about `1.806`, and its question weight is about `0.903` when the question mentions it once. The qualitative climate analysis also recognises related forms such as `climatique`.

| Use | Rows | Columns | Shape for this corpus |
| --- | --- | --- | --- |
| Part I, corpus analysis | Terms | Speeches | `1,645 × 8` |
| Part II, chatbot retrieval | Speeches | Terms | `8 × 1,645` |

### 3. Rank speeches and extract an answer

1. Build the question vector in the same sorted vocabulary order as the speech vectors. Terms outside the vocabulary contribute nothing.
2. Compare the question with every speech using `cosine(q, d) = dot(q, d) / (norm(q) × norm(d))`. The implementation returns zero if either vector has zero norm. The highest-scoring speech wins. Equal scores keep the first speech in sorted filename order.
3. Identify the highest-weight question term and find its first sentence in the original speech. If the winning speech lacks that term, use the highest-weight question term present in the speech.
4. Format the passage and print the matched keyword, original filename and cosine similarity.

## Project map

| File or directory | Responsibility |
| --- | --- |
| [`main.py`](main.py) | Prepare the corpus and start the application. |
| [`menu.py`](menu.py) | Handle the analysis and chatbot menus. |
| [`file_management.py`](file_management.py) | List files and map filenames to presidents. |
| [`text_processing.py`](text_processing.py) | Normalise text, tokenise it and write the cleaned files. |
| [`word_analysis.py`](word_analysis.py) | Count tokens and calculate statistics by president. |
| [`tfidf.py`](tfidf.py) | Calculate IDF, construct and transpose the TF-IDF matrix, and inspect its scores. |
| [`similarity.py`](similarity.py) | Compute dot products, vector norms and cosine similarity. |
| [`chatbot.py`](chatbot.py) | Vectorise questions and extract passages from the winning speech. |
| [`speeches/`](speeches/) | Original UTF-8 corpus used for answer excerpts. |
| [`cleaned/`](cleaned/) | Generated corpus used for word counts and indexing. |
| [`README.txt`](README.txt) | Plain-text instructions included with the course deliverable. |

## Checks and limitations

| Try this | Expected behaviour |
| --- | --- |
| Select `1` in the main menu, then `5` | The summary reports Chirac as the most frequent user of `nation`, with seven occurrences. |
| Ask `Comment protéger le climat ?` | The chatbot returns a passage from `Nomination_Macron.txt` with `climat` as the keyword. |
| Ask `France` | The chatbot asks for a more specific term because `france` appears in all eight speeches and has zero IDF. |
| Ask `xylophonoq` | The chatbot reports that none of the terms appears in the corpus. |

The chatbot retrieves passages by matching tokens. Paraphrases, synonyms and changes in word form can affect which speech ranks first. Climate and ecology results are keyword-based, so they can include figurative uses. The answer selection follows the first matching sentence in the chosen speech, which may omit context from surrounding sentences.
