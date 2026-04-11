"""
Test script demonstrating the recommender system with diverse user profiles.

Includes:
- 3 mainstream profiles: High-Energy Pop, Chill Lofi, Deep Intense Rock
- 3 edge case / adversarial profiles with conflicting preferences
- Results showing how scoring logic handles each scenario
"""

from src.recommender import load_songs, recommend_songs

# Load the song catalog
songs = load_songs("data/songs.csv")

# Define user profiles
profiles = {
    # === Mainstream Profiles ===
    "High-Energy Pop": {
        'genre': 'pop',
        'mood': 'happy',
        'energy': 0.9,
        'likes_acoustic': False,
        'description': 'User wants upbeat, produced pop music with high energy and happy vibes.'
    },
    
    "Chill Lofi": {
        'genre': 'lofi',
        'mood': 'chill',
        'energy': 0.3,
        'likes_acoustic': True,
        'description': 'User prefers low-energy, acoustic lofi music for relaxation and focus.'
    },
    
    "Deep Intense Rock": {
        'genre': 'rock',
        'mood': 'intense',
        'energy': 0.85,
        'likes_acoustic': False,
        'description': 'User wants intense rock music with high energy and aggressive production.'
    },
    
    # === Edge Cases / Adversarial Profiles ===
    "Contradictory: Happy + Low Energy": {
        'genre': 'pop',
        'mood': 'happy',
        'energy': 0.2,  # CONFLICT: happy mood typically pairs with higher energy
        'likes_acoustic': True,
        'description': 'Edge case: User wants happy mood BUT very low energy. Can the recommender balance this?'
    },
    
    "Contradictory: Intense + Acoustic": {
        'genre': 'ambient',
        'mood': 'intense',  # CONFLICT: intense mood + acoustic + low-energy ambient genre
        'energy': 0.4,
        'likes_acoustic': True,
        'description': 'Edge case: User wants intense mood with acoustic sound. Unusual combination—tests if recommender can find creative matches.'
    },
    
    "Extreme Outlier: Everything Neutral": {
        'genre': 'jazz',
        'mood': 'relaxed',
        'energy': 0.5,  # Middle of the range
        'likes_acoustic': True,
        'description': 'Edge case: User has neutral, middle-ground preferences. Few songs will match perfectly on all dimensions.'
    },
}

# Run recommendations for each profile
print("=" * 100)
print("MUSIC RECOMMENDER SYSTEM - USER PROFILE TESTING")
print("=" * 100)

for profile_name, profile_dict in profiles.items():
    description = profile_dict.pop('description')
    
    print(f"\n{'='*100}")
    print(f"PROFILE: {profile_name}")
    print(f"{'='*100}")
    print(f"Description: {description}")
    print(f"\nPreferences:")
    print(f"  • Genre: {profile_dict['genre']}")
    print(f"  • Mood: {profile_dict['mood']}")
    print(f"  • Target Energy: {profile_dict['energy']:.1f}")
    print(f"  • Acoustic: {'Yes' if profile_dict['likes_acoustic'] else 'No (Electronic)'}")
    
    # Generate recommendations
    recommendations = recommend_songs(profile_dict, songs, k=5)
    
    print(f"\nTop 5 Recommendations:")
    print("-" * 100)
    
    for rank, (song, score, reasons) in enumerate(recommendations, 1):
        print(f"\n{rank}. {song['title']} by {song['artist']}")
        print(f"   Overall Score: {score:.2f}")
        for reason in reasons:
            print(f"   {reason}")

print(f"\n{'='*100}")
print("END OF PROFILE TESTING")
print("=" * 100)

print("\n" + "=" * 100)
print("ANALYSIS & OBSERVATIONS")
print("=" * 100)
print("""
Mainstream Profiles:
- High-Energy Pop: Should strongly prefer pop songs with high energy (Sunrise City, Gym Hero)
- Chill Lofi: Should prefer lofi songs with low energy and acoustic production
- Deep Intense Rock: Should prioritize rock/synthwave with intense mood and high energy

Edge Cases / Adversarial Profiles:
1. Happy + Low Energy (CONTRADICTION):
   - Happy mood favors pop/indie pop (scores +1.0 for mood)
   - BUT low energy (0.2) conflicts with happy songs (which tend toward 0.7+)
   - Gaussian penalty kicks in: songs like Gym Hero (0.93 energy) score poorly on energy
   - OBSERVATION: Can recommender find happy-but-mellow songs? (Limited catalog)
   
2. Intense + Acoustic (CONFLICT):
   - Intense mood is rare and typically electronic (rock, synthwave)
   - Acoustic preference (1.0) conflicts with electronic genres
   - Genre (ambient) + Mood (intense) + Acoustic (True) = triple mismatch
   - OBSERVATION: No songs in catalog match this triple constraint well
   - Expected: Low scores across the board; recommender returns "best of bad options"
   
3. Neutral Everything (Edge Case):
   - Jazz + Relaxed + 0.5 energy + Acoustic = middle-of-road preferences
   - Only 1 jazz song in catalog (Coffee Shop Stories)
   - Genre mismatch (-2.0) heavily penalizes most songs
   - OBSERVATION: Single genre preference (jazz) with small catalog = limited matches

System Behavior Under Edge Cases:
- Genre weight (2x) dominates: conflicting mood/energy cannot overcome genre mismatch
- Gaussian tolerance (σ=0.2) handles small deviations but penalizes large ones
- The recommender does NOT "trick" easily—contradictions show up as lower scores
- Adversarial profiles reveal the algorithm's biases and limitations
""")
