from pathlib import Path


class ScoreManager:

    def __init__(self, base_dir=None):
        self.base_dir = base_dir or Path(__file__).resolve().parent.parent
        self.score_file = self.base_dir / "score.txt"
        self.last_score = 0
        self.best_session = 0
        self.best_saved = self._load_best_saved()

    def _load_best_saved(self):
        if not self.score_file.exists():
            return 0

        try:
            return int(self.score_file.read_text(encoding="utf-8").strip() or "0")
        except (OSError, ValueError) as error:
            print(f"[score] Nao foi possivel ler score salvo: {error}")
            return 0

    def submit(self, score):
        self.last_score = score
        self.best_session = max(self.best_session, score)

        if score > self.best_saved:
            self.best_saved = score
            try:
                self.score_file.write_text(str(score), encoding="utf-8")
            except OSError as error:
                print(f"[score] Nao foi possivel salvar score: {error}")
