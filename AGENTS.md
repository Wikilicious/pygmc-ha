# Agent instructions

Rules for every coding agent working in this repository. CLAUDE.md imports this file.

## Translations

UI strings live in `custom_components/pygmc/translations/`. `en.json` is the source.

- **Every translation changes with en.json.** Translate every new, changed or removed
  key in `en.json` into every other file in that folder, in the same change, without
  being asked. All files always have the same keys. A language added later joins this
  rule as soon as its file is in the folder.
- **Add a language only when asked.** The owner asks for it, or a translator submits it
  through a PR. Add a line for it under Language notes below.
- **Bold UI names match Home Assistant.**
  - A button named in bold must use the label Home Assistant shows in that language,
    for example **Enviar** (pt-BR) or **Mehet** (hu) for Submit.
  - The frontend's strings are in
    `.venv/lib/python3.*/site-packages/hass_frontend/static/translations/`, named
    `<lang>-<hash>.json`. Settings panel labels such as Reconfigure are in its
    `config/` subfolder. A `<lang>-*` glob also matches regional variants: `pt-*`
    matches pt-BR, `en-*` matches en-GB.
- **Use Home Assistant's terms and tone.** Core's own translations, in
  `.venv/lib/python3.*/site-packages/homeassistant/components/*/translations/<lang>.json`,
  show how terms such as "serial port" or "config entry" are usually translated.
- **Keep these unchanged:** `{placeholders}`, Markdown, code spans, paths such as
  `/dev/serial/by-id/`, units, and names such as PyGMC and Home Assistant.

### Language notes

- **pt-BR and pt are separate translations.** Never copy one file into the other.
  - `pt-BR` is Brazilian Portuguese: usuário, porta serial, Excluir.
  - `pt` is European Portuguese with the post-1990 spelling: utilizador, porta série,
    Eliminar, deteta.
- **hu** is Hungarian, in the formal address Home Assistant uses: Válassza, Ellenőrizze.
  Write `a(z) {port}` before a placeholder, and attach suffixes straight to names, as
  in Home Assistantot. Submit is **Mehet**, Reconfigure is **Újrakonfigurálás**.
- **de** is German. The maintainer doesn't know German and trusts the AI translation
  fully: nobody reviews it, so keep it in step with `en.json` like the others. Use the
  informal du, as Home Assistant does: Wähle, Überprüfe. Submit is **OK**, Reconfigure
  is **Neu konfigurieren**.
- **uk** is Ukrainian, an AI translation. The maintainer doesn't know Ukrainian and
  nobody reviews it. Use the formal ви, as Home Assistant does: Виберіть, Перевірте.
  Write `порт {port}` so only the noun is declined, never the placeholder. Submit is
  **Надіслати**, Reconfigure is **Переналаштувати**.
- **fr** is French, an AI translation. The maintainer doesn't know French and nobody
  reviews it. Use the formal vous, as Home Assistant does: Sélectionnez, Vérifiez. Put a
  non-breaking space before `:` and inside « ». Submit is **Valider**, Reconfigure is
  **Reconfigurer**.
- **it** is Italian, an AI translation that nobody has reviewed. Use the informal tu, as
  Home Assistant does: Seleziona, Controlla. Submit is **Invia**, Reconfigure is
  **Riconfigura**.
