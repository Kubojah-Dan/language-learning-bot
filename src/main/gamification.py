from datetime import datetime, timedelta
from src.main import db

POINTS_CORRECT = 10
POINTS_INCORRECT = -2
LEVEL_UP_THRESHOLD = 100  # Points needed to level up


class GameState:
    def __init__(self, username: str):
        self.username = username
        self.user_id = None
        self.points = 0
        self.level = 1
        self.streak = 0
        self.last_correct_timestamp = None
        self._load_state()

    def _load_state(self):
        """Loads the user's state from the database."""
        user_data = db.get_or_create_user(self.username)
        self.user_id = user_data["user"]["id"]
        progress = user_data["progress"]
        self.points = progress["total_points"]
        self.level = progress["level"]
        self.streak = progress["streak"]
        if progress["last_correct_timestamp"]:
            self.last_correct_timestamp = datetime.fromisoformat(progress["last_correct_timestamp"])

    def update_score(self, is_correct: bool) -> int:
        """
        Updates the score, level, and streak based on the answer's correctness.
        Returns the points delta.
        """
        points_delta = 0
        now = datetime.now()

        # Check if streak is broken (more than 24 hours since last correct answer)
        if self.last_correct_timestamp and (now - self.last_correct_timestamp > timedelta(hours=24)):
            self.streak = 0
            print("Streak broken.")

        if is_correct:
            points_delta = POINTS_CORRECT
            self.points += points_delta
            self.streak += 1
            self.last_correct_timestamp = now
            print(f"Correct! +{points_delta} points. Your streak is {self.streak}!")
        else:
            points_delta = POINTS_INCORRECT
            self.points = max(0, self.points + points_delta)  # Don't go below zero
            self.streak = 0
            print(f"Incorrect. {points_delta} points. Your streak is reset.")

        # Check for level up
        new_level = (self.points // LEVEL_UP_THRESHOLD) + 1
        if new_level > self.level:
            self.level = new_level
            print(f"🎉 LEVEL UP! You are now level {self.level}! 🎉")

        # Save the new state to the DB
        db.update_user_progress(self.user_id, self.points, self.streak, self.level, self.last_correct_timestamp)
        return points_delta

    def get_status_message(self) -> str:
        """Returns a string with the current user status."""
        return f"User: {self.username} | Level: {self.level} | Points: {self.points} | Streak: {self.streak}"