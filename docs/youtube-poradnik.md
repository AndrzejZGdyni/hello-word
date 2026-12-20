# Poradnik: film na YouTube z Claude Code (Shorts i dłuższe)

Krok po kroku od pomysłu do gotowego pliku. Claude pisze, montuje i renderuje,
ale **niczego nie publikuje** – film wrzucasz sam w YouTube Studio.

## 0. Raz na początku: profil kanału

1. Otwórz sesję Claude Code na repozytorium `hello-word`.
2. Napisz: *„Wypełnij `.claude/youtube/voice.md` dla mojego kanału. Kanał po angielsku,
   gameplay z Robloxa. Oto linki do trzech moich najlepszych filmów: …”*
3. Przeczytaj wynik i popraw to, co się nie zgadza. Każdy skill `yt-*` korzysta z tego pliku,
   więc im lepiej opisany kanał, tym lepsze scenariusze i tytuły.

## 1. Pomysł

- Plan na tydzień: *„Zaplanuj mi 3 Shorts i 1 dłuższy film na ten tydzień”* (`yt-plan`).
- Co działa w niszy: *„Znajdź, co teraz działa w filmach o Roblox Lua”* (`yt-viral`).

## 2. Scenariusz

- *„Napisz scenariusz Shorta o …”* (`yt-script`). Claude da kilka haczyków (pierwsze zdanie),
  oceni je i napisze cały tekst z zaznaczonymi momentami, w których widz mógłby odpaść.
- Dla Shorta wystarczy 30–55 sekund. Pierwsza sekunda decyduje, czy widz zostanie.

## 3. Nagranie

- Nagraj gameplay jak zwykle (np. OBS). Dla Shortów najlepiej od razu w pionie 1080×1920,
  ale poziome nagranie też da się przerobić.
- Mów według scenariusza albo nagraj lektora osobno.

## 4. Montaż i render

1. Wrzuć nagranie do sesji (przeciągnij plik do okna czatu).
2. Napisz: *„Zrób z tego Shorta 1080×1920: napisy, haczyk na pierwszej klatce, muzyka w tle”*
   (`hyperframes`). Do przeróbki gotowego filmu: *„Odtwórz styl tego filmu”* (`reverse-any-video`).
3. Claude pokaże podgląd. Poproś o poprawki („większy tytuł”, „szybsze cięcie”), a potem
   o render. Gotowy plik MP4 dostaniesz jako załącznik.
4. Dłuższe nagranie z przerwami: najpierw *„Wytnij ciszę i powtórki”* (`yt-edit`),
   potem montaż.

## 5. Tytuł, miniatura, opis

- *„Daj 5 tytułów z tekstem na miniaturę”* (`yt-package`) – tytuł i miniatura nie powinny
  mówić tego samego.
- *„Napisz opis i tagi”* (`yt-seo`).
- Dłuższy film: *„Dodaj rozdziały”* (`yt-chapters`).
- Gotowy zestaw dla kanału DefaulTY (scenariusz, tytuł, opis, hashtagi, komentarz
  przypięty, checklista) daje też skill `shorty-defaulty`.

## 6. Po publikacji

- Shorts z dłuższego filmu: *„Znajdź Shorts w tym filmie”* + transkrypcja (`yt-shorts`).
- Gdzie widzowie odpadają: wyeksportuj z YouTube Studio wykres utrzymania widzów (CSV)
  i napisz *„Przeanalizuj retencję”* (`yt-retention`).
- Odpowiedzi na komentarze: *„Pomóż odpowiedzieć na te komentarze”* (`yt-comment`).
- Przegląd kanału co miesiąc: *„Zrób audyt mojego kanału”* (`yt-audit`).

## Koszty

- Bez opłat: wszystkie skille `yt-*`, montaż i render na komputerze lub w sesji,
  lektor Kokoro (angielski), napisy z transkrypcji.
- Darmowe konto HeyGen: biblioteka muzyki, wyszukiwarka grafik, 3 min lektora miesięcznie.
- Płatne (tylko jeśli poprosisz): awatary, wideo generowane przez AI, lepsze głosy HeyGen.

## Zasady

- Nagrania i pliki MP4 nie trafiają do repozytorium (jest publiczne).
- Nie podawaj w czacie haseł ani danych logowania do YouTube.
- Muzyka i grafiki tylko z legalnych źródeł (katalog HeyGen, Openverse z podaniem autora).
