(gym) PS C:\Users\omjay\gym> python debug_db.py
done

=== TABLES ===
- app_setting
- exercise
- program
- program_exercise
- schema_version
- set_log
- sqlite_sequence
- workout
- workout_program

=== APP_SETTING ===
key                 TEXT        PK=1 NOT NULL=0 DEFAULT=None
value_json          TEXT        PK=0 NOT NULL=1 DEFAULT=None
updated_at          INTEGER     PK=0 NOT NULL=1 DEFAULT=None

--- Contenu : app_setting ---
{'key': 'seed.initial.version', 'value_json': '1', 'updated_at': 1785748572}

=== EXERCISE ===
id                  INTEGER     PK=1 NOT NULL=0 DEFAULT=None
name                TEXT        PK=0 NOT NULL=1 DEFAULT=None
muscle              TEXT        PK=0 NOT NULL=1 DEFAULT=None
rep_min             INTEGER     PK=0 NOT NULL=1 DEFAULT=6
rep_max             INTEGER     PK=0 NOT NULL=1 DEFAULT=12
select_grip         INTEGER     PK=0 NOT NULL=1 DEFAULT=0
active              INTEGER     PK=0 NOT NULL=1 DEFAULT=1
created_at          INTEGER     PK=0 NOT NULL=1 DEFAULT=None
updated_at          INTEGER     PK=0 NOT NULL=1 DEFAULT=None

--- Contenu : exercise ---
{'id': 1, 'name': 'Tractions', 'muscle': 'Back', 'rep_min': 8, 'rep_max': 10, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 2, 'name': 'Lat Pulldown', 'muscle': 'Back', 'rep_min': 10, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 3, 'name': 'Chest Supported Row', 'muscle': 'Back', 'rep_min': 8, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 4, 'name': 'DB Incline Bench Press (20-45°)', 'muscle': 'Chest', 'rep_min': 8, 'rep_max': 10, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 5, 'name': 'Lateral raises', 'muscle': 'Shoulders', 'rep_min': 8, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 6, 'name': 'Face Pull', 'muscle': 'Rear Delts', 'rep_min': 15, 'rep_max': 15, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 7, 'name': 'Preacher Curl', 'muscle': 'Biceps', 'rep_min': 6, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 8, 'name': 'Hack Squat', 'muscle': 'Quadriceps', 'rep_min': 8, 'rep_max': 8, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 9, 'name': 'Leg Press', 'muscle': 'Quadriceps', 'rep_min': 12, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 10, 'name': 'Romanian Deadlift', 'muscle': 'Hamstrings', 'rep_min': 6, 'rep_max': 8, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 11, 'name': 'Leg Curl assis', 'muscle': 'Hamstrings', 'rep_min': 12, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 12, 'name': 'Standing Calf Raise', 'muscle': 'Calves', 'rep_min': 10, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 13, 'name': 'Gainage', 'muscle': 'Core', 'rep_min': 30, 'rep_max': 90, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 14, 'name': 'Machine convergente poitrine', 'muscle': 'Chest', 'rep_min': 12, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 15, 'name': 'Lat Pulldown unilatéral', 'muscle': 'Back', 'rep_min': 10, 'rep_max': 10, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 16, 'name': 'Horizontal Cable Row', 'muscle': 'Back', 'rep_min': 8, 'rep_max': 10, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 17, 'name': 'Reverse Pec Deck', 'muscle': 'Rear Delts', 'rep_min': 8, 'rep_max': 10, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 18, 'name': 'Pushdown corde', 'muscle': 'Triceps', 'rep_min': 12, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 19, 'name': 'Curl incliné', 'muscle': 'Biceps', 'rep_min': 12, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 20, 'name': 'Bulgarian Split Squat', 'muscle': 'Quadriceps', 'rep_min': 10, 'rep_max': 10, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 21, 'name': 'Leg Curl', 'muscle': 'Hamstrings', 'rep_min': 12, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 22, 'name': 'Ab Wheel', 'muscle': 'Core', 'rep_min': 8, 'rep_max': 15, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 23, 'name': 'Pullover câble', 'muscle': 'Back', 'rep_min': 15, 'rep_max': 15, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 24, 'name': 'Row poitrine appuyée', 'muscle': 'Back', 'rep_min': 10, 'rep_max': 10, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 25, 'name': 'Développé haltères', 'muscle': 'Chest', 'rep_min': 8, 'rep_max': 8, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 26, 'name': 'DB Shrug', 'muscle': 'Traps', 'rep_min': 15, 'rep_max': 20, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 27, 'name': 'DB Wrist Curls', 'muscle': 'Forearms', 'rep_min': 10, 'rep_max': 15, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 28, 'name': 'DB Wrist Extensions', 'muscle': 'Forearms', 'rep_min': 10, 'rep_max': 15, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 29, 'name': 'Neck Curls', 'muscle': 'Neck', 'rep_min': 10, 'rep_max': 15, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 30, 'name': 'Cable Crunch', 'muscle': 'Abs', 'rep_min': 20, 'rep_max': 25, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 31, 'name': 'Dips', 'muscle': 'Chest', 'rep_min': 5, 'rep_max': 10, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 32, 'name': 'Machine Pec Deck', 'muscle': 'Chest', 'rep_min': 8, 'rep_max': 10, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 33, 'name': 'Hip Thrust', 'muscle': 'Glutes', 'rep_min': 6, 'rep_max': 10, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 34, 'name': 'Bayesian Cable Curl', 'muscle': 'Biceps', 'rep_min': 6, 'rep_max': 10, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 35, 'name': 'Lunges', 'muscle': 'Glutes', 'rep_min': 20, 'rep_max': 30, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 36, 'name': 'Seated Leg Extension', 'muscle': 'Quadriceps', 'rep_min': 6, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 37, 'name': 'Press down (bar)', 'muscle': 'Triceps', 'rep_min': 10, 'rep_max': 15, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 38, 'name': 'Cable Kickbacks', 'muscle': 'Triceps', 'rep_min': 10, 'rep_max': 15, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 39, 'name': 'Overhead Cable Triceps Extension', 'muscle': 'Triceps', 'rep_min': 10, 'rep_max': 15, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 40, 'name': 'Cable Y Raise', 'muscle': 'Shoulders', 'rep_min': 6, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 41, 'name': 'Scap pulldown', 'muscle': 'Back', 'rep_min': 10, 'rep_max': 15, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 42, 'name': 'Straight arm pushdowns', 'muscle': 'Back', 'rep_min': 8, 'rep_max': 10, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 43, 'name': 'Seated cable rows', 'muscle': 'Back', 'rep_min': 6, 'rep_max': 8, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 44, 'name': '1.5 rep db pullover ladder', 'muscle': 'Back', 'rep_min': 1, 'rep_max': 1, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 45, 'name': 'Deficit 1.5 rep db pushup ladder', 'muscle': 'Chest', 'rep_min': 1, 'rep_max': 1, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 46, 'name': 'External rotation', 'muscle': 'Back', 'rep_min': 10, 'rep_max': 15, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 47, 'name': '1.5 rep db pullover ladder back', 'muscle': 'Back', 'rep_min': 6, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 48, 'name': 'Seated Leg Curls', 'muscle': 'Hamstrings', 'rep_min': 6, 'rep_max': 12, 'select_grip': 0, 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}

=== PROGRAM ===
id                  INTEGER     PK=1 NOT NULL=0 DEFAULT=None
name                TEXT        PK=0 NOT NULL=1 DEFAULT=None
description         TEXT        PK=0 NOT NULL=0 DEFAULT=None
active              INTEGER     PK=0 NOT NULL=1 DEFAULT=1
created_at          INTEGER     PK=0 NOT NULL=1 DEFAULT=None
updated_at          INTEGER     PK=0 NOT NULL=1 DEFAULT=None

--- Contenu : program ---
{'id': 1, 'name': 'Upper A', 'description': 'Routine orientée poitrine / tirage horizontal.', 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 2, 'name': 'Lower A', 'description': 'Séance jambes avec travail dominant sur les bases.', 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 3, 'name': 'Pull B', 'description': 'Volume dos / biceps avec accent sur la technique.', 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}
{'id': 4, 'name': 'Push B', 'description': 'Développés et deltoïdes avec progression simple.', 'active': 1, 'created_at': 1785748572, 'updated_at': 1785748572}

=== PROGRAM_EXERCISE ===
program_id          INTEGER     PK=1 NOT NULL=1 DEFAULT=None
exercise_id         INTEGER     PK=2 NOT NULL=1 DEFAULT=None
position            INTEGER     PK=0 NOT NULL=1 DEFAULT=None
target_sets         INTEGER     PK=0 NOT NULL=1 DEFAULT=3
rep_min             INTEGER     PK=0 NOT NULL=1 DEFAULT=6
rep_max             INTEGER     PK=0 NOT NULL=1 DEFAULT=12
rest_min            INTEGER     PK=0 NOT NULL=0 DEFAULT=None
rest_max            INTEGER     PK=0 NOT NULL=0 DEFAULT=None
comment             TEXT        PK=0 NOT NULL=0 DEFAULT=None

--- Contenu : program_exercise ---
{'program_id': 1, 'exercise_id': 1, 'position': 0, 'target_sets': 3, 'rep_min': 2, 'rep_max': 5, 'rest_min': 120, 'rest_max': 150, 'comment': 'Contrôle et amplitude'}
{'program_id': 1, 'exercise_id': 3, 'position': 1, 'target_sets': 3, 'rep_min': 6, 'rep_max': 12, 'rest_min': 90, 'rest_max': 90, 'comment': 'Prise neutre conseillée'}
{'program_id': 1, 'exercise_id': 5, 'position': 2, 'target_sets': 4, 'rep_min': 6, 'rep_max': 12, 'rest_min': 75, 'rest_max': 75, 'comment': 'Partials autorisés en fin de série'}
{'program_id': 1, 'exercise_id': 6, 'position': 3, 'target_sets': 3, 'rep_min': 6, 'rep_max': 12, 'rest_min': 60, 'rest_max': 60, 'comment': None}
{'program_id': 2, 'exercise_id': 8, 'position': 0, 'target_sets': 4, 'rep_min': 6, 'rep_max': 12, 'rest_min': 150, 'rest_max': 150, 'comment': 'Pieds largeur épaules'}
{'program_id': 2, 'exercise_id': 9, 'position': 1, 'target_sets': 3, 'rep_min': 6, 'rep_max': 12, 'rest_min': 120, 'rest_max': 120, 'comment': 'Dos neutre'}
{'program_id': 2, 'exercise_id': 7, 'position': 2, 'target_sets': 3, 'rep_min': 6, 'rep_max': 12, 'rest_min': 75, 'rest_max': 75, 'comment': 'Concentration'}
{'program_id': 3, 'exercise_id': 4, 'position': 0, 'target_sets': 3, 'rep_min': 6, 'rep_max': 12, 'rest_min': 90, 'rest_max': 90, 'comment': 'Coude proche du buste'}
{'program_id': 3, 'exercise_id': 3, 'position': 1, 'target_sets': 4, 'rep_min': 6, 'rep_max': 12, 'rest_min': 90, 'rest_max': 90, 'comment': 'Amplitude complète'}
{'program_id': 3, 'exercise_id': 7, 'position': 2, 'target_sets': 3, 'rep_min': 6, 'rep_max': 12, 'rest_min': 60, 'rest_max': 60, 'comment': None}
{'program_id': 4, 'exercise_id': 2, 'position': 0, 'target_sets': 3, 'rep_min': 6, 'rep_max': 12, 'rest_min': 120, 'rest_max': 120, 'comment': 'Inclinaison modérée'}
{'program_id': 4, 'exercise_id': 10, 'position': 1, 'target_sets': 3, 'rep_min': 6, 'rep_max': 12, 'rest_min': 90, 'rest_max': 90, 'comment': 'Gainage strict'}
{'program_id': 4, 'exercise_id': 6, 'position': 2, 'target_sets': 3, 'rep_min': 6, 'rep_max': 12, 'rest_min': 60, 'rest_max': 60, 'comment': None}

=== SCHEMA_VERSION ===
id                  INTEGER     PK=1 NOT NULL=0 DEFAULT=None
version             INTEGER     PK=0 NOT NULL=1 DEFAULT=None
updated_at          INTEGER     PK=0 NOT NULL=1 DEFAULT=None

--- Contenu : schema_version ---
{'id': 1, 'version': 4, 'updated_at': 1785748572}

=== SET_LOG ===
id                  INTEGER     PK=1 NOT NULL=0 DEFAULT=None
workout_id          INTEGER     PK=0 NOT NULL=1 DEFAULT=None
exercise_id         INTEGER     PK=0 NOT NULL=1 DEFAULT=None
program_id          INTEGER     PK=0 NOT NULL=0 DEFAULT=None
session_run_id      TEXT        PK=0 NOT NULL=0 DEFAULT=None
set_number          INTEGER     PK=0 NOT NULL=1 DEFAULT=None
weight              REAL        PK=0 NOT NULL=1 DEFAULT=None
reps                INTEGER     PK=0 NOT NULL=1 DEFAULT=None
rir                 REAL        PK=0 NOT NULL=0 DEFAULT=None
created_at          INTEGER     PK=0 NOT NULL=1 DEFAULT=None
side                TEXT        PK=0 NOT NULL=1 DEFAULT='both'
grip                TEXT        PK=0 NOT NULL=1 DEFAULT='Normal'
is_warmup           INTEGER     PK=0 NOT NULL=1 DEFAULT=0

--- Contenu : set_log ---
(vide)

=== SQLITE_SEQUENCE ===
name                            PK=0 NOT NULL=0 DEFAULT=None
seq                             PK=0 NOT NULL=0 DEFAULT=None

--- Contenu : sqlite_sequence ---
{'name': 'exercise', 'seq': 48}
{'name': 'program', 'seq': 4}

=== WORKOUT ===
id                  INTEGER     PK=1 NOT NULL=0 DEFAULT=None
started_at          INTEGER     PK=0 NOT NULL=1 DEFAULT=None
duration            INTEGER     PK=0 NOT NULL=0 DEFAULT=None
notes               TEXT        PK=0 NOT NULL=0 DEFAULT=None
finished_at         INTEGER     PK=0 NOT NULL=0 DEFAULT=None
status              TEXT        PK=0 NOT NULL=1 DEFAULT='active'

--- Contenu : workout ---
(vide)

=== WORKOUT_PROGRAM ===
workout_id          INTEGER     PK=1 NOT NULL=1 DEFAULT=None
program_id          INTEGER     PK=0 NOT NULL=0 DEFAULT=None
position            INTEGER     PK=2 NOT NULL=1 DEFAULT=None
program_name_snapshotTEXT        PK=0 NOT NULL=1 DEFAULT=None

--- Contenu : workout_program ---
(vide)
(gym) PS C:\Users\omjay\gym>