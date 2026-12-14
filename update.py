import json
import re
import sys
from pathlib import Path
from urllib.request import urlopen
from datetime import date

home = 'https://hotskills.app'
raw = Path(sys.argv[1]).read_bytes() if len(sys.argv)>1 else urlopen(home+'/public/awesome.json',timeout=30).read(500000)
data = json.loads(raw)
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
for category in ['Top starred','Images','Video','Office','Social']:
    rows = data[category]
    if not 1 <= len(rows) <= 15:
        raise ValueError(category)
    lines += ['', '## '+category, '', '| Repository | Stars | Checked | Instructions and downloads |','|---|---:|---|---|']
    for row in rows:
        repo, sid, stars = row['repo'], row['id'], row['stars']
        if not (re.fullmatch(r'[a-zA-Z0-9-]+/[a-zA-Z0-9_.-]+',repo) and re.fullmatch(r'github-[a-z0-9-]+',sid) and type(stars) is int):
            raise ValueError(repo)
        checked = date.fromisoformat(row['starsCheckedAt'])
        lines.append(f'| [{repo}](https://github.com/{repo}) | {stars:,} | {checked} | [View skills]({home}/skills/{sid}/) |')
Path('README.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
