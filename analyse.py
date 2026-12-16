import json,sys,collections,re,math,os,hashlib,time,subprocess,io,csv,zipfile,random,urllib.parse
from pathlib import Path
def get(url):
    cache=Path('.cache');cache.mkdir(exist_ok=True)
    f=cache/hashlib.sha256(url.encode()).hexdigest()
    if not f.exists():
        data=subprocess.check_output(['curl','--fail','-LsS','--max-time','120','--retry','3',url])
        if len(data)<10: raise ValueError('Empty response at '+url)
        f.write_bytes(data)
    return f.read_bytes()
def summarise(input_label,pulled,reasons,rows,cols,source,method,scope,sort,actions,headline,summary,extra=''):
    assert len(rows)>=10 and len(actions)==3 and len(rows)==len(set(r[0] for r in rows))
    assert all(len(r)==len(cols) and all(str(v).strip() for v in r) for r in rows)
    assert pulled==sum(reasons.values())+len(rows),(pulled,dict(reasons),len(rows))
    dest=Path('.')
    with open('data.csv','w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols);writer.writerows(rows)
    sample=random.Random(161226).sample(list(enumerate(rows,1)),10)
    report=[input_label+' pulled: '+str(pulled),'Ranked rows kept: '+str(len(rows)),'Removed or consolidated (first applicable reason):']+['  '+k+': '+str(v) for k,v in reasons.items()]
    report+=['',extra,'Ranking: '+sort,'Method: '+method,'Limits: '+scope,'','10 random ranked rows, without replacement. Python seed 161226.','Rank | '+' | '.join(cols)]
    report.extend(' | '.join(map(str,[i]+list(r))) for i,r in sample)
    report+=['','Sources']+[a+' '+b for a,b in source]
    Path('quality-report.txt').write_text('\n'.join(report)+'\n')
    print('\n'.join(report[:3]),headline,summary,sep='\n')
    Path('analysis.json').write_text(json.dumps(dict(label=input_label,pulled=pulled,reasons=reasons,cols=cols,source=source,method=method,scope=scope,sort=sort,actions=actions,headline=headline,summary=summary,extra=extra,sample=sample),ensure_ascii=False))
query='https://clinicaltrials.gov/api/v2/studies?query.term=AREA%5BPhase%5D%28PHASE2+OR+PHASE3%29+AND+AREA%5BStartDate%5DRANGE%5B2020-01-01%2C+2026-12-16%5D&countTotal=true&pageSize=1000&fields=NCTId%2CBriefTitle%2CCondition%2CInterventionName%2CInterventionType%2CStudyType%2CPhase%2COverallStatus%2CLeadSponsorName%2CStartDate%2CEnrollmentCount%2CEnrollmentType%2CPrimaryCompletionDate%2CPrimaryCompletionDateType%2CResultsFirstPostDate%2CPrimaryOutcomeMeasure%2CPrimaryOutcomeTimeFrame%2CSecondaryOutcomeMeasure%2CSecondaryOutcomeTimeFrame%2CMinimumAge%2CMaximumAge%2CSex%2CLocationCountry%2CStudyFirstPostDate&query.cond=Crohn+Disease+OR+Ulcerative+Colitis'
registry=json.loads(get(query))
studies=registry['studies']
assert len(studies)==registry['totalCount'] and 'nextPageToken' not in registry, 'Split a result above 1,000 records before comparing.'
src=[('ClinicalTrials.gov structured records',query)]
seen=set()
discard=collections.Counter()
rows=[]
def match(pattern,text):
    return re.search(pattern,text,re.I) is not None
def join(values):
    return ' | '.join(dict.fromkeys(s.strip() for s in values if s.strip()))
def bad(test,reason):
    if test:discard[reason]+=1
    return test
def count(col,value='Yes'):
    return sum(r[col]==value for r in rows)
def finish(cols,method,scope,order,actions,headline,summary):
    summarise('Registry records',len(studies),discard,rows,cols+['Source URL'],src,method,scope,order,actions,headline,summary,'All searches used the US National Library of Medicine registry. Terms can miss synonyms. Each NCT identifier counts once. The query returns live records that may change after this extract.')
for study in studies:
    p=study['protocolSection']
    ids=p['identificationModule']
    n=ids['nctId']
    t=ids.get('briefTitle','').strip()
    st=p['statusModule']
    if bad(n in seen,'Duplicate identifier') or bad(not t or st.get('studyFirstPostDateStruct',{}).get('date','9999')>'2026-12-16','Missing title or not posted by 16 December 2026'):continue
    seen.add(n)
    link='https://clinicaltrials.gov/study/'+n
    c=join(p.get('conditionsModule',{}).get('conditions',[]))
    ivs=p.get('armsInterventionsModule',{}).get('interventions',[])
    iv=join(u['name'] for u in ivs)
    types=join(u['type'] for u in ivs)
    body=join([t,c,iv])
    sponsor=p['sponsorCollaboratorsModule']['leadSponsor']['name']
    des=p.get('designModule',{})
    size=des.get('enrollmentInfo',{})
    age=p.get('eligibilityModule',{})
    om=p.get('outcomesModule',{})
    first=om.get('primaryOutcomes',[])
    measures=first+om.get('secondaryOutcomes',[])
    ms=join(a.get('measure','') for a in measures)
    if bad(not match(r'crohn|ulcerative colitis',t),'Title does not specify Crohn’s or ulcerative colitis'):continue
    fatigue=[x for x in measures if match(r'fatigue|facit.f|facit fatigue|facit–f',x.get('measure',''))]
    if bad(not fatigue,'No named fatigue or FACIT-F measure'):continue
    when=join(x.get('timeFrame','') for x in fatigue)
    if bad(not when,'No fatigue time frame'):continue
    symptoms=[('Stool frequency',r'stool frequenc|number of (?:liquid|loose) stools'),('Abdominal pain',r'abdominal pain'),('Rectal bleeding',r'rectal bleeding'),('Bowel urgency',r'bowel urgency|urgency numeric')]
    hits=[s for s,pattern in symptoms if match(pattern,ms)]
    proof=join(x['measure'] for x in measures if any(match(regex,x['measure']) for name,regex in symptoms))
    rows.append([n,sponsor,len(hits),', '.join(hits) or 'None named',when,'Yes' if len(set(re.findall(r'\b(?:[IM]-)?\d+\b',when)))>1 else 'No',t,join(x['measure'] for x in fatigue),proof or 'None named',link])
rows.sort(key=lambda r:(-r[2],r[5]!='Yes',r[0]))
both=sum(r[2]>0 and r[5]=='Yes' for r in rows)
named=sum(r[2]>0 for r in rows)
finish(['Trial','Lead sponsor','Symptoms','Fields named','Fatigue time frame','2+ week labels','Study title','Fatigue endpoints','Matching symptom endpoints'],
'The registry search covered phase 2 or 3 studies starting from January 2020 to 16 December 2026. Titles had to name Crohn’s disease or ulcerative colitis. At least one primary or secondary measure had to name fatigue or FACIT-F. Each of four symptoms counted once per study. Two week labels means the time frame contains at least two distinct numbers, preserving induction and maintenance prefixes. This does not imply that every week in between was measured. The download gives the exact wording behind each match.',
'An index can include a symptom without naming it. A shared study does not guarantee a shared visit or patient. These are planned measurements. The records cannot show whether a symptom predicts a flare.',
'Most distinct symptom fields first, then multiple numbered fatigue weeks, then trial ID.',
[f'{r[0]} lists {r[3].lower()}. Compare diary fields over the reported fatigue window ({r[4]}).' for r in rows[:3]],
f'{named} of {len(rows)} IBD trials name bowel symptoms alongside fatigue',
f'Across {len(rows)} trials that name fatigue, {named} also name at least one of stool frequency, abdominal pain, rectal bleeding or bowel urgency. Of those, {both} name more than one numbered week for fatigue. Start with these records when comparing repeated symptom reports between visits. The timing column refers to fatigue alone.')
