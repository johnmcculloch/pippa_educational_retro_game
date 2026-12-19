import argparse
import hashlib
import os
import subprocess
import time
from gtts import gTTS

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CACHE_DIR = os.path.join(BASE_DIR, "voice_cache")
os.makedirs(CACHE_DIR, exist_ok=True)

PUNCT_STRIP = ".,!?;:«»\"' "
RETRY_WAITS = (5, 15, 35)


def is_speakable(text):
    """Returns True only if text contains at least one alphanumeric character."""
    return bool(text and any(ch.isalnum() for ch in text))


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


def convert_existing_mp3s(dry_run=False):
    """Locally converts any cached .mp3 files to .ogg and removes redundant/temp .mp3s."""
    converted = 0
    cleaned = 0
    if not os.path.isdir(CACHE_DIR):
        return converted, cleaned

    for fname in sorted(os.listdir(CACHE_DIR)):
        if not fname.endswith(".mp3"):
            continue
        mp3_path = os.path.join(CACHE_DIR, fname)

        # Clean up leftover temp files from interrupted runs
        if fname.startswith("_tmp_"):
            if dry_run:
                print(f"[DRY-RUN] Would remove temp file: {fname}")
            else:
                try:
                    os.remove(mp3_path)
                except OSError:
                    pass
            cleaned += 1
            continue

        stem = fname[:-4]
        ogg_path = os.path.join(CACHE_DIR, f"{stem}.ogg")
        has_valid_ogg = os.path.exists(ogg_path) and os.path.getsize(ogg_path) > 0

        if has_valid_ogg:
            if dry_run:
                print(f"[DRY-RUN] Would remove redundant .mp3 (valid .ogg exists): {fname}")
            else:
                try:
                    os.remove(mp3_path)
                except OSError:
                    pass
            cleaned += 1
        elif os.path.getsize(mp3_path) == 0:
            if dry_run:
                print(f"[DRY-RUN] Would remove empty .mp3: {fname}")
            else:
                try:
                    os.remove(mp3_path)
                except OSError:
                    pass
            cleaned += 1
        else:
            if dry_run:
                print(f"[DRY-RUN] Would convert .mp3 -> .ogg: {fname}")
                converted += 1
            else:
                if convert_mp3_to_ogg(mp3_path, ogg_path):
                    try:
                        os.remove(mp3_path)
                    except OSError:
                        pass
                    converted += 1
                    print(f"Converted local .mp3 -> .ogg: {stem}.ogg")
                else:
                    print(f"  Warning: ffmpeg conversion failed for local file: {fname}")

    return converted, cleaned


def _is_rate_limit_error(exc):
    msg = str(exc)
    return "429" in msg or "Too Many Requests" in msg


def cache_phrase(text, lang="fr", delay=0.45, dry_run=False, max_retries=0):
    """Caches a single phrase as stereo .ogg in CACHE_DIR. Returns a status string."""
    if not is_speakable(text):
        return "skipped"

    use_slow = (lang == "fr")
    speed_tag = "slow" if use_slow else "norm"
    digest = hashlib.md5(f"{lang}:{speed_tag}:{text}".encode("utf-8")).hexdigest()

    ogg_path = os.path.join(CACHE_DIR, f"{lang}_{speed_tag}_{digest}.ogg")
    if os.path.exists(ogg_path) and os.path.getsize(ogg_path) > 0:
        return "cached"

    existing_mp3 = os.path.join(CACHE_DIR, f"{lang}_{speed_tag}_{digest}.mp3")
    if os.path.exists(existing_mp3) and os.path.getsize(existing_mp3) > 0:
        if dry_run:
            return "convertible_mp3"
        if convert_mp3_to_ogg(existing_mp3, ogg_path):
            try:
                os.remove(existing_mp3)
            except OSError:
                pass
            print(f"Converted existing .mp3 -> [{lang}]: {text}")
            return "converted"
        print(f"  Warning: ffmpeg conversion failed for existing .mp3: {text}")
        return "error"

    if dry_run:
        return "missing"

    tmp_mp3 = os.path.join(CACHE_DIR, f"_tmp_{lang}_{speed_tag}_{digest}.mp3")
    attempts = max(1, max_retries + 1)
    for attempt in range(attempts):
        if delay > 0 and attempt == 0:
            time.sleep(delay)
        try:
            print(f"Generating [{lang}]: {text}")
            tts = gTTS(text=text, lang=lang, slow=use_slow)
            tts.save(tmp_mp3)
            if convert_mp3_to_ogg(tmp_mp3, ogg_path):
                return "generated"
            print(f"  Warning: ffmpeg conversion failed for: {text}")
            return "error"
        except Exception as e:
            if _is_rate_limit_error(e):
                if attempt < max_retries:
                    wait_s = RETRY_WAITS[min(attempt, len(RETRY_WAITS) - 1)]
                    print(f"  Rate limited (429) on '{text}'. Waiting {wait_s}s before retry {attempt + 1}/{max_retries}...")
                    time.sleep(wait_s)
                    continue
                print(f"  Rate limited (429) persisted for '{text}'.")
                return "rate_limited"
            print(f"  Error generating '{text}': {e}")
            return "error"
        finally:
            if os.path.exists(tmp_mp3):
                try:
                    os.remove(tmp_mp3)
                except OSError:
                    pass
    return "rate_limited"


def collect_sections():
    """Returns dict mapping section name -> list of (text, lang) pairs."""
    fr_static = [
        "Entre à l'école !",
        "Bravo ! C'est exact !",
        "Essaie encore !",
        "Essaie encore ! Ce n'est pas le bon opérateur.",
        "Essaie encore ! Ce n'est pas le bon symbole.",
        "Appuie sur (A) ou ESPACE pour entrer à l'École !",
        "L'École française est déjà terminée !",
        "Va sur le 1, appuie sur ENTRÉE pour le porter jusqu'à la case du haut !",
        "Maintenant, additionne la colonne des dizaines !",
        "Presque ! N'oublie pas d'additionner toute la colonne des dizaines.",
        "Bravo ! Fin des cours, retour à l'aventure !",
        "Ajuste le nombre avec les leviers puis appuie sur ESPACE pour valider !",
        "Pas tout à fait ! Ajuste encore le nombre.",
        "Bravo ! Atelier d'écriture terminé !",
        "Tout le monde à bord ! Le train des phrases est complet !",
    ]
    en_static = [
        "Tap or press Enter to enter English School!",
        "Walk to the 1, press ENTER to pick it up, and carry it to the top box!",
        "Now add the tens column! Use Up and Down, then press SPACE or ENTER.",
        "Almost! Don't forget to add all the numbers in the tens column.",
        "School Complete! Back to the platform world!",
        "Adjust the number with the levers, then press SPACE to confirm!",
        "Try again! That's not the right symbol.",
        "Not quite! Try adjusting the number again.",
        "Try again! That's not the right relation.",
    ]
    static_items = [(p, "fr") for p in fr_static] + [(p, "en") for p in en_static]

    math_items = []
    for u1 in range(10):
        for u2 in range(10):
            math_items.append((
                f"First, add the units column: {u1} plus {u2}. Use Up and Down, then press SPACE or ENTER.",
                "en",
            ))
            math_items.append((
                f"Not quite! Count the units column again: {u1} plus {u2}.",
                "en",
            ))
            math_items.append((
                f"D'abord, additionne les unités : {u1} plus {u2}. Utilise Haut et Bas, puis ESPACE ou ENTRÉE.",
                "fr",
            ))
            math_items.append((
                f"Pas tout à fait ! Recompte les unités : {u1} plus {u2}.",
                "fr",
            ))

    sentences_items = []
    fr_words = set()

    contexts_path = os.path.join(BASE_DIR, "french_contexts.txt")
    if os.path.exists(contexts_path):
        with open(contexts_path, "r", encoding="utf-8") as f:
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

                sentences_items.append((audio, "fr"))
                sentences_items.append((f"Bravo ! {audio}", "fr"))
                sentences_items.append((f"{audio} ... Écris le mot : {target}", "fr"))

                if is_speakable(target):
                    fr_words.add(target)

                for tok in audio.split():
                    clean = tok.strip(PUNCT_STRIP)
                    if is_speakable(clean):
                        fr_words.add(clean)

    mots_path = os.path.join(BASE_DIR, "mots_100.txt")
    if os.path.exists(mots_path):
        with open(mots_path, "r", encoding="utf-8") as f:
            for line in f:
                stripped = line.strip()
                if not stripped or stripped.startswith("//"):
                    continue
                word = stripped.split("|")[-1].strip() if "|" in stripped else stripped
                if is_speakable(word):
                    fr_words.add(word)

    word_items = [(w, "fr") for w in sorted(fr_words)]

    from scene_number_bond import get_number_bond_voice_phrases
    bond_items = get_number_bond_voice_phrases()

    return {
        "static": static_items,
        "math": math_items,
        "bonds": bond_items,
        "sentences": sentences_items,
        "words": word_items,
    }


def _new_stats():
    return {
        "cached": 0,
        "converted": 0,
        "convertible_mp3": 0,
        "generated": 0,
        "missing": 0,
        "skipped": 0,
        "errors": 0,
        "rate_limited": 0,
    }


def main():
    parser = argparse.ArgumentParser(description="Pre-generate offline .ogg voice clips for Pippa's School Quest.")
    parser.add_argument(
        "--section",
        choices=["all", "static", "math", "bonds", "words", "sentences", "convert-mp3"],
        default="all",
        help="Which section of prompts to process (default: all).",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.45,
        help="Seconds to pause between live gTTS network requests (default: 0.45).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Inspect cache status without downloading or modifying files.",
    )
    parser.add_argument(
        "--retries",
        type=int,
        default=0,
        help="Retries per phrase on HTTP 429 before reporting rate_limited (default: 0, fail fast).",
    )
    parser.add_argument(
        "--max-consecutive-429",
        type=int,
        default=1,
        help="Stop gracefully after this many consecutive HTTP 429 failures (default: 1).",
    )
    args = parser.parse_args()

    # Always scan and convert/clean any local .mp3 files first
    mp3_converted, mp3_cleaned = convert_existing_mp3s(dry_run=args.dry_run)
    action_word = "Pending" if args.dry_run else "Done"
    print(f"Local .mp3 pass ({action_word}): {mp3_converted} convertible/converted, {mp3_cleaned} redundant/temp cleaned.")
    if args.section == "convert-mp3":
        return

    sections = collect_sections()
    selected = ["static", "math", "bonds", "sentences", "words"] if args.section == "all" else [args.section]
    total_planned = sum(len(sections[name]) for name in selected)

    totals = _new_stats()
    consecutive_429 = 0
    processed = 0
    stopped_early = False

    for name in selected:
        items = sections[name]
        sec_stats = _new_stats()
        print(f"\n=== Section: {name} ({len(items)} items) ===")

        for text, lang in items:
            status = cache_phrase(
                text,
                lang=lang,
                delay=args.delay,
                dry_run=args.dry_run,
                max_retries=args.retries,
            )
            sec_stats[status] += 1
            totals[status] += 1
            processed += 1

            if status == "generated":
                consecutive_429 = 0
            elif status == "rate_limited":
                consecutive_429 += 1
                if consecutive_429 >= args.max_consecutive_429:
                    stopped_early = True
                    break

        print(
            f"  [{name}] cached={sec_stats['cached']} converted={sec_stats['converted']} "
            f"generated={sec_stats['generated']} missing={sec_stats['missing']} "
            f"convertible_mp3={sec_stats['convertible_mp3']} skipped={sec_stats['skipped']} "
            f"errors={sec_stats['errors']} rate_limited={sec_stats['rate_limited']}"
        )
        if stopped_early:
            break

    print("\n=== Summary ===")
    print(
        f"cached={totals['cached']} converted={totals['converted']} "
        f"generated={totals['generated']} missing={totals['missing']} "
        f"convertible_mp3={totals['convertible_mp3']} skipped={totals['skipped']} "
        f"errors={totals['errors']} rate_limited={totals['rate_limited']}"
    )

    if stopped_early:
        remaining = total_planned - processed
        print(
            f"\nStopped early after {consecutive_429} consecutive HTTP 429 rate-limit errors. "
            f"Generated {totals['generated']} new clip(s); ~{remaining} item(s) remain.\n"
            f"All completed clips are saved in voice_cache/. Wait a few minutes and re-run "
            f"`python3 pregenerate_voices.py --section {args.section}` to resume."
        )
    elif args.dry_run:
        print("\nDry run complete. No files were downloaded or modified.")
    else:
        print("\nDone!")


if __name__ == "__main__":
    main()
