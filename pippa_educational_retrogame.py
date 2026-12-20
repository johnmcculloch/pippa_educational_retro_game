import pygame
import sys
import os
import math
import json
import array
import random
import hashlib
import shutil
import tempfile
import threading
import time
import subprocess
import importlib

IS_WEB = (sys.platform == "emscripten")

# Initialize Pygame & Mixer before importing scene modules
pygame.init()
pygame.font.init()

try:
    if not pygame.mixer.get_init():
        pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=1024)
    pygame.mixer.set_num_channels(8)
except Exception as e:
    print(f"Warning: Audio mixer failed to initialize: {e}")

pygame.event.pump()
try:
    pygame.joystick.init()
except Exception:
    pass

from characters import CHARACTERS, CHARACTER_KEYS, load_character_sprite
from gameplay_parameters import LEVELS, load_mazes, load_worlds
from scene_addition_carryover import AdditionCarryoverScene
from scene_compare import CompareScene
from scene_number_bond import NumberBondScene
from scene_french_words import FrenchWordContextScene
from scene_french_spelling import FrenchSpellingScene
from scene_french_sentence import FrenchSentenceTrainScene
from scene_platformer import PlatformerScene

# -------------------------------------------------------------
# CONSTANTS & PALETTE
# -------------------------------------------------------------
WIDTH, HEIGHT = 900, 650
FPS = 60

BG_COLOR = (24, 26, 36)
COLOR_WALL = (45, 52, 70)
COLOR_CARD = (34, 38, 54)
COLOR_CARD_SEL = (52, 60, 88)
COLOR_TEXT_DIM = (120, 130, 155)
COLOR_TEXT_LIT = (255, 255, 255)
COLOR_ACCENT = (255, 204, 0)
COLOR_TARGET = (129, 140, 248)
COLOR_FEEDBACK = (239, 68, 68)
COLOR_SUCCESS = (34, 197, 94)

COLOR_FR_SCHOOL = (37, 99, 235)
COLOR_EN_SCHOOL = (225, 29, 72)
COLOR_SCHOOL_DONE = (75, 85, 105)

COLOR_RUBY = (239, 68, 68)
COLOR_EMERALD = (16, 185, 129)
COLOR_DIAMOND = (56, 189, 248)

CUSTOM_THEMES = ("paris_nuit", "blueprint", "observatory", "art_deco", "karateka", "retro_crt")

FONT_BIG = pygame.font.Font(None, 72)
FONT_MED = pygame.font.Font(None, 36)
FONT_SMALL = pygame.font.Font(None, 24)
FONT_TINY = pygame.font.Font(None, 20)


# -------------------------------------------------------------
# HIGH SCORE LEADERBOARD HELPERS (WEB localStorage + DESKTOP $HOME)
# -------------------------------------------------------------
def get_high_scores_path():
    if "ANDROID_PRIVATE" in os.environ:
        return os.path.join(os.environ["ANDROID_PRIVATE"], "high_scores.txt")
    home_dir = os.path.expanduser("~")
    if os.access(home_dir, os.W_OK):
        return os.path.join(home_dir, ".pippa_retrogame_highscores.txt")
    return os.path.join(tempfile.gettempdir(), ".pippa_retrogame_highscores.txt")


def load_high_scores():
    if IS_WEB:
        try:
            from platform import window
            raw = window.localStorage.getItem("pippa_high_scores")
            if raw:
                data = json.loads(raw)
                return sorted(data, key=lambda x: x[1], reverse=True)[:10]
        except Exception:
            return []
        return []

    path = get_high_scores_path()
    scores = []
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    parts = line.strip().split(",")
                    if len(parts) == 2:
                        scores.append((parts[0], int(parts[1])))
        except Exception:
            pass
    scores.sort(key=lambda x: x[1], reverse=True)
    return scores[:10]


def save_high_score(name, score):
    if score <= 0:
        return
    clean_name = (name or "PLAYER").strip().replace(",", "")[:12] or "PLAYER"
    scores = load_high_scores()
    scores.append((clean_name, int(score)))
    scores.sort(key=lambda x: x[1], reverse=True)
    scores = scores[:10]

    if IS_WEB:
        try:
            from platform import window
            window.localStorage.setItem("pippa_high_scores", json.dumps(scores))
        except Exception:
            pass
        return

    path = get_high_scores_path()
    try:
        with open(path, "w", encoding="utf-8") as f:
            for pname, pscore in scores:
                f.write(f"{pname},{pscore}\n")
    except Exception as e:
        print(f"Could not save high scores: {e}")


# -------------------------------------------------------------
# RETRO SOUND SYNTHESIZER
# -------------------------------------------------------------
class SoundFX:
    def __init__(self):
        self.enabled = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.sfx_channel = pygame.mixer.Channel(0)
            self.sample_rate = pygame.mixer.get_init()[0]
            self.gem_sound = self._make_gem_sound()
            self.success_sound = self._make_success_sound()
            self.buzz_sound = self._make_buzz_sound()
            self.level_sound = self._make_level_up_sound()
            self.jump_sound = self._make_jump_sound()
            self.spring_sound = self._make_spring_sound()
            self.fart_sounds = self._make_fart_sounds()
            self.enabled = True
        except Exception as e:
            print(f"Audio notice: {e}")

    def _tone(self, freq, duration_s, volume=0.25):
        num_samples = int(self.sample_rate * duration_s)
        is_stereo = (pygame.mixer.get_init()[2] == 2)
        buf = array.array("h")
        for i in range(num_samples):
            t = i / self.sample_rate
            decay = max(0.0, 1.0 - (i / max(1, num_samples)))
            val = int(32767 * volume * decay * math.sin(2 * math.pi * freq * t))
            buf.append(val)
            if is_stereo:
                buf.append(val)
        return buf

    def _make_gem_sound(self):
        b1 = self._tone(987, 0.05, 0.20)
        b2 = self._tone(1318, 0.12, 0.25)
        b1.extend(b2)
        return pygame.mixer.Sound(buffer=b1.tobytes())

    def _make_success_sound(self):
        notes = [523, 659, 784, 1046]
        comb = array.array("h")
        for idx, freq in enumerate(notes):
            dur = 0.07 if idx < 3 else 0.25
            comb.extend(self._tone(freq, dur, 0.25))
        return pygame.mixer.Sound(buffer=comb.tobytes())

    def _make_buzz_sound(self):
        return pygame.mixer.Sound(buffer=self._tone(140, 0.18, 0.25).tobytes())

    def _make_level_up_sound(self):
        fanfare = [523, 784, 1046, 1318, 1568]
        comb = array.array("h")
        for idx, freq in enumerate(fanfare):
            dur = 0.08 if idx < 4 else 0.40
            comb.extend(self._tone(freq, dur, 0.28))
        return pygame.mixer.Sound(buffer=comb.tobytes())

    def _make_jump_sound(self):
        comb = array.array("h")
        for freq in (330, 440, 587):
            comb.extend(self._tone(freq, 0.035, 0.18))
        return pygame.mixer.Sound(buffer=comb.tobytes())

    def _make_spring_sound(self):
        comb = array.array("h")
        for freq in (280, 420, 630, 880):
            comb.extend(self._tone(freq, 0.04, 0.22))
        return pygame.mixer.Sound(buffer=comb.tobytes())

    def _make_fart_sounds(self):
        # Optional override: drop assets/fart.ogg (or .wav) to use a recorded clip
        base_dir = os.path.dirname(os.path.abspath(__file__))
        for fname in ("fart.ogg", "fart.wav"):
            custom_path = os.path.join(base_dir, "assets", fname)
            if os.path.exists(custom_path):
                try:
                    return [pygame.mixer.Sound(custom_path)]
                except Exception:
                    pass

        sr = self.sample_rate
        mixer_info = pygame.mixer.get_init()
        is_stereo = bool(mixer_info and mixer_info[2] == 2)

        # (duration_s, start_hz, end_hz, flutter_hz, double_toot)
        presets = [
            (0.46, 118.0, 50.0, 26.0, False),  # Classic whoopee cushion
            (0.36, 235.0, 68.0, 34.0, False),  # Squeaky poot
            (0.54, 102.0, 48.0, 22.0, True),   # Bubbly double-toot (prrt-BRRRT!)
        ]

        sounds = []
        for dur, f_start, f_end, flutter_hz, double_toot in presets:
            num_samples = int(sr * dur)
            buf = array.array("h")
            phase = 0.0
            for i in range(num_samples):
                t = i / sr
                p = i / max(1, num_samples)

                # Downward pitch droop + slight wobble
                freq = f_start + (f_end - f_start) * (p ** 0.75)
                freq += 8.0 * math.sin(2.0 * math.pi * (flutter_hz * 0.5) * t)
                phase += 2.0 * math.pi * max(25.0, freq) / sr

                # Brassy reed/whoopee-cushion harmonics with soft clipping
                raw = (
                    math.sin(phase)
                    + 0.55 * math.sin(2.0 * phase)
                    + 0.35 * math.sin(3.0 * phase)
                    + 0.25 * math.sin(4.0 * phase)
                )
                buzz = math.tanh(raw * 1.45)

                # Flapping sputter + airy puff noise
                flutter = 0.60 + 0.40 * math.sin(2.0 * math.pi * flutter_hz * t)
                noise = random.uniform(-1.0, 1.0) * 0.20

                # Punchy attack & smooth tail fade
                env = min(1.0, p / 0.05) * (max(0.0, (1.0 - p) / 0.18) if p > 0.82 else 1.0)
                if double_toot and 0.34 < p < 0.48:
                    env *= 0.18

                val = int(32767 * 0.34 * env * (buzz * flutter + noise))
                val = max(-32000, min(32000, val))
                buf.append(val)
                if is_stereo:
                    buf.append(val)

            sounds.append(pygame.mixer.Sound(buffer=buf.tobytes()))
        return sounds

    def play_gem(self):
        if self.enabled:
            self.sfx_channel.play(self.gem_sound)

    def play_success(self):
        if self.enabled:
            self.sfx_channel.play(self.success_sound)

    def play_buzz(self):
        if self.enabled:
            self.sfx_channel.play(self.buzz_sound)

    def play_level_up(self):
        if self.enabled:
            self.sfx_channel.play(self.level_sound)

    def play_jump(self):
        if self.enabled:
            self.sfx_channel.play(self.jump_sound)

    def play_spring(self):
        if self.enabled:
            self.sfx_channel.play(self.spring_sound)

    def play_fart(self):
        if self.enabled and self.fart_sounds:
            self.sfx_channel.play(random.choice(self.fart_sounds))


# -------------------------------------------------------------
# WEB-SAFE & OFFLINE CACHED SPEECH ENGINE
# -------------------------------------------------------------
class SmartSpeechEngine:
    def __init__(self):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.cache_dir = os.path.join(base_dir, "voice_cache")
        if not IS_WEB:
            os.makedirs(self.cache_dir, exist_ok=True)

        self.voice_channel = pygame.mixer.Channel(1) if pygame.mixer.get_init() else None
        self._web_sound = None
        self.is_downloading = False
        self.fallback_proc = None
        self.gtts_cls = None
        self._req_id = 0
        self._gtts_cooldown_until = 0.0
        self._macos_fr_voice = None
        self._macos_en_voice = None
        self._has_ffmpeg = False

        if not IS_WEB:
            # Clean up any leftover 0-byte .mp3 or interrupted _tmp_ files
            try:
                for fname in os.listdir(self.cache_dir):
                    fpath = os.path.join(self.cache_dir, fname)
                    if fname.startswith("_tmp_") or (fname.endswith(".mp3") and os.path.getsize(fpath) == 0):
                        os.remove(fpath)
            except OSError:
                pass

            try:
                self.gtts_cls = importlib.import_module("gtts").gTTS
            except Exception:
                self.gtts_cls = None
            self._has_ffmpeg = bool(shutil.which("ffmpeg"))
            if shutil.which("say"):
                self._macos_fr_voice, self._macos_en_voice = self._detect_macos_voices()

    def _detect_macos_voices(self):
        fr_voice = None
        en_voice = None
        try:
            res = subprocess.run(["say", "-v", "?"], capture_output=True, text=True, timeout=3)
            installed = {line.split()[0] for line in res.stdout.splitlines() if line.strip()}
            for candidate in ("Thomas", "Amélie", "Audrey", "Aurélie"):
                if candidate in installed:
                    fr_voice = candidate
                    break
            for candidate in ("Samantha", "Daniel", "Karen", "Moira", "Tessa", "Alex"):
                if candidate in installed:
                    en_voice = candidate
                    break
        except Exception:
            pass
        return fr_voice, en_voice

    def _convert_mp3_to_ogg(self, mp3_path, ogg_path):
        commands = [
            ["ffmpeg", "-y", "-i", mp3_path, "-ac", "2", "-c:a", "vorbis", "-strict", "-2", "-b:a", "64k", ogg_path],
            ["ffmpeg", "-y", "-i", mp3_path, "-ac", "2", "-c:a", "libvorbis", "-q:a", "2", ogg_path],
        ]
        for cmd in commands:
            try:
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
                if res.returncode == 0 and os.path.exists(ogg_path) and os.path.getsize(ogg_path) > 0:
                    return True
            except Exception:
                pass
        return False

    def is_busy(self):
        ch_busy = self.voice_channel.get_busy() if self.voice_channel else False
        proc_busy = (self.fallback_proc is not None and self.fallback_proc.poll() is None)
        return self.is_downloading or ch_busy or proc_busy

    def stop(self):
        self._req_id += 1
        self.is_downloading = False
        if self._web_sound:
            try:
                self._web_sound.stop()
            except Exception:
                pass
            self._web_sound = None
        if self.voice_channel and self.voice_channel.get_busy():
            self.voice_channel.stop()
        if not IS_WEB and self.fallback_proc and self.fallback_proc.poll() is None:
            try:
                self.fallback_proc.terminate()
            except Exception:
                pass
            self.fallback_proc = None

    def _candidate_paths(self, text, lang, ext):
        use_slow = (lang == "fr")
        speed_tag = "slow" if use_slow else "norm"
        d_new = hashlib.md5(f"{lang}:{speed_tag}:{text}".encode("utf-8")).hexdigest()
        d_old = hashlib.md5(f"{lang}_{text}".encode("utf-8")).hexdigest()
        d_slow_old = hashlib.md5(f"{lang}_slow_{text}".encode("utf-8")).hexdigest()
        return [
            os.path.join(self.cache_dir, f"{lang}_{speed_tag}_{d_new}.{ext}"),
            os.path.join(self.cache_dir, f"{lang}_{d_slow_old}.{ext}"),
            os.path.join(self.cache_dir, f"{lang}_{d_old}.{ext}"),
        ]

    def speak(self, text, lang="en"):
        if not text or not any(ch.isalnum() for ch in text):
            return
        self.stop()

        # 1. WebAssembly / pygbag branch: play pre-converted .ogg, fallback to natural browser TTS
        if IS_WEB:
            for ogg_path in self._candidate_paths(text, lang, "ogg"):
                if os.path.exists(ogg_path):
                    try:
                        self._web_sound = pygame.mixer.Sound(ogg_path)
                        if self.voice_channel:
                            self.voice_channel.play(self._web_sound)
                        else:
                            self._web_sound.play()
                        return
                    except Exception as e:
                        print(f"[WEB AUDIO] OGG playback failed ({ogg_path}): {e}")

            try:
                from platform import window
                js_lang = "fr-FR" if lang == "fr" else "en-US"
                rate = 0.92 if lang == "fr" else 0.98
                prefs = (
                    ["Google français", "Thomas", "Audrey", "Aurélie"]
                    if lang == "fr"
                    else ["Google US English", "Samantha", "Daniel", "Karen"]
                )
                window.eval(
                    f"if (window.speechSynthesis) {{"
                    f"  window.speechSynthesis.cancel();"
                    f"  var u = new SpeechSynthesisUtterance({json.dumps(text)});"
                    f"  u.lang = '{js_lang}'; u.rate = {rate};"
                    f"  var vs = window.speechSynthesis.getVoices() || [];"
                    f"  var prefs = {json.dumps(prefs)};"
                    f"  var picked = null;"
                    f"  for (var i = 0; i < prefs.length && !picked; i++) {{"
                    f"    picked = vs.find(v => v.name && v.name.indexOf(prefs[i]) !== -1);"
                    f"  }}"
                    f"  if (!picked) picked = vs.find(v => v.lang === '{js_lang}' && !v.localService) || vs.find(v => v.lang === '{js_lang}');"
                    f"  if (picked) u.voice = picked;"
                    f"  window.speechSynthesis.speak(u);"
                    f"}}"
                )
            except Exception as e:
                print(f"[WEB AUDIO] Web Speech fallback error: {e}")
            return

        # 2. Desktop branch: try cached .ogg first, then cached .mp3
        for ext in ("ogg", "mp3"):
            for path in self._candidate_paths(text, lang, ext):
                if os.path.exists(path) and os.path.getsize(path) > 0:
                    if self._play_file(path):
                        return

        # 3. Desktop live gTTS download & atomic cache (with 429 cooldown circuit-breaker)
        if self.gtts_cls is not None and time.monotonic() >= self._gtts_cooldown_until:
            self._req_id += 1
            req_id = self._req_id
            target_ogg = self._candidate_paths(text, lang, "ogg")[0]
            target_mp3 = self._candidate_paths(text, lang, "mp3")[0]
            tmp_mp3 = os.path.join(self.cache_dir, f"_tmp_{os.getpid()}_{req_id}.mp3")
            tmp_ogg = os.path.join(self.cache_dir, f"_tmp_{os.getpid()}_{req_id}.ogg")
            self.is_downloading = True

            def _download_and_play():
                try:
                    tts = self.gtts_cls(text=text, lang=lang, slow=(lang == "fr"))
                    tts.save(tmp_mp3)
                    if not os.path.exists(tmp_mp3) or os.path.getsize(tmp_mp3) == 0:
                        raise RuntimeError("Empty gTTS output")

                    saved_path = None
                    if self._has_ffmpeg and self._convert_mp3_to_ogg(tmp_mp3, tmp_ogg):
                        if os.path.exists(tmp_ogg) and os.path.getsize(tmp_ogg) > 0:
                            os.replace(tmp_ogg, target_ogg)
                            saved_path = target_ogg
                    if saved_path is None:
                        os.replace(tmp_mp3, target_mp3)
                        saved_path = target_mp3

                    if req_id == self._req_id:
                        if not self._play_file(saved_path):
                            self._system_fallback(text, lang)
                except Exception as e:
                    err_str = str(e)
                    if "429" in err_str or "Too Many Requests" in err_str:
                        self._gtts_cooldown_until = time.monotonic() + 300.0
                        print("[TTS] Google gTTS rate-limited (HTTP 429); pausing live cache downloads for 5m and using native voice.")
                    else:
                        self._gtts_cooldown_until = time.monotonic() + 60.0
                        print(f"[TTS] Live gTTS unavailable ({e}); pausing live cache downloads for 60s and using native voice.")
                    if req_id == self._req_id:
                        self._system_fallback(text, lang)
                finally:
                    for p in (tmp_mp3, tmp_ogg):
                        if os.path.exists(p):
                            try:
                                os.remove(p)
                            except OSError:
                                pass
                    if req_id == self._req_id:
                        self.is_downloading = False

            threading.Thread(target=_download_and_play, daemon=True).start()
        else:
            self._system_fallback(text, lang)

    def _play_file(self, filepath):
        try:
            sound = pygame.mixer.Sound(filepath)
            if self.voice_channel:
                self.voice_channel.play(sound)
            else:
                sound.play()
            return True
        except Exception:
            return False

    def _system_fallback(self, text, lang):
        if IS_WEB:
            return
        try:
            if shutil.which("say"):
                rate = "130" if lang == "fr" else "175"
                voice = self._macos_fr_voice if lang == "fr" else self._macos_en_voice
                if voice:
                    cmd = ["say", "-v", voice, "-r", rate, text]
                else:
                    cmd = ["say", "-r", rate, text]
                self.fallback_proc = subprocess.Popen(cmd)
            elif shutil.which("espeak-ng"):
                voice = "fr" if lang == "fr" else "en"
                speed = "120" if lang == "fr" else "150"
                self.fallback_proc = subprocess.Popen(["espeak-ng", f"-v{voice}", "-s", speed, text])
            elif shutil.which("espeak"):
                voice = "fr" if lang == "fr" else "en"
                speed = "120" if lang == "fr" else "150"
                self.fallback_proc = subprocess.Popen(["espeak", f"-v{voice}", "-s", speed, text])
        except Exception:
            pass


# -------------------------------------------------------------
# SCENE: START / TITLE SCREEN (TOUCH + KEYBOARD + GAMEPAD)
# -------------------------------------------------------------
class StartScene:
    def __init__(self, director):
        self.director = director
        self.pulse = 0
        self.bg_image = None
        base_dir = os.path.dirname(os.path.abspath(__file__))
        title_path = os.path.join(base_dir, "assets", "title_screen.png")
        if os.path.exists(title_path):
            try:
                img = pygame.image.load(title_path).convert()
                self.bg_image = pygame.transform.scale(img, (WIDTH, HEIGHT))
            except Exception:
                self.bg_image = None

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.director.sfx.play_gem()
            self.director.start_game()
        elif event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
            self.director.sfx.play_gem()
            self.director.start_game()
        elif event.type == pygame.JOYBUTTONDOWN and event.button in (0, 1, 7, 9):
            self.director.sfx.play_gem()
            self.director.start_game()

    def update(self):
        self.pulse += 1

    def draw(self, surface):
        if self.bg_image:
            surface.blit(self.bg_image, (0, 0))
        else:
            surface.fill(BG_COLOR)
            title = FONT_BIG.render("PIPPA'S SCHOOL QUEST", True, COLOR_ACCENT)
            surface.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 60)))

        if (self.pulse // 25) % 2 == 0:
            banner = pygame.Rect(WIDTH // 2 - 230, HEIGHT - 95, 460, 56)
            pygame.draw.rect(surface, (18, 20, 30), banner, border_radius=12)
            pygame.draw.rect(surface, COLOR_ACCENT, banner, width=3, border_radius=12)
            prompt = FONT_MED.render("TAP SCREEN or PRESS START", True, COLOR_ACCENT)
            surface.blit(prompt, prompt.get_rect(center=banner.center))


# -------------------------------------------------------------
# SCENE: MODE SELECT + TOP 10 LEADERBOARD
# -------------------------------------------------------------
class ModeSelectScene:
    def __init__(self, director):
        self.director = director
        self.options = [
            {"key": "campaign", "title": "PLAY GAME", "sub": "Campaign & High Scores"},
            {"key": "practice", "title": "PRACTICE A SCENE", "sub": "Atelier / Free Practice"},
        ]
        self.selected_idx = 0
        self.stick_cooldown = 15
        self.high_scores = load_high_scores()
        self.card_rects = [
            pygame.Rect(60, 180, 380, 120),
            pygame.Rect(60, 330, 380, 120),
        ]

    def _confirm(self):
        choice = self.options[self.selected_idx]["key"]
        self.director.sfx.play_gem()
        if choice == "campaign":
            self.director.practice_mode = False
            self.director.active_scene = NameEntryScene(self.director)
        else:
            self.director.practice_mode = True
            self.director.active_scene = PracticeSelectScene(self.director)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for idx, rect in enumerate(self.card_rects):
                if rect.collidepoint(event.pos):
                    self.selected_idx = idx
                    self._confirm()
                    return
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w, pygame.K_DOWN, pygame.K_s):
                self.selected_idx = (self.selected_idx + 1) % len(self.options)
                self.director.sfx.play_gem()
                self.stick_cooldown = 15
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self._confirm()
        elif event.type == pygame.JOYBUTTONDOWN and event.button in (0, 1, 7):
            self._confirm()
        elif event.type == pygame.JOYHATMOTION and event.value[1] != 0:
            self.selected_idx = (self.selected_idx + 1) % len(self.options)
            self.director.sfx.play_gem()
            self.stick_cooldown = 15

    def update(self):
        if self.stick_cooldown > 0:
            self.stick_cooldown -= 1
            return
        vy = self.director.get_stick_vertical()
        if abs(vy) > 0.5:
            self.selected_idx = (self.selected_idx + 1) % len(self.options)
            self.director.sfx.play_gem()
            self.stick_cooldown = 15

    def draw(self, surface):
        surface.fill(BG_COLOR)
        hdr = FONT_BIG.render("MAIN MENU", True, COLOR_ACCENT)
        surface.blit(hdr, hdr.get_rect(center=(WIDTH // 2, 75)))

        # Mode Cards (Left)
        for idx, opt in enumerate(self.options):
            rect = self.card_rects[idx]
            is_sel = (idx == self.selected_idx)
            pygame.draw.rect(surface, COLOR_CARD_SEL if is_sel else COLOR_CARD, rect, border_radius=12)
            pygame.draw.rect(surface, COLOR_ACCENT if is_sel else COLOR_WALL, rect, width=3, border_radius=12)
            t1 = FONT_MED.render(opt["title"], True, COLOR_ACCENT if is_sel else COLOR_TEXT_LIT)
            t2 = FONT_SMALL.render(opt["sub"], True, COLOR_TEXT_DIM)
            surface.blit(t1, (rect.x + 24, rect.y + 24))
            surface.blit(t2, (rect.x + 24, rect.y + 72))

        # High Score Leaderboard (Right)
        lb_rect = pygame.Rect(480, 150, 360, 420)
        pygame.draw.rect(surface, COLOR_CARD, lb_rect, border_radius=12)
        pygame.draw.rect(surface, COLOR_TARGET, lb_rect, width=2, border_radius=12)
        lb_title = FONT_MED.render("TOP 10 SCORES", True, COLOR_TARGET)
        surface.blit(lb_title, lb_title.get_rect(center=(lb_rect.centerx, lb_rect.y + 30)))

        if not self.high_scores:
            empty = FONT_SMALL.render("No scores yet — play a game!", True, COLOR_TEXT_DIM)
            surface.blit(empty, empty.get_rect(center=lb_rect.center))
        else:
            for i, (pname, pscore) in enumerate(self.high_scores):
                y = lb_rect.y + 68 + i * 33
                row_txt = FONT_SMALL.render(f"{i+1:2d}. {pname:<12} {pscore:05d}", True, COLOR_TEXT_LIT)
                surface.blit(row_txt, (lb_rect.x + 26, y))


# -------------------------------------------------------------
# SCENE: ARCADE NAME ENTRY (KEYBOARD + TABLET QUICK-TAP KEYS)
# -------------------------------------------------------------
class NameEntryScene:
    def __init__(self, director):
        self.director = director
        self.name = self.director.player_name or "PIPPA"
        self.presets = ["PIPPA", "MARRYO", "GUEST"]
        self.preset_rects = [
            pygame.Rect(180 + i * 190, 250, 160, 46) for i in range(len(self.presets))
        ]
        self.keys_layout = [
            "ABCDEFGHIJ",
            "KLMNOPQRST",
            "UVWXYZ",
        ]
        self.key_rects = []
        for r_idx, row in enumerate(self.keys_layout):
            start_x = (WIDTH - len(row) * 62) // 2
            y = 325 + r_idx * 58
            for c_idx, ch in enumerate(row):
                self.key_rects.append((ch, pygame.Rect(start_x + c_idx * 62, y, 54, 48)))

        self.del_rect = pygame.Rect(210, 515, 200, 54)
        self.ok_rect = pygame.Rect(450, 515, 240, 54)

    def _confirm(self):
        self.director.player_name = self.name.strip() or "PIPPA"
        self.director.sfx.play_gem()
        self.director.active_scene = CharacterSelectScene(self.director)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos
            for preset, rect in zip(self.presets, self.preset_rects):
                if rect.collidepoint(pos):
                    self.name = preset
                    self.director.sfx.play_gem()
                    return
            for ch, rect in self.key_rects:
                if rect.collidepoint(pos) and len(self.name) < 10:
                    self.name += ch
                    self.director.sfx.play_gem()
                    return
            if self.del_rect.collidepoint(pos):
                self.name = self.name[:-1]
                self.director.sfx.play_buzz()
                return
            if self.ok_rect.collidepoint(pos):
                self._confirm()
                return

        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._confirm()
            elif event.key == pygame.K_BACKSPACE:
                self.name = self.name[:-1]
            elif event.key == pygame.K_ESCAPE:
                self.director.return_to_menu()
            elif event.unicode and event.unicode.isalnum() and len(self.name) < 10:
                self.name += event.unicode.upper()
        elif event.type == pygame.JOYBUTTONDOWN and event.button in (0, 1, 7):
            self._confirm()

    def update(self):
        pass

    def draw(self, surface):
        surface.fill(BG_COLOR)
        hdr = FONT_BIG.render("ENTER YOUR NAME", True, COLOR_ACCENT)
        surface.blit(hdr, hdr.get_rect(center=(WIDTH // 2, 70)))

        # Name Box
        box = pygame.Rect(WIDTH // 2 - 200, 130, 400, 80)
        pygame.draw.rect(surface, COLOR_CARD_SEL, box, border_radius=12)
        pygame.draw.rect(surface, COLOR_ACCENT, box, width=3, border_radius=12)
        txt = FONT_BIG.render(self.name + "_", True, COLOR_TEXT_LIT)
        surface.blit(txt, txt.get_rect(center=box.center))

        # Quick Presets
        for preset, rect in zip(self.presets, self.preset_rects):
            pygame.draw.rect(surface, COLOR_CARD, rect, border_radius=8)
            pygame.draw.rect(surface, COLOR_TARGET, rect, width=2, border_radius=8)
            p_txt = FONT_SMALL.render(preset, True, COLOR_TEXT_LIT)
            surface.blit(p_txt, p_txt.get_rect(center=rect.center))

        # On-screen A-Z keys
        for ch, rect in self.key_rects:
            pygame.draw.rect(surface, COLOR_CARD, rect, border_radius=8)
            pygame.draw.rect(surface, COLOR_WALL, rect, width=2, border_radius=8)
            c_txt = FONT_MED.render(ch, True, COLOR_TEXT_LIT)
            surface.blit(c_txt, c_txt.get_rect(center=rect.center))

        # DEL & START buttons
        pygame.draw.rect(surface, COLOR_FEEDBACK, self.del_rect, border_radius=10)
        del_surf = FONT_MED.render("DELETE", True, COLOR_TEXT_LIT)
        surface.blit(del_surf, del_surf.get_rect(center=self.del_rect.center))

        pygame.draw.rect(surface, COLOR_SUCCESS, self.ok_rect, border_radius=10)
        ok_surf = FONT_MED.render("CONTINUE ->", True, COLOR_TEXT_LIT)
        surface.blit(ok_surf, ok_surf.get_rect(center=self.ok_rect.center))


# -------------------------------------------------------------
# SCENE: PRACTICE MODE SELECTOR (TOUCH + KEYBOARD + GAMEPAD)
# -------------------------------------------------------------
class PracticeSelectScene:
    def __init__(self, director):
        self.director = director
        self.practice_lang = director.practice_lang
        self.options = [
            {"key": "addition", "label": "Column Addition with Carryover"},
            {"key": "compare", "label": "Number Comparison (<, =, >)"},
            {"key": "number_bond", "label": "Number Bonds (4 Progressive Modes)"},
            {"key": "french_words", "label": "French Sight Words (Mots)"},
            {"key": "french_spelling", "label": "French Spelling (Dictée)"},
            {"key": "french_sentence", "label": "French Sentence Train (Phrases)"},
        ]
        self.selected_idx = 0
        self.stick_cooldown = 15
        self.card_rects = [
            pygame.Rect(140, 162 + i * 68, 620, 56) for i in range(len(self.options))
        ]
        self.lang_rect = pygame.Rect(WIDTH // 2 - 160, 105, 320, 44)
        self.back_rect = pygame.Rect(30, 25, 130, 40)

    def _confirm(self):
        self.director.practice_lang = self.practice_lang
        self.director.pending_practice_key = self.options[self.selected_idx]["key"]
        self.director.sfx.play_gem()
        self.director.active_scene = CharacterSelectScene(self.director)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.back_rect.collidepoint(event.pos):
                self.director.return_to_menu()
                return
            if self.lang_rect.collidepoint(event.pos):
                self.practice_lang = "fr" if self.practice_lang == "en" else "en"
                self.director.practice_lang = self.practice_lang
                self.director.sfx.play_gem()
                return
            for idx, rect in enumerate(self.card_rects):
                if rect.collidepoint(event.pos):
                    self.selected_idx = idx
                    self._confirm()
                    return
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.director.return_to_menu()
            elif event.key in (pygame.K_UP, pygame.K_w):
                self.selected_idx = (self.selected_idx - 1) % len(self.options)
                self.director.sfx.play_gem()
                self.stick_cooldown = 15
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_idx = (self.selected_idx + 1) % len(self.options)
                self.director.sfx.play_gem()
                self.stick_cooldown = 15
            elif event.key in (pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_d):
                self.practice_lang = "fr" if self.practice_lang == "en" else "en"
                self.director.practice_lang = self.practice_lang
                self.director.sfx.play_gem()
                self.stick_cooldown = 15
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self._confirm()
        elif event.type == pygame.JOYBUTTONDOWN and event.button in (0, 1, 7):
            self._confirm()
        elif event.type == pygame.JOYHATMOTION:
            hx, hy = event.value
            if hy != 0:
                self.selected_idx = (self.selected_idx - hy) % len(self.options)
                self.director.sfx.play_gem()
                self.stick_cooldown = 15
            if hx != 0:
                self.practice_lang = "fr" if self.practice_lang == "en" else "en"
                self.director.practice_lang = self.practice_lang
                self.director.sfx.play_gem()
                self.stick_cooldown = 15

    def update(self):
        if self.stick_cooldown > 0:
            self.stick_cooldown -= 1
            return
        vy = self.director.get_stick_vertical()
        hx = self.director.get_stick_horizontal()
        if abs(vy) > 0.5:
            self.selected_idx = (self.selected_idx + (1 if vy > 0 else -1)) % len(self.options)
            self.director.sfx.play_gem()
            self.stick_cooldown = 15
        elif abs(hx) > 0.5:
            self.practice_lang = "fr" if self.practice_lang == "en" else "en"
            self.director.practice_lang = self.practice_lang
            self.director.sfx.play_gem()
            self.stick_cooldown = 15

    def draw(self, surface):
        surface.fill(BG_COLOR)
        pygame.draw.rect(surface, COLOR_CARD, self.back_rect, border_radius=8)
        pygame.draw.rect(surface, COLOR_WALL, self.back_rect, width=2, border_radius=8)
        b_txt = FONT_SMALL.render("<- MENU", True, COLOR_TEXT_LIT)
        surface.blit(b_txt, b_txt.get_rect(center=self.back_rect.center))

        hdr = FONT_BIG.render("PRACTICE ARENA", True, COLOR_ACCENT)
        surface.blit(hdr, hdr.get_rect(center=(WIDTH // 2, 55)))

        lang_col = COLOR_FR_SCHOOL if self.practice_lang == "fr" else COLOR_EN_SCHOOL
        pygame.draw.rect(surface, lang_col, self.lang_rect, border_radius=20)
        lang_lbl = (
            "Language: FRANÇAIS (tap to switch)"
            if self.practice_lang == "fr"
            else "Language: ENGLISH (tap to switch)"
        )
        l_txt = FONT_SMALL.render(lang_lbl, True, COLOR_TEXT_LIT)
        surface.blit(l_txt, l_txt.get_rect(center=self.lang_rect.center))

        for idx, opt in enumerate(self.options):
            rect = self.card_rects[idx]
            is_sel = (idx == self.selected_idx)
            pygame.draw.rect(surface, COLOR_CARD_SEL if is_sel else COLOR_CARD, rect, border_radius=10)
            pygame.draw.rect(surface, COLOR_ACCENT if is_sel else COLOR_WALL, rect, width=3, border_radius=10)
            lbl = FONT_MED.render(opt["label"], True, COLOR_ACCENT if is_sel else COLOR_TEXT_LIT)
            surface.blit(lbl, lbl.get_rect(center=rect.center))


# -------------------------------------------------------------
# SCENE: CHARACTER SELECT (TOUCH + KEYBOARD + GAMEPAD)
# -------------------------------------------------------------
class CharacterSelectScene:
    def __init__(self, director):
        self.director = director
        self.selected_idx = 0
        self.pulse = 0
        self.stick_cooldown = 15
        self.previews = {
            k: load_character_sprite(k, target_height=110) for k in CHARACTER_KEYS
        }
        card_w = 185
        gap = 24
        total_w = len(CHARACTER_KEYS) * card_w + (len(CHARACTER_KEYS) - 1) * gap
        start_x = (WIDTH - total_w) // 2
        self.card_rects = [
            pygame.Rect(start_x + i * (card_w + gap), 160, card_w, 290)
            for i in range(len(CHARACTER_KEYS))
        ]

    def _confirm(self):
        chosen_key = CHARACTER_KEYS[self.selected_idx]
        self.director.sfx.play_gem()
        self.director.set_character(chosen_key)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for idx, rect in enumerate(self.card_rects):
                if rect.collidepoint(event.pos):
                    self.selected_idx = idx
                    self._confirm()
                    return
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.director.return_to_menu()
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.selected_idx = (self.selected_idx - 1) % len(CHARACTER_KEYS)
                self.director.sfx.play_gem()
                self.stick_cooldown = 15
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.selected_idx = (self.selected_idx + 1) % len(CHARACTER_KEYS)
                self.director.sfx.play_gem()
                self.stick_cooldown = 15
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER):
                self._confirm()
        elif event.type == pygame.JOYBUTTONDOWN and event.button in (0, 1, 7):
            self._confirm()
        elif event.type == pygame.JOYHATMOTION and event.value[0] != 0:
            self.selected_idx = (self.selected_idx + event.value[0]) % len(CHARACTER_KEYS)
            self.director.sfx.play_gem()
            self.stick_cooldown = 15

    def update(self):
        self.pulse += 1
        if self.stick_cooldown > 0:
            self.stick_cooldown -= 1
            return
        hx = self.director.get_stick_horizontal()
        if abs(hx) > 0.5:
            self.selected_idx = (self.selected_idx + (1 if hx > 0 else -1)) % len(CHARACTER_KEYS)
            self.director.sfx.play_gem()
            self.stick_cooldown = 15

    def draw(self, surface):
        surface.fill(BG_COLOR)
        hdr = FONT_BIG.render("CHOOSE YOUR HERO", True, COLOR_ACCENT)
        surface.blit(hdr, hdr.get_rect(center=(WIDTH // 2, 75)))

        for idx, key in enumerate(CHARACTER_KEYS):
            rect = self.card_rects[idx]
            info = CHARACTERS[key]
            is_sel = (idx == self.selected_idx)
            pygame.draw.rect(surface, COLOR_CARD_SEL if is_sel else COLOR_CARD, rect, border_radius=12)
            pygame.draw.rect(surface, COLOR_ACCENT if is_sel else COLOR_WALL, rect, width=3, border_radius=12)

            spr = self.previews[key]
            surface.blit(spr, spr.get_rect(center=(rect.centerx, rect.y + 100)))

            name_surf = FONT_MED.render(info["name"], True, COLOR_ACCENT if is_sel else COLOR_TEXT_LIT)
            surface.blit(name_surf, name_surf.get_rect(center=(rect.centerx, rect.y + 195)))

            role_surf = FONT_TINY.render(info["title"], True, COLOR_TEXT_DIM)
            surface.blit(role_surf, role_surf.get_rect(center=(rect.centerx, rect.y + 235)))

        sel_info = CHARACTERS[CHARACTER_KEYS[self.selected_idx]]
        desc = FONT_SMALL.render(sel_info["desc_en"], True, COLOR_TEXT_LIT)
        surface.blit(desc, desc.get_rect(center=(WIDTH // 2, 515)))

        hint = FONT_SMALL.render("Tap a hero or press ENTER to begin!", True, COLOR_SUCCESS)
        surface.blit(hint, hint.get_rect(center=(WIDTH // 2, 575)))


# -------------------------------------------------------------
# SCENE: OVERWORLD MAZE (KEYBOARD + GAMEPAD + TOUCH STEERING)
# -------------------------------------------------------------
class MazeScene:
    def __init__(self, director, layout):
        self.director = director
        self.layout = layout
        self.tile_size = 50
        self.walls = []
        self.gems = []
        self.school_fr_rect = None
        self.school_en_rect = None
        self.hovered_school = None
        self.touch_target = None

        self.player_rect = pygame.Rect(0, 0, 24, 28)
        self.speed = 5
        self.load_map()

    def load_map(self):
        self.walls.clear()
        self.gems.clear()
        self.school_fr_rect = None
        self.school_en_rect = None
        gem_colors = [COLOR_RUBY, COLOR_EMERALD, COLOR_DIAMOND]

        for r_idx, row in enumerate(self.layout):
            for c_idx, ch in enumerate(row):
                x = c_idx * self.tile_size
                y = r_idx * self.tile_size + 75
                if ch == "#":
                    self.walls.append(pygame.Rect(x, y, self.tile_size, self.tile_size))
                elif ch == ".":
                    self.gems.append({
                        "rect": pygame.Rect(x + 18, y + 18, 14, 14),
                        "color": random.choice(gem_colors),
                    })
                elif ch == "F":
                    self.school_fr_rect = pygame.Rect(x, y, self.tile_size * 2, self.tile_size)
                elif ch == "E":
                    self.school_en_rect = pygame.Rect(x - self.tile_size, y, self.tile_size * 2, self.tile_size)
                elif ch == "P":
                    self.player_rect.center = (x + self.tile_size // 2, y + self.tile_size // 2)

    def reset_after_school(self, school_lang):
        self.touch_target = None
        if school_lang == "fr" and self.school_fr_rect:
            self.player_rect.x = self.school_fr_rect.right + 10
            self.player_rect.y = self.school_fr_rect.y + 10
        elif school_lang == "en" and self.school_en_rect:
            self.player_rect.x = self.school_en_rect.left - 35
            self.player_rect.y = self.school_en_rect.y + 10
        self.hovered_school = None

    def is_complete(self):
        return (
            self.director.school_fr_done
            and self.director.school_en_done
            and len(self.gems) == 0
        )

    def get_hud_text(self):
        fr_tag = "OK" if self.director.school_fr_done else "--"
        en_tag = "OK" if self.director.school_en_done else "--"
        return f"Gems: {len(self.gems)} | FR:{fr_tag} EN:{en_tag}"

    def try_enter_school(self):
        if self.school_fr_rect and self.player_rect.colliderect(self.school_fr_rect):
            if not self.director.school_fr_done:
                self.director.enter_school("fr")
            else:
                self.director.sfx.play_buzz()
        elif self.school_en_rect and self.player_rect.colliderect(self.school_en_rect):
            if not self.director.school_en_done:
                self.director.enter_school("en")
            else:
                self.director.sfx.play_buzz()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.school_fr_rect and self.school_fr_rect.collidepoint(event.pos):
                if self.player_rect.colliderect(self.school_fr_rect.inflate(40, 40)):
                    if not self.director.school_fr_done:
                        self.director.enter_school("fr")
                        return
            if self.school_en_rect and self.school_en_rect.collidepoint(event.pos):
                if self.player_rect.colliderect(self.school_en_rect.inflate(40, 40)):
                    if not self.director.school_en_done:
                        self.director.enter_school("en")
                        return
            self.touch_target = event.pos
        elif event.type == pygame.MOUSEMOTION and pygame.mouse.get_pressed()[0]:
            self.touch_target = event.pos
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.touch_target = None
        elif event.type == pygame.JOYBUTTONDOWN and event.button in (0, 1):
            self.try_enter_school()
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_KP_ENTER):
                self.try_enter_school()
            elif event.key == pygame.K_ESCAPE:
                self.director.return_to_menu()

    def update(self):
        move_x, move_y = self.director.get_movement_vector(self.speed)

        if move_x == 0 and move_y == 0 and self.touch_target:
            dx = self.touch_target[0] - self.player_rect.centerx
            dy = self.touch_target[1] - self.player_rect.centery
            dist = math.hypot(dx, dy)
            if dist > 6:
                move_x = (dx / dist) * self.speed
                move_y = (dy / dist) * self.speed

        # X collision
        self.player_rect.x += int(move_x)
        for wall in self.walls:
            if self.player_rect.colliderect(wall):
                if move_x > 0:
                    self.player_rect.right = wall.left
                elif move_x < 0:
                    self.player_rect.left = wall.right

        # Y collision
        self.player_rect.y += int(move_y)
        for wall in self.walls:
            if self.player_rect.colliderect(wall):
                if move_y > 0:
                    self.player_rect.bottom = wall.top
                elif move_y < 0:
                    self.player_rect.top = wall.bottom

        # Clamp to outer edges of schools & screen bounds
        if self.school_fr_rect and self.player_rect.colliderect(self.school_fr_rect):
            if self.player_rect.left < self.school_fr_rect.left:
                self.player_rect.left = self.school_fr_rect.left
        if self.school_en_rect and self.player_rect.colliderect(self.school_en_rect):
            if self.player_rect.right > self.school_en_rect.right:
                self.player_rect.right = self.school_en_rect.right
        self.player_rect.clamp_ip(pygame.Rect(0, 50, WIDTH, HEIGHT - 50))

        # Gem Pickups
        for gem in self.gems[:]:
            if self.player_rect.colliderect(gem["rect"]):
                self.gems.remove(gem)
                self.director.score += 5
                self.director.sfx.play_gem()
                if self.director.is_level_complete():
                    self.director.advance_level()
                    return

        # School Proximity
        current_contact = None
        if self.school_fr_rect and self.player_rect.colliderect(self.school_fr_rect):
            current_contact = "fr"
        elif self.school_en_rect and self.player_rect.colliderect(self.school_en_rect):
            current_contact = "en"

        if current_contact and current_contact != self.hovered_school:
            is_done = self.director.school_fr_done if current_contact == "fr" else self.director.school_en_done
            if not is_done:
                msg = "Entre à l'école !" if current_contact == "fr" else "Tap or press Enter to enter English School!"
                self.director.speech.speak(msg, lang=current_contact)
        self.hovered_school = current_contact

    def draw(self, surface):
        surface.fill(BG_COLOR)
        for wall in self.walls:
            pygame.draw.rect(surface, COLOR_WALL, wall, border_radius=4)
            pygame.draw.rect(surface, (60, 70, 95), wall, width=1, border_radius=4)

        for gem in self.gems:
            pygame.draw.rect(surface, gem["color"], gem["rect"], border_radius=3)

        if self.school_fr_rect:
            fr_col = COLOR_SCHOOL_DONE if self.director.school_fr_done else COLOR_FR_SCHOOL
            pygame.draw.rect(surface, fr_col, self.school_fr_rect, border_radius=6)
            lbl = "ECOLE (OK)" if self.director.school_fr_done else "ECOLE (FR)"
            txt = FONT_SMALL.render(lbl, True, COLOR_TEXT_LIT)
            surface.blit(txt, txt.get_rect(center=self.school_fr_rect.center))

        if self.school_en_rect:
            en_col = COLOR_SCHOOL_DONE if self.director.school_en_done else COLOR_EN_SCHOOL
            pygame.draw.rect(surface, en_col, self.school_en_rect, border_radius=6)
            lbl = "SCHOOL (OK)" if self.director.school_en_done else "SCHOOL (EN)"
            txt = FONT_SMALL.render(lbl, True, COLOR_TEXT_LIT)
            surface.blit(txt, txt.get_rect(center=self.school_en_rect.center))

        spr_rect = self.director.maze_player_sprite.get_rect(center=self.player_rect.center)
        surface.blit(self.director.maze_player_sprite, spr_rect)

        if self.hovered_school == "fr" and not self.director.school_fr_done:
            p = FONT_MED.render("Appuie / Touche l'ÉCOLE pour entrer !", True, COLOR_ACCENT)
            surface.blit(p, p.get_rect(center=(WIDTH // 2, HEIGHT - 32)))
        elif self.hovered_school == "en" and not self.director.school_en_done:
            p = FONT_MED.render("Tap SCHOOL or press ENTER to enter!", True, COLOR_ACCENT)
            surface.blit(p, p.get_rect(center=(WIDTH // 2, HEIGHT - 32)))


# -------------------------------------------------------------
# SCENE: VICTORY / CAMPAIGN COMPLETE
# -------------------------------------------------------------
class VictoryScene:
    def __init__(self, director):
        self.director = director
        save_high_score(director.player_name, director.score)
        self.director.sfx.play_level_up()
        self.stars = [
            (
                random.randint(40, WIDTH - 40),
                random.randint(90, HEIGHT - 90),
                random.choice([COLOR_ACCENT, COLOR_DIAMOND, COLOR_EMERALD]),
            )
            for _ in range(45)
        ]

    def handle_event(self, event):
        if (
            (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1)
            or (event.type == pygame.KEYDOWN and event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE))
            or (event.type == pygame.JOYBUTTONDOWN and event.button in (0, 1, 7))
        ):
            self.director.return_to_menu()

    def update(self):
        pass

    def draw(self, surface):
        surface.fill(BG_COLOR)
        for sx, sy, col in self.stars:
            pygame.draw.circle(surface, col, (sx, sy), 3)

        t1 = FONT_BIG.render("VICTORY!", True, COLOR_ACCENT)
        surface.blit(t1, t1.get_rect(center=(WIDTH // 2, 170)))

        t2 = FONT_MED.render(f"Well done, {self.director.player_name}!", True, COLOR_SUCCESS)
        surface.blit(t2, t2.get_rect(center=(WIDTH // 2, 250)))

        t3 = FONT_MED.render(f"Final Score: {self.director.score:05d}", True, COLOR_TEXT_LIT)
        surface.blit(t3, t3.get_rect(center=(WIDTH // 2, 320)))

        spr = self.director.math_player_sprite
        surface.blit(spr, spr.get_rect(center=(WIDTH // 2, 420)))

        t4 = FONT_SMALL.render("Tap anywhere or press ENTER to return to Menu", True, COLOR_TARGET)
        surface.blit(t4, t4.get_rect(center=(WIDTH // 2, 540)))


# -------------------------------------------------------------
# GAME DIRECTOR
# -------------------------------------------------------------
class GameDirector:
    def __init__(self, character_key="pippa"):
        self.score = 0
        self.combo = 0
        self.current_level = 1
        self.language = "en"
        self.last_school = "en"
        self.player_name = "PIPPA"
        self.character_key = character_key
        self.current_theme = "paris_nuit"

        self.practice_mode = False
        self.practice_lang = "fr"
        self.pending_practice_key = None

        self.school_fr_done = False
        self.school_en_done = False

        self.sfx = SoundFX()
        self.speech = SmartSpeechEngine()
        self.controller = None
        self.init_controller()

        self.digit_w, self.digit_h = FONT_BIG.size("1")
        self.player_sprite_h = 72
        self.math_player_sprite = load_character_sprite(self.character_key, target_height=self.player_sprite_h)
        self.maze_player_sprite = load_character_sprite(self.character_key, target_height=34)
        self.player_sprite = self.math_player_sprite

        self.mazes = load_mazes()
        self.worlds = load_worlds()
        self.overworld_scene = None
        self.maze_scene = None
        self.active_scene = StartScene(self)

        self._screenshot_pending = False
        self._screenshot_toast_msg = ""
        self._screenshot_toast_timer = 0

    def init_controller(self):
        try:
            if pygame.joystick.get_count() > 0:
                self.controller = pygame.joystick.Joystick(0)
            else:
                self.controller = None
        except Exception:
            self.controller = None

    def start_game(self):
        self.active_scene = ModeSelectScene(self)

    def return_to_menu(self):
        self.speech.stop()
        if not self.practice_mode and self.score > 0:
            save_high_score(self.player_name, self.score)
        self.score = 0
        self.combo = 0
        self.current_level = 1
        self.practice_mode = False
        self.active_scene = ModeSelectScene(self)

    def set_character(self, char_key):
        self.character_key = char_key
        self.math_player_sprite = load_character_sprite(char_key, target_height=self.player_sprite_h)
        self.maze_player_sprite = load_character_sprite(char_key, target_height=34)
        self.player_sprite = self.math_player_sprite

        if self.practice_mode:
            self.launch_practice_scene(self.pending_practice_key, self.practice_lang)
        else:
            self.score = 0
            self.combo = 0
            self.load_level(1)

    def load_level(self, level_num):
        self.current_level = level_num
        cfg = LEVELS.get(level_num)
        if not cfg:
            self.active_scene = VictoryScene(self)
            return

        overworld_type = cfg.get("overworld_type", "maze")
        if overworld_type == "platformer" and self.worlds:
            world_id = cfg.get("world_id", "WORLD_1")
            w_data = self.worlds.get(world_id) or next(iter(self.worlds.values()))
            self.current_theme = w_data.get("theme", "paris_nuit")
            self.overworld_scene = PlatformerScene(
                self, w_data["layout"], theme_name=self.current_theme
            )
        else:
            self.current_theme = cfg.get("theme", "paris_nuit")
            maze_id = cfg.get("maze_id", "MAZE_A")
            layout = self.mazes.get(maze_id) or next(iter(self.mazes.values()))
            self.overworld_scene = MazeScene(self, layout)

        self.maze_scene = self.overworld_scene
        self.school_fr_done = (self.overworld_scene.school_fr_rect is None)
        self.school_en_done = (self.overworld_scene.school_en_rect is None)
        self.active_scene = self.overworld_scene

    def is_level_complete(self):
        if not self.overworld_scene:
            return False
        if hasattr(self.overworld_scene, "is_complete"):
            return self.overworld_scene.is_complete()
        return self.school_fr_done and self.school_en_done

    def advance_level(self):
        self.speech.stop()
        self.sfx.play_level_up()
        next_lvl = self.current_level + 1
        if next_lvl in LEVELS:
            self.load_level(next_lvl)
        else:
            self.active_scene = VictoryScene(self)

    def launch_practice_scene(self, scene_key, lang):
        self.speech.stop()
        self.language = lang
        pool = [t for t in CUSTOM_THEMES if t != self.current_theme] or list(CUSTOM_THEMES)
        self.current_theme = random.choice(pool)
        cfg = LEVELS.get(1, {})
        quota = 999
        if scene_key == "addition":
            self.active_scene = AdditionCarryoverScene(
                self,
                total_challenges=quota,
                language=lang,
                num1_range=cfg.get("num1_range", (10, 19)),
                num2_range=cfg.get("num2_range", (4, 19)),
            )
        elif scene_key == "compare":
            self.active_scene = CompareScene(
                self,
                total_challenges=quota,
                language=lang,
                mode="operator",
            )
        elif scene_key == "number_bond":
            self.active_scene = NumberBondScene(
                self,
                total_challenges=quota,
                language=lang,
                mode="progressive",
                allow_mode_switch=True,
            )
        elif scene_key == "french_words":
            self.language = "fr"
            self.active_scene = FrenchWordContextScene(self, total_challenges=quota)
        elif scene_key == "french_spelling":
            self.language = "fr"
            self.active_scene = FrenchSpellingScene(self, total_challenges=quota)
        elif scene_key == "french_sentence":
            self.language = "fr"
            self.active_scene = FrenchSentenceTrainScene(self, total_challenges=quota)
        else:
            self.active_scene = AdditionCarryoverScene(
                self,
                total_challenges=quota,
                language=lang,
                num1_range=cfg.get("num1_range", (10, 19)),
                num2_range=cfg.get("num2_range", (4, 19)),
            )

    def enter_school(self, lang="en"):
        self.speech.stop()
        self.language = lang
        self.last_school = lang
        cfg = LEVELS.get(self.current_level, LEVELS.get(1, {}))
        default_quota = cfg.get("challenges_per_school", 3)
        tiers = cfg.get("tiers", ["TIER_1", "TIER_2"])

        if lang == "fr":
            fr_quota = cfg.get("french_challenges", default_quota)
            fr_theme = cfg.get("french_theme", cfg.get("classroom_theme"))
            fr_type = cfg.get("french_scene_type", "french_words")
            if fr_type == "french_spelling":
                self.active_scene = FrenchSpellingScene(
                    self, total_challenges=fr_quota, tier=tiers, theme_name=fr_theme
                )
            elif fr_type == "french_sentence":
                self.active_scene = FrenchSentenceTrainScene(
                    self, total_challenges=fr_quota, tier=tiers, theme_name=fr_theme
                )
            elif fr_type == "french_words":
                self.active_scene = FrenchWordContextScene(
                    self, total_challenges=fr_quota, tier=tiers, theme_name=fr_theme
                )
            elif fr_type == "compare":
                self.active_scene = CompareScene(
                    self,
                    total_challenges=fr_quota,
                    language=lang,
                    mode=cfg.get("compare_mode", "operator"),
                    theme_name=fr_theme,
                    num_range=cfg.get("compare_range", (10, 99)),
                )
            elif fr_type == "number_bond":
                self.active_scene = NumberBondScene(
                    self,
                    total_challenges=fr_quota,
                    language=lang,
                    mode=cfg.get("bond_mode", "progressive"),
                    stages=cfg.get("bond_stages"),
                    whole_range=cfg.get("bond_whole_range", (5, 10)),
                    theme_name=fr_theme,
                )
            else:
                self.active_scene = AdditionCarryoverScene(
                    self,
                    total_challenges=fr_quota,
                    language=lang,
                    num1_range=cfg.get("num1_range", (10, 19)),
                    num2_range=cfg.get("num2_range", (4, 19)),
                    theme_name=fr_theme,
                )
        else:
            en_quota = cfg.get("english_challenges", default_quota)
            en_theme = cfg.get("english_theme", cfg.get("classroom_theme"))
            en_type = cfg.get("english_scene_type", cfg.get("scene_type", "addition"))
            if en_type == "compare":
                self.active_scene = CompareScene(
                    self,
                    total_challenges=en_quota,
                    language=lang,
                    mode=cfg.get("compare_mode", "operator"),
                    theme_name=en_theme,
                    num_range=cfg.get("compare_range", (10, 99)),
                )
            elif en_type == "number_bond":
                self.active_scene = NumberBondScene(
                    self,
                    total_challenges=en_quota,
                    language=lang,
                    mode=cfg.get("bond_mode", "progressive"),
                    stages=cfg.get("bond_stages"),
                    whole_range=cfg.get("bond_whole_range", (5, 10)),
                    theme_name=en_theme,
                )
            else:
                self.active_scene = AdditionCarryoverScene(
                    self,
                    total_challenges=en_quota,
                    language=lang,
                    num1_range=cfg.get("num1_range", (10, 19)),
                    num2_range=cfg.get("num2_range", (4, 19)),
                    theme_name=en_theme,
                )

    def exit_school(self):
        self.speech.stop()
        if self.practice_mode:
            self.return_to_menu()
            return
        if self.last_school == "fr":
            self.school_fr_done = True
        elif self.last_school == "en":
            self.school_en_done = True

        if self.is_level_complete():
            self.advance_level()
        else:
            self.overworld_scene.reset_after_school(self.last_school)
            self.active_scene = self.overworld_scene

    # ---- Controller & Keyboard Input Helpers ----
    def get_stick_axes(self):
        if not self.controller:
            return 0.0, 0.0
        lx = self.controller.get_axis(0)
        ly = self.controller.get_axis(1)
        if sys.platform == "darwin":
            ly = -ly
        rx, ry = 0.0, 0.0
        num_axes = self.controller.get_numaxes()
        if num_axes == 4:
            rx, ry = self.controller.get_axis(2), self.controller.get_axis(3)
        elif num_axes >= 5:
            rx, ry = self.controller.get_axis(3), self.controller.get_axis(4)
        if sys.platform == "darwin":
            ry = -ry
        if (abs(rx) + abs(ry)) > (abs(lx) + abs(ly)) and (abs(rx) + abs(ry)) > 0.2:
            return rx, ry
        if (abs(lx) + abs(ly)) > 0.2:
            return lx, ly
        return 0.0, 0.0

    def get_stick_vertical(self):
        return self.get_stick_axes()[1]

    def get_stick_horizontal(self):
        return self.get_stick_axes()[0]

    def get_movement_vector(self, speed=5):
        move_x, move_y = 0.0, 0.0
        ax, ay = self.get_stick_axes()
        if abs(ax) > 0.2:
            move_x += ax * speed
        if abs(ay) > 0.2:
            move_y += ay * speed

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_x = -speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_x = speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            move_y = -speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            move_y = speed
        return move_x, move_y

    def handle_global_event(self, event):
        if event.type == pygame.JOYDEVICEADDED:
            self.init_controller()
        elif event.type == pygame.JOYDEVICEREMOVED:
            self.controller = None
        elif not IS_WEB and event.type == pygame.KEYDOWN and event.key == pygame.K_F12:
            self._screenshot_pending = True

    def _save_screenshot(self, surface):
        try:
            out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs", "screenshots")
            os.makedirs(out_dir, exist_ok=True)
            scene_name = self.active_scene.__class__.__name__
            theme = getattr(self.active_scene, "theme_name", None) or getattr(self, "current_theme", "")
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            stem = f"shot_{scene_name}_{theme}_{timestamp}" if theme else f"shot_{scene_name}_{timestamp}"
            filename = f"{stem}.png"
            filepath = os.path.join(out_dir, filename)
            counter = 2
            while os.path.exists(filepath):
                filename = f"{stem}_{counter}.png"
                filepath = os.path.join(out_dir, filename)
                counter += 1
            pygame.image.save(surface, filepath)
            print(f"[Screenshot] Saved: {filepath}")
            self._screenshot_toast_msg = f"Saved: {filename}"
            self._screenshot_toast_timer = 90
        except Exception as e:
            print(f"[Screenshot] Failed to save screenshot: {e}")
            self._screenshot_toast_msg = "Screenshot failed"
            self._screenshot_toast_timer = 90

    # ---- Unified Frame Methods (Used by main.py & Desktop Loop) ----
    def handle_event(self, event):
        self.handle_global_event(event)

        # Practice mode quick-exit via ESC or Q
        if self.practice_mode and isinstance(
            self.active_scene,
            (
                AdditionCarryoverScene,
                CompareScene,
                NumberBondScene,
                FrenchWordContextScene,
                FrenchSpellingScene,
                FrenchSentenceTrainScene,
            ),
        ):
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_q):
                self.return_to_menu()
                return

        self.active_scene.handle_event(event)

    def update(self):
        self.active_scene.update()

    def draw(self, surface):
        self.active_scene.draw(surface)
        if not isinstance(
            self.active_scene,
            (StartScene, ModeSelectScene, NameEntryScene, PracticeSelectScene, CharacterSelectScene),
        ):
            draw_persistent_hud(surface, self)

        if self._screenshot_pending:
            self._screenshot_pending = False
            self._save_screenshot(surface)

        if self._screenshot_toast_timer > 0:
            self._screenshot_toast_timer -= 1
            toast_surf = FONT_TINY.render(self._screenshot_toast_msg, True, COLOR_ACCENT)
            pill_w = toast_surf.get_width() + 24
            pill_h = toast_surf.get_height() + 12
            pill_rect = pygame.Rect(WIDTH - pill_w - 14, HEIGHT - pill_h - 14, pill_w, pill_h)
            pygame.draw.rect(surface, (18, 20, 28), pill_rect, border_radius=8)
            pygame.draw.rect(surface, COLOR_ACCENT, pill_rect, 2, border_radius=8)
            surface.blit(toast_surf, toast_surf.get_rect(center=pill_rect.center))


# -------------------------------------------------------------
# GLOBAL HUD
# -------------------------------------------------------------
def draw_persistent_hud(surface, director):
    pygame.draw.rect(surface, (18, 20, 28), (0, 0, WIDTH, 50))
    pygame.draw.line(surface, (45, 52, 70), (0, 50), (WIDTH, 50), 2)

    if director.practice_mode:
        left_txt = f"PRACTICE  |  SCORE: {director.score:05d}  (ESC/Q: Menu)"
    else:
        left_txt = f"LVL {director.current_level}  |  {director.player_name}: {director.score:05d}"
    surface.blit(FONT_MED.render(left_txt, True, COLOR_ACCENT), (18, 12))

    if hasattr(director.active_scene, "get_hud_text"):
        obj = director.active_scene.get_hud_text()
        obj_surf = FONT_SMALL.render(obj, True, COLOR_TEXT_LIT)
        surface.blit(obj_surf, (WIDTH - obj_surf.get_width() - 18, 16))


# -------------------------------------------------------------
# DESKTOP ENTRY POINT (main.py is used for pygbag)
# -------------------------------------------------------------
if __name__ == "__main__":
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.SCALED)
    pygame.display.set_caption("Pippa's School Quest")
    clock = pygame.time.Clock()
    director = GameDirector()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                director.speech.stop()
                if not director.practice_mode and director.score > 0:
                    save_high_score(director.player_name, director.score)
                pygame.quit()
                sys.exit()
            director.handle_event(event)

        director.update()
        director.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)
