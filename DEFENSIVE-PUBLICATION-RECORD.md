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

Completed after the HTMLPPT format repository was made public and its draft release was published.

- Public repository URL: <https://github.com/BooksBoss17/HTMLPPT-Format>
- Repository visibility at publication: Public (GitHub API reported `private: false`, `visibility: public`)
- First public commit SHA: `6573a35bb889dc8b4c35afbc14b1f2d08fe1cca7`
- Commit timestamp (UTC): 2026-11-30T15:36:38Z — Git committer date. The repository was created at 2026-11-30T15:36:53Z and the push completed at 2026-11-30T15:37:05Z per the GitHub API, so public accessibility of this commit is evidenced from the push time, not from the Git object timestamp.
- Draft release tag: `v1.0.0-draft.1`
- Release URL: <https://github.com/BooksBoss17/HTMLPPT-Format/releases/tag/v1.0.0-draft.1>
- Release publication timestamp (UTC): 2026-11-30T15:37:26Z (GitHub API `published_at`)
- DOI / archival identifier: not yet obtained. Zenodo archival requires user account authorization, which was not available in the publishing environment; this field remains open until a DOI is issued.
- SHA-256 of the released source archive: `f8e59b633a2e6a48088812a48a90ab89e46e3d95073c60bd823c7bed7a3f5364` (GitHub-generated tar.gz source archive of the tag, identical across two downloads on 2026-11-30)
- SHA-256 of the specification file: `8c15f5a8fbc9898f5d3850718b35450e3138080349c3791e1234387c911aabe3` (`SPECIFICATION.md` at tag `v1.0.0-draft.1`)

Evidence for this section was obtained from the GitHub REST API at the time of publication. The repository creation timestamp is not used as proof of first public accessibility; the push timestamp and the release `published_at` value are recorded as the accessibility evidence. No public accessibility of the HTMLPPT-Format repository earlier than the recorded push time is claimed.

### 4.1 Second publication event — v1.0.0-draft.2 (administrative maintenance)

This release is a documentation and repository-governance update. The `classpage/1` data model is unchanged; `SPECIFICATION.md` is byte-identical to the first publication.

- Release tag: `v1.0.0-draft.2`
- Release URL: <https://github.com/BooksBoss17/HTMLPPT-Format/releases/tag/v1.0.0-draft.2>
- Content commit SHA: `32f3f616ae93bd456442ec05057ba6cad4d69545`
- Commit timestamp (UTC): 2026-12-01T04:42:00Z — Git committer date; the push completed at 2026-12-01T04:42:44Z per the GitHub API, so public accessibility of this commit is evidenced from the push time, not from the Git object timestamp.
- Release publication timestamp (UTC): 2026-12-01T04:43:20Z (GitHub API `published_at`)
- Release immutable status: `true` (repository-level release immutability was enabled on 2026-12-01; GitHub applies it to releases published after enabling, not retroactively)
- SHA-256 of the released source archive: `779181442000b50ddf6c28d7c8a15e3ce98ead18ad3d2833487201522c4e02ea` (GitHub-generated tar.gz source archive of the tag, identical across three downloads on 2026-12-01)
- SHA-256 of the specification file: `8c15f5a8fbc9898f5d3850718b35450e3138080349c3791e1234387c911aabe3` (unchanged from the first publication)
- DOI / archival identifier: not yet obtained; Zenodo archiving still requires user account authorization.

Repository protections in force as of this release: a ruleset blocks deletion and non-fast-forward updates of `refs/heads/main`; a ruleset blocks updates and deletion of existing `refs/tags/v*` (new version tags may still be created). The v1.0.0-draft.1 release predates the immutability setting and remains mutable per GitHub's non-retroactive behavior; its tag is protected by the version-tag ruleset.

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

## 8. Third publication event · v1.0.0-draft.3

The earlier sections retain the original publication wording. This technical draft covers `classpage/1` and `classpage/2`. It adds the document generation rule, library locks and resource identities, structured text and math, boards, playback, motion and import extensions. See the [tagged specification](https://github.com/BooksBoss17/HTMLPPT-Format/blob/v1.0.0-draft.3/SPECIFICATION.md), [chapters](https://github.com/BooksBoss17/HTMLPPT-Format/tree/v1.0.0-draft.3/specifications) and [file manifest](https://github.com/BooksBoss17/HTMLPPT-Format/blob/v1.0.0-draft.3/CURRENT-MANIFEST-SHA256.md).

- [GitHub pre-release](https://github.com/BooksBoss17/HTMLPPT-Format/releases/tag/v1.0.0-draft.3) published at `2026-12-15T06:44:38Z` according to [GitHub release metadata](https://api.github.com/repos/BooksBoss17/HTMLPPT-Format/releases/482785133). GitHub reported `immutable=true`.
- [Version tag](https://github.com/BooksBoss17/HTMLPPT-Format/tree/v1.0.0-draft.3) points to [`d3926fd5ebf82fed1e2855ac73602c69334dbba7`](https://github.com/BooksBoss17/HTMLPPT-Format/commit/d3926fd5ebf82fed1e2855ac73602c69334dbba7). The [automated checks](https://github.com/BooksBoss17/HTMLPPT-Format/actions/runs/49481631147) passed for that commit.
- The original technical baseline is [Keye 1.22.7](https://github.com/BooksBoss17/Keye/commit/44d6ba496ca86acd4d768334f85a822083803edf). [Conformance notes](https://github.com/BooksBoss17/HTMLPPT-Format/blob/v1.0.0-draft.3/CONFORMANCE.md) record the sample checks with 1.23.0.
- The attached ZIP and checksum file were downloaded without credentials on 2026-12-15. The ZIP and both generated source archives contained the same 59 repository files with identical file bytes. Generated archives can change at the hosting provider. The hashes below record the downloads observed on that date.

| Artifact | SHA-256 |
|---|---|
| `SPECIFICATION.md` at the tag | `9ce943e543aa5d33ca0a6e088a1eea495665409762929c66ae480adbc7b793e4` |
| `CURRENT-MANIFEST-SHA256.md` at the tag | `445341864c8ba8533aac380066efa0cf8f9b2cb8b503cd0bbdc2dd38911d9910` |
| [HTMLPPT-Format-1.0.0-draft.3.zip](https://github.com/BooksBoss17/HTMLPPT-Format/releases/download/v1.0.0-draft.3/HTMLPPT-Format-1.0.0-draft.3.zip) | `3232d0011a90a4530bc49d896208532d67b068fdcdd599d3623aea5fcf6ff3fd` |
| [HTMLPPT-Format-1.0.0-draft.3.sha256](https://github.com/BooksBoss17/HTMLPPT-Format/releases/download/v1.0.0-draft.3/HTMLPPT-Format-1.0.0-draft.3.sha256) | `732ef9c6ed409388441643f35d57f2d273e759d8a1f7d690424caed9451beb67` |
| [GitHub source zip](https://codeload.github.com/BooksBoss17/HTMLPPT-Format/zip/refs/tags/v1.0.0-draft.3) | `da452ba54d614ba3b5b4958339484c91af39af25a9e28c7a0ca303b53d91c4ba` |
| [GitHub source tar.gz](https://codeload.github.com/BooksBoss17/HTMLPPT-Format/tar.gz/refs/tags/v1.0.0-draft.3) | `b861a52e8a479f4e560762775f2734793770f22e45bfffa53946423743920737` |

This entry and its matching main-branch manifest were added after publication. The tag retains the released files.
