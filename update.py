import json
import re
import sys
from pathlib import Path
from urllib.request import urlopen
from datetime import date

home = 'https://hotskills.app'
raw = Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urlopen(home+'/public/catalog.json',timeout=30).read(20000000)
catalog = json.loads(raw)
lines = ['# Awesome AI Agent Skills', '',
'Find a skill for a task, inspect its source and download just the folder you need. Curated by [HotSkills](https://hotskills.app/).',
'', '[Weekly movers](https://hotskills.app/guides/trending/) · [Excel](https://hotskills.app/guides/excel/) · [Slides](https://hotskills.app/guides/powerpoint/) · [Video editing](https://hotskills.app/guides/video-editing/) · [Content creation](https://hotskills.app/guides/content-creators/)',
'', '## Try a free skill in Claude Code', '',
'1. Open [Data Storytelling](https://hotskills.app/skills/data-story/) and download the ZIP. Inspect the extracted instructions and any scripts.',
'2. Place the folder at `~/.claude/skills/data-story/` with `SKILL.md` directly inside.',
'3. In a new session try `/data-story Compare 10 Monday orders with 15 Tuesday orders`. Check for +5 and +50%.',
'', '[Installation guide](https://hotskills.app/guides/install-claude-skills/) · [Free templates](https://hotskills.app/guides/free-ai-skills/) · [Skills vs MCP](https://hotskills.app/guides/skills-vs-mcp/)',
'', '## How to read the lists', '',
'Ranked by total GitHub stars within the HotSkills catalog. The daily job checks for new snapshots. Dates show when counts were recorded. Category lists may overlap the overall list. Stars do not establish quality or compatibility. Review licenses, dependencies and costs before installing.']

tasks = {
    'Images': ('Image creation', 'Design three square cover concepts for a coffee guide. Keep the title legible at 160 px.'),
    'Video': ('Video editing', 'Turn a 30-second product demo into a 12-second cut. List source timestamps and caption breaks.'),
    'Office': ('Office workflows', 'Reconcile invoice IDs A, B, A for $25, $40, $25. Show totals before and after deduplication.'),
    'Social': ('Social content', 'Write two 15-second hooks for the same tutorial. Keep the promise verifiable in the first five seconds.'),
    'Research': ('Research', 'Compare the supplied reports and cite a page for each point of disagreement.'),
    'Design': ('Design', 'Review the checkout screen for contrast, spacing and keyboard focus. Rank the three biggest obstacles.'),
    'Marketing': ('Marketing', 'Draft two landing page headlines for a calendar app. Use only the features in the brief.'),
    'Presentations': ('Presentations', 'Show May sales of 80 and June sales of 100 on one editable slide. Include the percentage change.'),
    'Education': ('Education', 'Teach equivalent fractions with a pizza example and a three-question quiz. Include an answer key.'),
    'Development': ('Development', 'Review this patch for edge cases. Propose a failing test before suggesting a fix.')
}
rows = []
seen = set()
for s in catalog:
    if not s.get('isGithub'):
        continue
    name = s['repo']
    if not re.fullmatch(r'[A-Za-z0-9-]+/[A-Za-z0-9_.-]+',name) or not re.fullmatch(r'github-[a-z0-9-]+', s['id']):
        continue
    if name.lower() in seen or re.search('nsfw|porn|adult-content', name+' '+s['description'], re.I):
        continue
    date.fromisoformat(s['starsCheckedAt'])
    if type(s['stars']) is not int:
        raise ValueError(name)
    seen.add(name.lower())
    rows.append(s)
rows.sort(key=lambda s:(-s['stars'],s['repo'].lower()))

def table(items):
    result = ['| Repository | What it does | Stars | Checked | Guide |','|---|---|---:|---|---|']
    for s in items:
        name = s['repo']
        desc = ' '.join(s['description'].split())
        if len(desc)>140:
            desc = desc[:137].rsplit(' ',1)[0]+'…'
        desc = ''.join(c if c.isalnum() or c==' ' else f'&#{ord(c)};' for c in desc)
        result.append(f"| [{name}](https://github.com/{name}) | {desc} | {s['stars']:,} | {s['starsCheckedAt']} | [Skills]({home}/skills/{s['id']}/) |")
    return result

folder = Path('collections')
folder.mkdir(exist_ok=True)
lines[4:4] = ['## Browse by task','','| Collection | Projects | Example task |','|---|---:|---|']
index = []
pages = {}
for key,(title,prompt) in tasks.items():
    items = [s for s in rows if s['category']==key][:30]
    if len(items)<15:
        raise ValueError('Incomplete category '+key)
    path = folder/(key.lower()+'.md')
    index.append(f'| [{title}]({path.as_posix()}) | {len(items)} | {prompt} |')
    pages[path] = [f'# {title}', '', '[All collections](../README.md)', '', 'Try this prompt with a suitable project', '', '> '+prompt, '', 'Check the project instructions first. Descriptions come from catalog snapshots and may use the author’s language.', ''] + table(items)
lines[8:8] = index+['']
lines += ['', '## Most starred across the catalog','']+table(rows[:20])
for key in ['Images','Video','Office','Social']:
    lines += ['', '## '+tasks[key][0]+' highlights','']+table([s for s in rows if s['category']==key][:10])
lines += ['', '## Suggest a skill', '', 'Open an issue with the repository URL, the path to SKILL.md, a sample input and the expected output. Mention any paid dependencies. Please omit API keys and private files.']
pages[Path('README.md')] = lines
for path,content in pages.items():
    path.write_text('\n'.join(content)+'\n',encoding='utf-8')
