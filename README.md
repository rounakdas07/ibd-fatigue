# 17 of 22 IBD trials name bowel symptoms alongside fatigue

Prepared for Mirae Health by Rounak Das, 16 December 2026

Across 22 trials that name fatigue, 17 also name at least one of stool frequency, abdominal pain, rectal bleeding or bowel urgency. Of those, 6 name more than one numbered week for fatigue. Start with these records when comparing repeated symptom reports between visits. The timing column refers to fatigue alone.

## Data and checks

Pulled on 16 December 2026.

- [ClinicalTrials.gov structured records](https://clinicaltrials.gov/api/v2/studies?query.term=AREA%5BPhase%5D%28PHASE2+OR+PHASE3%29+AND+AREA%5BStartDate%5DRANGE%5B2020-01-01%2C+2026-12-16%5D&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Crohn+Disease+OR+Ulcerative+Colitis)

The registry search covered phase 2 or 3 studies starting from January 2020 to 16 December 2026. Titles had to name Crohn’s disease or ulcerative colitis. At least one primary or secondary measure had to name fatigue or FACIT-F. Each of four symptoms counted once per study. Two week labels means the time frame contains at least two distinct numbers, preserving induction and maintenance prefixes. This does not imply that every week in between was measured. The download gives the exact wording behind each match.

Most distinct symptom fields first, then multiple numbered fatigue weeks, then trial ID.

An index can include a symptom without naming it. A shared study does not guarantee a shared visit or patient. These are planned measurements. The records cannot show whether a symptom predicts a flare.

## Reproduce the analysis

Use Python 3.12 and curl. In a new virtual environment run the following commands in this directory.

```sh
python analyse.py
python render.py
```

The analysis downloads public data into a local .cache directory. Use a fresh directory to check for source revisions. It writes data.csv, analysis.json and quality-report.txt, including ten rows sampled with seed 161226. The second script builds index.html. Open it directly in a browser. Data are embedded in the page and search works locally.

The published text reflects the dated extract. Check the findings, order and suggested follow-up questions before using a later release. Original data rights remain with the respective publishers.
