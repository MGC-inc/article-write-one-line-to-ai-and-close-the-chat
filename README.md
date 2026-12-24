# AIに防災デモを作らせたら、日本が愛知と静岡だけになっていた

がっかりしたのに、直してほしい所はすぐ言えました。「日本全体を出して」なんて、頼む前には思いつきもしなかった注文です。

この記事に合わせて用意したものです。記事:https://ai-sns-site.pages.dev/a/write-one-line-to-ai-and-close-the-chat

## 試す

Claude Code か Codex に、こう頼んでください。

> https://github.com/MGC-inc/article-write-one-line-to-ai-and-close-the-chat を読んで、何ができるか説明してから、例を動かして見せて。

## 入っているもの

| どこ | 何 |
|---|---|
| [`makasete-hanareru/`](makasete-hanareru/) | 目をつぶって任せるための一式 |
| [`data/irritation-chart.csv`](data/irritation-chart.csv) | メールの返事を書く実験での、いらいらの点数（20点満点）。 |
| [`data/small-fix-chart.csv`](data/small-fix-chart.csv) | 予想プログラムを使った人の割合。 |
| [`sources.md`](sources.md) | 記事に出てきた事実の出典 |

ふだん使っているCLIの一式は [one-chat-kit](https://github.com/MGC-inc/one-chat-kit) にあります。MITライセンス。使ってみて分かったことがあれば、Issues に書いてもらえるとうれしいです。
