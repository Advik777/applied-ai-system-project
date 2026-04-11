# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name  

Give your model a short, descriptive name.  
Example: **VibeFinder 1.0**  

SongRecommender 1.0

---

## 2. Intended Use  

Describe what your recommender is designed to do and who it is for. 

Prompts:  

- What kind of recommendations does it generate  
- What assumptions does it make about the user  
- Is this for real users or classroom exploration  

SongRecommender suggests music based on user preferences. It generates playlist style recommendations for songs with matching genre, energy, and acoustic characteristics. It assumes the user can pick a favorite genre, a target energy level, and whether they like acoustic music. This is for classroom exploration.

---

## 3. How the Model Works  

Explain your scoring approach in simple language.  

Prompts:  

- What features of each song are used (genre, energy, mood, etc.)  
- What user preferences are considered  
- How does the model turn those into a score  
- What changes did you make from the starter logic  

The model uses song features like genre, energy, and acousticness. It also has mood data, but mood is currently ignored in the scoring experiment. The scoring gives 1 point for genre match, up to 2 points for energy closeness using a Gaussian formula, and up to 1 point for acoustic match. The total is divided by 4 so scores stay between 0 and 1. Compared to starter logic, genre weight was lowered, energy weight was doubled, and mood was temporarily disabled.

---

## 4. Data  

Describe the dataset the model uses.  

Prompts:  

- How many songs are in the catalog  
- What genres or moods are represented  
- Did you add or remove data  
- Are there parts of musical taste missing in the dataset  

The catalog has 17 songs in 14 genres. It includes pop, lofi, rock, jazz, classical, ambient, electronic, rap, reggae, soul, synthwave, folk, metal, and indie pop. Moods include happy, chill, intense, relaxed, dreamy, and more. No songs were added or removed. The dataset is small and lacks broad coverage of many musical dimensions like user history, artist popularity, or full mood variety.

---

## 5. Strengths  

Where does your system seem to work well  

Prompts:  

- User types for which it gives reasonable results  
- Any patterns you think your scoring captures correctly  
- Cases where the recommendations matched your intuition  

It works well for users who like common genres such as pop and lofi. It also gives good results when the user wants a moderate energy level around 0.4 to 0.8. The system captures energy closeness correctly, and the top songs often match intuitive expectations for those cases.

---

## 6. Limitations and Bias 

Where the system struggles or behaves unfairly. 

Prompts:  

- Features it does not consider  
- Genres or moods that are underrepresented  
- Cases where the system overfits to one preference  
- Ways the scoring might unintentionally favor some users  

The system currently ignores mood even though mood is in the data. Most genres are underrepresented with only one song each, so users who like rare genres get fewer good options. Extreme energy preferences also perform poorly because the catalog is small and energy matching is strict. The scoring favors common genres and strong energy matches, which can unfairly hurt niche listeners.

---

## 7. Evaluation  

How you checked whether the recommender behaved as expected. 

Prompts:  

- Which user profiles you tested  
- What you looked for in the recommendations  
- What surprised you  
- Any simple tests or comparisons you ran  

I tested the system with several user profiles: high-energy pop, chill lofi, intense rock, happy low-energy, intense acoustic, and neutral preferences. I checked whether top results matched the requested genre, energy, and acoustic style, and I read the scoring reasons for each recommendation. I was surprised that energy weight changed rankings dramatically and that mood had no effect under the current setup. I ran test_profiles.py and python -m src.main as simple functional checks.

---

## 8. Future Work  

Ideas for how you would improve the model next. 

Prompts:  

- Additional features or preferences  
- Better ways to explain recommendations  
- Improving diversity among the top results  
- Handling more complex user tastes  

Future work would add mood back into scoring, expand the song catalog, and include more user and song features like tempo, valence, and danceability. Supporting more complex tastes and more realistic user profiles would make the model stronger.

---

## 9. Personal Reflection  

A few sentences about your experience. 

Prompts:  

- What you learned about recommender systems  
- Something unexpected or interesting you discovered  
- How this changed the way you think about music recommendation apps  

I learned that recommender systems depend heavily on how you weight each feature. It was interesting to see how removing mood and doubling energy changed the top song order. This made me realize that small changes in scoring can make a big difference in what recommendations feel right to listeners. During this project, I felt using AI was a big help, specially for writing tests to create a verification of my work.
