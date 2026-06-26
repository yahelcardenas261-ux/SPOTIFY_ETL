import pandas as pd
import re
import shutil
import os

def contains_japanese_chars(text):
    """Detects if a string contains Kanji, Hiragana, or Katakana characters."""
    if not isinstance(text, str):
        return False
    # Unicode ranges:
    # Hiragana: \u3040-\u309f
    # Katakana: \u30a0-\u30ff
    # Kanji (CJK Unified Ideographs): \u4e00-\u9fff
    jp_pattern = re.compile(r'[\u3040-\u309f\u30a0-\u30ff\u4e00-\u9fff]')
    return bool(jp_pattern.search(text))

def is_japanese_genre(genre_str):
    """Checks if the artist's genre list contains Japanese music tags."""
    if not isinstance(genre_str, str) or not genre_str:
        return False
    genres = [g.strip().lower() for g in genre_str.split(";")]
    
    j_genres = [
        "j-pop", "j-rock", "j-rap", "japanese", "j-metal", "j-pixie", "visual kei", 
        "utaite", "j-acoustic", "j-indie", "j-dance", "j-core", "japanese city pop",
        "japanese indie", "japanese pop", "japanese rock", "japanese soundtrack",
        "anime", "otacore", "vocaloid", "seiyu", "denpa", "touhou"
    ]
    
    for genre in genres:
        for jg in j_genres:
            if jg in genre:
                return True
    return False

def is_anime_genre(genre_str):
    """Checks if the genre specifies anime or related subcultures directly."""
    if not isinstance(genre_str, str) or not genre_str:
        return False
    genres = [g.strip().lower() for g in genre_str.split(";")]
    anime_tags = ["anime", "vocaloid", "otacore", "seiyu", "denpa", "touhou"]
    for genre in genres:
        for tag in anime_tags:
            if tag in genre:
                return True
    return False

# Strong keywords: highly specific to anime/Japanese media. A single match is enough.
STRONG_ANIME_KEYWORDS = [
    r'\btv size\b', r'\btv-size\b', r'\binsert song\b', r'\bcharacter song\b',
    r'\bimage song\b', r'\bvocaloid\b', r'\butaite\b',
]

# Weak keywords: generic enough to appear in non-anime media (Western films, games).
# These only count when there is additional Japanese/anime corroboration.
WEAK_ANIME_KEYWORDS = [
    r'\bopening\b', r'\bending\b', r'\bost\b', r'\bsoundtrack\b', r'\btheme\b',
]

# Known anime album/series name fragments. If an album title contains any of these,
# it is treated as a confirmed anime album regardless of keyword type.
KNOWN_ANIME_SERIES = [
    "ghibli", "hayao miyazaki", "studio ghibli", "spirited away", "howl's moving castle",
    "princess mononoke", "my neighbor totoro", "nausicaa", "porco rosso", "kiki's delivery",
    "castle in the sky", "the wind rises", "grave of the fireflies", "ponyo",
    "your name", "weathering with you", "a silent voice", "violet evergarden",
    "attack on titan", "shingeki no kyojin", "demon slayer", "kimetsu no yaiba",
    "naruto", "bleach", "one piece", "dragon ball", "fullmetal alchemist",
    "sword art online", "death note", "hunter x hunter", "jojo's bizarre",
    "my hero academia", "boku no hero", "evangelion", "neon genesis",
    "cowboy bebop", "fullmetal", "re:zero", "steins;gate", "made in abyss",
    "frieren", "mushishi", "vinland saga", "chainsaw man", "spy x family",
    "bocchi the rock", "oshi no ko", "jujutsu kaisen", "berserk",
    "code geass", "fate/", "kaguya-sama", "kaguya sama", "overlord",
    "no game no life", "konosuba", "mahou shoujo", "madoka", "anohana",
    "clannad", "angel beats", "toradora", "nisekoi", "oregairu",
    "sakurasou", "monogatari", "bakemonogatari", "danmachi", "rezero",
    "sword art", "log horizon", "black clover", "fairy tail", "tokyo ghoul",
    "inuyasha", "ranma", "ruroni kenshin", "rurouni", "trigun", "bebop",
    "makeine", "bocchi", "ousama ranking", "spy family", "lycoris recoil",
    "dungeon meshi", "solo leveling", "shangri-la frontier", "blue lock",
    "haikyuu", "kuroko", "kuroko no basket", "captain tsubasa",
    "anime lofi", "anime cover", "anime ost", "anime soundtrack",
    "weeb", "otaku", "2.5d seduction", "komi",
]

def has_anime_album(album_name):
    """Returns True if the album title strongly suggests it belongs to anime media."""
    if not isinstance(album_name, str):
        return False
    album_lower = album_name.lower()
    for title in KNOWN_ANIME_SERIES:
        # Use word-boundary-aware matching to avoid substring false positives
        # e.g., 'your name' should NOT match 'Call Me By Your Name'
        # We check that the series name appears as a standalone phrase
        pattern = r'(?<![a-z])' + re.escape(title) + r'(?![a-z])'
        if re.search(pattern, album_lower):
            # Extra guard: skip if the match is preceded by 'by ' (common in non-anime titles)
            match = re.search(pattern, album_lower)
            if match and title in ("your name", "weathering with you"):
                # Ensure it's not part of a phrase like 'call me by your name'
                start = match.start()
                preceding = album_lower[max(0, start-10):start]
                if re.search(r'\bby\b|\bcall\b|\bme\b', preceding):
                    continue
            return True
    # Also check if album itself contains Japanese characters
    return contains_japanese_chars(album_name)

def has_anime_keywords(text, album_name=None, require_corroboration=False):
    """Checks for anime-related keywords in song/album titles.
    
    Args:
        text: The track or album title to check.
        album_name: Optional album name for corroboration of weak keywords.
        require_corroboration: If True, weak keywords only count when the album
            is confirmed anime or contains Japanese characters.
    """
    if not isinstance(text, str):
        return False
    text_lower = text.lower()
    
    # Strong keywords always match
    for kw in STRONG_ANIME_KEYWORDS:
        if re.search(kw, text_lower):
            return True

    # Weak keywords need extra evidence if require_corroboration is set
    for kw in WEAK_ANIME_KEYWORDS:
        if re.search(kw, text_lower):
            if not require_corroboration:
                return True
            # Need corroboration: check album name for anime series or Japanese chars
            if album_name and has_anime_album(album_name):
                return True
            # Also check if the text itself contains Japanese chars or series names
            if has_anime_album(text):
                return True
    return False
COMMON_J_ARTISTS = {
    "aimer", "lisa", "kenshi yonezu", "yoasobi", "radwimps", "eve", "tk from", 
    "ling tosite sigure", "flow", "asian kung-fu generation", "kana-boon", 
    "linked horizon", "claris", "spyair", "uverworld", "man with a mission", 
    "sawanohiroyuki", "garnidelia", "co shu nie", "unison square garden", 
    "myth & roid", "reona", "minami", "kana hanazawa", "tatsuya kitani", 
    "mrs. green apple", "official hige dandism", "fujii kaze", "granrodeo", 
    "miyano mamoru", "asca", "nano.ripe", "chico with honeyworks", "honeyworks", 
    "alia", "true", "fripside", "supercell", "egoist", "one ok rock", "vocaloid",
    "hatsune miku", "masayuki suzuki", "sheena ringo", "tokyo jihen", "utada hikaru",
    "ayumi hamasaki", "namie amuro", "perfume", "babymetal", "kyary pamyu pamyu",
    "scandal", "akb48", "nogizaka46", "orangerange", "porno graffitti",
    "l'arc-en-ciel", "do as infinity", "galneryus", "fear, and loathing in las vegas",
    "maximum the hormone", "bump of chicken", "ikimono-gakari", "yui",
    "miwa", "shoko nakagawa", "may'n", "kalafina", "sayuri", "blue encount",
    "king gnu", "vaundy", "creepy nuts", "yorushika", "tuyu", "zutomayo", "imase",
    "atarashii gakko", "ado", "yama", "daoko", "joji", "queen bee", "vickeblanka",
    "sid", "mucc", "the oral cigarettes", "coldrain", "survive said the prophet",
    "girugamesh", "nightmare", "alice nine", "gazette", "dir en grey", "x japan",
    "hironobu kageyama", "jam project", "masaaki endoh", "ichiro mizuki", "yoko takahashi",
    "megumi hayashibara", "kotoko", "mami kawada", "nagi yanagi",
    "haruna luna", "halca", "sajou no hana", "elisa", "akino", "bless4", "petit milady",
    "trysail", "sora amamiya", "momo asakura", "shiina natsukawa", "sphere",
    "aki toyosaki", "yoko hikasa", "satomi sato", "mygo!!!!!", "ave mujica", "poppin'party", 
    "roselia", "raise a suilen", "morfonica", "afterglow", "pastel*palettes", 
    "hello, happy world!", "glay", "buck-tick", "hide", "t.m.revolution", 
    "abingdon boys school", "tm network", "aliproject", "ali project", "miyavi", 
    "gackt", "hyde", "tatsuro yamashita", "mariya takeuchi", "haruomi hosono", 
    "ryuichi sakamoto", "yukihiro takahashi", "yellow magic orchestra", "casiopea", 
    "t-square", "masayoshi takanaka",
    # Anime/Ghibli composers and soundtrack artists
    "joe hisaishi", "yoko kanno", "hiroyuki sawano", "yoshihisa hirano",
    "kenji kawai", "toshio masuda", "shiro sagisu", "kensuke ushio",
    "evan call", "kohei tanaka", "yasuharu takanashi", "satoshi takebe",
    "masashi hamauzu", "akira ifukube", "koichi sugiyama", "nobuo uematsu",
    "yuzo koshiro", "yasunori mitsuda", "motoi sakuraba", "hitoshi sakimoto",
    "frog coat records", "kaoru wada", "taku iwasaki", "hiroaki tsutsumi",
    "yoshiki hayashi", "chieko baisho",
}

def is_known_japanese_artist(artist_name):
    if not isinstance(artist_name, str):
        return False
    name_lower = artist_name.lower()
    for artist in COMMON_J_ARTISTS:
        # Check for word boundaries around the artist name to avoid substring collisions
        pattern = r'\b' + re.escape(artist) + r'\b'
        if re.search(pattern, name_lower):
            return True
    return False

def is_cover_or_western_version(row):
    """Detects if a track is likely a cover or English/western version of a Japanese song."""
    track_name = str(row.get("track_name", "")).lower()
    artist_name = str(row.get("artist_name", "")).lower()
    
    # Common words indicating covers
    cover_keywords = ["cover", "english ver", "english version", "lullaby", "piano version", "instrumental"]
    has_cover_word = any(kw in track_name for kw in cover_keywords)
    
    # If the track has anime keywords but the artist doesn't have J-genres,
    # or it explicitly has "cover" in the title
    if has_cover_word:
        return True
        
    is_j_artist = (
        is_japanese_genre(row.get("artist_genres", "")) or 
        contains_japanese_chars(artist_name) or 
        is_known_japanese_artist(artist_name)
    )
    if has_anime_keywords(row.get("track_name", "")) and not is_j_artist:
        return True
        
    return False

def main():
    original_file = "liked_songs_original.csv"
    filtered_file = "liked_songs_filtered.csv"
    anime_output_file = "liked_songs_anime.csv"

    if not os.path.exists(original_file):
        print(f"Error: No se encontró el archivo '{original_file}'.")
        print("Por favor, ejecuta primero 'extract_liked_songs.py' para generar la base.")
        return

    # 1. Create a copy to work with (keeping the original untouched)
    print(f"Creando copia de trabajo '{filtered_file}' desde '{original_file}'...")
    shutil.copy(original_file, filtered_file)

    # 2. Read working copy
    df = pd.read_csv(filtered_file)
    print(f"Cargadas {len(df)} canciones para análisis.")

    # 3. Apply Filters and logic
    matches = []
    reasons = []
    is_japanese_list = []
    is_anime_list = []
    is_cover_list = []

    for idx, row in df.iterrows():
        track_name = row.get("track_name", "")
        artist_name = row.get("artist_name", "")
        album_name = row.get("album_name", "")
        genres = row.get("artist_genres", "")

        # A. Japanese check
        has_jp_chars = (
            contains_japanese_chars(track_name) or 
            contains_japanese_chars(artist_name) or 
            contains_japanese_chars(album_name)
        )
        has_jp_genre = is_japanese_genre(genres)
        is_known_j_artist = is_known_japanese_artist(artist_name)
        is_japanese = has_jp_chars or has_jp_genre or is_known_j_artist
        
        # B. Anime check
        has_anime_genre = is_anime_genre(genres)
        # For keyword-based detection: use corroboration mode when artist has no
        # Japanese markers. This prevents Western film/game soundtracks from matching.
        is_j_context = (
            contains_japanese_chars(track_name) or
            contains_japanese_chars(artist_name) or
            contains_japanese_chars(album_name) or
            is_japanese_genre(genres) or
            is_known_japanese_artist(artist_name)
        )
        # If we already know it's a Japanese context, keyword check is lenient.
        # Otherwise, require the album to confirm it's anime-related.
        has_anime_kw = (
            has_anime_keywords(track_name, album_name=album_name, require_corroboration=not is_j_context) or
            has_anime_keywords(album_name, album_name=album_name, require_corroboration=not is_j_context)
        )
        is_anime = has_anime_genre or has_anime_kw
        
        # C. Cover check
        is_cover = is_cover_or_western_version(row)

        is_japanese_list.append(is_japanese)
        is_anime_list.append(is_anime)
        is_cover_list.append(is_cover)

        # Classify and match
        match_reasons = []
        if has_jp_chars:
            match_reasons.append("japanese_characters")
        if has_jp_genre:
            match_reasons.append("japanese_genre")
        if is_known_j_artist:
            match_reasons.append("known_japanese_artist")
        if has_anime_genre:
            match_reasons.append("anime_genre")
        if has_anime_kw:
            match_reasons.append("anime_title_keyword")

        if (is_japanese or is_anime) and not is_cover:
            # If it's Japanese or has Anime elements, and it's NOT a western cover
            matches.append(True)
            reasons.append(", ".join(match_reasons) if match_reasons else "matched_heuristic")
        elif is_cover and (is_japanese or is_anime):
            # If it's a cover/western version of anime/J-music
            matches.append(True)
            reasons.append("western_cover (" + ", ".join(match_reasons) + ")")
        else:
            matches.append(False)
            reasons.append("")

    # Add classification columns to the working copy
    df["is_japanese"] = is_japanese_list
    df["is_anime_related"] = is_anime_list
    df["is_cover"] = is_cover_list
    df["matched_as_anime_or_jmusic"] = matches
    df["classification_reason"] = reasons

    # Save updated working copy
    df.to_csv(filtered_file, index=False, encoding="utf-8")
    print(f"Copia de trabajo '{filtered_file}' actualizada con clasificaciones.")

    # 4. Extract only matches to the final anime output
    anime_df = df[df["matched_as_anime_or_jmusic"] == True].copy()
    
    # Save the filtered results
    anime_df.to_csv(anime_output_file, index=False, encoding="utf-8")
    
    print("\n=== Resumen de la Exploración ===")
    print(f"Total canciones en biblioteca: {len(df)}")
    print(f"Canciones de origen Japonés detectadas: {sum(is_japanese_list)}")
    print(f"Canciones con temática Anime detectadas: {sum(is_anime_list)}")
    print(f"Covers / Versiones occidentales detectadas: {sum(is_cover_list)}")
    print(f"Total canciones guardadas en '{anime_output_file}': {len(anime_df)}")
    
    # Show top matching items
    if len(anime_df) > 0:
        print("\nEjemplo de canciones encontradas:")
        sample_size = min(5, len(anime_df))
        sample = anime_df.sample(sample_size)[["track_name", "artist_name", "classification_reason"]]
        for _, r in sample.iterrows():
            print(f"- {r['track_name']} de {r['artist_name']} ({r['classification_reason']})")

if __name__ == "__main__":
    main()
