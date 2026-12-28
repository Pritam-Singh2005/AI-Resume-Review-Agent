# Evaluating skill matching

## Label your data
1. Save 20-30 resumes as `data/resumes/r01.txt`, `r02.txt`, ... Get permission, and remove
   names, emails, phone numbers and addresses.
2. In `data/labels.csv`, add about 8 skills per resume, including some it does NOT have.
   `present` is 1 if you judge the resume shows the skill, even in other words, otherwise 0.
3. Label before running the script, so its guesses don't influence you.

## Run
    pip install -r requirements-eval.txt     # large download
    python evaluate.py data

The first run downloads the embedding model. `example_data` only checks that the script
works. Do not report its numbers.

## Reading the results
- Precision: of the skills marked present, how many really were.
- Recall: of the skills really present, how many were found.
- Thresholds are chosen on half the resumes and scored on the other half.
- Open errors.csv and group the mistakes by cause.
- If you change the method after seeing test mistakes, say so, or check it on new resumes.

## Using it in the app
Only if hybrid does better: add `sentence-transformers` to requirements.txt and put
`MATCHER=hybrid` and `THRESHOLD=<your value>` in `.env` (or Streamlit secrets).
The larger install may make deployment slower or exceed free hosting limits.

## My results
(Paste your table, number of resumes, and three failures you found.)
