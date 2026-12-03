# Agent instructions

Rules for every coding agent working in this repository. CLAUDE.md imports this file.

## Translations

UI strings live in `custom_components/pygmc/translations/`. `en.json` is the source.

- **en, pt-BR and pt change together.** Translate every new, changed or removed key in
  `en.json` into `pt-BR.json` and `pt.json` in the same change, without being asked.
  The three files always have the same keys.
- **Every other language needs a pull request.** Don't create or edit any other
  translation file. Translators submit those through a PR.
- **pt-BR and pt are separate translations.**
  - `pt-BR` is Brazilian Portuguese: usuário, porta serial, Excluir.
  - `pt` is European Portuguese with the post-1990 spelling: utilizador, porta série,
    Eliminar, deteta.
  - Never copy one file into the other.
- **Bold UI names match Home Assistant.**
  - A button named in bold must use the label Home Assistant shows in that language,
    for example **Enviar** for Submit and **Reconfigurar** for Reconfigure.
  - The frontend's strings are in
    `.venv/lib/python3.*/site-packages/hass_frontend/static/translations/`, named
    `<lang>-<hash>.json`. Note that `pt-*` also matches the pt-BR files.
- **Keep these unchanged:** `{placeholders}`, Markdown, code spans, paths such as
  `/dev/serial/by-id/`, units, and names such as PyGMC and Home Assistant.
