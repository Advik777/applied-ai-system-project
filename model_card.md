# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name  

Give your model a short, descriptive name.  
Example: **VibeFinder 1.0**  

**VibeSync**

---

## 2. Intended Use  

Describe what your recommender is designed to do and who it is for. 

Prompts:  

- What kind of recommendations does it generate  
- What assumptions does it make about the user  
- Is this for real users or classroom exploration  

VibeSync is a music recommendation system that suggests songs based on how a user is feeling, not just what genre they picked from a dropdown. A user can describe their mood in plain text, like "something calm for a late night", and the system will interpret that and return the five most relevant songs from the catalog. It also lets users set explicit filters for genre, mood, energy level, and whether they prefer acoustic sounds.

The system assumes that users know roughly what they want but may not know how to express it in technical terms. It does not require any account or listening history. It was built for a classroom project at NJIT, so the catalog is small and not meant for real production use. That said, the architecture mirrors how real recommenders work, including a retrieval step, a scoring step, and a feedback loop.

---

## 3. How the Model Works  

Explain your scoring approach in simple language.  

Prompts:  

- What features of each song are used (genre, energy, mood, etc.)  
- What user preferences are considered  
- How does the model turn those into a score  
- What changes did you make from the starter logic  

Each song in the catalog has four features used for scoring: genre, mood, energy level (a number from 0 to 1), and acousticness (also 0 to 1). The user's preferences across those same four dimensions are compared against each song to produce a score between 0 and 1, where 1 means a perfect match.

Genre and mood use binary matching. If the song's genre matches the user's preferred genre, it scores 1.0 for that feature. If not, it scores 0.0. When the user leaves the genre or mood set to "any", the feature gets a neutral score of 0.5 so it does not unfairly hurt or help any song. Energy and acousticness use a Gaussian curve instead of a hard match. A song with energy very close to what the user wants scores near 1.0, and one that is far off scores closer to 0.0. This rewards closeness rather than punishing any mismatch completely.

The four feature scores are combined using weighted averaging. Genre carries 40% of the total score because it is the strongest signal for matching taste. Mood, energy, and acousticness each carry 20%. The starter logic in the CLI version used a different set of weights and ignored mood entirely during the experiment. The web app version restores all four features and makes the weights dynamic so they shift based on user feedback over time.

---

## 4. Data  

Describe the dataset the model uses.  

Prompts:  

- How many songs are in the catalog  
- What genres or moods are represented  
- Did you add or remove data  
- Are there parts of musical taste missing in the dataset  

The catalog has 17 songs stored in data/songs.csv. Each song has a title, artist, genre, mood, energy level, acousticness, tempo, valence, and danceability. For the web app, two extra columns were added to each song: context_tags (a list of keywords like "study, calm, night, focus") and description (a one-sentence summary). These two fields are what the TF-IDF retriever reads to match user queries.

The genres represented include pop, lofi, rock, ambient, jazz, synthwave, indie pop, classical, electronic, folk, rap, metal, reggae, and soul. The moods include happy, chill, intense, relaxed, focused, moody, dreamy, energetic, nostalgic, confident, aggressive, laid-back, and soulful. Most genres only have one song in the catalog, which limits diversity.

---

## 5. Strengths  

Where does your system seem to work well  

Prompts:  

- User types for which it gives reasonable results  
- Any patterns you think your scoring captures correctly  
- Cases where the recommendations matched your intuition  

The system performs best when the user's vibe text closely matches the language used in the song descriptions and context tags. For example, typing "need to focus, something calm for work" consistently surfaces Focus Flow by LoRoom as the top result, which is genuinely the most relevant song in the catalog for that input. Similarly, typing "late night drive, dark and electronic" reliably returns Night Drive Loop by Neon Echo, which is tagged with exactly those concepts.

The Gaussian energy scoring works better than a hard cutoff because it rewards songs that are close without completely throwing out songs that are slightly off. Users who set a target energy of 0.5 will get songs across a reasonable range rather than only songs that are exactly 0.5. The feedback loop also adds noticeable personalization. After a few likes and dislikes, the weights shift in a way that changes which songs appear at the top, and the shift is explained in the debug panel.

---

## 6. Limitations and Bias 

Where the system struggles or behaves unfairly. 

Prompts:  

- Features it does not consider  
- Genres or moods that are underrepresented  
- Cases where the system overfits to one preference  
- Ways the scoring might unintentionally favor some users  

The biggest limitation is catalog size. With 17 songs and most genres having only one representative, a user who selects reggae will always see the same single song no matter what else they say. This creates an unavoidable filter bubble for niche preferences. The system also does not consider tempo, danceability, valence, or lyrics at all, even though those fields exist in the data. A user who wants something danceable or something with a positive emotional tone has no way to express that preference.


---

## 7. Evaluation  

How you checked whether the recommender behaved as expected. 

Prompts:  

- Which user profiles you tested  
- What you looked for in the recommendations  
- What surprised you  
- Any simple tests or comparisons you ran  

The system was evaluated using two approaches. First, automated unit tests in tests/test_recommender.py check that the scoring function ranks the clearly best matching song first for a known user profile, and that the explanation function always returns non empty text. Both tests pass. Second, a stress test script (test_profiles.py) runs six different user profiles through the full pipeline, including a pop happy mainstream user, a metal only user, a user with all filters set to "any", a user with very low energy preference, an acoustic-only user, and one with conflicting preferences. All six returned five results without crashing.

What surprised me most was the edge case where a user sets genre to "any" and mood to "any" with no vibe text. Rather than failing, the system constructs a fallback query using the word "music" and retrieves a reasonable spread of songs. The ranking in that case is mostly driven by TF-IDF similarity, which produces results that are somewhat random but still valid. I also noticed that the Gaussian energy scoring slightly penalizes users who prefer very high or very low energy, simply because fewer songs in the catalog sit at those extremes.

---

## 8. Future Work  

Ideas for how you would improve the model next. 

Prompts:  

- Additional features or preferences  
- Better ways to explain recommendations  
- Improving diversity among the top results  
- Handling more complex user tastes  

The most impactful improvement would be expanding the catalog. Even going from 17 to 200 songs would significantly reduce the filter bubble problem and give the retriever more signal to work with. After that, adding a diversity term to the ranker would help. Right now the top 5 results can all be very similar if the query is specific. A reranking step that penalizes songs too close to an already-selected result would spread the recommendations out more.

---

## 9. Personal Reflection  

A few sentences about your experience. 

Prompts:  

- What you learned about recommender systems  
- Something unexpected or interesting you discovered  
- How this changed the way you think about music recommendation apps  

Building this project changed how I think about recommender systems in a pretty concrete way. Before, I assumed the hard part was the algorithm, the math behind matching preferences to items. After actually building it, I realized the algorithm is the easy part. The hard part is everything around it, how you retrieve candidates, how you validate inputs, how you handle edge cases, and how you surface the results in a way the user can actually trust. The scoring function is four weighted operations. The system around it is hundreds of lines.

The thing that surprised me most was how much the quality of the retrieval step matters. When the TF-IDF retriever pulls the wrong 10 songs because the user's query used vocabulary that does not appear in any song description, the scorer cannot recover from that. It can only rank what it was given. That was a good reminder that in a multi stage pipeline, each stage is a bottleneck, and the first stage determines the ceiling for everything that follows. It made me much more skeptical of music apps that claim to understand what you want but might just be matching keywords in ways that break as soon as you say something slightly unusual.
