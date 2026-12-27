# Sources and legal references

## Technical draft 4 · 2026-12-27

Compare [Keye 1.26.36 format notes](https://github.com/BooksBoss17/Keye/blob/623f991a24b7876094ce879e8d7425d5cfda3692/FORMAT.md) and the [reference reader and writer](https://github.com/BooksBoss17/Keye/blob/623f991a24b7876094ce879e8d7425d5cfda3692/htmlppt.py). The validator operates independently. The original publication record and previous manifest remain historical records.


## Technical draft 3 · 2026-12-15

The technical baseline is [Keye 1.22.7](https://github.com/BooksBoss17/Keye/tree/44d6ba496ca86acd4d768334f85a822083803edf). The [comparison with Keye 1.23.0](https://github.com/BooksBoss17/Keye/compare/44d6ba496ca86acd4d768334f85a822083803edf...54d36db336e8bdf74fb35a0ac09c23c5b7416016) leaves the following sources unchanged. The examples were also checked against 1.23.0.

- [FORMAT.md](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/FORMAT.md)
- [deck.py](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/deck.py)
- [portable.py](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/portable.py)
- [store.py](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/store.py)
- [component_resources.py](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/component_resources.py)
- [resource_manifest.json](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/resource_manifest.json)
- [richtext.py](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/richtext.py)
- [equations.py](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/equations.py)
- [pptx_motion.py](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/pptx_motion.py)
- [ui/motion.json](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/ui/motion.json)
- [ui/player.js](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/ui/player.js)
- [ui/component.js](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/ui/component.js)
- [ui/ink.js](https://github.com/BooksBoss17/Keye/blob/44d6ba496ca86acd4d768334f85a822083803edf/ui/ink.js)

The [motion catalogue](catalogues/motion.json) combines the effect and transition IDs with built-in compatibility IDs from the document validator. The [resource catalogue](catalogues/resources.json) records exact locked identities, API names, sizes, dependencies, license identifiers and compressed digests. Each catalogue includes a source URL and the SHA-256 of that source file. The [cube notice](examples/THIRD_PARTY_NOTICES.txt) identifies the only bundled third-party library.

## Earlier reference list

Sources checked while preparing this draft on 2026-11-30.

## Technical reference implementation

- Keye repository: <https://github.com/BooksBoss17/Keye>
- Keye `FORMAT.md`: <https://github.com/BooksBoss17/Keye/blob/main/FORMAT.md>
- Keye `deck.py`: <https://github.com/BooksBoss17/Keye/blob/main/deck.py>
- Keye `portable.py`: <https://github.com/BooksBoss17/Keye/blob/main/portable.py>
- Keye `motion.py`: <https://github.com/BooksBoss17/Keye/blob/main/motion.py>
- Keye player: <https://github.com/BooksBoss17/Keye/blob/main/ui/player.js>
- Keye component sandbox: <https://github.com/BooksBoss17/Keye/blob/main/ui/component.js>
- Keye ink implementation: <https://github.com/BooksBoss17/Keye/blob/main/ui/ink.js>

## Defensive publication and patent law

- WIPO, Frequently Asked Questions: Patents: <https://www.wipo.int/en/web/patents/faq_patents>
  - Explains defensive publication as public disclosure intended to make later patent applications face prior-art objections.
  - Also warns that public disclosure before filing may limit the discloser's own patent options.
- China National Intellectual Property Administration, Patent Law of the People's Republic of China (translation for reference): <https://english.cnipa.gov.cn/col/col3068/>
  - See Articles 2, 6, 8, 22, 24, and 25.
  - The English page identifies itself as a translation for reference.
- USPTO, MPEP 2128 — “Printed Publications” as Prior Art: <https://www.uspto.gov/web/offices/pac/mpep/s2128.html>
  - Discusses public accessibility and electronic publications.

## Open specification patent policy

- Open Web Foundation, OWFa 1.0 Agreements — Granted Claims: <https://www.openwebfoundation.org/the-agreements/the-owf-1-0-agreements-granted-claims>
- Open Web Foundation, OWFa 1.0 Patent-only: <https://www.openwebfoundation.org/the-agreements/the-owf-1-0-agreements-granted-claims/owfa-1-0-patent-only>
  - This is a formal instrument with defined patent non-assert and licence terms. It must be executed by an authorized rights holder; merely linking to it or copying its name does not create a grant.

## Archival and reuse

- Zenodo, Enable a repository: <https://help.zenodo.org/docs/github/enable-repository/>
- GitHub Docs, Referencing and citing content / Zenodo DOI: <https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content>
- Creative Commons Attribution 4.0: <https://creativecommons.org/licenses/by/4.0/>
- Creative Commons CC0 1.0: <https://creativecommons.org/publicdomain/zero/1.0/>

This source list is informational. It is not a substitute for jurisdiction-specific legal advice.
