# Note: representative_ids in taxonomy_table.json were curated by hand after this script ran (quality-ranked ones remain in representative_ids_quality_ranked).
import json,re,collections
D='/home/majid/Documents/PROJECTS/SHIFT/paper/literature/slr/'
R=[json.loads(l) for l in open(D+'extraction.jsonl')]
S=lambda x,k:set(x[k].split(';'))
def fam(x):
    th=S(x,'theme'); ps=S(x,'patch_source'); un=S(x,'unit_of_analysis')
    agent=bool(ps&{'coding-agent','llm'})
    sub=bool(un-{'whole-patch'})
    if agent and sub: return 'F1'
    if agent: return 'F2'
    if th&{'patch-correctness','apr-patch-study'}: return 'F3'
    if th&{'reduction','minimal-repair'}: return 'F4'
    if 'untangling' in th: return 'F5'
    if 'history-slicing' in th: return 'F6'
    if 'impact-analysis' in th: return 'F7'
    return 'F8'
names={
'F1':('Edit-level analysis and minimization of agent/LLM patches','Studies of LLM or coding-agent patches that look below the whole patch (hunk, statement, edit, trajectory step) to find unneeded, risky or misplaced parts, or to shrink the patch.'),
'F2':('Whole-patch evaluation of agent/LLM patches and benchmark validity','Studies that judge agent or LLM patches as a whole (resolution, overfitting, security, test-suite weakness, verbosity) without attributing individual edits.'),
'F3':('Patch-correctness assessment for APR and human patches','Whole-patch verdict, ranking or measurement of plausible/overfitting patches from APR tools or developers using tests, similarity, learned models, or dynamic analysis.'),
'F4':('Change reduction, delta debugging and minimal repair','Techniques that shrink a change, failing input or patch to a smaller one that still satisfies a property, mostly on human changes.'),
'F5':('Commit and change untangling','Partition a composite or tangled change into concern-specific parts, mostly by static dependencies, similarity or learned models.'),
'F6':('Semantic history slicing','Extract the subset of a version history or edits needed for a behavior, with dependency-aware slicing.'),
'F7':('Change impact analysis at the edit level','Determine which parts of a change affect which behaviors, tests or program entities.'),
'F8':('Test adequacy for patches and other','Studies of test-suite adequacy for judging changes (mutation, coverage of the change) and miscellaneous works.'),
}
rows=[]
cells=collections.defaultdict(list)
for x in R: x['fam']=fam(x)
def pct(sub,f): return round(100*sum(1 for x in sub if f(x))/len(sub),1) if sub else 0
deps=lambda x:x['handles_dependencies']=='yes'
dep_py=lambda x:x['handles_dependencies'] in('yes','partial')
sep=lambda x:x['separates_goal_and_preservation']=='yes'
per=lambda x:x['per_part_explanation']=='yes'
gua=lambda x:not x['guarantee'].startswith('none')
ag=lambda x:bool(S(x,'patch_source')&{'coding-agent','llm'})
cf=lambda x:'counterfactual-execution' in S(x,'evidence_source')
for f in sorted(names):
    sub=[x for x in R if x['fam']==f]
    rep=sorted(sub,key=lambda x:(-x['quality_score'],-x['year']))[:5]
    rows.append({'family_id':f,'family':names[f][0],'definition':names[f][1],'n_studies':len(sub),
     'year_range':[min(x['year'] for x in sub),max(x['year'] for x in sub)],
     'representative_ids':[x['id'] for x in rep],
     'representative':[f"{x['id']} ({x['year']}) {x['title']}" for x in rep],
     'pct_handle_dependencies_yes':pct(sub,deps),'pct_handle_dependencies_yes_or_partial':pct(sub,dep_py),
     'pct_separate_goal_preservation':pct(sub,sep),'pct_per_part_explanation':pct(sub,per),
     'pct_state_guarantee':pct(sub,gua),'pct_agent_or_llm_patches':pct(sub,ag),'pct_counterfactual_execution':pct(sub,cf)})
tot={'family':'ALL','n_studies':len(R),'pct_handle_dependencies_yes':pct(R,deps),'pct_handle_dependencies_yes_or_partial':pct(R,dep_py),'pct_separate_goal_preservation':pct(R,sep),'pct_per_part_explanation':pct(R,per),'pct_state_guarantee':pct(R,gua),'pct_agent_or_llm_patches':pct(R,ag),'pct_counterfactual_execution':pct(R,cf)}
json.dump({'note':'Computed by script from extraction.jsonl; families assigned by priority rules (F1 agent/LLM patch with sub-patch unit; F2 other agent/LLM; then by theme).','rows':rows,'total':tot},open(D+'taxonomy_table.json','w'),indent=1)
for r in rows: print(r['family_id'],r['n_studies'],{k:v for k,v in r.items() if k.startswith('pct')})
print(tot)
# list F1
for x in R:
    if x['fam']=='F1': print('F1',x['id'],x['year'],x['title'][:90],'|',x['guarantee'],x['handles_dependencies'],x['separates_goal_and_preservation'],x['per_part_explanation'],x['evidence_source'])
# dims
C=collections.Counter
print('theme x unit',)
for th in ['untangling','reduction','history-slicing','impact-analysis','patch-correctness','agent-patch-study','apr-patch-study','minimal-repair','test-adequacy','other']:
    print(th,dict(C(u for x in R if th in S(x,'theme') for u in S(x,'unit_of_analysis'))))
# combination counts
print('cf & dep yes',sum(1 for x in R if cf(x) and deps(x)), 'cf&dep yes/partial',sum(1 for x in R if cf(x) and dep_py(x)))
print('cf & sep',sum(1 for x in R if cf(x) and sep(x)))
print('sep & per',[ (x['id'],x['title'][:60]) for x in R if sep(x) and per(x)])
print('sep yes',[(x['id'],x['year'],x['title'][:60],x['fam']) for x in R if sep(x)])
print('guar',[(x['id'],x['year'],x['guarantee'],x['fam'],x['title'][:60]) for x in R if gua(x) and x['guarantee']!='none (empirical only)'])
print('cf list',[(x['id'],x['fam'],ag(x),x['title'][:50]) for x in R if cf(x)])
print('agent & guarantee', [(x['id']) for x in R if ag(x) and x['guarantee'] in('1-minimality','minimality-under-assumption','soundness-or-safety')])
print('agent&dep yes',[(x['id'],x['title'][:50]) for x in R if ag(x) and deps(x)])
print('agent&per',[(x['id'],x['title'][:50]) for x in R if ag(x) and per(x)])
print('per yes', [(x['id'],x['fam']) for x in R if per(x)])
print('SWEbench mention',sum(1 for x in R if re.search('swe-bench',x['evaluation'],re.I)), 'agent:',sum(1 for x in R if ag(x)))
print('formal',[(x['id'],x['year'],x['title'][:50]) for x in R if 'formal-reasoning' in S(x,'evidence_source')])
print('mono ass',[(x['id'],x['title'][:60]) for x in R if x['guarantee']=='minimality-under-assumption'])
print('year>=2025', sum(1 for x in R if x['year']>=2025), 'F1 years',C(x['year'] for x in R if x['fam']=='F1'))
