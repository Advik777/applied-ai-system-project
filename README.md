# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

Replace this paragraph with your own summary of what your version does.

---

## How The System Works

Explain your design in plain language.
Each song uses 10 attributes, but my scoring system considers 4 key features.

Some prompts to answer:

- What features does each `Song` use in your system
Genre, mood, energy, acousticness.
- What information does your `UserProfile` store
The user is defined by 4 preferences:
favorite_genre, favorite_mood, target_energy, likes_acoustic
- How does your `Recommender` compute a score for each song
It scores each of the 4 features individually.
For genre and mood, it's binary: 1.0 if the song matches the user's preference, 0.0 if it doesn't. The system overprioretizes genre for better long term results. For energy and acousticness, it uses a Gaussian curve that rewards closeness. A song with energy exactly matching the user's target gets nearly 1.0, while a song that's very different gets close to 0.0. Then it combines these 4 scores into one number using a weighted average. Genre is weighted at 40% because it is most important, while mood, energy, and acousticness each get 20%. This produces a final score between 0 and 1 where 1 means perfect match for this user.
- How do you choose which songs to recommend
Once every song has a score, the system simply sorts them from highest to lowest score and returns the top songs for the user. The song at the top of the list is the best recommendation, and so on down the line.

You can include a simple diagram or bullet list if helpful.

flowchart 
    A[CSV file: songs.csv]
    B[load_songs()\nread rows and convert fields]
    C[Song list\n(each song as a dict)]
    D[user_prefs / taste_profile]
    E[recommend_songs()\nfor each song:]
    E1[calculate genre_score\ncalculate mood_score\ncalculate energy_score]
    E2[combine scores\ninto weighted total_score]
    F[collect (song, score, explanation)]
    G[sort songs by score descending]
    H[return top-k ranked recommendations]

    A --> B --> C
    D --> E
    C --> E
    E --> E1 --> E2 --> F --> G --> H

---

## Implementation screenshot

![screenshot of the terminal output showing the recommendations (song titles, scores, and reasons)](images/ss.png)

## Stress Test with Diverse Profiles screenshots 
![screenshot of the terminal output showing test case recommendations](images/ss2.1.png)
![screenshot of the terminal output showing test case recommendations](images/ss2.2.png)
![screenshot of the terminal output showing test case recommendations](images/ss2.3.png)
![screenshot of the terminal output showing test case recommendations](images/ss2.4.png)
![screenshot of the terminal output showing test case recommendations](images/ss2.5.png)
![screenshot of the terminal output showing test case recommendations](images/ss2.6.png)

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Experiments You Tried

Use this section to document the experiments you ran. For example:

- What happened when you changed the weight on genre from 2.0 to 0.5
- What happened when you added tempo or valence to the score
- How did your system behave for different types of users

I experimented with changing the scoring weights to see how it affects recommendations. Originally, genre was weighted at 2.0 points, mood at 1.0, energy at 1.0, and acousticness at 1.0. I halved the genre weight to 1.0 and doubled the energy weight to 2.0, which made energy matching much more important than genre. I also temporarily commented out mood scoring to see how recommendations change without mood consideration. The results showed that energy became the dominant factor, and rare genre preferences got fewer good matches. I tested with 6 different user profiles including mainstream and edge cases to observe how the system handles various preferences.

---

## Limitations and Risks

Summarize some limitations of your recommender.

Examples:

- It only works on a tiny catalog
- It does not understand lyrics or language
- It might over favor one genre or mood

You will go deeper on this in your model card.

The recommender has several limitations due to its small catalog of only 17 songs. Most genres have just one song, creating filter bubbles where users with rare genre preferences get poor recommendations. The Gaussian energy scoring heavily penalizes extreme preferences like very high or low energy, limiting options for those users. Mood is currently ignored in the experiment, which removes an important dimension of user taste. The system could be unfair in real use by favoring common genres and moderate energy levels while systematically under-serving niche preferences.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this


---

## 7. `model_card_template.md`

Combines reflection and model card framing from the Module 3 guidance. :contentReference[oaicite:2]{index=2}  

```markdown
# 🎧 Model Card - Music Recommender Simulation

## 1. Model Name

Give your recommender a name, for example:

> VibeFinder 1.0

---

## 2. Intended Use

- What is this system trying to do
- Who is it for

Example:

> This model suggests 3 to 5 songs from a small catalog based on a user's preferred genre, mood, and energy level. It is for classroom exploration only, not for real users.

---

## 3. How It Works (Short Explanation)

Describe your scoring logic in plain language.

- What features of each song does it consider
- What information about the user does it use
- How does it turn those into a number

Try to avoid code in this section, treat it like an explanation to a non programmer.

---

## 4. Data

Describe your dataset.

- How many songs are in `data/songs.csv`
- Did you add or remove any songs
- What kinds of genres or moods are represented
- Whose taste does this data mostly reflect

---

## 5. Strengths

Where does your recommender work well

You can think about:
- Situations where the top results "felt right"
- Particular user profiles it served well
- Simplicity or transparency benefits

---

## 6. Limitations and Bias

Where does your recommender struggle

Some prompts:
- Does it ignore some genres or moods
- Does it treat all users as if they have the same taste shape
- Is it biased toward high energy or one genre by default
- How could this be unfair if used in a real product

---

## 7. Evaluation

How did you check your system

Examples:
- You tried multiple user profiles and wrote down whether the results matched your expectations
- You compared your simulation to what a real app like Spotify or YouTube tends to recommend
- You wrote tests for your scoring logic

You do not need a numeric metric, but if you used one, explain what it measures.

---

## 8. Future Work

If you had more time, how would you improve this recommender

Examples:

- Add support for multiple users and "group vibe" recommendations
- Balance diversity of songs instead of always picking the closest match
- Use more features, like tempo ranges or lyric themes

---

## 9. Personal Reflection

A few sentences about what you learned:

- What surprised you about how your system behaved
- How did building this change how you think about real music recommenders
- Where do you think human judgment still matters, even if the model seems "smart"

