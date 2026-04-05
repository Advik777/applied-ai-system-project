from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import csv
import math

@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool

class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        self.songs = songs

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        scored_songs = []
        sigma = 0.2
        sigma_sq = sigma ** 2
        
        for song in self.songs:
            genre_score = 1.0 if song.genre == user.favorite_genre else 0.0
            mood_score = 1.0 if song.mood == user.favorite_mood else 0.0
            energy_diff = song.energy - user.target_energy
            energy_score = math.exp(-energy_diff**2 / (2 * sigma_sq))
            acoustic_target = 1.0 if user.likes_acoustic else 0.0
            acoustic_diff = song.acousticness - acoustic_target
            acoustic_score = math.exp(-acoustic_diff**2 / (2 * sigma_sq))
            
            total_score = (2 * genre_score + mood_score + energy_score + acoustic_score) / 5
            
            scored_songs.append((song, total_score))
        
        # Sort by score descending
        scored_songs.sort(key=lambda x: x[1], reverse=True)
        
        return [song for song, score in scored_songs[:k]]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        genre_match = "matches" if song.genre == user.favorite_genre else "does not match"
        mood_match = "matches" if song.mood == user.favorite_mood else "does not match"
        energy_diff = abs(song.energy - user.target_energy)
        acoustic_pref = "acoustic" if user.likes_acoustic else "non-acoustic"
        acoustic_diff = abs(song.acousticness - (1.0 if user.likes_acoustic else 0.0))
        
        return f"This song {genre_match} your favorite genre ({user.favorite_genre}), {mood_match} your favorite mood ({user.favorite_mood}), has energy {song.energy:.2f} (close to your target {user.target_energy:.2f}), and is {'more' if song.acousticness > 0.5 else 'less'} acoustic (you prefer {acoustic_pref} songs)."

def score_song(song: Dict, user_prefs: Dict) -> Tuple[float, List[str]]:
    """
    Calculate a recommendation score for a single song with detailed reasoning.
    
    Evaluates the song against user preferences across 4 features:
    1. Genre (categorical): 2.0 points if match, 0.0 otherwise
    2. Mood (categorical): 1.0 points if match, 0.0 otherwise
    3. Energy (numerical): 0-1.0 points via Gaussian similarity
    4. Acousticness (numerical): 0-1.0 points via Gaussian similarity
    
    Final score = (total_points) / 5.0, normalized to [0, 1].
    
    The Gaussian formula for numerical features:
        score = exp(-(value - target)^2 / (2 * sigma^2))
        where sigma = 0.2 (bandwidth controlling preference zone)
    
    Args:
        song (Dict): Song dictionary with keys:
            'genre', 'mood', 'energy', 'acousticness'
        user_prefs (Dict): User preference dictionary with keys:
            'genre', 'mood', 'energy', 'likes_acoustic' (bool)
    
    Returns:
        Tuple[float, List[str]]: 
            - float: Numeric score on [0, 1] scale (1.0 = perfect match)
            - List[str]: Itemized reasoning for each feature contribution
    
    Example:
        >>> song = {'genre': 'pop', 'mood': 'happy', 'energy': 0.82, 'acousticness': 0.18}
        >>> user = {'genre': 'pop', 'mood': 'happy', 'energy': 0.8, 'likes_acoustic': False}
        >>> score, reasons = score_song(song, user)
        >>> print(f"Score: {score:.2f}")
        >>> for reason in reasons:
        ...     print(f"  {reason}")
    """
    sigma = 0.2
    sigma_sq = sigma ** 2
    reasons = []
    
    # Genre scoring: 2.0 points max
    genre_points = 2.0 if song['genre'] == user_prefs['genre'] else 0.0
    reasons.append(f"Genre match: {song['genre']} vs. {user_prefs['genre']} (+{genre_points:.2f} points)")
    
    # Mood scoring: 1.0 points max
    mood_points = 1.0 if song['mood'] == user_prefs['mood'] else 0.0
    reasons.append(f"Mood match: {song['mood']} vs. {user_prefs['mood']} (+{mood_points:.2f} points)")
    
    # Energy scoring: 1.0 points max (Gaussian)
    energy_diff = song['energy'] - user_prefs['energy']
    energy_points = math.exp(-energy_diff**2 / (2 * sigma_sq))
    reasons.append(f"Energy closeness: {song['energy']:.2f} vs. target {user_prefs['energy']:.2f} (+{energy_points:.2f} points)")
    
    # Acousticness scoring: 1.0 points max (Gaussian)
    acoustic_target = 1.0 if user_prefs.get('likes_acoustic', False) else 0.0
    acoustic_pref = "acoustic" if user_prefs.get('likes_acoustic', False) else "electronic"
    acoustic_diff = song['acousticness'] - acoustic_target
    acoustic_points = math.exp(-acoustic_diff**2 / (2 * sigma_sq))
    reasons.append(f"Acousticness: {song['acousticness']:.2f} vs. target {acoustic_target:.2f} ({acoustic_pref}) (+{acoustic_points:.2f} points)")
    
    # Total score: normalize by max possible (2+1+1+1=5)
    total_points = genre_points + mood_points + energy_points + acoustic_points
    numeric_score = total_points / 5.0
    reasons.append(f"Final Score: {total_points:.2f} / 5.0 = {numeric_score:.2f}")
    
    return numeric_score, reasons

def load_songs(csv_path: str) -> List[Dict]:
    """
    Loads songs from a CSV file.
    Required by src/main.py
    """
    songs = []
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            # Convert numerical fields
            song_dict = {
                'id': int(row['id']),
                'title': row['title'],
                'artist': row['artist'],
                'genre': row['genre'],
                'mood': row['mood'],
                'energy': float(row['energy']),
                'tempo_bpm': float(row['tempo_bpm']),
                'valence': float(row['valence']),
                'danceability': float(row['danceability']),
                'acousticness': float(row['acousticness'])
            }
            songs.append(song_dict)
    return songs

def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, List[str]]]:
    """
    Functional implementation of the recommendation logic.
    Returns list of (song, score, reasons) tuples.
    Required by src/main.py
    """
    scored_songs = []
    
    for song in songs:
        score, reasons = score_song(song, user_prefs)
        scored_songs.append((song, score, reasons))
    
    # Sort by score descending
    scored_songs.sort(key=lambda x: x[1], reverse=True)
    
    return scored_songs[:k]
