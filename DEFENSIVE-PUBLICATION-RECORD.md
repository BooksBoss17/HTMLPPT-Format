# HTMLPPT Defensive Publication Record

**Record status:** Draft record; publication evidence fields must be completed after the public release.  
**Prepared:** 2026-11-30  
**Subject:** HTMLPPT single-file presentation format; current data-model identifier `classpage/1`.

## 1. Purpose

This record identifies technical materials that describe the HTMLPPT format and records their publication history. It is intended to help patent examiners, researchers, and implementers locate relevant technical disclosures.

A defensive publication is intended to make disclosed material available as potential prior art against later patent claims. Whether a particular disclosure qualifies as prior art, and what effect it has on a particular patent claim, depends on the applicable jurisdiction, the date and proof of public accessibility, the content of the disclosure, and the claim under examination.

This record is not a legal opinion and does not guarantee that any later patent application will be refused or invalidated.

## 2. Technical subject matter identified

The implementation-derived disclosure includes:

1. A UTF-8 single-file HTML presentation container.
2. An embedded `application/json` script block identified as `classpage-data`.
3. A deck data model with stable page identifiers, explicit page ordering, object maps, and explicit object ordering.
4. Slide objects containing notes, background, optional reference/backdrop assets, transitions, ordered elements, and animation steps.
5. Element types for text, shapes, images, formulas, tables, charts, audio, video, ink, and interactive components.
6. Embedded assets indexed by SHA-256 digest and represented as base64 data URLs.
7. Animation timing relationships using `click`, `with`, and `after` triggers.
8. Interactive component HTML with parameters and declared actions, executed by the Keye reference player in a sandboxed iframe.
9. Persistent editable ink geometry and eraser masks.
10. A shared document model used by the editor and offline player.

This list is a navigation aid, not a substitute for reading the complete technical disclosure.

## 3. Source materials and implementation evidence

The following public source locations are relevant:

- Format note: <https://github.com/BooksBoss17/Keye/blob/main/FORMAT.md>
- Deck schema and validation: <https://github.com/BooksBoss17/Keye/blob/main/deck.py>
- HTML import/export: <https://github.com/BooksBoss17/Keye/blob/main/portable.py>
- Animation catalogue and runtime assembly: <https://github.com/BooksBoss17/Keye/blob/main/motion.py>
- Player implementation: <https://github.com/BooksBoss17/Keye/blob/main/ui/player.js>
- Interactive component isolation: <https://github.com/BooksBoss17/Keye/blob/main/ui/component.js>
- Ink geometry and erasure: <https://github.com/BooksBoss17/Keye/blob/main/ui/ink.js>
- ZIP delivery package: <https://github.com/BooksBoss17/Keye/blob/main/package_deck.py>

Relevant GitHub history identified during preparation:

| Event | GitHub timestamp (UTC) | Evidence | Caution |
|---|---|---|---|
| Keye repository metadata reports creation | 2026-11-28 15:45:53Z | GitHub repository API | Creation timestamp alone does not prove public accessibility at that time |
| Initial repository commit | 2026-11-28 15:47:59Z | Commit `5c96c61c4697e9708d011f8f42e1fbf751d7b117` | Git object timestamp, not independent proof of public accessibility |
| Commit containing the initial full source and `FORMAT.md` | 2026-11-28 15:49:18Z | Commit `1c17ccf65ef0e90d45b15b3f6471c3be58aed8c4` | Earliest identified full implementation commit; first public-access time is not independently established here |
| Keye 1.4.0 release | 2026-11-30 05:07:20Z | <https://github.com/BooksBoss17/Keye/releases/tag/v1.4.0> | Confirms this later release; does not establish the earlier first-public timestamp |

The timestamps above are recorded in UTC. China Standard Time is UTC+8.

## 4. New specification publication event

Complete this section only after the new HTMLPPT format repository has been made public and its draft release has been published.

- Public repository URL: `PENDING`
- First public commit SHA: `PENDING`
- Commit timestamp (UTC): `PENDING`
- Draft release tag: `PENDING`
- Release URL: `PENDING`
- Release publication timestamp (UTC): `PENDING`
- DOI / archival identifier: `PENDING`
- SHA-256 of the released source archive: `PENDING`
- SHA-256 of the specification file: `PENDING`

Do not replace `PENDING` with estimates or with the repository creation timestamp unless the relevant evidence supports that exact statement.

## 5. Evidence preservation procedure

For each published version, preserve:

1. The immutable Git commit SHA.
2. The release tag and release page.
3. The exact specification file and its SHA-256 digest.
4. The release source archive and its SHA-256 digest.
5. GitHub API metadata showing the release publication timestamp.
6. A third-party archive record, preferably a Zenodo DOI, if enabled.
7. Any dated mirrors or institutional repository records.
8. A copy of the publication metadata in the next maintenance commit.

Do not rewrite or force-push the historical commits or tags used as publication evidence.

## 6. Legal limits

- A public internet document may be relevant prior art where it was sufficiently accessible to the relevant public before the patent filing date. Accessibility and proof are fact-specific.
- A patent examiner or court may assess novelty and inventive step claim by claim.
- A brief overview or an incomplete disclosure may not disclose enough technical detail to defeat a later claim.
- Publication may also reduce the project's own ability to obtain patent protection for the disclosed subject matter.
- A public Git commit timestamp is not necessarily proof that the repository was publicly accessible on that date.
- A defensive publication does not bind third-party patent owners and is not a freedom-to-operate opinion.

## 7. Primary references

- WIPO, Frequently Asked Questions: Patents — confidentiality and defensive publication: <https://www.wipo.int/en/web/patents/faq_patents>
- CNIPA, Patent Law of the People's Republic of China, Articles 22 and 24: <https://english.cnipa.gov.cn/col/col3068/>
- USPTO, MPEP 2128 — public accessibility and electronic publications as prior art: <https://www.uspto.gov/web/offices/pac/mpep/s2128.html>
- Open Web Foundation, OWFa 1.0 Patent-only: <https://www.openwebfoundation.org/the-agreements/the-owf-1-0-agreements-granted-claims/owfa-1-0-patent-only>
- Zenodo, enabling a GitHub repository for archival: <https://help.zenodo.org/docs/github/enable-repository/>
