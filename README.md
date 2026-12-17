# Canine Training Tracker

A local Python 3.10+ command-line training journal. Initial implementation generated with AI assistance for study and extension; not evidence of independent authorship.

## Run

```sh
python tracker.py record Dog sit 10 8 5
python tracker.py report Dog
python -m unittest -v
```

SQLite stores sessions locally. Reports aggregate attempts rather than averaging percentages, and calculate a Wilson interval over the five most recent sessions. The interval is descriptive: repeated dog training trials are not necessarily independent. Recommendations are conservative heuristics, not professional behavioral advice. No external dependencies or network access.

## Extend

Add CSV export, distraction levels, and a migration system. Write tests for each change and document your own contributions before submitting as a work sample.
