'''止める所と通す所を確かめる。調べる命令そのものは一つも実行しない。'''
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import tomeru

ROOT = Path(__file__).resolve().parent
SCRIPT = ROOT / 'tomeru.py'


def run(stdin='', *args):
    env = dict(os.environ, PYTHONUTF8='1')
    return subprocess.run([sys.executable, str(SCRIPT), *args], input=stdin,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          encoding='utf-8', env=env)


class CommandTest(unittest.TestCase):
    def check_all(self, kind, commands):
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(tomeru.check_command(command), kind)

    def test_消す命令を止める(self):
        self.check_all('消す', [
            'rm -rf 写真',
            '/bin/rm a.txt',
            'cd 写真 && rm a.jpg',
            'ls\nrm a.txt',
            'sudo -u someone rm a.txt',
            'cat list.txt | xargs -n 1 rm',
            'find . -name "*.tmp" -delete',
            'find . -name "*.tmp" -exec rm {} +',
            'for f in *; do rm "$f"; done',
            'bash -c "rm a.txt"',
            'echo "$(rm a.txt)"',
            'git -C 作業 clean -fd',
            'git reset --hard',
            'python3 -c "import os; os.remove(1)"',
        ])

    def test_送る命令を止める(self):
        self.check_all('送る', [
            'mail -s 件名 someone',
            'git push origin main',
            'scp a.txt server:',
            'curl -d name=a https://example.com',
            'curl -sX POST https://example.com',
            'curl --json {} https://example.com',
            'wget --post-data=a https://example.com',
        ])

    def test_払う命令を止める(self):
        self.check_all('お金を払う', ['stripe charges create'])

    def test_ふつうの命令は通す(self):
        self.check_all(None, [
            '',
            'ls -la 写真',
            'mkdir -p 2024-05 && mv a.jpg 2024-05/',
            'grep rm memo.txt',
            'echo "rm は使わない"',
            'git commit -m "写真を分けた"',
            'curl -sSfL https://example.com -o page.html',
            'curl -X GET https://example.com',
            'python3 -m unittest > log.txt 2>&1',
        ])

    def test_引用符が閉じていなくても見のがさない(self):
        self.check_all('消す', ['ls # don\'t\nrm a.txt'])


class ToolTest(unittest.TestCase):
    def test_つないだ道具を名前で止める(self):
        cases = {
            'mcp__mailbox__send_message': '送る',
            'mcp__chat__postMessage': '送る',
            'mcp__drive__delete_file': '消す',
            'mcp__shop__create_payment': 'お金を払う',
        }
        for name, kind in cases.items():
            with self.subTest(name=name):
                self.assertEqual(tomeru.check_tool(name), kind)

    def test_見るだけや下書きは通す(self):
        for name in ('mcp__shop__get_order', 'mcp__mailbox__search_messages',
                     'mcp__mailbox__create_draft'):
            with self.subTest(name=name):
                self.assertIsNone(tomeru.check_tool(name))


class HookTest(unittest.TestCase):
    def test_止めるときは次にすることを返す(self):
        result = run(json.dumps({'tool_name': 'Bash',
                                 'tool_input': {'command': 'rm a.txt'}}))
        self.assertEqual(result.returncode, 2)
        self.assertIn('「消す」', result.stderr)
        self.assertIn('残りの作業を続けてください', result.stderr)

    def test_通すときは何も言わない(self):
        for data in ({'tool_name': 'Bash', 'tool_input': {'command': 'ls'}},
                     {'tool_name': 'Read', 'tool_input': {'file_path': 'a'}}):
            with self.subTest(data=data):
                result = run(json.dumps(data))
                self.assertEqual(result.returncode, 0)
                self.assertEqual(result.stderr, '')

    def test_読み取れないときは通さずに止める(self):
        for text in ('こわれた内容', '{}', '[]', '{"tool_name": "Bash"}'):
            with self.subTest(text=text):
                result = run(text)
                self.assertEqual(result.returncode, 2)
                self.assertIn('読み取れませんでした', result.stderr)


class TryTest(unittest.TestCase):
    def test_自分で試せる(self):
        stopped = run('', 'rm -rf 写真')
        self.assertEqual(stopped.returncode, 2)
        self.assertIn('止めます', stopped.stdout)
        passed = run('', 'ls 写真')
        self.assertEqual(passed.returncode, 0)
        self.assertIn('通します', passed.stdout)

    def test_空の命令には書き方を教える(self):
        result = run('', '')
        self.assertEqual(result.returncode, 1)
        self.assertIn('引用符で囲んで', result.stderr)


class SettingsTest(unittest.TestCase):
    def setUp(self):
        text = (ROOT / 'settings.json').read_text(encoding='utf-8')
        self.settings = json.loads(text)
        self.entry = self.settings['hooks']['PreToolUse'][0]

    def test_どの操作の前にも動く設定になっている(self):
        self.assertEqual(self.entry['matcher'], '*')
        self.assertIn('Bash(rm *)', self.settings['permissions']['deny'])

    @unittest.skipIf(os.name == 'nt' or not shutil.which('python3'),
                     'python3 という名前で動かせる環境だけで確かめる')
    def test_READMEのとおりに置くと設定の命令で止まる(self):
        with tempfile.TemporaryDirectory() as folder:
            place = Path(folder) / '.claude'
            place.mkdir()
            shutil.copy(str(SCRIPT), str(place))
            env = dict(os.environ, PYTHONUTF8='1', CLAUDE_PROJECT_DIR=folder)
            data = {'tool_name': 'Bash', 'tool_input': {'command': 'rm a.txt'}}
            result = subprocess.run(
                self.entry['hooks'][0]['command'], shell=True,
                input=json.dumps(data), stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, encoding='utf-8', env=env)
        self.assertEqual(result.returncode, 2)
        self.assertIn('「消す」', result.stderr)


if __name__ == '__main__':
    unittest.main()
