"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from .recommender import load_songs, recommend_songs


def main() -> None:
    songs = load_songs("data/songs.csv") 

    # Define the taste profile
    taste_profile = {
        'favorite_genre': 'pop',
        'favorite_mood': 'happy', 
        'target_energy': 0.8,
        'likes_acoustic': False
    }

    # For functional version
    user_prefs = {
        'genre': taste_profile['favorite_genre'],
        'mood': taste_profile['favorite_mood'],
        'energy': taste_profile['target_energy']
    }

    recommendations = recommend_songs(user_prefs, songs, k=5)

    print("\nTop recommendations:\n")
    for rec in recommendations:
        song, score, reasons = rec
        print(f"{song['title']} - Score: {score:.2f}")
        for reason in reasons:
            print(f"  • {reason}")
        print()


if __name__ == "__main__":
    main()
