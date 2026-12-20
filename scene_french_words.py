import pygame
import random
import os
import sys
from carry_mechanics import CarryManager
from classroom_themes import (
    get_classroom_theme,
    build_classroom_backdrop,
    draw_themed_panel,
    draw_themed_block,
    draw_themed_slot,
)

if not pygame.font.get_init():
    pygame.font.init()

BG_COLOR = (24, 26, 36)
COLOR_TEXT_LIT = (255, 255, 255)
COLOR_TEXT_DIM = (100, 110, 135)
COLOR_ACCENT = (255, 204, 0)
COLOR_TARGET = (129, 140, 248)
COLOR_FEEDBACK = (239, 68, 68)
COLOR_SUCCESS = (34, 197, 94)

FONT_MED = pygame.font.Font(None, 38)
FONT_SMALL = pygame.font.Font(None, 24)


class PushableBlock:
    def __init__(self, char, center_pos, size=(140, 56)):
        self.char = char
        self.home_pos = center_pos
        self.rect = pygame.Rect(0, 0, size[0], size[1])
        self.rect.center = center_pos

    def reset(self):
        self.rect.center = self.home_pos


class FrenchWordContextScene:
    def __init__(self, director, total_challenges=4, tier=["TIER_1"],
                 contexts_file="french_contexts.txt", words_file="mots_100.txt",
                 theme_name=None):
        self.director = director
        self.language = "fr"
        self.remaining_challenges = total_challenges
        self.carry = CarryManager()

        # Classroom theme & pre-baked backdrop
        self.theme = get_classroom_theme(self.director, theme_name=theme_name)
        self.backdrop = build_classroom_backdrop(self.theme, 900, 650, 50)

        if isinstance(tier, str):
            self.active_tiers = [tier]
        else:
            self.active_tiers = list(tier)

        self.target_tier = " + ".join(self.active_tiers)
        pw, ph = director.math_player_sprite.get_size()
        self.player_rect = pygame.Rect(100, 520, pw, ph)
        self.speed = 5
        self.slot_rect = pygame.Rect(0, 0, 130, 50)

        self.contexts = self.load_contexts(contexts_file, self.active_tiers)
        self.word_bank = self.load_word_bank(words_file, self.active_tiers)

        self.state = "PLAYING"
        self.feedback_msg = ""
        self.success_timer = 0
        self.spawn_new_problem()

    def load_contexts(self, filepath, tiers):
        challenges = []
        if os.path.exists(filepath):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    for line in f:
                        stripped = line.strip()
                        if not stripped or stripped.startswith("//"):
                            continue
                        if "|" in stripped:
                            parts = [p.strip() for p in stripped.split("|")]
                            if parts[0].startswith("[") and parts[0].endswith("]"):
                                row_tier = parts[0][1:-1]
                                if row_tier in tiers and len(parts) == 4:
                                    challenges.append({
                                        "target": parts[1],
                                        "sentence": parts[2],
                                        "audio": parts[3]
                                    })
            except Exception:
                pass
        if not challenges:
            challenges = [
                {"target": "sur", "sentence": "Le chat ___ la table.", "audio": "Le chat sur la table."},
                {"target": "dans", "sentence": "L'oiseau ___ la maison.", "audio": "L'oiseau dans la maison."}
            ]
        return challenges

    def load_word_bank(self, filepath, tiers):
        words = []
        if os.path.exists(filepath):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    current_tier = ""
                    for line in f:
                        stripped = line.strip()
                        if not stripped or stripped.startswith("//"):
                            continue
                        if "|" in stripped:
                            parts = [p.strip() for p in stripped.split("|")]
                            if parts[0].startswith("[") and parts[0].endswith("]"):
                                current_tier = parts[0][1:-1]
                                word = parts[1] if len(parts) > 1 else ""
                            else:
                                word = parts[0]
                            if current_tier in tiers and word:
                                words.append(word)
            except Exception:
                pass
        return list(set(words)) if words else ["sur", "dans", "avec", "pour", "et"]

    def spawn_new_problem(self):
        self.carry.reset()
        challenge = random.choice(self.contexts)
        self.target_word = challenge["target"]
        self.sentence_template = challenge["sentence"]
        self.audio_prompt = challenge["audio"]

        parts = self.sentence_template.split("___")
        if len(parts) == 2:
            left_surf = FONT_MED.render(parts[0], True, COLOR_TEXT_LIT)
            total_w = left_surf.get_width() + self.slot_rect.width + FONT_MED.render(parts[1], True, COLOR_TEXT_LIT).get_width() + 20
            start_x = (900 - total_w) // 2
            slot_x = start_x + left_surf.get_width() + 10
            self.slot_rect.topleft = (slot_x, 240)

        distractor_pool = [w for w in self.word_bank if w != self.target_word] or ["dans", "sur", "avec"]
        distractors = random.sample(distractor_pool, min(2, len(distractor_pool)))

        choices = distractors + [self.target_word]
        random.shuffle(choices)

        self.blocks = [
            PushableBlock(choices[0], (230, 500)),
            PushableBlock(choices[1], (450, 500)),
            PushableBlock(choices[2], (670, 500)),
        ]

        self.feedback_msg = ""
        self.state = "PLAYING"
        self.player_rect.midbottom = (450, 628)
        self.director.speech.speak(self.audio_prompt, lang="fr")

    def handle_event(self, event):
        if self.state == "PLAYING":
            if self.carry.handle_event(
                event, self.blocks, self.slot_rect, self.check_answer,
                player_rect=self.player_rect, sfx=self.director.sfx
            ):
                return

        is_action_press = (
            (event.type == pygame.JOYBUTTONDOWN and event.button in (0, 7)) or
            (event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_KP_ENTER))
        )
        if is_action_press:
            if self.state == "SUCCESS" and self.success_timer <= 60:
                self._advance_or_dismiss()
            elif self.state == "DISMISSED":
                self.director.exit_school()
            elif self.state == "PLAYING":
                self.director.speech.speak(self.audio_prompt, lang=self.language)

    def _advance_or_dismiss(self):
        if self.remaining_challenges > 0:
            self.spawn_new_problem()
        else:
            self.state = "DISMISSED"
            self.feedback_msg = f"Bravo ! {self.target_tier} terminé !"
            self.director.speech.speak(self.feedback_msg, lang="fr")
            self.success_timer = 90

    def update(self):
        if self.state in ("SUCCESS", "DISMISSED"):
            self.success_timer -= 1
            if (self.success_timer <= 0 and not self.director.speech.is_busy()) or self.success_timer <= -240:
                if self.state == "SUCCESS":
                    self._advance_or_dismiss()
                else:
                    self.director.exit_school()
            return

        move_x, move_y = self.director.get_movement_vector(self.speed)
        self.player_rect.x = max(20, min(900 - self.player_rect.width - 20, self.player_rect.x + int(move_x)))
        self.player_rect.y = max(80, min(650 - self.player_rect.height - 20, self.player_rect.y + int(move_y)))

        self.carry.update(
            self.player_rect, self.blocks, self.slot_rect,
            self.check_answer, sfx=self.director.sfx
        )

    def check_answer(self, block):
        if block.char == self.target_word:
            self.state = "SUCCESS"
            self.director.score += 500
            self.director.sfx.play_success()
            self.remaining_challenges -= 1
            self.success_timer = 120
            self.feedback_msg = f"Bravo ! '{block.char}' est correct ! (+500 pts)"
            self.director.speech.speak("Bravo ! C'est exact !", lang="fr")
        else:
            self.director.sfx.play_buzz()
            block.reset()
            self.feedback_msg = "Essaie encore ! Écoute bien la phrase."
            self.director.speech.speak("Essaie encore !", lang="fr")

    def draw(self, surface):
        # Cached themed classroom backdrop below the 50px HUD
        surface.fill((18, 20, 28), (0, 0, 900, 50))
        surface.blit(self.backdrop, (0, 50))

        # Top instruction header banner
        header_rect = pygame.Rect(65, 64, 770, 44)
        draw_themed_panel(surface, self.theme, header_rect, variant="header")
        inst_str = f"Club des 100 ({self.target_tier}) — Porte ou glisse le bon mot :"
        inst_surf = FONT_SMALL.render(inst_str, True, self.theme["text_primary"])
        surface.blit(inst_surf, inst_surf.get_rect(center=header_rect.center))

        # Quota indicator
        quota_str = f"Objectif : encore {self.remaining_challenges}"
        q_surf = FONT_SMALL.render(quota_str, True, self.theme["text_muted"])
        surface.blit(q_surf, (880 - q_surf.get_width(), 116))

        # Sentence work card
        card_rect = pygame.Rect(55, 195, 790, 140)
        draw_themed_panel(surface, self.theme, card_rect, variant="card")

        parts = self.sentence_template.split("___")
        if len(parts) == 2:
            left_surf = FONT_MED.render(parts[0], True, self.theme["text_primary"])
            right_surf = FONT_MED.render(parts[1], True, self.theme["text_primary"])

            if self.state == "SUCCESS":
                draw_themed_block(
                    surface, self.theme, self.slot_rect,
                    label=self.target_word, font=FONT_MED, state="correct"
                )
            else:
                draw_themed_slot(
                    surface, self.theme, self.slot_rect,
                    label="?", font=FONT_MED, filled=False, highlighted=True
                )

            start_x = self.slot_rect.left - left_surf.get_width() - 10
            surface.blit(left_surf, (start_x, self.slot_rect.y + 7))
            surface.blit(right_surf, (self.slot_rect.right + 10, self.slot_rect.y + 7))

        # Pushable word blocks
        carried = getattr(self.carry, "carried_block", None)
        for b in self.blocks:
            if self.state == "SUCCESS" and b.char == self.target_word:
                continue
            b_state = "active" if carried is b else "normal"
            draw_themed_block(
                surface, self.theme, b.rect,
                label=b.char, font=FONT_MED, state=b_state
            )

        self.carry.draw_carried_highlight(surface, self.player_rect)
        surface.blit(self.director.math_player_sprite, self.player_rect)

        # Feedback pill banner
        if self.feedback_msg:
            is_ok = (self.state in ("SUCCESS", "DISMISSED"))
            border_col = self.theme["ok_border"] if is_ok else self.theme["err_border"]
            text_col = self.theme["ok_text"] if is_ok else self.theme["err_text"]
            f_surf = FONT_SMALL.render(self.feedback_msg, True, text_col)
            pill_w = min(820, max(340, f_surf.get_width() + 40))
            pill_rect = pygame.Rect(0, 0, pill_w, 42)
            pill_rect.center = (450, 400)
            draw_themed_panel(surface, self.theme, pill_rect, variant="pill", border_override=border_col)
            surface.blit(f_surf, f_surf.get_rect(center=pill_rect.center))


# -------------------------------------------------------------
# ISOLATED SCENE TEST HARNESS
# Run: python3 scene_french_words.py [classic|art_deco|blueprint]
# -------------------------------------------------------------
if __name__ == "__main__":
    from pippa_educational_retrogame import GameDirector, draw_persistent_hud
    pygame.init()
    screen = pygame.display.set_mode((900, 650))
    pygame.display.set_caption("French Words Scene Test")
    clock = pygame.time.Clock()

    director = GameDirector("pippa")
    TEST_THEME = sys.argv[1] if len(sys.argv) > 1 else "art_deco"
    scene = FrenchWordContextScene(director, total_challenges=4, theme_name=TEST_THEME)
    director.active_scene = scene
    director.exit_school = lambda: print("Exited French words test!")

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                director.speech.stop()
                pygame.quit()
                sys.exit()
            director.handle_global_event(event)
            scene.handle_event(event)

        scene.update()
        scene.draw(screen)
        draw_persistent_hud(screen, director)
        pygame.display.flip()
        clock.tick(60)