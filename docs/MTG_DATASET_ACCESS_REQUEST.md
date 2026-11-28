# Draft Access Request Email — MTG-Jamendo Dataset (`raw_30s_audio-10.tar`)

**Status:** `DRAFT — FOR PROJECT OWNER REVIEW (NOT SENT)`  
**Prepared:** 2026-11-28  
**Target Recipients:**
- **Music Technology Group (MTG), Universitat Pompeu Fabra** (dataset maintainers via official repository `https://github.com/MTG/mtg-jamendo-dataset` / UPF MTG contact)
- **Jamendo Licensing Team (if commercial/authorization clarification is required):** `hello@jamendo.com` (per official README notice added in commit `4f88388a8a`)

---

## Suggested Email Subject

`[Academic Research Request] Official Download Access for Single MTG-Jamendo Audio Archive (raw_30s_audio-10.tar) — MusicScope AI`

---

## Email Body (English Draft)

```text
Dear Music Technology Group (MTG-Jamendo Maintainers),

I hope this email finds you well.

I am writing to request guidance and authorized access to a small subset of the MTG-Jamendo Dataset audio files for an educational and non-commercial research project called MusicScope AI.

About the Project:
- Project Name: MusicScope AI (independent educational/academic research project)
- Technology Stack: Python, Librosa, and scikit-learn
- Research Purpose: Extracting open acoustic signal descriptors (tempo, RMS energy, zero-crossing rate, spectral descriptors, MFCCs, and chroma) to investigate unsupervised clustering (K-Means), dimensionality reduction (PCA), and multi-label music genre classification using your official artist-disjoint splits (split-0).

Data Governance & Compliance Commitments:
1. Strict Non-Commercial Use: MusicScope AI is strictly for non-commercial academic/educational study. We will not use the dataset for any commercial product, advertising, affiliate integration, or monetary compensation without prior written authorization from Jamendo S.A.
2. Per-Track License Compliance: We have already parsed and audited the entire official audio_licenses.txt (55,701 entries). We respect all Creative Commons attribution requirements and have proactively excluded all CC BY-ND, CC BY-NC-ND, and non-CC (License Art Libre) tracks from our pilot candidate selection, retaining only CC BY, CC BY-SA, CC BY-NC, and CC BY-NC-SA tracks.
3. No Audio Redistribution: Raw audio files will remain strictly local for feature extraction and will never be committed to Git, published, or redistributed.
4. No Spotify Content: Our pipeline is 100% independent of Spotify; we do not ingest, reference, or train on any Spotify Content or Spotify Audio Features.

Current Technical Blocker:
While we successfully downloaded the official metadata and split files from https://github.com/MTG/mtg-jamendo-dataset (commit cafd8e20c265ed84f1e61f1c875327971f43a62f), our automated checks of the official audio distribution channels returned:
- https://cdn.freesound.org/mtg-jamendo/ (and redirects from https://essentia.upf.edu/documentation/datasets/mtg-jamendo/): HTTP 403
- Official Google Drive IDs in data/download/raw_30s_audio_gids.txt: HTTP 404 Not Found
- Zenodo record 10.5281/zenodo.3826813: contains metadata archive data.zip only (no audio archives)

Our Request:
Instead of downloading the full 508 GB collection, we only need a single archive for our 349-track license-audited pilot study:
- File requested: raw_30s_audio-10.tar (reported size ~4.8 GB, SHA-256: 05859d9181455b81debaadf94712be66c0019903bafb4eb5451d328a951d4a6a)

Could you please advise:
1. Which official download channel or mirror is currently active and supported for academic researchers?
2. Whether you can grant authorized access or provide official download instructions for raw_30s_audio-10.tar?

Thank you very much for creating and maintaining MTG-Jamendo for the research community, and thank you for your time and assistance.

Best regards,

[Your Full Name]
[Your Role / Student / Researcher Title]
[Your Institution / Organization]
[Your Contact Email]
```

---

## Pre-Send Checklist for Project Owner

- [ ] Replace `[Your Full Name]`, `[Your Role / Student / Researcher Title]`, `[Your Institution / Organization]`, and `[Your Contact Email]`.
- [ ] Verify recipient address via official UPF MTG contact channel / GitHub Discussions or Issues (`https://github.com/MTG/mtg-jamendo-dataset`) and `hello@jamendo.com` if Jamendo licensing confirmation is also desired.
- [ ] Attach or reference your institution affiliation if available to help maintainers verify non-commercial academic status.
