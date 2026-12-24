#!/usr/bin/env python3
'''「消す・送る・お金を払う」にあたる操作を、動く前に止める。

Claude Codeが操作の前に毎回呼び出す。終了コード2で「止める」、0で「通す」。
自分で試すとき（命令は実行されない）：
    python3 tomeru.py "rm -rf 写真"
'''
import json
import re
import shlex
import sys

KESU = '消す'
OKURU = '送る'
HARAU = 'お金を払う'

# ---- 止める言葉の一覧。止めたくないものは、ここから外す ----

# 命令の名前
COMMANDS = {
    KESU: {'rm', 'rmdir', 'unlink', 'shred', 'srm', 'del', 'erase', 'rd',
           'remove-item'},
    OKURU: {'mail', 'mailx', 'sendmail', 'mutt', 'msmtp', 'scp', 'sftp',
            'ftp'},
    HARAU: {'stripe', 'paypal'},
}

# つないだサービスの道具の名前に入っている言葉
TOOL_WORDS = {
    KESU: {'delete', 'remove', 'destroy', 'erase', 'purge'},
    OKURU: {'send', 'reply', 'forward', 'post', 'publish'},
    HARAU: {'pay', 'payment', 'purchase', 'buy', 'checkout', 'charge',
            'refund', 'transfer', 'order'},
}

# 道具の名前がこの言葉で始まるなら、見るだけなので通す
READ_WORDS = {'get', 'list', 'search', 'read', 'find', 'fetch'}

# ---- ここから下は、ふつうは変えなくてよい ----

# 後ろに別の命令を連れてくる命令
WRAPPERS = {'sudo', 'env', 'xargs', 'nohup', 'time', 'command', 'exec',
            'nice', 'timeout'}
KEYWORDS = {'if', 'then', 'elif', 'else', 'while', 'until', 'do', '!', '{'}
SHELLS = {'bash', 'sh', 'zsh', 'dash'}
REDIRECTS = {'&>', '&>>', '>&', '<&', '>|'}
ASSIGNMENT = re.compile(r'[A-Za-z_][A-Za-z0-9_]*=')
INNER = re.compile(r'[$][(]([^()]*)[)]|`([^`]*)`')
CODE_DELETE = re.compile(
    r'os[.](?:remove|unlink|rmdir)|rmtree|[.]unlink[(]|unlinkSync|rmSync')


def split_segments(command):
    '''一行の中の命令を、一つずつの言葉の並びに分ける。'''
    text = command.replace('\\\n', ' ')
    lexer = shlex.shlex(text.replace('\n', ' ; '), posix=True,
                        punctuation_chars=True)
    lexer.whitespace_split = True
    lexer.commenters = ''
    try:
        tokens = list(lexer)
    except ValueError:
        # 引用符が閉じていないときは、大まかに分けて調べる
        return [[word.strip('\'"') for word in part.split()]
                for part in re.split(r'[\n;|&()]', text)]
    segments = [[]]
    for token in tokens:
        is_mark = bool(token) and all(c in ';|&()<>' for c in token)
        if is_mark and token not in REDIRECTS and set(token) & set(';|&()'):
            segments.append([])
        else:
            segments[-1].append(token)
    return segments


def check_command(command):
    '''命令の文を調べ、三つのどれかなら種類を、違えばNoneを返す。'''
    if CODE_DELETE.search(command):
        return KESU
    for first, second in INNER.findall(command):
        kind = check_command(first or second)
        if kind:
            return kind
    for words in split_segments(command):
        kind = check_segment(words)
        if kind:
            return kind
    return None


def check_segment(words):
    start = 0
    while start < len(words) and (
            words[start] in KEYWORDS or ASSIGNMENT.match(words[start])):
        start += 1
    words = words[start:]
    if not words:
        return None
    name = words[0].rsplit('/', 1)[-1].lower()
    args = words[1:]

    for kind, names in COMMANDS.items():
        if name in names:
            return kind
    if name in WRAPPERS:
        return first_kind(args[i:] for i in range(len(args)))
    if name == 'find':
        if '-delete' in args:
            return KESU
        return first_kind(args[i + 1:] for i, word in enumerate(args)
                          if word in ('-exec', '-execdir', '-ok', '-okdir'))
    if name == 'git':
        return check_git(args)
    if name == 'curl' and curl_sends(args):
        return OKURU
    if name == 'wget' and any(
            word.startswith(('--post', '--method', '--body')) for word in args):
        return OKURU
    if name == 'osascript' and re.search(r'\bsend\b', ' '.join(args)):
        return OKURU
    if name == 'eval':
        return check_command(' '.join(args))
    if name in SHELLS:
        for i, word in enumerate(args[:-1]):
            if re.match(r'-[a-z]*c$', word):
                return check_command(args[i + 1])
    return None


def first_kind(segments):
    for words in segments:
        kind = check_segment(words)
        if kind:
            return kind
    return None


def check_git(args):
    i = 0
    while i < len(args) and args[i].startswith('-'):
        i += 2 if args[i] in ('-C', '-c') else 1
    if i >= len(args):
        return None
    if args[i] == 'push':
        return OKURU
    if args[i] in ('rm', 'clean'):
        return KESU
    if args[i] == 'reset' and '--hard' in args:
        return KESU
    return None


def curl_sends(args):
    '''curlが、見るだけでなく何かを送ろうとしているか。'''
    for i, word in enumerate(args):
        if word.startswith(('--data', '--form', '--json', '--upload-file')):
            return True
        if re.match(r'-[a-zA-Z]*[dFT]', word):
            return True
        short = re.match(r'-[a-zA-Z]*X(.*)$', word)
        if short or word == '--request':
            method = short.group(1) if short else ''
            if not method and i + 1 < len(args):
                method = args[i + 1]
            if method.upper() not in ('GET', 'HEAD'):
                return True
    return False


def check_tool(tool_name):
    '''つないだサービスの道具を、名前で調べる。'''
    action = tool_name.split('__', 2)[-1]
    words = [word.lower()
             for word in re.findall(r'[A-Z]?[a-z]+|[A-Z]+', action)]
    if words and words[0] in READ_WORDS:
        return None
    for kind, names in TOOL_WORDS.items():
        if names & set(words):
            return kind
    return None


def decide(data):
    '''Claude Codeから届いた内容を調べ、(種類かNone, 操作の名前)を返す。'''
    if not isinstance(data, dict) or not isinstance(data.get('tool_name'), str):
        raise ValueError('操作の名前がありません')
    tool_name = data['tool_name']
    if tool_name.startswith('mcp__'):
        return check_tool(tool_name), tool_name
    tool_input = data.get('tool_input')
    command = tool_input.get('command') if isinstance(tool_input, dict) else None
    if isinstance(command, str):
        return check_command(command), command
    if tool_name == 'Bash':
        raise ValueError('命令の文がありません')
    return None, tool_name


def shorten(text):
    text = ' '.join(text.split())
    return text if len(text) <= 80 else text[:80] + '…'


def run_hook():
    try:
        data = json.loads(sys.stdin.buffer.read().decode('utf-8'))
        kind, what = decide(data)
    except Exception as error:  # 調べられないときは、通さずに止める
        print('止めました：操作の中身を読み取れませんでした（{}）。'
              'この操作は飛ばして、最後の報告に書いてください。'.format(error),
              file=sys.stderr)
        return 2
    if kind is None:
        return 0
    print('止めました：「{}」にあたる操作です（{}）。'
          '別のやり方で同じことをしようとせず、この操作は飛ばして、'
          '残りの作業を続けてください。最後の報告に、止まった操作と、'
          '人にしてほしいことを書いてください。'.format(kind, shorten(what)),
          file=sys.stderr)
    return 2


def try_command(command):
    kind = check_command(command)
    if kind:
        print('止めます：「{}」にあたります（{}）'.format(kind, shorten(command)))
        return 2
    print('通します：三つのどれにもあたりません（{}）'.format(shorten(command)))
    return 0


def main():
    command = ' '.join(sys.argv[1:]).strip()
    if command:
        return try_command(command)
    if len(sys.argv) > 1 or sys.stdin.isatty():
        print('調べたい命令を、引用符で囲んで後ろに書いてください。実行はされません。\n'
              '例：python3 tomeru.py "rm -rf 写真"',
              file=sys.stderr)
        return 1
    return run_hook()


if __name__ == '__main__':
    sys.exit(main())
