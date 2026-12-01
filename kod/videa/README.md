# Skripty na videa inzerátů (Listio)

Přesunuto ze Stažených (U4-work, U6-work, L-work) 1. 12. 2026. Spouštět v device_bash nebo v kontejneru (cv2, ffmpeg, PIL, font Latin Modern Roman 10).

- `compose.py` – NOVÉ video: pozadí mockupu (ruka, telefon) + video opravené šablony v displeji + štítek. Viz skill „Videa pro inzeráty“.
- `pozadi-cz-1280.mp4` – české pozadí (ruka, CZ nápisy) pro compose.py.
- `fixcz2.py` + `abylib.py` – oprava starého CZ videa („aby jste“ → „abyste“, 2026 → 2027, štítek).
- `fixvid_gen.py` (světlé datum na tmavém), `fixvid_gen_pink2.py` (tmavé datum na světlém), `fixvid_gold3.py` (zlaté datum), `fixcream.py` (tmavé datum výš, y 508) – oprava EN videí.
- `detect.py` – najde snímky s datem; `audit.py` – kontrola, že nic nezůstalo (bere vzorové snímky z `cz-in/4475462423.mp4` – původní video z Etsy).
- `en_kolaz_fix4.py` – oprava data/RSVP v kolážích fotek EN (Ú3).
