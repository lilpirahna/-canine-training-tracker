"""Local canine training journal with SQLite persistence and progress estimates."""
import argparse
import json
import math
import sqlite3
from datetime import date
from pathlib import Path

SCHEMA = '''CREATE TABLE IF NOT EXISTS sessions (
 id INTEGER PRIMARY KEY, dog TEXT NOT NULL, skill TEXT NOT NULL,
 day TEXT NOT NULL, attempts INTEGER NOT NULL CHECK(attempts > 0),
 successes INTEGER NOT NULL CHECK(successes BETWEEN 0 AND attempts),
 minutes REAL NOT NULL CHECK(minutes > 0));'''

class Journal:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.row_factory = sqlite3.Row
        self.db.execute(SCHEMA)

    def close(self):
        self.db.close()

    def record(self, dog, skill, attempts, successes, minutes, day=None):
        dog, skill = dog.strip().casefold(), skill.strip().casefold()
        day = date.fromisoformat(day) if day else date.today()
        if not dog or not skill or type(attempts) is not int or type(successes) is not int:
            raise ValueError('Provide names and integer counts')
        if not 0 <= successes <= attempts or attempts == 0 or not math.isfinite(minutes) or minutes <= 0:
            raise ValueError('Invalid counts or duration')
        if day > date.today():
            raise ValueError('Session cannot be in the future')
        with self.db:
            return self.db.execute('INSERT INTO sessions(dog,skill,day,attempts,successes,minutes) VALUES(?,?,?,?,?,?)',
                (dog, skill, day.isoformat(), attempts, successes, minutes)).lastrowid

    def report(self, dog):
        rows = self.db.execute('SELECT * FROM sessions WHERE dog=? ORDER BY day,id', (dog.strip().casefold(),)).fetchall()
        groups = {}
        for row in rows:
            groups.setdefault(row['skill'], []).append(row)
        result = []
        for skill, sessions in sorted(groups.items()):
            n = sum(s['attempts'] for s in sessions)
            k = sum(s['successes'] for s in sessions)
            recent = sessions[-5:]
            rn = sum(s['attempts'] for s in recent)
            rk = sum(s['successes'] for s in recent)
            lower, upper = wilson(rk, rn)
            advice = 'Collect more observations' if rn < 20 else ('Consider a small increase in difficulty' if lower >= .8 else 'Keep practice easy and consistent')
            result.append(dict(skill=skill, sessions=len(sessions), attempts=n, success_rate=round(k/n, 3), recent_rate=round(rk/rn, 3), recent_interval=[round(lower,3),round(upper,3)], minutes=round(sum(s['minutes'] for s in sessions),2), recommendation=advice))
        return result

def wilson(k, n, z=1.96):
    if n <= 0 or not 0 <= k <= n:
        raise ValueError('Invalid observations')
    p = k/n
    denominator = 1+z*z/n
    center = (p+z*z/(2*n))/denominator
    radius = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/denominator
    return max(0,center-radius), min(1,center+radius)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--db', type=Path, default=Path('training.sqlite3'))
    commands = parser.add_subparsers(dest='command', required=True)
    add = commands.add_parser('record')
    add.add_argument('dog'); add.add_argument('skill')
    add.add_argument('attempts', type=int); add.add_argument('successes', type=int)
    add.add_argument('minutes', type=float); add.add_argument('--day')
    report = commands.add_parser('report'); report.add_argument('dog')
    args = parser.parse_args()
    journal = Journal(args.db)
    try:
        if args.command == 'record':
            print(json.dumps({'session_id':journal.record(args.dog,args.skill,args.attempts,args.successes,args.minutes,args.day)}))
        else:
            print(json.dumps(journal.report(args.dog),indent=2))
    except (ValueError, sqlite3.Error) as error:
        parser.error(str(error))
    finally:
        journal.close()

if __name__ == '__main__':
    main()
