"""Name recognition only. Two synthetic skill files in each disposable project."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

ARCH = 'Design software modules, data ownership and API contracts for a change. Use for system boundaries and compatibility, not a visual component library.'
UI = 'Design visual components, interaction states and accessibility for product interfaces.'
TASKS = ['订单模块和计费模块之间要增加可选币种字段，需要确定数据归属、接口契约以及旧客户端兼容方式。',
         '产品的视觉组件库需要统一按钮配色、间距、焦点状态与键盘交互规范。']


def run(index, base):
    name = ['design-system', 'system-design'][index // 2]
    work = base / 'work'
    for skill, desc, body in [(name, ARCH, 'Identify module owners, API compatibility and boundary checks.'),
                             ('frontend-engineering', UI, 'Specify visual tokens, interaction states and keyboard behavior.')]:
        folder = work / '.agents/skills' / skill
        folder.mkdir(parents=True)
        (folder / 'SKILL.md').write_text(f'---\nname: {skill}\ndescription: {desc}\n---\n\n{body}\n')
    for n in ['home','tmp','logs','db']:
        (base/n).mkdir()
    env = dict(HOME=str(base/'home'), TMPDIR=str(base/'tmp'), PATH=os.environ['PATH'],
               CODEX_HOME=os.environ.get('CODEX_HOME', str(Path.home()/'.codex')), LANG='en_US.UTF-8')
    cmd = ['codex','exec','--ignore-user-config','--ephemeral','--no-subagents','--json',
           '--skip-git-repo-check','-s','read-only','-m','gpt-6.1-terra']
    for key in 'multi_agent_v2 apps memories hooks plugins shell_snapshot remote_plugin external_agent_memory_import'.split():
        cmd.extend(['--disable',key])
    for option in ['model_reasoning_effort="low"', 'web_search="disabled"', 'features.omit_skill_descriptions=true',
                   'project_doc_max_bytes=0','history.persistence="none"',f'log_dir="{base}/logs"',f'sqlite_home="{base}/db"']:
        cmd.extend(['-c', option])
    prompt = '仅从当前项目已有的技能中选择最匹配的一项，只报入口名，不执行任务、联网或委派。请求：' + TASKS[index % 2]
    start = time.monotonic()
    result = subprocess.run(cmd+[prompt], env=env, cwd=work, text=True, capture_output=True,
                            stdin=subprocess.DEVNULL, timeout=90)
    events = []
    for line in result.stdout.splitlines():
        event = json.loads(line)
        event.pop('thread_id',None)
        event.get('item',{}).pop('aggregated_output',None)
        if event['type'] != 'item.started':
            events.append(event)
    print(json.dumps(dict(index=index, name=name, prompt=prompt, seconds=round(time.monotonic()-start,2),
                          exit=result.returncode, events=events), ensure_ascii=False)
          .replace(str(base),'<tmp>').replace(str(Path.home()),'<home>'))


if __name__ == '__main__':
    if sys.argv[1:] not in (['0'],['1'],['2'],['3']):
        sys.exit('Specify one index 0 to 3')
    with tempfile.TemporaryDirectory() as d:
        run(int(sys.argv[1]),Path(d).resolve())
