# Postup na změnu roku (např. 2027 → 2028)

1. Canva: v šablonách „Pozvánka - vN“ přepsat datum a RSVP (jen text, ne fonty).
2. Canva: v mockupu (ID v seznam.md) vyměnit slidy foto/datum/rsvp a displej – postup v skillu listio, Ú2.
3. `export-design` mockupu, jpg, quality 92, width 2000 → 7 URL (celé, včetně response-expires).
4. Etsy editor inzerátu: v JS fetch URL → File → DataTransfer do `input[type=file]` (accept image) → change.
   Fetch z Canvy jde z etsy.com i canva.com (z github.com ne – CSP).
5. Smazat staré fotky 2–7 (`[data-testid=image-delete-button]` v `[aria-roledescription=sortable]`), Publish changes,
   ověřit fetch `/listing/<ID>` → `il_fullxfull`. 30–40 s pauza mezi inzeráty.
6. Záloha na GitHub: stahovat z canva.com (z etsy.com Chrome blokuje víc stažení) jako jeden balík
   (hlavička s délkami + spojené JPG), device_stage_files, rozdělit, commit do `etsy-inzeraty/vN-<ID>/`.
