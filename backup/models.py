from dataclasses import dataclass


@dataclass
class Exercise:
    id: int
    name: str
    muscle: str


@dataclass
class Workout:
    id: int
    date: str
    duration: int | None


@dataclass
class SetLog:
    id: int
    workout_id: int
    exercise_id: int
    weight: float
    reps: int
    rir: int
