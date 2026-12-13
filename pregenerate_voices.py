import os
import re
import hashlib
import subprocess
from gtts import gTTS

CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "voice_cache")
os.makedirs(CACHE_DIR, exist_ok=True)


def convert_mp3_to_ogg(mp3_path, ogg_path):
    """Converts MP3 to stereo OGG (works on Homebrew ffmpeg 9.x and Linux)."""
    commands = [
        ["ffmpeg", "-y", "-i", mp3_path, "-ac", "2", "-c:a", "vorbis", "-strict", "-2", "-b:a", "64k", ogg_path],
        ["ffmpeg", "-y", "-i", mp3_path, "-ac", "2", "-c:a", "libvorbis", "-q:a", "2", ogg_path],
    ]
    for cmd in commands:
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0 and os.path.exists(ogg_path) and os.path.getsize(ogg_path) > 0:
            return True
    return False


def cache_phrase(text, lang="fr"):
    if not text or not text.strip():
        return
    use_slow = (lang == "fr")
    speed_tag = "slow" if use_slow else "norm"
    digest = hashlib.md5(f"{lang}:{speed_tag}:{text}".encode("utf-8")).hexdigest()

    ogg_path = os.path.join(CACHE_DIR, f"{lang}_{speed_tag}_{digest}.ogg")
    if os.path.exists(ogg_path) and os.path.getsize(ogg_path) > 0:
        return  # Already cached

    tmp_mp3 = os.path.join(CACHE_DIR, f"_tmp_{lang}_{speed_tag}_{digest}.mp3")
    try:
        print(f"Generating [{lang}]: {text}")
        tts = gTTS(text=text, lang=lang, slow=use_slow)
        tts.save(tmp_mp3)
        if not convert_mp3_to_ogg(tmp_mp3, ogg_path):
            print(f"  Warning: ffmpeg conversion failed for: {text}")
    except Exception as e:
        print(f"  Error generating '{text}': {e}")
    finally:
        if os.path.exists(tmp_mp3):
            os.remove(tmp_mp3)


def main():
    fr_words = set()

    # 1. Cache all French context sentences, spelling prompts, and every individual word in them
    if os.path.exists("french_contexts.txt"):
        with open("french_contexts.txt", "r", encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if not stripped or stripped.startswith("//") or "|" not in stripped:
                    continue
                parts = [p.strip() for p in stripped.split("|")]
                if parts[0].startswith("[") and len(parts) >= 4:
                    target, audio = parts[1], parts[3]
                elif len(parts) >= 3:
                    target, audio = parts[0], parts[2]
                else:
                    continue

                cache_phrase(audio, "fr")
                cache_phrase(f"Bravo ! {audio}", "fr")
                cache_phrase(f"{audio} ... Écris le mot : {target}", "fr")
                fr_words.add(target)

                # Cache every raw token & cleaned word (for Sentence Train carriages)
                for tok in audio.split():
                    fr_words.add(tok)
                    clean = tok.strip(".,!?;:«»\"'")
                    if clean:
                        fr_words.add(clean)

    # 2. Cache all 100 words from mots_100.txt
    if os.path.exists("mots_100.txt"):
        with open("mots_100.txt", "r", encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if not stripped or stripped.startswith("//"):
                    continue
                word = stripped.split("|")[-1].strip() if "|" in stripped else stripped
                if word:
                    fr_words.add(word)

    for w in sorted(fr_words):
        cache_phrase(w, "fr")

    # 3. Cache all French letters (for FrenchSpellingScene tile feedback)
    for ch in "abcdefghijklmnopqrstuvwxyzéèêëàâçùûîïôœ":
        cache_phrase(ch, "fr")
        cache_phrase(ch.upper(), "fr")

    # 4. Cache static French UI & Math prompts (exact strings from all scenes)
    fr_static = [
        "Entre à l'école !",
        "Essaie encore !",
        "Essaie encore ! Ce n'est pas le bon opérateur.",
        "Essaie encore ! Ce n'est pas le bon symbole.",
        "Appuie sur (A) ou ESPACE pour entrer à l'École !",
        "L'École française est déjà terminée !",
        "Va sur le 1, appuie sur ENTRÉE pour le porter jusqu'à la case du haut !",
        "Maintenant, additionne la colonne des dizaines !",
        "Presque ! N'oublie pas d'additionner toute la colonne des dizaines.",
        "Bravo ! Fin des cours, retour au labyrinthe...",
        "Bravo ! Fin des cours, retour au village...",
        "Bravo ! Atelier d'écriture terminé !",
        "Tout le monde à bord ! Le train des phrases est complet !",
    ]
    for phrase in fr_static:
        cache_phrase(phrase, "fr")

    # 5. Cache static English UI & Math prompts (exact strings from all scenes)
    en_static = [
        "Tap or press Enter to enter English School!",
        "Walk to the 1, press ENTER to pick it up, and carry it to the top box!",
        "Now add the tens column! Use Up and Down, then press SPACE or ENTER.",
        "Almost! Don't forget to add all the numbers in the tens column.",
        "School Complete! Returning to the Maze...",
        "School Complete! Returning to Maze...",
        "Try again! That's not the right relation.",
    ]
    for phrase in en_static:
        cache_phrase(phrase, "en")

    # 6. Cache all 0..9 units-column prompts in AdditionCarryoverScene (both EN & FR)
    for u1 in range(10):
        for u2 in range(10):
            cache_phrase(
                f"First, add the units column: {u1} plus {u2}. Use Up and Down, then press SPACE or ENTER.",
                "en",
            )
            cache_phrase(
                f"Not quite! Count the units column again: {u1} plus {u2}.",
                "en",
            )
            cache_phrase(
                f"D'abord, additionne les unités : {u1} plus {u2}. Utilise Haut et Bas, puis ESPACE ou ENTRÉE.",
                "fr",
            )
            cache_phrase(
                f"Pas tout à fait ! Recompte les unités : {u1} plus {u2}.",
                "fr",
            )

    print("Done! All reading, spelling, and static/units math prompts are cached as .ogg.")


if __name__ == "__main__":
    main()