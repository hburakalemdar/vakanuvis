# Vakanüvis

[Türkçe](README.md) | **English**

**A persistent personal record for Claude Code and Codex.**

Vakanüvis writes the decisions, preferences and project status that come up in a conversation to plain Markdown files. The next session reads them and picks up where the last one left off.

The name means "court chronicler": the official who recorded events day by day. Here the record is kept by the AI, not by the user.

> The rules, tool messages and code comments are in Turkish, and search is built for Turkish.

## Example

A sentence in passing:

> Which of these bike lights is good? By the way, I get stuck when there are more than three options.

The line added to that day's file (translated):

```
gunler/2026-03-14.md
- shopping · Got stuck when shown more than three bike lights; asked for three suggestions at most
```

The preference is now part of the record that later sessions can read.

## Features

- **Plain files.** Everything is Markdown and git. No database, no server, no extra packages.
- **Protected history.** A git hook rejects any commit that deletes or changes a past day. Deletion only happens at the user's explicit request.
- **Inferences wait for approval.** Anything the AI worked out on its own goes to a separate file and does not count as a decision until approved.
- **Turkish-aware search.** Handles `İ/ı` correctly and falls back to inflected forms (`kayıt`, `kaydı`) when a word does not appear as typed.
- **Project cards.** Opening a session in a project folder brings up that project's latest status automatically.

## Compared with second brain systems

| | Common second brain systems | Vakanüvis |
|---|---|---|
| **Focus** | An archive of notes, articles, videos and tasks | The user's decisions, preferences and work status |
| **History** | Mostly depends on the AI being careful | Protected by a git hook |
| **Scope** | Some only work inside their own folder | The same record in every project |
| **Size** | Some have tens of thousands of lines of code, a search index and background jobs | About 2,000 lines of Python, no background jobs |

## Setup

Requires Python 3 and git. Tested on macOS; not tested on Linux; Windows is not supported.

To try it with the record of a fictional person:

```sh
git clone https://github.com/hburakalemdar/vakanuvis
cd vakanuvis
./kur ~/vakanuvis-deneme --ornek
cd ~/vakanuvis-deneme
araclar/ara sürüş
```

To see the hook stop an attempt to overwrite history:

```sh
echo "- iş · tek satır" > gunler/2026-03-27.md
araclar/kaydet gunler/2026-03-27.md -m "deneme"
```

The commit is rejected with a message saying that lines were deleted from an append-only file.

To start an empty record, from the repository folder:

```sh
./kur ~/Vakanuvis
```

The command prints the lines to add to the Claude Code and Codex settings; it does not edit those files itself. For a backup, connect a **private** remote repository; otherwise the record stays on the computer only. The record is read by the AI service in use, so passwords and keys should not be written to it.

## Layout

| File | Contents |
|---|---|
| `gunler/` | Events, day by day |
| `alanlar/` | Current status of areas such as sports, languages and health |
| `projeler/`, `fikirler/` | A short card for each project and idea |
| `profil.md`, `program.md` | User profile and weekly schedule |
| `bekleyen.md` | Inferences waiting for approval |

| Tool | Purpose |
|---|---|
| `kaydet` | Commits and pushes changes; keeps the lines of both sessions when two write at once |
| `koruma` | The git hook that protects history |
| `ara` | Searches the whole record |
| `kart` | Supplies the project card at the start of a session |
| `acik` | Lists past-due plans on request |

The full rules the AI follows are in [KURALLAR.md](sablon/KURALLAR.md) (Turkish).

## Measurements and tests

11 of 12 facts mentioned in passing were recorded. In a harder test, built from facts that had been missed in earlier conversations, the figure was 14 of 32. The method and its limits are in [OLCUM.md](OLCUM.md) (Turkish).

The tools have 190 tests:

```sh
for t in acik ara kart kaydet koruma; do python3 -m unittest discover araclar/test/$t; done
```

## License

[MIT](LICENSE)
