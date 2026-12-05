# MusicScope AI — Research & FAQ (Câu hỏi, Phương pháp & Nguồn Dữ liệu Nghiên cứu)

Tài liệu học thuật này tổng hợp toàn bộ nội dung tích hợp tại trang **`pages/11_Research_FAQ.py`** (**Research & FAQ — Câu hỏi và phương pháp nghiên cứu**), bảo đảm tính minh bạch về phương pháp luận, công thức toán học, nguồn dữ liệu **MTG-Jamendo**, quyền sử dụng Creative Commons và giới hạn truy cập âm thanh hiện hành.

---

## Phần A — Câu hỏi Nghiên cứu Định tính (Qualitative Analysis)

### [QUAL-01] 1. Phân tích định tính trong nghiên cứu âm nhạc là gì?
Phân tích định tính trong nghiên cứu âm nhạc là cách tiếp cận diễn giải ý nghĩa nghệ thuật, cảm nhận thính giác, phong cách phối khí và bối cảnh văn hóa của tác phẩm mà không quy giản ngay thành các phép đo số học thuần túy. Phương pháp này tập trung vào các câu hỏi "như thế nào" và "tại sao" bản nhạc gợi lên một không khí, cấu trúc kể chuyện hay truyền thống thể loại cụ thể. Trong MusicScope AI, lớp thông tin định tính thể hiện rõ qua hệ thống nhãn mô tả của MTG-Jamendo gồm `95` nhãn thể loại, `41` nhãn nhạc cụ và `59` nhãn cảm xúc hoặc chủ đề gắn trên `55.609` bản nhạc.

- **Ví dụ minh họa:** Khi người nghe hoặc nghệ sĩ trên Jamendo gắn các nhãn như `ambient`, `relaxing` và `piano` cho một bản nhạc, họ đang mô tả sắc thái không gian và trải nghiệm cảm xúc lắng đọng. Đây là nhận định định tính giúp định hướng cách hiểu ngữ cảnh trước khi đo bất kỳ chỉ số tần số nào.
- **Phân biệt nhận xét & bằng chứng:** Nhận xét định tính mô tả ý nghĩa và bối cảnh nghe nhạc theo cảm nhận con người, còn kết luận định lượng chỉ được xác lập khi có phép đếm minh bạch trên siêu dữ liệu hoặc phép đo tín hiệu tái lập.
- **Nguồn tham chiếu:** [MTG-Jamendo Dataset](https://github.com/MTG/mtg-jamendo-dataset) · [MTG-Jamendo Official Project Page](https://mtg.github.io/mtg-jamendo-dataset/)

### [QUAL-02] 2. Những yếu tố nào tạo nên đặc trưng của một thể loại âm nhạc?
Một thể loại âm nhạc thường hình thành từ sự kết hợp giữa cấu trúc nhịp điệu, tổ hợp nhạc cụ chủ đạo, màu sắc hòa âm, kỹ thuật sản xuất âm thanh và bối cảnh văn hóa hoặc mục đích thưởng thức. Không có một tiêu chí đơn lẻ nào đủ để đóng khung tuyệt đối một thể loại, bởi ranh giới thể loại mang tính quy ước xã hội và biến đổi theo lịch sử âm nhạc. Vì vậy, trong thực tế lưu trữ dữ liệu đa nhãn như MTG-Jamendo, một tác phẩm thường đồng thời mang nhiều nhãn phản ánh sự giao thoa giữa các phong cách.

- **Ví dụ minh họa:** Bản nhạc mang nhãn `electronic` thường nổi bật với `synthesizer` và `drummachine`, trong khi `rock` thường gắn với `electricguitar`, `bass` và `drums`. Trên tập `autotagging_genre.tsv` của MTG-Jamendo, có tới `43.494` trên `55.215` bản nhạc (~`78,77%`) mang từ `2` nhãn thể loại trở lên.
- **Phân biệt nhận xét & bằng chứng:** Việc liệt kê yếu tố phong cách mang tính mô tả định tính, còn tỷ lệ `78,77%` bản nhạc đa nhãn (trung bình `2,4598` nhãn thể loại/bản nhạc) là bằng chứng định lượng đã kiểm toán trên siêu dữ liệu.
- **Nguồn tham chiếu:** [MTG-Jamendo Dataset](https://github.com/MTG/mtg-jamendo-dataset) · [UPF — Music Technology Group](https://www.upf.edu/web/mtg)

### [QUAL-03] 3. Vì sao hai bài hát cùng thể loại có thể có đặc điểm âm thanh khác nhau?
Nhãn thể loại là một phạm trù rộng bao trùm nhiều tiểu thể loại, thời kỳ thu âm, phong cách hòa âm phối khí và lựa chọn sản xuất khác nhau của từng nghệ sĩ. Hai tác phẩm cùng chia sẻ một nhãn chung vẫn có thể khác biệt rõ rệt về tốc độ phách, mật độ nhạc cụ, dải tần ưu tiên và độ tương phản động. Do đó, không thể suy diễn máy móc rằng mọi bài hát cùng nhãn đều phải sở hữu cùng một khuôn mẫu sóng âm.

- **Ví dụ minh họa:** Cả hai bản nhạc đều thuộc nhãn `electronic` hoặc `soundtrack`, nhưng một bản là nhạc nền điện tử êm dịu dùng tiếng synth đệm chậm rãi, còn bản kia là nhạc dance tiết tấu nhanh với trống điện tử dồn dập. Sự đa dạng nội tại này cũng là lý do MusicScope AI yêu cầu tách biệt nghệ sĩ hoàn toàn trong `split-0`.
- **Phân biệt nhận xét & bằng chứng:** Cảm nhận về phong cách biểu đạt khác nhau thuộc về quan sát định tính, còn mức độ phân tán giá trị âm học chỉ có thể kết luận định lượng khi đo trực tiếp trên tệp âm thanh đã xác minh.
- **Nguồn tham chiếu:** [MTG-Jamendo Dataset](https://github.com/MTG/mtg-jamendo-dataset) · [K-Means Documentation](https://scikit-learn.org/stable/modules/clustering.html#k-means)

### [QUAL-04] 4. Phân tích âm sắc (Timbre) giúp nhận biết điều gì?
Âm sắc là đặc tính chất liệu của âm thanh giúp người nghe phân biệt hai nguồn phát khác nhau ngay cả khi chúng vang lên cùng cao độ và cùng độ to. Về mặt định tính, âm sắc hỗ trợ nhận diện nhạc cụ trình diễn, kết cấu hòa quyện giữa các lớp âm thanh và bầu không khí thu âm như mộc mạc, ấm áp hay sắc lạnh. Về mặt vật lý và tín hiệu, sự khác biệt âm sắc bắt nguồn từ cấu trúc hài âm, đường bao tấn công — ngân — tắt của âm và sự phân bố năng lượng theo tần số.

- **Ví dụ minh họa:** Một nốt La chuẩn (`440 Hz`) do đàn piano cơ gõ phím tạo cảm giác âm sắc khác hẳn tiếng synthesizer điện tử hay đàn violin kéo vĩ. Trong ngôn ngữ định tính người nghe mô tả là "ấm" hoặc "sáng", còn ở góc độ định lượng trên Trang 03 và Trang 10 các đặc trưng như Trọng tâm phổ và MFCC lượng hóa phân bố năng lượng ấy.
- **Phân biệt nhận xét & bằng chứng:** Mô tả cảm giác như "mượt", "đục" hay "giàu chất mộc" mang tính chủ quan theo người nghe, trong khi kết luận định lượng chỉ dựa trên phổ tần và hệ số cepstral đo được từ dạng sóng.
- **Nguồn tham chiếu:** [Librosa Documentation](https://librosa.org/doc/latest/) · [UPF — Music Technology Group](https://www.upf.edu/web/mtg)

### [QUAL-05] 5. Vì sao cần kết hợp phân tích định tính với định lượng?
Phân tích định lượng cung cấp thước đo khách quan, có thể kiểm chứng thống kê và mở rộng trên hàng chục nghìn bản nhạc, nhưng con số thuần túy có thể bỏ sót ngữ nghĩa nghệ thuật hoặc bối cảnh văn hóa. Ngược lại, phân tích định tính mang lại góc nhìn sâu sắc về ý đồ âm nhạc và giúp đặt giả thuyết đúng đắn, nhưng nếu đứng một mình dễ chịu thiên kiến cá nhân và khó tổng quát hóa. Kết hợp hai hướng nghiên cứu tạo ra quy trình kiểm chứng chéo giúp kết quả vừa có nền tảng toán học vững chắc vừa có diễn giải âm nhạc hợp lý.

- **Ví dụ minh họa:** Trong Trang 06 (Phân cụm K-Means), thuật toán phân nhóm thuần túy dựa trên đặc trưng số học không dùng nhãn thể loại, sau đó mới đối chiếu hậu nghiệm với nhãn thể loại định tính để hiểu ý nghĩa âm nhạc của từng tâm cụm. Hiện tại ở MusicScope AI, phân tích định tính cấu trúc siêu dữ liệu (`55.609` bản nhạc) đã hoàn thành, còn bước đối chiếu trên âm thanh MTG-Jamendo thật vẫn đang tạm dừng cho tới khi tải được archive hợp lệ.
- **Phân biệt nhận xét & bằng chứng:** Diễn giải ý nghĩa nhãn cụm cần thận trọng tránh gán ghép tuyệt đối, còn độ tách cụm hay mối liên kết số học phải dựa trên chỉ số kiểm định minh bạch và ghi rõ khi dùng dữ liệu tổng hợp.
- **Nguồn tham chiếu:** [MTG-Jamendo Dataset](https://github.com/MTG/mtg-jamendo-dataset) · [K-Means Documentation](https://scikit-learn.org/stable/modules/clustering.html#k-means) · [SciPy Stats](https://docs.scipy.org/doc/scipy/reference/stats.html)

### [QUAL-06] 6. Phân tích dữ liệu âm nhạc có thể hỗ trợ những ứng dụng thực tế nào?
Khoa học Dữ liệu Âm nhạc (*Music Information Retrieval*) hỗ trợ nhiều bài toán ứng dụng như tìm kiếm bài hát theo âm sắc tương đồng, tổ chức kho lưu trữ âm thanh số quy mô lớn và gợi ý danh sách phát phù hợp tâm trạng học tập hay thư giãn. Ngoài ra, công nghệ phân tích tín hiệu còn hỗ trợ gắn nhãn bán tự động cho thư viện truyền thông độc lập và giúp học sinh quan sát trực quan mối liên hệ giữa lý thuyết âm nhạc với dạng sóng thực tế. Đối với bộ dữ liệu MTG-Jamendo, mọi ứng dụng triển khai từ dữ liệu này cần tuân thủ phạm vi nghiên cứu học thuật phi thương mại trừ khi được chủ sở hữu bản quyền chấp thuận bằng văn bản.

- **Ví dụ minh họa:** Ở Trang 10 của MusicScope AI, người dùng có thể tải lên một đoạn nhạc cá nhân (`WAV`, `MP3`, `FLAC` hoặc `OGG`) để quan sát ngay dạng sóng, phổ Mel và MFCC phục vụ minh họa học tập âm học mà tệp sẽ được xóa ngay sau khi xử lý.
- **Phân biệt nhận xét & bằng chứng:** Tiềm năng ứng dụng là định hướng thiết kế hệ thống mang tính thực tiễn, khác với bằng chứng hiệu năng dự báo thật vốn chưa thể kết luận khi mô hình chưa huấn luyện trên audio MTG-Jamendo.
- **Nguồn tham chiếu:** [UPF — Music Technology Group](https://www.upf.edu/web/mtg) · [Librosa Documentation](https://librosa.org/doc/latest/) · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)

### [QUAL-07] 7. Hệ thống gắn nhãn cộng đồng (Folksonomy) trên MTG-Jamendo có hạn chế định tính nào?
Các nhãn trên Jamendo ban đầu do nghệ sĩ hoặc người tải lên tự khai báo rồi được nhóm MTG làm sạch theo ngưỡng đồng thuận và quy chuẩn `195` nhãn phổ biến. Tuy đã chuẩn hóa thành bộ `cleantags`, việc gắn nhãn bởi con người vẫn tồn tại độ mơ hồ ngữ nghĩa giữa các thể loại gần nhau hoặc mức độ chi tiết không đồng đều giữa các nghệ sĩ. Hiểu rõ giới hạn chủ quan của nhãn gốc giúp nhà nghiên cứu không tuyệt đối hóa nhãn mục tiêu thành chân lý duy nhất và chú trọng các thước đo đánh giá đa nhãn phù hợp.

- **Ví dụ minh họa:** Một nghệ sĩ có thể gắn nhãn `ambient` kèm `chillout` cho bản nhạc nhẹ, trong khi nghệ sĩ khác với phong cách tương tự lại chọn `electronic` và `soundtrack`. Đội ngũ MTG cũng đã lọc sạch các thẻ quá hiếm hoặc trùng nghĩa trước khi phát hành bảng `raw_30s_cleantags_50artists.tsv`.
- **Phân biệt nhận xét & bằng chứng:** Tính chủ quan của người gắn nhãn là đặc trưng định tính tự nhiên của dữ liệu nghệ thuật, còn số lượng `195` nhãn hợp lệ trên `55.609` bản nhạc là thông số định lượng đã xác minh.
- **Nguồn tham chiếu:** [MTG-Jamendo Dataset](https://github.com/MTG/mtg-jamendo-dataset) · [MTG-Jamendo Official Project Page](https://mtg.github.io/mtg-jamendo-dataset/)

---

## Phần B — Câu hỏi Nghiên cứu Định lượng (Quantitative Analysis)

1. **[QUANT-01] Phân tích định lượng trong âm nhạc là gì?** Chuyển hóa sóng âm rời rạc $x[n]$ ($f_s = 22.050\text{ Hz}$, $T \le 30{,}0\text{ s}$) qua $M$ khung STFT (`n_fft = 2048`, `hop_length = 512`) thành giá trị trung bình $\mu_f$ và độ lệch chuẩn $\sigma_f$. Liên kết: `src/feature_extraction/extractor.py` · Trang 03 & Trang 04. Tham khảo: [Librosa](https://librosa.org/doc/latest/), [SciPy Stats](https://docs.scipy.org/doc/scipy/reference/stats.html).
2. **[QUANT-02] Tempo (BPM) biểu thị điều gì?** Đo tốc độ nhịp qua $\text{BPM} = 60 / \Delta t_{\text{beat}}$ từ đường bao khởi phát dòng phổ $O(m) = \sum_{k} \max(0, |X(m,k)| - |X(m-1,k)|)$. Liên kết: `src/feature_extraction/extractor.py` (`tempo_bpm`, `onset_strength_mean/std`) · Trang 03 & Trang 10. Tham khảo: [Librosa](https://librosa.org/doc/latest/).
3. **[QUANT-03] RMS Energy được dùng để phân tích đặc điểm nào?** Đo $\text{RMS}_m = \sqrt{\frac{1}{L}\sum_{n=0}^{L-1} x_m[n]^2}$ (`L = 2048`) phản ánh năng lượng và độ động. Liên kết: `rms_mean`, `rms_std` · Trang 03 & Trang 10. Tham khảo: [Librosa](https://librosa.org/doc/latest/).
4. **[QUANT-04] Spectral Centroid phản ánh đặc điểm âm thanh gì?** Trọng tâm tần số $C_m = \frac{\sum f_k |X(m,k)|}{\sum |X(m,k)| + \varepsilon}$ đại diện cho độ sáng âm sắc. Liên kết: `spectral_centroid_mean/std` · Trang 03, 04 & 10. Tham khảo: [Librosa](https://librosa.org/doc/latest/).
5. **[QUANT-05] MFCC có vai trò gì trong trích xuất đặc trưng âm thanh?** Quy đổi thang Mel $\text{Mel}(f) = 2595\log_{10}(1 + f/700)$ và biến đổi DCT thu 13 hệ số $c_i$ nén đường bao phổ âm sắc (`26/65` đặc trưng). Liên kết: `mfcc_01..13` · Trang 03 & Trang 10. Tham khảo: [Librosa](https://librosa.org/doc/latest/).
6. **[QUANT-06] Correlation Analysis giúp phát hiện điều gì?** Đo liên kết tuyến tính (Pearson $r$), đơn điệu (Spearman $\rho$), khoảng tin cậy 95% Fisher-$z$ và hiệu chỉnh kiểm định bội Benjamini–Hochberg FDR $q_{(k)}$ (`correlation != causation`). Liên kết: `src/statistical_analysis/correlation.py` · Trang 05. Tham khảo: [SciPy Stats](https://docs.scipy.org/doc/scipy/reference/stats.html), [Statsmodels](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html).
7. **[QUANT-07] K-Means Clustering hoạt động như thế nào trong phân nhóm dữ liệu âm nhạc?** Tối thiểu hóa quán tính nội cụm $J = \sum_{k=1}^{K}\sum_{\mathbf{x}_i \in C_k}\|\mathbf{x}_i - \boldsymbol{\mu}_k\|_2^2$ và đánh giá bằng chỉ số Silhouette $s(i)$; đối chiếu nhãn thể loại hoàn toàn hậu nghiệm. Khác với Phân loại (Classification — học có giám sát dùng nhãn để học ranh giới), K-Means là học không giám sát không dùng nhãn khi tìm cụm. Liên kết: `src/clustering/kmeans_pipeline.py` · Trang 06. Tham khảo: [K-Means Docs](https://scikit-learn.org/stable/modules/clustering.html#k-means).
8. **[QUANT-08] PCA giúp giảm chiều dữ liệu và trực quan hóa như thế nào?** Phân rã ma trận hiệp phương sai $\Sigma = \frac{1}{n-1}Z^\top Z$ thành trị riêng $\lambda_j$ và thành phần chính $\mathbf{v}_j$ với tỷ lệ phương sai giữ lại $\text{EVR}_j$; chỉ khớp trên `train`. Đặc biệt, PCA **không phải thuật toán phân loại (classification)** mà là phép giảm chiều không giám sát nén dữ liệu và giảm đa cộng tuyến. Liên kết: `src/dimensionality_reduction/pca_pipeline.py` · Trang 07. Tham khảo: [PCA Docs](https://scikit-learn.org/stable/modules/decomposition.html).
9. **[QUANT-09] Accuracy, Precision, Recall và F1-score có ý nghĩa gì khi đánh giá mô hình phân loại?** Đánh giá đa nhãn qua `Precision`, `Recall`, `Micro/Macro/Weighted F1`, `Subset Accuracy`, `Hamming Loss` và `PR-AUC`; khẳng định `models/trained/` hiện trống và chưa có kết quả thật trên MTG-Jamendo. Liên kết: `src/evaluation/metrics.py` · Trang 08 & Trang 09. Tham khảo: [Scikit-learn Evaluation](https://scikit-learn.org/stable/modules/model_evaluation.html).
10. **[QUANT-10] Vì sao cần chia dữ liệu thành tập Train, Validation và Test?** Tách rời $\mathcal{D} = \mathcal{D}_{\text{train}} \sqcup \mathcal{D}_{\text{val}} \sqcup \mathcal{D}_{\text{test}}$ kèm bất biến tách biệt nghệ sĩ $A(\cdot) \cap A(\cdot) = \varnothing$ trên `split-0` (`0/0/0` giao nhau) để ngăn học vẹt phong cách phòng thu của nghệ sĩ. Liên kết: `src/validation/splits.py`, `data/splits/split_audit.json` · Trang 01, 02 & 08.

*(Chi tiết công thức LaTeX đầy đủ và giải thích từng biến số hiển thị trực tiếp trong giao diện `pages/11_Research_FAQ.py` và cấu trúc chuẩn tại `src/services/research_faq_content.py`.)*

---

## Phần C — Nguồn Dữ liệu Nghiên cứu, Giấy phép & Giới hạn Truy cập

- **Dataset chính:** MTG-Jamendo — phát triển bởi **Music Technology Group (MTG)**, **Universitat Pompeu Fabra**, Barcelona, Tây Ban Nha (`https://github.com/MTG/mtg-jamendo-dataset`, commit `cafd8e20c265ed84f1e61f1c875327971f43a62f`).
- **Thông số metadata đã xác minh:** `55.609` tracks (`raw_30s_cleantags_50artists.tsv`), `3.565` nghệ sĩ, `195` tags (`95` thể loại, `41` nhạc cụ, `59` cảm xúc/chủ đề); `55.701` audio license records (`audio_licenses.txt`).
- **Chính xác hóa `36.728` vs `36.664` (`64` track IDs):** `36.728` là số bản ghi giấy phép đủ điều kiện trong `55.701` audio-license records; `36.664` là số track đủ điều kiện đồng thời xuất hiện trong `clean-tags` metadata (`55.609` tracks). Chênh lệch `64` track IDs xuất phát từ `92` track nằm trong `audio_licenses.txt` nhưng không nằm trong `raw_30s_cleantags_50artists.tsv` (trong đó `64` mang giấy phép hợp lệ: `41` CC BY-NC-SA, `15` CC BY-SA, `7` CC BY, `1` CC BY-NC) — **không phải lỗi dữ liệu**.
- **Giấy phép Creative Commons:** Hợp lệ theo bộ lọc dự án gồm `CC BY` (`3.122`), `CC BY-SA` (`9.933`), `CC BY-NC` (`2.274`), `CC BY-NC-SA` (`21.399`). Toàn bộ điều khoản `ND` (`CC BY-NC-ND`: `15.584`, `CC BY-ND`: `3.303`) và `Other` (`86`) bị loại (`18.973` bản ghi) theo chính sách thận trọng. Bắt buộc ghi công (`Attribution`), tôn trọng `ShareAlike` và phi thương mại (`NC`) khi áp dụng; **không** tuyên bố toàn bộ MTG-Jamendo miễn phí không điều kiện.
- **Tình trạng truy cập audio (`AUDIO PILOT: BLOCKED — AWAITING OFFICIAL DATA ACCESS`):**
  - Kho âm thanh gốc phục vụ Pilot (`raw_30s_audio-10.tar`) chưa tải được.
  - Đường dẫn CDN chính thức trả về `HTTP 403`; Google Drive IDs trong tệp chính thức trả về `HTTP 404`; Zenodo record `10.5281/zenodo.3826813` chỉ chứa `data.zip` metadata (`34,9 MB`), không chứa audio archive.
  - Kế hoạch Pilot gồm `349` track candidates (`Train 211`, `Validation 61`, `Test 77`).
  - Số audio files thực tế đã giải nén: **`0`**. Số track audio đã xác minh: **`0`**. Real audio decoding: **chưa thực hiện**. Real audio model training: **chưa thực hiện**.
- **Dữ liệu tổng hợp (`data/synthetic/synthetic_audio_features.parquet`):** `DỮ LIỆU MÔ PHỎNG — CHỈ DÙNG CHO KIỂM THỬ VÀ MINH HỌA`; không đại diện cho âm thanh MTG-Jamendo thật và luôn gắn nhãn cảnh báo.

---

## Phần D — Quy trình Nghiên cứu 10 Giai đoạn

1. `MTG-Jamendo Metadata` — **ĐÃ HOÀN THÀNH**
2. `Data Validation` — **ĐÃ HOÀN THÀNH**
3. `License Filtering` — **ĐÃ HOÀN THÀNH**
4. `Data Cleaning` — **ĐÃ HOÀN THÀNH (Metadata)** / **Chờ Audio thật**
5. `Audio Feature Extraction (khi có audio hợp lệ)` — **CHƯA THỂ THỰC HIỆN TRÊN AUDIO THẬT (`BLOCKED`)**
6. `Statistical Analysis` — **MỘT PHẦN (Code & Synthetic test; chờ Audio thật)**
7. `Visualization` — **MỘT PHẦN (Metadata thật đã xác minh; Đặc trưng/ML ở chế độ xem trước tổng hợp)**
8. `Clustering / Classification` — **CHƯA THỂ THỰC HIỆN TRÊN AUDIO THẬT (`models/trained/` rỗng)**
9. `Model Evaluation` — **CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ**
10. `Research Conclusions` — **KẾT LUẬN SIÊU DỮ LIỆU / ĐANG CHỜ AUDIO PILOT**

---

## Phần E — Tài liệu Tham khảo

1. MTG-Jamendo Dataset: https://github.com/MTG/mtg-jamendo-dataset
2. Universitat Pompeu Fabra — Music Technology Group: https://www.upf.edu/web/mtg
3. Scikit-learn Documentation: https://scikit-learn.org/stable/
4. Librosa Documentation: https://librosa.org/doc/latest/
5. Streamlit Documentation: https://docs.streamlit.io/
6. PCA Documentation: https://scikit-learn.org/stable/modules/decomposition.html
7. K-Means Documentation: https://scikit-learn.org/stable/modules/clustering.html#k-means
8. MTG-Jamendo Official Project Page: https://mtg.github.io/mtg-jamendo-dataset/
9. Creative Commons BY-NC-SA 4.0: https://creativecommons.org/licenses/by-nc-sa/4.0/
10. Scikit-learn Model Evaluation: https://scikit-learn.org/stable/modules/model_evaluation.html
11. SciPy Statistical Functions: https://docs.scipy.org/doc/scipy/reference/stats.html
12. Statsmodels Multiple Testing (BH-FDR): https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html
