# MusicScope AI — Báo cáo Kiểm định Metadata Chính thức

- **Trạng thái:** `VERIFIED`
- **Nguồn:** https://github.com/MTG/mtg-jamendo-dataset
- **Git Commit SHA:** `cafd8e20c265ed84f1e61f1c875327971f43a62f`
- **Commit Date:** `2026-03-18T15:02:49Z`
- **Thời điểm tải (UTC):** `2026-11-28T02:57:26.562380+00:00`
- **Số tệp đã tải & kiểm SHA-256:** `31`

## 1. Kiểm tra Schema, Encoding và Khóa chính

| Tệp metadata | Encoding | Số cột (min..max) | Số tracks hợp lệ | Số artist duy nhất | `TRACK_ID` trùng | Dòng lỗi |
|---|---|---:|---:|---:|---:|---:|
| `data/raw_30s_cleantags_50artists.tsv` | `utf-8` | 6..39 | 55,609 | 3,565 | 0 | 0 |
| `data/autotagging_genre.tsv` | `utf-8` | 6..14 | 55,215 | 3,547 | 0 | 0 |
| `data/autotagging_instrument.tsv` | `utf-8` | 6..36 | 25,135 | 2,006 | 0 | 0 |
| `data/autotagging_moodtheme.tsv` | `utf-8` | 6..13 | 18,486 | 1,533 | 0 | 0 |
| `data/autotagging_top50tags.tsv` | `utf-8` | 6..21 | 54,380 | 3,517 | 0 | 0 |
| `data/splits/split-0/autotagging-train.tsv` | `utf-8` | 6..30 | 32,859 | 2,139 | 0 | 0 |
| `data/splits/split-0/autotagging-validation.tsv` | `utf-8` | 6..38 | 11,101 | 713 | 0 | 0 |
| `data/splits/split-0/autotagging-test.tsv` | `utf-8` | 6..31 | 11,565 | 713 | 0 | 0 |
| `data/splits/split-0/autotagging_genre-train.tsv` | `utf-8` | 6..14 | 32,572 | 2,131 | 0 | 0 |
| `data/splits/split-0/autotagging_genre-validation.tsv` | `utf-8` | 6..12 | 11,043 | 705 | 0 | 0 |
| `data/splits/split-0/autotagging_genre-test.tsv` | `utf-8` | 6..13 | 11,479 | 710 | 0 | 0 |

## 2. Thống kê phân bố nhãn (`raw_30s_cleantags_50artists.tsv`)

- **Tổng số tags duy nhất:** 195
- **Genre tags:** 95 tags trên 55,215 tracks (có **43,494** tracks đa nhãn genre; trung bình 2.4598 genre/track).
- **Instrument tags:** 41 tags trên 25,135 tracks.
- **Mood/Theme tags:** 59 tags trên 18,486 tracks.

### Top 15 Genre Tags

| Genre Tag | Số tracks |
|---|---:|
| `electronic` | 16,480 |
| `soundtrack` | 8,094 |
| `pop` | 7,805 |
| `ambient` | 7,570 |
| `rock` | 6,865 |
| `classical` | 5,602 |
| `easylistening` | 4,833 |
| `experimental` | 3,941 |
| `alternative` | 3,761 |
| `chillout` | 3,678 |
| `dance` | 2,827 |
| `hiphop` | 2,657 |
| `indie` | 2,632 |
| `folk` | 2,498 |
| `orchestral` | 2,434 |

### Top 15 Instrument Tags

| Instrument Tag | Số tracks |
|---|---:|
| `piano` | 7,750 |
| `synthesizer` | 7,496 |
| `drums` | 6,120 |
| `bass` | 5,726 |
| `guitar` | 4,804 |
| `electricguitar` | 4,241 |
| `computer` | 2,080 |
| `keyboard` | 2,044 |
| `acousticguitar` | 1,947 |
| `violin` | 1,837 |
| `drummachine` | 1,764 |
| `voice` | 1,604 |
| `electricpiano` | 1,282 |
| `strings` | 1,278 |
| `cello` | 1,114 |

### Top 15 Mood/Theme Tags

| Mood/Theme Tag | Số tracks |
|---|---:|
| `happy` | 1,657 |
| `film` | 1,502 |
| `energetic` | 1,357 |
| `relaxing` | 1,350 |
| `emotional` | 1,271 |
| `melodic` | 1,213 |
| `dark` | 1,202 |
| `epic` | 982 |
| `dream` | 951 |
| `love` | 909 |
| `inspiring` | 877 |
| `sad` | 749 |
| `meditative` | 742 |
| `uplifting` | 693 |
| `advertising` | 673 |

## 3. Danh sách tệp tải xuống & SHA-256

| Tệp | Kích thước (bytes) | SHA-256 |
|---|---:|---|
| `data/raw_30s_cleantags_50artists.tsv` | 7,807,534 | `a30655f45f4a7b4f9dba2d6b51d78733be33687eae3e8b9795e2234d54ef4e56` |
| `data/autotagging_genre.tsv` | 5,710,640 | `2b59cf0ba1c447da88858f7f51bdd8b15f791e65330b1710918324543680a998` |
| `data/autotagging_instrument.tsv` | 2,968,610 | `c045c496870a788a03766b1b572f388e716247e43a72410149dfc0feacbdc43a` |
| `data/autotagging_moodtheme.tsv` | 1,831,540 | `c920e97252586f3e570fa89c4708adcd45a1924dc0e3d3460ac65788257865a8` |
| `data/autotagging_top50tags.tsv` | 6,460,527 | `a0dad7ba7995f112eb765ba0fdcf6c0d52c0cb8d79ab89b57db4f907eb69c70a` |
| `data/raw.meta.tsv` | 7,848,074 | `bb1efa2876536cbe1a8b67db5dda15249ca144f0cff69e481b638803cbdc9aca` |
| `data/tag_map.json` | 2,835 | `d8e81d8b32955df4627d522fe83d48febff089bf090e42b1c5ad2367efffb0f6` |
| `audio_licenses.txt` | 12,686,550 | `c207c476d1714dfc9061f5ae9f2047c0490bfaa5d861dc090acc786508948933` |
| `data/splits/split-0/autotagging-train.tsv` | 4,461,782 | `3b6766ee0a0aea01fa2c2c34769cb3873c0adc04378bba35912edad37077f42b` |
| `data/splits/split-0/autotagging-validation.tsv` | 1,680,437 | `b93639bc4f716148e7a41e35e9a1d73058a0b9e65c1cc723b66e9e72726072a7` |
| `data/splits/split-0/autotagging-test.tsv` | 1,611,903 | `c80e43416e89afc0b2656848e9d4d6f076ca0426003d7e0148ac8cdc6254d366` |
| `data/splits/split-0/autotagging_genre-train.tsv` | 3,352,194 | `c1cddb195ef94a07e67e227bf38e2a79389c1820950702b8c8894a2096f21e54` |
| `data/splits/split-0/autotagging_genre-validation.tsv` | 1,149,174 | `3e203b4c573db6ec63a06c7066cf678dcf673a68ad5694c8fed22637c270dbcf` |
| `data/splits/split-0/autotagging_genre-test.tsv` | 1,178,477 | `cf917388eebfa7d17d363c2fca037e2379ac027e31aa6dbe92e8dbf409ac5098` |
| `data/splits/split-0/autotagging_instrument-train.tsv` | 1,620,241 | `f844a85f0b40bb31a5d5b448ddfc10a68d7b38ecc760673d23df2bd6e7ca0f4c` |
| `data/splits/split-0/autotagging_instrument-validation.tsv` | 739,141 | `a5060020013ac5ba65c6470ee83fc2a9785db1fe554b55065de08aa9b0cca70d` |
| `data/splits/split-0/autotagging_instrument-test.tsv` | 591,244 | `8c1ab86f3212b6484106baf2e78f70dd5520b917607487ac98999adbd5d7ab1a` |
| `data/splits/split-0/autotagging_moodtheme-train.tsv` | 994,295 | `e5e9e798364b34bd241b773e5011809b24429edf471f27cf21dd8181077ba2d4` |
| `data/splits/split-0/autotagging_moodtheme-validation.tsv` | 367,846 | `ecaa279367153476884d84d686479e566234cef1814bd6892a8755ba0a550dbf` |
| `data/splits/split-0/autotagging_moodtheme-test.tsv` | 421,306 | `4341b5586bb3e5a80a882ce9ef33cb8b1bdaa7df856246ecc5de188dfe1cf394` |
| `data/splits/split-0/autotagging_top50tags-train.tsv` | 3,742,433 | `6dee445ddd1901286184c2059d3d5eef7486f083ae80de9011705f852a850dde` |
| `data/splits/split-0/autotagging_top50tags-validation.tsv` | 1,368,240 | `4f5f0f0a7662f523b45727476f67d799d6e98151b2c585a8e94e19d980ad93c1` |
| `data/splits/split-0/autotagging_top50tags-test.tsv` | 1,349,950 | `3ede06a35e6cb27e1dbe8cfc84708a607622e30e5cd0a7199fce6c081124bc35` |
| `data/download/raw_30s_audio_gids.txt` | 9,500 | `5946742a9b08c9f41d6f477b04a2439d968fd7bea9fa988adfb485739558028f` |
| `data/download/raw_30s_audio_sha256_tars.txt` | 8,600 | `e49803608329103a78f82697a86b8c96d0b16f9cd02ddb6f4efb0b5207bd721f` |
| `data/download/raw_30s_audio_sha256_tracks.txt` | 4,425,393 | `afa8a6d86ad2d6982f71a65525aee75f87387bc7937684b98da960c429d87b6a` |
| `data/download/raw_30s_audio-low_sha256_tars.txt` | 9,000 | `9c28e6090fac7fae7274296622e8fc8b6e905672c18707ac02c8be716d4623c3` |
| `data/download/raw_30s_audio-low_sha256_tracks.txt` | 4,648,197 | `7b7dcb44af0013d672377b9f9bce91247bf8b961f6a9c4b9527c055608e491ad` |
| `data/download/autotagging_moodtheme_audio_gids.txt` | 10,900 | `5196c2cc42765d345d1b4efc8287cad14f50065f394fae30de9d5876bc1f86f2` |
| `data/download/autotagging_moodtheme_audio_sha256_tars.txt` | 10,000 | `cab7bd1b599a000a296f4aab03fa0ce37422a18fa2820338ec39c7fb47eca8b0` |
| `data/download/autotagging_moodtheme_audio_sha256_tracks.txt` | 1,472,177 | `c978880b055fd38e66a87c4de8cb0e473c96b262f5963d1c28db2912b78cd738` |
