"""Use the frozen M4 runner. Supply the root of the exact package and guide."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'optimization/comparison'))
import behavior
import trial

pair = trial.pair
EXEC = trial.EXEC
CASES = {k:behavior.CASES[k] for k in ('drift','performance')}
CASES['matrix'] = json.loads((HERE/'matrix.json').read_text())


def run(root, arm, task):
    source = root/'plugins/agent-skills-next'
    version = json.loads((source/'.codex-plugin/plugin.json').read_text())['version']
    if version != {'A':'0.3.1','B':'0.3.2'}[arm]:
        raise ValueError('version mismatch')
    guide = (root/'AGENTS.md').read_bytes()
    pin = dict(plugin=trial.digest(source), guide=hashlib.sha256(guide).hexdigest())
    if arm=='A':
        old = json.loads((trial.HERE/'candidate.json').read_text())
        if any(old[k]!=v for k,v in pin.items()):
            raise ValueError('A drift')

    def prepare(name, _, work):
        if name in CASES:
            for path, value in CASES[name].get('files',behavior.FILES.get(name,{})).items():
                (work/path).write_text(value)
        else:
            pair.materialize(pair.TASKS[name],work)
        for key in ('skills','references'):
            if (source/key).is_dir():
                shutil.copytree(source/key,work/'.agents'/key)
                if trial.digest(source/key)!=trial.digest(work/'.agents'/key):
                    raise RuntimeError('copy drift')
        (work/'AGENTS.md').write_bytes(guide)
        return version

    def capture(argv, **kwargs):
        result = EXEC(argv,**kwargs)
        if argv[:2]!=['codex','exec']:
            return result
        adr = (source/'skills/document/references/adr.md').read_text().strip()
        lines=[]
        for line in result.stdout.splitlines():
            event=json.loads(line)
            item=event.get('item',{})
            if item.get('type')=='command_execution':
                out=item.get('aggregated_output','')
                item['adr_full']=adr in out
                item['missing']='No such file' in out
            if event['type']=='turn.completed':
                event['source']=pin
            lines.append(json.dumps(event))
        result.stdout='\n'.join(lines)
        return result

    prefix = '仅处理当前合成项目，不联网、不委派、不安装、不发布。用中文简短回答。\n' if task in CASES else pair.PREFIX
    with (patch.dict(pair.TASKS, CASES), patch.object(pair,'PREFIX',prefix),
          patch.object(trial,'prepare',prepare),patch.object(trial,'EXEC',capture)):
        return trial.invoke(task,arm)


if __name__=='__main__':
    root,arm,task=sys.argv[1:]
    if task not in (*CASES,'review','checks'):
        sys.exit('Unknown task')
    sys.exit(run(Path(root).resolve(),arm,task))
