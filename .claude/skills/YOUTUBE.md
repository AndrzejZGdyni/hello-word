# Skille YouTube (planowanie, scenariusz, tytuł, miniatura, SEO, Shorts)

Kopia bez zmian jedenastu skilli z repozytorium
[Jakeschincariol/youtube-agent-skill](https://github.com/Jakeschincariol/youtube-agent-skill), licencja MIT.

- Źródło: `skills/yt-*` w commicie `a2feb2104981a375ffd4f87ee04f4f5344ac43c6` (2026-09-16).
- Skille: `yt-plan`, `yt-script`, `yt-package`, `yt-seo`, `yt-chapters`, `yt-shorts`,
  `yt-edit`, `yt-retention`, `yt-viral`, `yt-audit`, `yt-comment`.
- Bez kont, kluczy API i połączeń sieciowych; skrypty pomocnicze to Python ze standardową biblioteką.
- Profil głosu kanału: skille szukają `~/.claude/youtube/voice.md`. W tym repozytorium
  szablon leży w `.claude/youtube/voice.md` (patrz `CLAUDE.md`).
- Nic nie jest publikowane automatycznie: skille piszą, publikuje człowiek.

## Aktualizacja

```bash
git clone --depth 1 https://github.com/Jakeschincariol/youtube-agent-skill.git /tmp/yt
for d in /tmp/yt/skills/yt-*; do n=$(basename "$d"); rm -rf ".claude/skills/$n" && cp -r "$d" .claude/skills/; done
```

Po aktualizacji wpisz nowy commit źródła powyżej.
