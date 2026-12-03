#!/usr/bin/env python3
"""Prepare a JobOS requirement review or validate and score an explicit assessment."""
import argparse,json
from pathlib import Path
from scoring_policy import requirements,apply_policy,load_policy
from jobos_scoring import review_skeleton

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--job',required=True,help='Single job JSON object')
    parser.add_argument('--settings'); parser.add_argument('--preferences')
    parser.add_argument('--review',help='Completed evidenceAssessment JSON; omit to prepare a review')
    parser.add_argument('--output',required=True)
    args=parser.parse_args()
    job=json.loads(Path(args.job).read_text())
    policy=load_policy(Path(args.settings).read_text() if args.settings else '',Path(args.preferences).read_text() if args.preferences else '')
    if args.review:
        review=json.loads(Path(args.review).read_text())
        if args.preferences and not review.get('preferencesText'):
            review['preferencesText']=Path(args.preferences).read_text()
        job['evidenceAssessment']=review;job['scoreStage']='evidence'
        result=apply_policy(job,policy)
        if not result.get('jobosAssessment'):
            parser.error('No assessable evidence: fill requirementCoverage or the legacy dimensions')
    else:
        rows=requirements(job)
        skeleton=review_skeleton(job,rows)
        if args.preferences:
            skeleton['preferencesText']=Path(args.preferences).read_text()
        skeleton['requirements']=rows
        skeleton['eligibility']=apply_policy(job,policy)['eligibility']
        result=skeleton
    Path(args.output).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
