"""Deterministic seniority gates and JobOS multi-dimensional score provenance. No model calls."""
import configparser
import re
import math
from html import unescape

from jobos_scoring import (
    CATEGORY_WEIGHTS, assess as jobos_assess, normalize_hard_status,
)

# Legacy six-dimension weight names, retained for older reviews and callers.
WEIGHTS = {
    'hardSkills': 30, 'experience': 25, 'technicalDepth': 20,
    'domain': 10, 'education': 5, 'communication': 10,
}
LEGACY_CATEGORY_WEIGHTS = {
    'hardSkills': CATEGORY_WEIGHTS['Hard Skills'],
    'experience': CATEGORY_WEIGHTS['Experience'],
    'technicalDepth': CATEGORY_WEIGHTS['Technical Depth'],
    'domain': CATEGORY_WEIGHTS['Domain Alignment'],
    'education': CATEGORY_WEIGHTS['Education'],
    'communication': CATEGORY_WEIGHTS['Soft Skills / Stakeholder Fit'],
}

def load_policy(settings='', preferences=''):
    cfg=configparser.ConfigParser(interpolation=None)
    cfg.read_string(settings or '')
    def number(section,key):
        value=cfg.get(section,key,fallback='').strip()
        if not value: return None
        n=float(value)
        if not math.isfinite(n) or n<0: raise ValueError(key+' must be non-negative')
        return n
    maximum=number('seniority','target_years_max')
    minimum=number('seniority','target_years_min')
    if maximum is None:
        m=re.search(r'target[_ ]years[_ ]max\s*[:=]\s*(\d+)',preferences,re.I)
        if m: maximum=float(m[1])
    if maximum is None:
        m=re.search(r'target seniority[^\n]*?(\d+)\s*[-–—]\s*(\d+)\s*(?:years|年|jahre)',preferences,re.I)
        if m: minimum,maximum=map(float,m.groups())
    if minimum is not None and maximum is not None and minimum>maximum: raise ValueError('target_years_min exceeds max')
    limit=number('thresholds','max_required_years')
    return {'maxRequiredYears':limit if limit is not None else maximum,
            'targetYearsMin':minimum,'targetYearsMax':maximum,
            'excludeManagers':cfg.getboolean('seniority','exclude_non_engineering_managers',fallback=False),
            'managerExceptions':[x.strip().lower() for x in cfg.get('seniority','manager_title_exceptions',fallback='product manager').split(',') if x.strip()]}

_SCRIPT_STYLE=re.compile(r'<(script|style)\b[^>]*>.*?</\1>',re.I|re.S)
_TAG=re.compile(r'<[^>]+>')
_REQ_SPLIT=re.compile(r'[\n;；。]|(?<=[.!?])\s+')
_REQ_PREFERRED=re.compile(r'preferred|nice.to.have|a plus|ideally|wünschenswert|von vorteil|idealerweise|加分|优先',re.I)
_REQ_OPTIONAL=re.compile(r'not required|nicht erforderlich|无需|不要求',re.I)
_REQ_YEARS=re.compile(r'(\d+)\s*(?:[-–—]\s*(\d+)\s*)?\+?\s*(?:years?|jahre[n]?|年)',re.I)
_REQ_EXPERIENCE=re.compile(r'experience|erfahrung|经验',re.I)
_REQ_YEARS_IN=re.compile(r'\b\d+\s*(?:[-–—]\s*\d+\s*)?\+?\s*years?\s+in\b',re.I)
_REQ_YEARS_IN_BUSINESS=re.compile(r'\byears?\s+in\s+(?:business|operation|existence)\b',re.I)
_REQ_UP_TO=re.compile(r'up to|bis zu|最多|不超过',re.I)
_REQ_OR=re.compile(r'\bor\b|\boder\b|或',re.I)
_REQ_DEGREE=re.compile(r'degree|qualification|bachelor|master|phd|equivalent|alternative|studium|abschluss|gleichwertig|学位|学历|同等',re.I)
_REQ_LANGUAGE=re.compile(r'english|german|deutsch|英语|德语',re.I)
_REQ_DRIVING=re.compile(r'driving licen[cs]e|driver.?s licen[cs]e|führerschein|驾照',re.I)


def job_text(job):
    values=[]
    for key in ('jd','jdEn','jdDe','jdZh','description','requirements','description_raw'):
        value=job.get(key,'')
        if isinstance(value,list): value='\n'.join(str(v) for v in value if isinstance(v,str))
        if isinstance(value,str) and value: values.append(value)
    text=unescape('\n'.join(values))
    text=_SCRIPT_STYLE.sub('', text)
    return _TAG.sub('\n', text)

def requirements(job):
    items=[]
    seen=set()
    section_level='required'
    for clause in _REQ_SPLIT.split(job_text(job)):
        clause=clause.strip()
        if not clause: continue
        heading=clause.strip(' #:*-').lower()
        if heading in ('preferred','preferred qualifications','nice to have','wünschenswert','加分项'): section_level='preferred'; continue
        if heading in ('required','requirements','required qualifications','must have','anforderungen','必需条件'): section_level='required'; continue
        preferred=section_level=='preferred' or bool(_REQ_PREFERRED.search(clause))
        optional=bool(_REQ_OPTIONAL.search(clause))
        # Experience context prevents company ages, dates and benefit durations becoming requirements.
        years=_REQ_YEARS.search(clause)
        experience=bool(_REQ_EXPERIENCE.search(clause)) or bool(_REQ_YEARS_IN.search(clause) and not _REQ_YEARS_IN_BUSINESS.search(clause))
        item={'text':clause,'level':'preferred' if preferred else 'mentioned' if optional else 'required', 'kind':'other'}
        if years and experience:
            item.update(kind='experience',minimum=int(years[1]),maximum=int(years[2]) if years[2] else None)
            if _REQ_UP_TO.search(clause): item['level']='mentioned'
            # Alternative qualifications need review, not an unconditional exclusion.
            if _REQ_OR.search(clause) and _REQ_DEGREE.search(clause): item['level']='review'
        elif _REQ_LANGUAGE.search(clause): item['kind']='language'
        elif _REQ_DRIVING.search(clause): item['kind']='drivingLicence'
        # Same equality as the previous "item not in items" scan, without the O(n^2) list walk.
        key=(item['text'],item['level'],item['kind'],'minimum' in item,item.get('minimum'),
             'maximum' in item,item.get('maximum'))
        if key not in seen:
            seen.add(key); items.append(item)
    return items

def evidence_result(job):
    """JobOS matchScore from a documented review; None means not assessable."""
    review=job.get('evidenceAssessment')
    if not isinstance(review,dict): return None
    assessment=jobos_assess(job, review, LEGACY_CATEGORY_WEIGHTS)
    if assessment is None: return None
    return assessment['matchScore']

def apply_policy(job, policy=None):
    result=dict(job); policy=policy or {}; analysis=dict(result.get('analysis') or {})
    items=requirements(result)
    explicit=[x for x in items if x['kind']=='experience' and x['level']=='required']
    analysis['requiredYears']=max((x['minimum'] for x in explicit),default=None)
    analysis['requiredYearsEvidence']=[x['text'] for x in explicit]
    analysis['hardRequirements']=[x for x in items if x['kind']!='other']
    result['analysis']=analysis
    # Preserve audited preference exclusions through save/build normalization.
    # In particular, language/location/title reviews must not disappear when a
    # workbench rebuild reapplies the deterministic experience gates.
    reasons=[dict(x) for x in result.get('screeningExclusions', [])
             if isinstance(x,dict) and str(x.get('code','')).startswith('EXCLUDED_')
             and x.get('evidence') and x.get('reviewedOn') and x.get('preferencesSource')]
    limit=policy.get('maxRequiredYears')
    if limit is not None and analysis['requiredYears'] is not None and analysis['requiredYears']>limit:
        reasons.append({'code':'EXCLUDED_SENIORITY','evidence':analysis['requiredYearsEvidence'],'limit':limit})
    title=str(result.get('title','')).lower()
    if policy.get('excludeManagers') and re.search(r'\bmanager\b|经理',title) and not any(x in title for x in policy.get('managerExceptions',[])) and not re.search(r'engineering|technical|software|工程|技术',title):
        reasons.append({'code':'EXCLUDED_MANAGEMENT','evidence':result.get('title','')})
    review=result.get('evidenceAssessment')
    assessment=jobos_assess(result, review, LEGACY_CATEGORY_WEIGHTS) if isinstance(review,dict) else None
    score=assessment['matchScore'] if assessment else None
    requested=result.get('scoreStage')
    if assessment is not None:
        result['jobosAssessment']=assessment
    else:
        result.pop('jobosAssessment',None)
    if score is not None and requested=='evidence':
        result['score']=score; result['scoreStage']='evidence'
        seen=set()
        for check in assessment['hardConstraints']:
            if check['status']=='FAIL':
                evidence=check['candidateEvidence'] or check['requirement']
                if evidence not in seen:
                    reasons.append({'code':'EXCLUDED_HARD_REQUIREMENT','evidence':evidence})
                    seen.add(evidence)
        for check in review.get('hardConstraints',[]):
            if isinstance(check,dict) and normalize_hard_status(check.get('status'))=='FAIL':
                evidence=check.get('evidence') or check.get('candidateEvidence') or check.get('kind')
                if evidence and evidence not in seen:
                    reasons.append({'code':'EXCLUDED_HARD_REQUIREMENT','evidence':evidence})
                    seen.add(evidence)
    else:
        result['scoreStage']='triage' if requested=='triage' else 'unverified'
    result['eligibility']={'status':reasons[0]['code'] if reasons else 'NOT_EXCLUDED','reasons':reasons,'policy':policy}
    return result
