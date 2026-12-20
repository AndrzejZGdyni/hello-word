# Skille HyperFrames (montaż wideo, np. YouTube Shorts)

Kopia bez zmian sześciu skilli z repozytorium
[heygen-com/hyperframes](https://github.com/heygen-com/hyperframes), licencja Apache 2.0.

- Źródło: `skills/` w commicie `a06b2f699b83fe53d987c3158f31c94f91ee1a5c` (2026-12-20).
- Skille: `hyperframes`, `hyperframes-cli`, `hyperframes-registry`, `media-use`,
  `reverse-any-video`, `style-sampling`.
- Pominięte: `figma`, `slideshow`, `remotion-to-hyperframes`, `community/agent-wrapped`.
- Statystyki użycia (PostHog) są wyłączone zmienną `HYPERFRAMES_NO_TELEMETRY=1`
  w `.claude/settings.json`.
- Wymagania: Node.js ≥ 22.19 i FFmpeg. CLI (`hyperframes` z npm) pobiera się
  przy pierwszym użyciu przez `scripts/plugin-cli.mjs`.
- Darmowe bez konta: render lokalny, lektor Kokoro, transkrypcja, napisy.
  Konto HeyGen (darmowe): muzyka z katalogu, wyszukiwarka grafik, 3 min Voice Turbo/mies.
  Awatary i generowane wideo wymagają kredytów (plan Pro).

## Aktualizacja

```bash
git clone --depth 1 https://github.com/heygen-com/hyperframes.git /tmp/hf
for s in hyperframes hyperframes-cli hyperframes-registry media-use reverse-any-video style-sampling; do
  rm -rf .claude/skills/$s && cp -r /tmp/hf/skills/$s .claude/skills/
done
```

Po aktualizacji wpisz nowy commit źródła powyżej.
