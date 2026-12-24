# 出典

- スキルは文章のファイルで、いつ使うかの説明と、使うときに従う指示からできている。先に読みこまれるのは説明だけで、中身は使うときに読まれる（Claude Codeの公式説明）。
  https://code.claude.com/docs/en/skills
- Claudeのスキルは無料プランを含む全プラン（Free、Pro、Max、Ultra、Team、Enterprise）で使える。ただし、設定で「Code execution and file creation」（新しい画面では「Create and edit files」）が有効になっている必要がある。
  https://support.claude.com/en/articles/12512180-using-skills-in-claude
- ふつうのチャットでも、作りたいスキルをClaudeに話せば、Claudeがスキルのファイルにまとめる。公式の手順には、できたファイルを自分で保存する一手間がある。
  https://academy.claude.com/tutorials/how-to-create-a-skill-with-claude-through-conversation
- Claudeで過去のチャットを検索できるのは有料プラン（Pro、Max、Ultra、Team、Enterprise）。設定の「Search and reference chats」を入れる。プロジェクトの外で頼むとプロジェクト内の会話は対象にならず、プロジェクト内ではその中だけが対象。
  https://support.claude.com/en/articles/11817273-using-claude-s-chat-search-and-memory-to-build-on-previous-context
- ChatGPTのスキルもチャットで頼んで作れるが、公式の案内にある対象はBusiness、Enterprise、Healthcare、Edu。無料、Go、Plus、Proは挙がっていない。
  https://help.openai.com/en/articles/20001066-skills-in-chatgpt
- ChatGPTのプロジェクトには、そのプロジェクトだけに効く指示を置け、ファイルや貼り付けた文章も入れられる。ファイル数の上限は無料5、GoとPlusは25、Proなどは40。スキルを使えない個人プランでの代わりになる（代わりに使うという提案は編集側の判断）。
  https://help.openai.com/en/articles/10169521-projects-in-chatgpt
- Claudeの有料プランにあるCoworkは、結果を伝えて席を離れ、終わった仕事を見に戻る使い方ができる。アプリを閉じても続くが、自分のPCのファイルやブラウザを使う仕事ではアプリを開いておく必要がある。一部の利用者から順に、ふつうのチャットと統合が進んでいる。
  https://support.claude.com/en/articles/13345190-get-started-with-cowork
- 私が使っているClaude Codeには「auto」という許可の設定があり、安全の確認を裏で動かしながら、確認なしで進む。長い仕事や、確認の多さに疲れる場合に向くと公式にある。バージョン2.1.283以降は、ターミナルとVS Codeで最初からこの設定。
  https://code.claude.com/docs/en/permission-modes
- Coworkは、つないだフォルダのファイルを完全に消す前に、初期設定で許可を求める。一方、Autoの設定では「Needs approval」の連携が確認なしで動くことがあり、メール送信などを毎回止めるには「Always ask」にする（順次提供中）。お金や自分の名前で送るものは、そばで見て確認するよう公式も書いている。
  https://support.claude.com/en/articles/13345190-get-started-with-cowork
- Claude Codeでは、許可の設定を守らせるのはAIではなくプログラム側。頼み文に書いた指示は、AIがやろうとすることに影響するだけで、許可の設定は変わらない。
  https://code.claude.com/docs/en/permissions
- 48人の実験で、途中で話しかけられた人は、その対応の時間を除くと仕事が早く終わった（22.77分に対し20.31分と20.60分）。間違いの数に差はなかった。
  https://ics.uci.edu/~gmark/chi08-mark.pdf
- 同じ実験で、話しかけられた人のストレスは20点満点で6.92から9.46と9.13へ、いらいらは4.73から6.63と6.48へ上がった。
  https://ics.uci.edu/~gmark/chi08-mark.pdf
- 予測の実験で、人は、プログラムが間違える所を見ると、人間より当たる所を見ていても、使いたがらなくなった（2015年）。
  https://faculty.wharton.upenn.edu/wp-content/uploads/2016/11/20-Dietvorst-Simmons-Massey-2015.pdf
- 別の実験では、プログラムの予測を直せないと使う人は32%、一部だけ直せると73%、少しの幅だけ直せると76%だった。
  https://marketing.wharton.upenn.edu/wp-content/uploads/2020/07/Dietvorst-Overcoming-Algorithm-Aversion.pdf
- 自動化の研究のまとめ（2010年）では、ほかの作業で忙しいと機械任せの見落としが起き、慣れた人でも初心者でも同じで、ただ練習するだけでは防げない。
  https://pubmed.ncbi.nlm.nih.gov/21077562/
