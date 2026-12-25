# Vakanüvis

[Türkçe](README.md) · **English**

**A personal record that Claude Code and Codex keep themselves, as the conversation goes.**

Decisions made along the way, preferences mentioned in passing and the current state of ongoing work are written to plain Markdown files under git. The next session reads the same record, whichever project it is opened in. The point is not having to explain the same thing in every session.

*Vakanüvis* means court chronicler: the official who wrote events down as they happened. Here that job belongs to the AI; the user keeps no notes of their own. The rules the AI follows, the tool output and the search are all in Turkish.

Python, standard library only · 206 tests · [MIT](LICENSE)

## A day in the record

The sample record in this repository belongs to a fictional user. On 14 March, while asking about bike lights, the user also mentions getting stuck whenever there are more than three options. Nobody has to say "write that down"; two lines from that day stay in the record (translated here):

```
gunler/2026-03-14.md
- shopping · While looking at bike lights, said that more than three options leads to indecision and asked for three suggestions at most

bekleyen.md
- 2026-03-14 · profile · inference · Wants to see at most three suggestions when weighing options · basis: gunler/2026-03-14.md
```

The first is what was said; a daily log only accepts lines appended at the end. The second is the generalization the AI drew from it, and it is not applied as a decision until the user approves it.

## Trying it

Python 3 and git are enough; there is nothing to install. The commands below set up the sample record in a temporary folder and leave the AI tools' settings alone.

```sh
git clone https://github.com/hburakalemdar/vakanuvis
cd vakanuvis
./kur /tmp/vakanuvis-deneme --ornek
cd /tmp/vakanuvis-deneme
```

What happened to the podcast idea?

```console
$ araclar/ara podcast
ara: 2 satır · 2 dosya
[kayıt] fikirler/podcast.md (1)
  fikirler/podcast.md:1: # Haftalık Kısa Podcast
[kayıt] gunler/2026-03-24.md (1)
  gunler/2026-03-24.md:1: - iş · Haftalık kısa podcast fikrinden düzenli kayıt ve kurgu süresi bulamayacağı için vazgeçti → fikirler/podcast.md
```

Two hits: the idea's card, and the day it was dropped for lack of time to record and edit regularly.

A commit that rewrites a past day is rejected:

```console
$ echo "- spor · bambaşka bir satır" > gunler/2026-03-27.md
$ git commit -am "eski günü değiştir"
eklemeli dosya: gunler/2026-03-27.md içinde silinen/araya eklenen satır var. --no-verify kullanma, kullanıcıya bildir.
  (ilk fark 1. satırda; eklemeli dosyaya yalnız son satırın ardına eklenir. Kullanıcının istediği silme: commit mesajı `Kullanıcı istedi:` ile başlar ve aynı commit o günün gunler/ dosyasına satır ekler.)
```

The message reads: "append-only file: lines were deleted or inserted in gunler/2026-03-27.md. Do not use --no-verify; tell the user." It is addressed to the AI, so a session that gets rejected learns from it what to do next.

## How it works

- **The AI does the writing.** During the conversation the session decides what is worth keeping, following [KURALLAR.md](sablon/KURALLAR.md), and writes it in the same reply. No transcript is dumped and nothing runs in the background. Every write is a commit; `araclar/kaydet` commits and pushes to the remote. Git hooks do not travel with a clone, so on a copy brought to another computer it also installs the missing hooks at the first write.
- **Reading starts small.** A session loads the few lines of `BASLANGIC.md` when it opens; the current state and history of a topic are read once that topic comes up.
- **What was said and what was inferred stay apart.** The user's words, the AI's suggestions and verified results are written separately. The session's own inferences wait for approval in `bekleyen.md`.
- **Search is built for Turkish.** `araclar/ara` treats capital `İ` and `i`, and `â` and `a`, as the same letter; a search for `gerginlik` also returns the line containing its inflected form `gerginliği`.

```
~/Vakanuvis
├── BASLANGIC.md   the entry point every session reads
├── KURALLAR.md    what to write, where and how
├── profil.md      lasting facts about the user
├── program.md     the weekly schedule
├── gunler/        what happened, day by day
├── alanlar/       current state of areas such as sports or a language
├── projeler/      a short card per project
├── fikirler/      ideas discussed and what became of them
├── bekleyen.md    inferences waiting for approval
└── araclar/       kaydet, koruma (the git hook), ara, kart, acik
```

## Compared with second-brain systems

It grows out of the same need as AI-assisted second-brain systems and parts ways with them in four places:

- **The user, not an archive.** Only decisions, preferences and the state of ongoing work are kept. Most of these systems also take on an archive of notes, articles and videos; without that load the record stays short and readable.
- **A hook guards the history.** In append-only files such as daily logs and change logs, a commit that deletes or edits a line is rejected by a git hook; this is not left to the AI's attention. Deletion takes a commit whose message starts with `Kullanıcı istedi:` ("the user asked"). Current-state files are edited in place; there the hook refuses to let a file be deleted or lose more than half its text in a single commit, and for smaller losses it shows the AI each line that went missing.
- **One record across every project.** The entry file is linked from the AI tool's global rules file, so a session reads and writes the same record whichever folder it is opened in. Some of these systems only work inside their own folder. With the optional session hook installed, a session opened in a project folder also gets that project's card automatically.
- **Small.** There is no database, server or search index; the whole thing is about 2,200 lines of Python. Some of these systems run to tens of thousands.

## Setup

From the repository folder:

```sh
./kur ~/Vakanuvis
```

The command creates an empty record and sets up the git repository and the hooks. It prints the lines to add for Claude Code and Codex and does not touch their settings files itself.

The record is also written from other projects, so the AI tool's permissions have to allow it. Claude Code asks for approval at every write unless it has been allowed. By default Codex cannot write outside its working folder or reach the network; without write access to the record folder and network access, the record cannot be written or pushed.

After this repository is updated, the tools of an installed record are refreshed like this; the record itself and `KURALLAR.md` are left alone:

```sh
./kur --guncelle ~/Vakanuvis
```

The record is personal: the remote used for backup must be private, and without a remote the record lives on that computer only. The AI service in use reads these files too, so passwords and keys should never be written to the record.

## Limits

- Recording depends on the AI's attention in the moment, and it sometimes misses things. In a small test with Claude, 11 of 12 facts mentioned in passing were recorded. In a harder test, built from facts that had actually been missed in earlier conversations, 14 of 32 were recorded, and 4 of 20 ordinary messages were written down needlessly. The method and what the numbers do not show are in [OLCUM.md](OLCUM.md) (in Turkish).
- The hook is there to stop accidental deletion. For small losses in current-state files, and for changes to the guarding tools themselves, it only warns.
- A deleted line stays in the git history and on the remote.
- Runs on macOS and Linux. Windows needs WSL, which has not been tested.

## Tests

The full run takes a few minutes:

```sh
for t in acik ara kart kaydet koruma kur; do python3 -m unittest discover araclar/test/$t; done
```
