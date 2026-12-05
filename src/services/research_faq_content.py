"""Nội dung học thuật có cấu trúc cho trang Research & FAQ (Định tính, Định lượng, Nguồn dữ liệu, Quy trình & Tham khảo)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ReferenceSource:
    """Tài liệu tham khảo học thuật và kỹ thuật có đường dẫn xác thực."""

    ref_id: str
    title: str
    organization: str
    url: str
    category: str
    description: str


@dataclass(frozen=True)
class QualitativeQuestion:
    """Câu hỏi và giải đáp phương pháp định tính trong nghiên cứu âm nhạc."""

    qid: str
    question: str
    answer: str
    example: str
    evidence_distinction: str
    citation_ids: tuple[str, ...]


@dataclass(frozen=True)
class QuantitativeQuestion:
    """Câu hỏi và giải đáp định lượng kèm công thức toán học và liên kết mô-đun."""

    qid: str
    question: str
    answer: str
    latex_formula: str
    variables_explanation: tuple[tuple[str, str], ...]
    module_link: str
    evidence_note: str
    citation_ids: tuple[str, ...]


@dataclass(frozen=True)
class PipelineStage:
    """Một giai đoạn trong quy trình nghiên cứu khoa học 10 bước của MusicScope AI."""

    step_no: int
    name: str
    status_code: str  # "done" | "partial" | "blocked"
    status_label_vi: str
    summary: str
    verified_output: str


REFERENCE_SOURCES: tuple[ReferenceSource, ...] = (
    ReferenceSource(
        ref_id="mtg_repo",
        title="MTG-Jamendo Dataset (Official GitHub Repository)",
        organization="Music Technology Group — Universitat Pompeu Fabra",
        url="https://github.com/MTG/mtg-jamendo-dataset",
        category="Tập dữ liệu chính",
        description="Kho mã nguồn, siêu dữ liệu TSV (commit cafd8e20c2), bảng giấy phép audio_licenses.txt và phân hoạch split-0.",
    ),
    ReferenceSource(
        ref_id="upf_mtg",
        title="Universitat Pompeu Fabra — Music Technology Group",
        organization="Universitat Pompeu Fabra (Barcelona, Tây Ban Nha)",
        url="https://www.upf.edu/web/mtg",
        category="Đơn vị nghiên cứu",
        description="Trang thông tin học thuật chính thức của nhóm nghiên cứu Music Technology Group phát triển MTG-Jamendo.",
    ),
    ReferenceSource(
        ref_id="sklearn_docs",
        title="Scikit-learn Documentation",
        organization="scikit-learn Developers",
        url="https://scikit-learn.org/stable/",
        category="Học máy",
        description="Tài liệu chuẩn cho StandardScaler, Pipeline, OneVsRestClassifier, LogisticRegression, RandomForest và LinearSVC.",
    ),
    ReferenceSource(
        ref_id="librosa_docs",
        title="Librosa Documentation",
        organization="librosa Development Team",
        url="https://librosa.org/doc/latest/",
        category="Xử lý tín hiệu âm thanh",
        description="Tài liệu trích xuất đặc trưng tín hiệu độc lập: Tempo, Onset Strength, RMS, Spectral Centroid, MFCC và Chroma STFT.",
    ),
    ReferenceSource(
        ref_id="streamlit_docs",
        title="Streamlit Documentation",
        organization="Snowflake / Streamlit",
        url="https://docs.streamlit.io/",
        category="Giao diện tương tác",
        description="Tài liệu xây dựng ứng dụng phân tích tương tác đa trang, st.expander, st.tabs và kiểm thử AppTest.",
    ),
    ReferenceSource(
        ref_id="sklearn_pca",
        title="PCA Documentation (Matrix Decomposition — scikit-learn)",
        organization="scikit-learn Developers",
        url="https://scikit-learn.org/stable/modules/decomposition.html",
        category="Giảm chiều dữ liệu",
        description="Cơ sở toán học và API của Phân tích Thành phần Chính (PCA), phương sai giải thích và ma trận tải (Loadings).",
    ),
    ReferenceSource(
        ref_id="sklearn_kmeans",
        title="K-Means Documentation (Clustering — scikit-learn)",
        organization="scikit-learn Developers",
        url="https://scikit-learn.org/stable/modules/clustering.html#k-means",
        category="Phân cụm không giám sát",
        description="Thuật toán K-Means tối thiểu hóa tổng bình phương sai số nội cụm (WCSS) và đánh giá Silhouette.",
    ),
    ReferenceSource(
        ref_id="mtg_pages",
        title="MTG-Jamendo Official Project Page",
        organization="Music Technology Group — UPF",
        url="https://mtg.github.io/mtg-jamendo-dataset/",
        category="Tài liệu dữ liệu",
        description="Trang giới thiệu tổng quan cấu trúc MTG-Jamendo, hướng dẫn trích dẫn bài báo gốc và quy định sử dụng.",
    ),
    ReferenceSource(
        ref_id="cc_by_nc_sa",
        title="Creative Commons Attribution-NonCommercial-ShareAlike 4.0",
        organization="Creative Commons",
        url="https://creativecommons.org/licenses/by-nc-sa/4.0/",
        category="Giấy phép",
        description="Khung pháp lý tham chiếu cho siêu dữ liệu CC BY-NC-SA 4.0, điều kiện ghi công (BY), phi thương mại (NC) và chia sẻ tương tự (SA).",
    ),
    ReferenceSource(
        ref_id="sklearn_eval",
        title="Scikit-learn Model Evaluation & Metrics",
        organization="scikit-learn Developers",
        url="https://scikit-learn.org/stable/modules/model_evaluation.html",
        category="Đánh giá mô hình",
        description="Định nghĩa Precision, Recall, Micro/Macro F1, Hamming Loss, Subset Accuracy và Average Precision (PR-AUC).",
    ),
    ReferenceSource(
        ref_id="scipy_stats",
        title="SciPy Statistical Functions Documentation",
        organization="SciPy Community",
        url="https://docs.scipy.org/doc/scipy/reference/stats.html",
        category="Thống kê suy diễn",
        description="Cơ sở kiểm định chuẩn Shapiro–Wilk, D'Agostino–Pearson, Kruskal–Wallis, Pearson r và Spearman rho.",
    ),
    ReferenceSource(
        ref_id="statsmodels_fdr",
        title="Statsmodels Multiple Testing & BH-FDR Documentation",
        organization="statsmodels Developers",
        url="https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html",
        category="Hiệu chỉnh bội",
        description="Phương pháp Benjamini–Hochberg kiểm soát tỷ lệ phát hiện sai (False Discovery Rate) trong phân tích tương quan.",
    ),
)

REFERENCE_BY_ID: dict[str, ReferenceSource] = {ref.ref_id: ref for ref in REFERENCE_SOURCES}


QUALITATIVE_QUESTIONS: tuple[QualitativeQuestion, ...] = (
    QualitativeQuestion(
        qid="QUAL-01",
        question="1. Phân tích định tính trong nghiên cứu âm nhạc là gì?",
        answer=(
            "Phân tích định tính trong nghiên cứu âm nhạc là cách tiếp cận diễn giải ý nghĩa nghệ thuật, cảm nhận thính giác, phong cách phối khí và bối cảnh văn hóa của tác phẩm mà không quy giản ngay thành các phép đo số học thuần túy. "
            "Phương pháp này tập trung vào các câu hỏi 'như thế nào' và 'tại sao' bản nhạc gợi lên một không khí, cấu trúc kể chuyện hay truyền thống thể loại cụ thể. "
            "Trong MusicScope AI, lớp thông tin định tính thể hiện rõ qua hệ thống nhãn mô tả của MTG-Jamendo gồm 95 nhãn thể loại, 41 nhãn nhạc cụ và 59 nhãn cảm xúc hoặc chủ đề gắn trên 55.609 bản nhạc."
        ),
        example=(
            "Ví dụ: Khi người nghe hoặc nghệ sĩ trên Jamendo gắn các nhãn như `ambient`, `relaxing` và `piano` cho một bản nhạc, họ đang mô tả sắc thái không gian và trải nghiệm cảm xúc lắng đọng. "
            "Đây là nhận định định tính giúp định hướng cách hiểu ngữ cảnh trước khi đo bất kỳ chỉ số tần số nào."
        ),
        evidence_distinction=(
            "Nhận xét định tính giúp mô tả ý nghĩa và bối cảnh nghe nhạc theo cảm nhận con người, còn kết luận định lượng chỉ được xác lập khi có phép đếm minh bạch trên siêu dữ liệu hoặc phép đo tín hiệu tái lập."
        ),
        citation_ids=("mtg_repo", "mtg_pages"),
    ),
    QualitativeQuestion(
        qid="QUAL-02",
        question="2. Những yếu tố nào tạo nên đặc trưng của một thể loại âm nhạc?",
        answer=(
            "Một thể loại âm nhạc thường hình thành từ sự kết hợp giữa cấu trúc nhịp điệu, tổ hợp nhạc cụ chủ đạo, màu sắc hòa âm, kỹ thuật sản xuất âm thanh và bối cảnh văn hóa hoặc mục đích thưởng thức. "
            "Không có một tiêu chí đơn lẻ nào đủ để đóng khung tuyệt đối một thể loại, bởi ranh giới thể loại mang tính quy ước xã hội và biến đổi theo lịch sử âm nhạc. "
            "Vì vậy, trong thực tế lưu trữ dữ liệu đa nhãn như MTG-Jamendo, một tác phẩm thường đồng thời mang nhiều nhãn phản ánh sự giao thoa giữa các phong cách."
        ),
        example=(
            "Ví dụ: Bản nhạc mang nhãn `electronic` thường nổi bật với `synthesizer` và `drummachine`, trong khi `rock` thường gắn với `electricguitar`, `bass` và `drums`. "
            "Trên tập `autotagging_genre.tsv` của MTG-Jamendo, có tới 43.494 trên 55.215 bản nhạc (~78,77%) mang từ 2 nhãn thể loại trở lên, cho thấy bản chất đa nhãn phổ biến của âm nhạc đương đại."
        ),
        evidence_distinction=(
            "Việc liệt kê yếu tố phong cách mang tính mô tả định tính, còn tỷ lệ 78,77% bản nhạc đa nhãn (trung bình 2,4598 nhãn thể loại/bản nhạc) là bằng chứng định lượng đã kiểm toán trên siêu dữ liệu."
        ),
        citation_ids=("mtg_repo", "upf_mtg"),
    ),
    QualitativeQuestion(
        qid="QUAL-03",
        question="3. Vì sao hai bài hát cùng thể loại có thể có đặc điểm âm thanh khác nhau?",
        answer=(
            "Nhãn thể loại là một phạm trù rộng bao trùm nhiều tiểu thể loại, thời kỳ thu âm, phong cách hòa âm phối khí và lựa chọn sản xuất khác nhau của từng nghệ sĩ. "
            "Hai tác phẩm cùng chia sẻ một nhãn chung vẫn có thể khác biệt rõ rệt về tốc độ phách, mật độ nhạc cụ, dải tần ưu tiên và độ tương phản động. "
            "Do đó, không thể suy diễn máy móc rằng mọi bài hát cùng nhãn đều phải sở hữu cùng một khuôn mẫu sóng âm."
        ),
        example=(
            "Ví dụ: Cả hai bản nhạc đều thuộc nhãn `electronic` hoặc `soundtrack`, nhưng một bản là nhạc nền điện tử êm dịu dùng tiếng synth đệm chậm rãi, còn bản kia là nhạc dance tiết tấu nhanh với trống điện tử dồn dập. "
            "Sự đa dạng nội tại này cũng là lý do MusicScope AI yêu cầu tách biệt nghệ sĩ hoàn toàn trong `split-0` để mô hình không học vẹt phong cách thu âm riêng của một nghệ sĩ."
        ),
        evidence_distinction=(
            "Cảm nhận về phong cách biểu đạt khác nhau thuộc về quan sát định tính, còn mức độ phân tán giá trị âm học hay độ chênh giữa các cụm chỉ có thể kết luận định lượng khi đo trực tiếp trên tệp âm thanh đã xác minh."
        ),
        citation_ids=("mtg_repo", "sklearn_kmeans"),
    ),
    QualitativeQuestion(
        qid="QUAL-04",
        question="4. Phân tích âm sắc (Timbre) giúp nhận biết điều gì?",
        answer=(
            "Âm sắc là đặc tính chất liệu của âm thanh giúp người nghe phân biệt hai nguồn phát khác nhau ngay cả khi chúng vang lên cùng cao độ và cùng độ to. "
            "Về mặt định tính, âm sắc hỗ trợ nhận diện nhạc cụ trình diễn, kết cấu hòa quyện giữa các lớp âm thanh và bầu không khí thu âm như mộc mạc, ấm áp hay sắc lạnh. "
            "Về mặt vật lý và tín hiệu, sự khác biệt âm sắc bắt nguồn từ cấu trúc hài âm, đường bao tấn công — ngân — tắt của âm và sự phân bố năng lượng theo tần số."
        ),
        example=(
            "Ví dụ: Một nốt La chuẩn (440 Hz) do đàn piano cơ gõ phím sẽ tạo cảm giác âm sắc khác hẳn tiếng synthesizer điện tử hay đàn violin kéo vĩ. "
            "Trong ngôn ngữ định tính người nghe mô tả là 'ấm' hoặc 'sáng', còn ở góc độ định lượng trên Trang 03 và Trang 10 các đặc trưng như Trọng tâm phổ và MFCC lượng hóa phân bố năng lượng ấy."
        ),
        evidence_distinction=(
            "Mô tả cảm giác như 'mượt', 'đục' hay 'giàu chất mộc' mang tính chủ quan theo người nghe, trong khi kết luận định lượng chỉ dựa trên phổ tần và hệ số cepstral đo được từ dạng sóng."
        ),
        citation_ids=("librosa_docs", "upf_mtg"),
    ),
    QualitativeQuestion(
        qid="QUAL-05",
        question="5. Vì sao cần kết hợp phân tích định tính với định lượng?",
        answer=(
            "Phân tích định lượng cung cấp thước đo khách quan, có thể kiểm chứng thống kê và mở rộng trên hàng chục nghìn bản nhạc, nhưng con số thuần túy có thể bỏ sót ngữ nghĩa nghệ thuật hoặc bối cảnh văn hóa. "
            "Ngược lại, phân tích định tính mang lại góc nhìn sâu sắc về ý đồ âm nhạc và giúp đặt giả thuyết đúng đắn, nhưng nếu đứng một mình dễ chịu thiên kiến cá nhân và khó tổng quát hóa. "
            "Kết hợp hai hướng nghiên cứu tạo ra quy trình kiểm chứng chéo giúp kết quả vừa có nền tảng toán học vững chắc vừa có diễn giải âm nhạc hợp lý."
        ),
        example=(
            "Ví dụ: Trong Trang 06 (Phân cụm K-Means), thuật toán phân nhóm thuần túy dựa trên đặc trưng số học không dùng nhãn thể loại, sau đó mới đối chiếu hậu nghiệm với nhãn thể loại định tính để hiểu ý nghĩa âm nhạc của từng tâm cụm. "
            "Hiện tại ở MusicScope AI, phân tích định tính cấu trúc siêu dữ liệu (55.609 bản nhạc) đã hoàn thành, còn bước đối chiếu trên âm thanh MTG-Jamendo thật vẫn đang tạm dừng cho tới khi tải được archive hợp lệ."
        ),
        evidence_distinction=(
            "Diễn giải ý nghĩa nhãn cụm cần thận trọng tránh gán ghép tuyệt đối, còn độ tách cụm hay mối liên kết số học phải dựa trên chỉ số kiểm định minh bạch và ghi rõ khi dùng dữ liệu tổng hợp."
        ),
        citation_ids=("mtg_repo", "sklearn_kmeans", "scipy_stats"),
    ),
    QualitativeQuestion(
        qid="QUAL-06",
        question="6. Phân tích dữ liệu âm nhạc có thể hỗ trợ những ứng dụng thực tế nào?",
        answer=(
            "Khoa học Dữ liệu Âm nhạc (Music Information Retrieval) hỗ trợ nhiều bài toán ứng dụng như tìm kiếm bài hát theo âm sắc tương đồng, tổ chức kho lưu trữ âm thanh số quy mô lớn và gợi ý danh sách phát phù hợp tâm trạng học tập hay thư giãn. "
            "Ngoài ra, công nghệ phân tích tín hiệu còn hỗ trợ gắn nhãn bán tự động cho thư viện truyền thông độc lập và giúp học sinh quan sát trực quan mối liên hệ giữa lý thuyết âm nhạc với dạng sóng thực tế. "
            "Đối với bộ dữ liệu MTG-Jamendo, mọi ứng dụng triển khai từ dữ liệu này cần tuân thủ phạm vi nghiên cứu học thuật phi thương mại trừ khi được chủ sở hữu bản quyền chấp thuận bằng văn bản."
        ),
        example=(
            "Ví dụ: Ở Trang 10 của MusicScope AI, người dùng có thể tải lên một đoạn nhạc cá nhân (WAV, MP3, FLAC hoặc OGG) để quan sát ngay dạng sóng, phổ Mel và MFCC phục vụ minh họa học tập âm học mà tệp sẽ được xóa ngay sau khi xử lý."
        ),
        evidence_distinction=(
            "Tiềm năng ứng dụng là định hướng thiết kế hệ thống mang tính thực tiễn, khác với bằng chứng hiệu năng dự báo thật vốn chưa thể kết luận khi mô hình chưa huấn luyện trên audio MTG-Jamendo."
        ),
        citation_ids=("upf_mtg", "librosa_docs", "cc_by_nc_sa"),
    ),
    QualitativeQuestion(
        qid="QUAL-07",
        question="7. Hệ thống gắn nhãn cộng đồng (Folksonomy) trên MTG-Jamendo có hạn chế định tính nào?",
        answer=(
            "Các nhãn trên Jamendo ban đầu do nghệ sĩ hoặc người tải lên tự khai báo rồi được nhóm MTG làm sạch theo ngưỡng đồng thuận và quy chuẩn 195 nhãn phổ biến. "
            "Tuy đã chuẩn hóa thành bộ `cleantags`, việc gắn nhãn bởi con người vẫn tồn tại độ mơ hồ ngữ nghĩa giữa các thể loại gần nhau hoặc mức độ chi tiết không đồng đều giữa các nghệ sĩ. "
            "Hiểu rõ giới hạn chủ quan của nhãn gốc giúp nhà nghiên cứu không tuyệt đối hóa nhãn mục tiêu thành chân lý duy nhất và chú trọng các thước đo đánh giá đa nhãn phù hợp."
        ),
        example=(
            "Ví dụ: Một nghệ sĩ có thể gắn nhãn `ambient` kèm `chillout` cho bản nhạc nhẹ, trong khi nghệ sĩ khác với phong cách tương tự lại chọn `electronic` và `soundtrack`. "
            "Đội ngũ MTG cũng đã lọc sạch các thẻ quá hiếm hoặc trùng nghĩa trước khi phát hành bảng `raw_30s_cleantags_50artists.tsv`."
        ),
        evidence_distinction=(
            "Tính chủ quan của người gắn nhãn là đặc trưng định tính tự nhiên của dữ liệu nghệ thuật, còn số lượng 195 nhãn hợp lệ trên 55.609 bản nhạc là thông số định lượng đã xác minh."
        ),
        citation_ids=("mtg_repo", "mtg_pages"),
    ),
)


QUANTITATIVE_QUESTIONS: tuple[QuantitativeQuestion, ...] = (
    QuantitativeQuestion(
        qid="QUANT-01",
        question="1. Phân tích định lượng trong âm nhạc là gì?",
        answer=(
            "Phân tích định lượng trong âm nhạc là quá trình chuyển hóa sóng âm liên tục hoặc siêu dữ liệu bản nhạc thành các đại lượng số rời rạc để mô tả phân bố, kiểm định giả thuyết thống kê và xây dựng mô hình toán học. "
            "Trên tín hiệu âm thanh, sóng âm đơn kênh được lấy mẫu ở tần số chuẩn rồi chia thành nhiều khung cửa sổ trượt gối đầu nhau nhằm tính giá trị trung bình và độ lệch chuẩn theo thời gian. "
            "Trong MusicScope AI, phần định lượng trên siêu dữ liệu MTG-Jamendo thật đã được xác minh, còn nhánh định lượng từ tệp âm thanh MTG-Jamendo hiện chỉ minh họa bằng dữ liệu tổng hợp do kho audio thật đang bị chặn."
        ),
        latex_formula=(
            r"x[n],\; n \in \{0, 1, \dots, N-1\},\; N = \lfloor T \cdot f_s \rfloor \qquad "
            r"\mu_f = \frac{1}{M}\sum_{m=1}^{M} f_m, \qquad "
            r"\sigma_f = \sqrt{\frac{1}{M}\sum_{m=1}^{M}(f_m - \mu_f)^2}"
        ),
        variables_explanation=(
            ("x[n]", "Biên độ chuẩn hóa của mẫu tín hiệu âm thanh rời rạc tại chỉ số thời gian n."),
            ("f_s", "Tần số lấy mẫu (Sample Rate), cố định bằng 22.050 Hz trong cấu hình chuẩn của dự án."),
            ("T", "Thời lượng cửa sổ phân tích tập trung, tối đa 30,0 giây cho mỗi bản nhạc."),
            ("M", "Tổng số khung phân tích STFT (với độ dài khung n_fft = 2048 và bước nhảy hop_length = 512 mẫu)."),
            ("f_m", "Giá trị đặc trưng tính tại khung thứ m; $\\mu_f$ và $\\sigma_f$ lần lượt là trung bình và độ lệch chuẩn toàn đoạn."),
        ),
        module_link="src/feature_extraction/extractor.py · Trang 03 (Đặc trưng âm thanh) & Trang 04 (Phân tích thống kê)",
        evidence_note=(
            "Đã xác minh bộ đếm thống kê trên 55.609 dòng siêu dữ liệu thật; phân bố 65 đặc trưng tín hiệu hiện mới chạy kiểm thử trên dữ liệu tổng hợp hoặc tệp người dùng tự tải ở Trang 10."
        ),
        citation_ids=("librosa_docs", "scipy_stats"),
    ),
    QuantitativeQuestion(
        qid="QUANT-02",
        question="2. Tempo (BPM) biểu thị điều gì?",
        answer=(
            "Tempo đo bằng đơn vị nhịp trên phút (Beats Per Minute — BPM) biểu thị tốc độ lặp lại đều đặn của các phách nhịp chủ đạo trong bản nhạc. "
            "Thuật toán của Librosa tính đường bao cường độ khởi phát phổ (spectral flux onset strength) từ sự gia tăng đột ngột năng lượng tần số giữa các khung liên tiếp rồi ước lượng chu kỳ phách trội nhất. "
            "Do nhịp nhạc có thể được cảm nhận theo bội đôi hoặc một nửa chu kỳ, kết quả BPM tự động đôi khi xuất hiện sai số gấp đôi hoặc chia đôi nhịp thực tế và cần đối chiếu cẩn thận."
        ),
        latex_formula=(
            r"\text{BPM} = \frac{60}{\Delta t_{\text{beat}}}, \qquad "
            r"O(m) = \sum_{k=0}^{K-1} \max\!\big(0,\; |X(m, k)| - |X(m-1, k)|\big)"
        ),
        variables_explanation=(
            (r"\text{BPM}", "Nhịp độ ước lượng tính theo số phách trong 60 giây."),
            (r"\Delta t_{\text{beat}}", "Khoảng thời gian trung bình giữa hai phách nhịp liên tiếp, tính bằng giây."),
            ("O(m)", "Cường độ khởi phát dòng phổ (onset_strength) tại khung thời gian m (Librosa mặc định tính chênh lệch bán sóng chỉnh lưu trên phổ log-Mel)."),
            ("|X(m, k)|", "Biên độ phổ biến đổi Fourier ngắn hạn (STFT) tại khung m và bin tần số k."),
            ("K", "Tổng số bin tần số dương của phổ STFT."),
        ),
        module_link="src/feature_extraction/extractor.py (tempo_bpm, onset_strength_mean/std) · Trang 03 & Trang 10",
        evidence_note=(
            "Công thức khớp trực tiếp với hàm librosa.feature.tempo và librosa.onset.onset_strength; chưa có thống kê BPM thực nghiệm cho kho MTG-Jamendo vì 0 tệp MP3 thật được giải mã."
        ),
        citation_ids=("librosa_docs",),
    ),
    QuantitativeQuestion(
        qid="QUANT-03",
        question="3. RMS Energy được dùng để phân tích đặc điểm nào?",
        answer=(
            "Năng lượng hiệu dụng RMS (Root-Mean-Square Energy) đo căn bậc hai của trung bình bình phương biên độ sóng âm trong mỗi khung cửa sổ thời gian. "
            "Đại lượng này phản ánh trực tiếp cường độ năng lượng vật lý và sự biến thiên độ động theo thời gian của bản nhạc thông qua hai đặc trưng `rms_mean` và `rms_std`. "
            "Nhờ vậy, RMS giúp phân biệt các đoạn lắng nhẹ với đoạn cao trào bùng nổ, dù nó chưa đồng nhất hoàn toàn với độ to cảm nhận phi tuyến theo tần số của tai người."
        ),
        latex_formula=r"\text{RMS}_m = \sqrt{\frac{1}{L}\sum_{n=0}^{L-1} x_m[n]^2}",
        variables_explanation=(
            (r"\text{RMS}_m", "Giá trị năng lượng hiệu dụng RMS tại khung phân tích thứ m."),
            ("L", "Số mẫu trong một khung phân tích (frame_length = 2048 mẫu trong extractor.py)."),
            ("x_m[n]", "Biên độ tín hiệu rời rạc ở vị trí mẫu thứ n bên trong khung thứ m."),
        ),
        module_link="src/feature_extraction/extractor.py (rms_mean, rms_std) · Trang 03 & Trang 10",
        evidence_note=(
            "Đã kiểm chứng trích xuất trên sóng hài tổng hợp và tệp âm thanh tải lên tức thời tại Trang 10; chưa đo trên 349 ứng viên MTG-Jamendo thật."
        ),
        citation_ids=("librosa_docs",),
    ),
    QuantitativeQuestion(
        qid="QUANT-04",
        question="4. Spectral Centroid phản ánh đặc điểm âm thanh gì?",
        answer=(
            "Trọng tâm phổ (Spectral Centroid) xác định tần số trung bình có trọng số theo biên độ phổ tại mỗi khung thời gian, tương tự như 'trọng tâm khối lượng' của dải tần âm thanh. "
            "Chỉ số này là đại diện định lượng quan trọng cho độ sáng của âm sắc: giá trị càng cao chứng tỏ năng lượng dồn nhiều về vùng tần số cao sáng sắc, còn giá trị thấp ứng với âm thanh trầm ấm. "
            "Trong MusicScope AI, hệ thống ghi nhận cả `spectral_centroid_mean` và `spectral_centroid_std` (đơn vị Hz) để theo dõi mức độ ổn định sắc thái phổ xuyên suốt bản nhạc."
        ),
        latex_formula=r"C_m = \frac{\sum_{k=0}^{K-1} f_k \cdot |X(m, k)|}{\sum_{k=0}^{K-1} |X(m, k)| + \varepsilon}",
        variables_explanation=(
            ("C_m", "Trọng tâm phổ tại khung thời gian m, đo bằng đơn vị Hertz (Hz)."),
            ("f_k", "Tần số trung tâm của bin phổ thứ k trong biến đổi Fourier ngắn hạn (Hz)."),
            ("|X(m, k)|", "Biên độ phổ (trọng số năng lượng) tại khung m và bin tần số k."),
            ("K", "Số lượng bin tần số không âm (với n_fft = 2048 thì K = 1025)."),
            (r"\varepsilon", "Hằng số dương rất nhỏ dùng để tránh phép chia cho 0 tại các khung im lặng."),
        ),
        module_link="src/feature_extraction/extractor.py (spectral_centroid_mean/std) · Trang 03, Trang 04 & Trang 10",
        evidence_note=(
            "Các giá trị hiển thị ở Trang 03–05 khi bật xem trước thuộc bộ dữ liệu tổng hợp cô lập, chỉ dùng minh họa phân bố và kiểm thử giao diện."
        ),
        citation_ids=("librosa_docs",),
    ),
    QuantitativeQuestion(
        qid="QUANT-05",
        question="5. MFCC có vai trò gì trong trích xuất đặc trưng âm thanh?",
        answer=(
            "MFCC (Mel-Frequency Cepstral Coefficients) là tập hệ số cepstral thu được sau khi biến đổi phổ công suất sang thang tần số Mel gần với cảm nhận thính giác phi tuyến của tai người, lấy logarit năng lượng băng lọc rồi áp dụng Biến đổi Cosin Rời rạc (DCT). "
            "Nhờ khả năng nén gọn hình dáng đường bao phổ (spectral envelope), 13 hệ số MFCC đầu tiên (kèm trung bình và độ lệch chuẩn tạo thành 26 trên 65 đặc trưng của dự án) giúp tách biệt tốt đặc trưng âm sắc giữa các nhạc cụ và lớp phối âm. "
            "Đây là nhóm đặc trưng nền tảng giúp thuật toán phân cụm và phân loại nhận diện mẫu âm học hiệu quả mà không phụ thuộc vào nguồn ngoài như Spotify."
        ),
        latex_formula=(
            r"\text{Mel}(f) = 2595 \cdot \log_{10}\!\left(1 + \frac{f}{700}\right), \qquad "
            r"c_i = \sum_{j=0}^{J-1} \log(E_j) \cos\!\left[\frac{\pi\, i\, (j + 0.5)}{J}\right]"
        ),
        variables_explanation=(
            ("f", "Tần số vật lý tuyến tính tính bằng Hz."),
            (r"\text{Mel}(f)", "Cao độ cảm nhận quy đổi sang thang Mel phi tuyến."),
            ("E_j", "Tổng năng lượng phổ qua băng lọc tam giác Mel thứ j trong tổng số J băng lọc."),
            ("c_i", "Hệ số MFCC bậc thứ i (trong dự án lấy i từ 1 đến 13 ở cả trung bình và độ lệch chuẩn)."),
        ),
        module_link="src/feature_extraction/extractor.py (mfcc_01..13_mean/std) · Trang 03 & Trang 10",
        evidence_note=(
            "Ma trận MFCC 13 hệ số được tính trực tiếp cho tệp âm thanh tải lên tức thời tại Trang 10; chưa có bộ ma trận MFCC thực nghiệm trên MTG-Jamendo thật."
        ),
        citation_ids=("librosa_docs",),
    ),
    QuantitativeQuestion(
        qid="QUANT-06",
        question="6. Correlation Analysis giúp phát hiện điều gì?",
        answer=(
            "Phân tích tương quan (Correlation Analysis) đo lường cường độ và chiều hướng liên kết giữa các cặp đặc trưng âm học nhằm phát hiện hiện tượng đồng biến tuyến tính (Pearson r), đồng biến đơn điệu phi tuyến (Spearman rho) và đa cộng tuyến dư thừa thông tin. "
            "Trong MusicScope AI, mỗi cặp kiểm định đều tính kèm khoảng tin cậy 95% qua biến đổi Fisher-z, phân loại mức độ ảnh hưởng (mạnh, trung bình, yếu, không đáng kể) và hiệu chỉnh p-value kiểm định bội theo Benjamini–Hochberg FDR để hạn chế phát hiện ngẫu nhiên giả. "
            "Kết quả tương quan tuyệt đối chỉ phản ánh sự liên kết thống kê trên mẫu quan sát, không bao giờ đồng nghĩa với quan hệ nhân quả vật lý."
        ),
        latex_formula=(
            r"r = \frac{\sum_{i=1}^{n}(x_i - \bar{x})(y_i - \bar{y})}{\sqrt{\sum_{i=1}^{n}(x_i - \bar{x})^2}\sqrt{\sum_{i=1}^{n}(y_i - \bar{y})^2}}, \qquad "
            r"\rho = 1 - \frac{6\sum_{i=1}^{n} d_i^2}{n(n^2 - 1)}, \qquad "
            r"q_{(k)} = \min_{m \ge k}\!\left(\min\!\left(1,\; \frac{N_{\text{test}} \cdot p_{(m)}}{m}\right)\right)"
        ),
        variables_explanation=(
            ("x_i, y_i", "Giá trị của hai đặc trưng âm học X và Y tại bản nhạc thứ i; $\\bar{x}$ và $\\bar{y}$ là trung bình mẫu của hai đặc trưng."),
            ("d_i", "Chênh lệch thứ hạng (rank) giữa x_i và y_i trong mẫu có n bản nhạc."),
            ("p_{(m)}", "Giá trị p-value gốc đứng thứ m sau khi sắp xếp tăng dần trong tổng số N_test cặp."),
            ("q_{(k)}", "Giá trị p hiệu chỉnh (adjusted q-value) theo quy trình Benjamini–Hochberg FDR ở hạng k."),
        ),
        module_link="src/statistical_analysis/correlation.py · Trang 05 (Phân tích tương quan)",
        evidence_note=(
            "Hệ số cặp tương quan hiện có khi chạy Trang 05 xuất phát từ 240 mẫu dữ liệu tổng hợp minh họa, không phản ánh tương quan thực nghiệm của MTG-Jamendo."
        ),
        citation_ids=("scipy_stats", "statsmodels_fdr"),
    ),
    QuantitativeQuestion(
        qid="QUANT-07",
        question="7. K-Means Clustering hoạt động như thế nào trong phân nhóm dữ liệu âm nhạc?",
        answer=(
            "K-Means là thuật toán học không giám sát phân chia các bản nhạc thành K cụm rời rạc sao cho tổng bình phương khoảng cách Euclidean từ mỗi vector đặc trưng đã chuẩn hóa về tâm cụm gần nhất đạt cực tiểu (WCSS). "
            "Khác biệt cốt lõi với Phân loại (Classification — học có giám sát) vốn sử dụng nhãn thể loại để học ranh giới dự đoán, K-Means hoàn toàn không nhìn thấy nhãn khi phân nhóm mà chỉ dựa vào độ tương đồng hình học của đặc trưng âm thanh. "
            "Thuật toán lặp lại hai bước gán cụm theo tâm gần nhất và cập nhật tâm cụm cho tới khi hội tụ, đánh giá bằng Khuỷu tay (Elbow), Silhouette và Davies–Bouldin; trong MusicScope AI nhãn `genre_tags` bị chặn trước khi fit và chỉ đối chiếu hậu nghiệm."
        ),
        latex_formula=(
            r"J = \sum_{k=1}^{K}\sum_{\mathbf{x}_i \in C_k} \|\mathbf{x}_i - \boldsymbol{\mu}_k\|_2^2, \qquad "
            r"s(i) = \frac{b(i) - a(i)}{\max\big(a(i),\, b(i)\big)} \in [-1, 1]"
        ),
        variables_explanation=(
            ("J", "Hàm mục tiêu quán tính nội cụm (Within-Cluster Sum of Squares — WCSS)."),
            ("K", "Số lượng cụm cấu hình trước (khảo sát dải K = 2..8 trong run_kmeans_k_sweep)."),
            (r"\mathbf{x}_i, \boldsymbol{\mu}_k", "Vector đặc trưng đã chuẩn hóa z-score của bài hát i và tâm cụm thứ k của tập C_k."),
            ("a(i), b(i)", "Khoảng cách trung bình từ điểm i tới các điểm cùng cụm và tới cụm lân cận gần nhất; s(i) là hệ số Silhouette."),
        ),
        module_link="src/clustering/kmeans_pipeline.py · Trang 06 (Phân cụm K-Means)",
        evidence_note=(
            "Mọi đường Elbow, Silhouette và hồ sơ tâm cụm hiển thị ở Trang 06 hiện sử dụng chế độ xem trước dữ liệu tổng hợp và luôn đi kèm cảnh báo minh họa."
        ),
        citation_ids=("sklearn_kmeans", "sklearn_docs"),
    ),
    QuantitativeQuestion(
        qid="QUANT-08",
        question="8. PCA giúp giảm chiều dữ liệu và trực quan hóa như thế nào?",
        answer=(
            "Phân tích Thành phần Chính (Principal Component Analysis — PCA) tìm ra tập trục trực giao mới (PC1, PC2, ...) theo hướng tối đa hóa phương sai giữ lại từ không gian 65 đặc trưng chuẩn hóa ban đầu. "
            "Đặc biệt, PCA hoàn toàn không phải thuật toán phân loại (classification): nó là phép biến đổi giảm chiều không giám sát, không dùng nhãn thể loại và không tự gán nhãn dự đoán cho bài hát, mà chỉ nén dữ liệu để trực quan hóa 2D/3D hoặc giảm đa cộng tuyến trước các bước phân tích sau. "
            "Để chống rò rỉ dữ liệu tuyệt đối, MusicScope AI chỉ khớp `StandardScaler + PCA` trên tập `train` rồi biến đổi sang `validation` và `test`, đồng thời so sánh K-Means trước và sau PCA qua chỉ số Silhouette và ARI."
        ),
        latex_formula=(
            r"\Sigma = \frac{1}{n-1} Z^\top Z, \qquad "
            r"\Sigma \mathbf{v}_j = \lambda_j \mathbf{v}_j, \qquad "
            r"\text{EVR}_j = \frac{\lambda_j}{\sum_{d=1}^{p}\lambda_d}"
        ),
        variables_explanation=(
            ("Z", "Ma trận đặc trưng đầu vào kích thước n × p (p = 65) đã chuẩn hóa trung bình 0 và độ lệch chuẩn 1 trên tập train."),
            (r"\Sigma", "Ma trận hiệp phương sai của tập đặc trưng đã chuẩn hóa."),
            (r"\mathbf{v}_j, \lambda_j", "Vector riêng (trọng số tải — loadings) và giá trị riêng (phương sai) ứng với thành phần chính thứ j."),
            (r"\text{EVR}_j", "Tỷ lệ phương sai giải thích (Explained Variance Ratio) của thành phần chính thứ j."),
        ),
        module_link="src/dimensionality_reduction/pca_pipeline.py · Trang 07 (Phân tích thành phần chính)",
        evidence_note=(
            "Biểu đồ Scree, trọng số tải và so sánh K-Means trước/sau PCA trên Trang 07 hiện chạy minh họa trên dữ liệu tổng hợp (audio thật đang bị chặn)."
        ),
        citation_ids=("sklearn_pca", "sklearn_docs"),
    ),
    QuantitativeQuestion(
        qid="QUANT-09",
        question="9. Accuracy, Precision, Recall và F1-score có ý nghĩa gì khi đánh giá mô hình phân loại?",
        answer=(
            "Trong bài toán đa nhãn như MTG-Jamendo (nơi một bản nhạc thường có nhiều hơn một thể loại), Subset Accuracy yêu cầu dự đoán khớp chính xác toàn bộ vector nhãn nên thường rất khắt khe, còn Precision và Recall đánh giá cân bằng giữa tỷ lệ báo động giả và mức độ phát hiện đủ nhãn đúng. "
            "Điểm F1 tổng hợp hài hòa giữa Precision và Recall ở ba mức độ: Micro-F1 cân theo từng cặp mẫu-nhãn (nhấn mạnh lớp phổ biến), Macro-F1 lấy trung bình đều mọi lớp (nhạy với lớp hiếm), và Weighted-F1 có trọng số theo số mẫu thực tế (support), đi kèm Hamming Loss và PR-AUC. "
            "MusicScope AI khẳng định minh bạch rằng hiện chưa huấn luyện mô hình nào trên audio MTG-Jamendo thật (`models/trained/` trống), nên mọi chỉ số phân loại hiển thị khi bật xem trước chỉ là số liệu kiểm thử trên tập tổng hợp."
        ),
        latex_formula=(
            r"P = \frac{TP}{TP + FP}, \quad "
            r"R = \frac{TP}{TP + FN}, \quad "
            r"F_1 = \frac{2PR}{P + R}, \qquad "
            r"\text{Subset Acc} = \frac{1}{N}\sum_{i=1}^{N}\mathbb{I}(\hat{\mathbf{y}}_i = \mathbf{y}_i), \quad "
            r"\text{Hamming Loss} = \frac{1}{N \cdot L}\sum_{i=1}^{N}\sum_{l=1}^{L} \mathbb{I}(y_{il} \ne \hat{y}_{il})"
        ),
        variables_explanation=(
            ("TP, FP, FN", "Lần lượt là số dự đoán dương tính đúng, dương tính giả và âm tính giả trên từng nhãn thể loại."),
            ("P, R, F_1", "Precision (độ chính xác dự đoán dương), Recall (độ bao phủ) và điểm trung bình điều hòa F1."),
            ("N, L", "Tổng số bản nhạc đánh giá N và số lượng nhãn thể loại mục tiêu L trong không gian đa nhãn."),
            (r"y_{il}, \hat{y}_{il}", "Nhãn thật (0/1) và nhãn dự đoán (0/1) của bài hát i đối với thể loại l; $\\mathbb{I}(\\cdot)$ là hàm chỉ thị lỗi (bằng 1 nếu sai, 0 nếu đúng)."),
        ),
        module_link="src/evaluation/metrics.py & src/classification/multilabel.py · Trang 08 & Trang 09",
        evidence_note=(
            "Trang 09 luôn giữ banner 'MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN | CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ | LÝ DO: THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN'; bảng đánh giá xem trước tuyệt đối không được coi là hiệu năng MTG-Jamendo."
        ),
        citation_ids=("sklearn_eval", "sklearn_docs"),
    ),
    QuantitativeQuestion(
        qid="QUANT-10",
        question="10. Vì sao cần chia dữ liệu thành tập Train, Validation và Test?",
        answer=(
            "Việc tách rời dữ liệu thành ba tập Train (huấn luyện), Validation (tinh chỉnh siêu tham số và ngưỡng quyết định) và Test (kiểm định cuối cùng một lần duy nhất) ngăn mô hình ghi nhớ mẫu hoặc rò rỉ thông tin đánh giá ngược vào quá trình tối ưu hóa. "
            "Riêng với dữ liệu âm nhạc, nhiều bài hát của cùng một nghệ sĩ thường chia sẻ thiết bị phòng thu và màu sắc phối khí giống nhau, nên nếu xuất hiện chéo giữa Train và Test sẽ tạo ra ảo giác độ chính xác cao do 'nhận mặt nghệ sĩ'. "
            "Vì lý do đó, MusicScope AI sử dụng phân hoạch `split-0` tách biệt nghệ sĩ hoàn toàn với giao tập `artist_id` và `track_id` đều bằng `0/0/0`, đồng thời loại trước 25 nhóm file âm thanh trùng SHA-256 xuyên split."
        ),
        latex_formula=(
            r"\mathcal{D} = \mathcal{D}_{\text{train}} \sqcup \mathcal{D}_{\text{val}} \sqcup \mathcal{D}_{\text{test}}, \qquad "
            r"A(\mathcal{D}_{\text{train}}) \cap A(\mathcal{D}_{\text{val}}) = "
            r"A(\mathcal{D}_{\text{train}}) \cap A(\mathcal{D}_{\text{test}}) = "
            r"A(\mathcal{D}_{\text{val}}) \cap A(\mathcal{D}_{\text{test}}) = \varnothing"
        ),
        variables_explanation=(
            (r"\mathcal{D}", "Toàn bộ tập dữ liệu đánh giá (ví dụ kế hoạch ứng viên Pilot 349 bản nhạc = 211 Train + 61 Validation + 77 Test)."),
            (r"\sqcup", "Phép hợp rời rạc, bảo đảm không có track_id nào xuất hiện ở hai tập khác nhau."),
            (r"A(\cdot)", "Tập hợp các artist_id hiện diện trong từng phân hoạch; giao nhau từng đôi bằng tập rỗng (\u2205)."),
        ),
        module_link="src/validation/splits.py & data/splits/split_audit.json · Trang 01, Trang 02 & Trang 08",
        evidence_note=(
            "Tính tách biệt nghệ sĩ 0/0/0 trên split-0 và phân hoạch 211/61/77 của 349 ứng viên Pilot là kết quả kiểm toán đã xác minh trên siêu dữ liệu thật."
        ),
        citation_ids=("mtg_repo", "sklearn_eval"),
    ),
)


DATA_SOURCE_FACTS: dict[str, object] = {
    "dataset_name": "MTG-Jamendo",
    "developer_unit": "Music Technology Group (MTG)",
    "university": "Universitat Pompeu Fabra",
    "location": "Barcelona, Tây Ban Nha",
    "official_repo": "https://github.com/MTG/mtg-jamendo-dataset",
    "pinned_commit": "cafd8e20c265ed84f1e61f1c875327971f43a62f",
    "total_cleantags_tracks": 55609,
    "unique_artists": 3565,
    "unique_tags": 195,
    "genre_tags": 95,
    "instrument_tags": 41,
    "mood_tags": 59,
    "total_license_records": 55701,
    "eligible_license_records": 36728,
    "eligible_clean_tracks": 36664,
    "clean_vs_license_diff": 64,
    "unmatched_license_tracks": 92,
    "excluded_license_records": 18973,
    "pilot_candidates": 349,
    "pilot_train": 211,
    "pilot_validation": 61,
    "pilot_test": 77,
    "extracted_audio_files": 0,
    "verified_audio_tracks": 0,
    "real_audio_decoding": False,
    "real_model_training": False,
}


LICENSE_POLICY_ROWS: tuple[dict[str, str], ...] = (
    {
        "Giấy phép": "CC BY-NC-SA",
        "Số bản ghi": "21.399",
        "Tỷ lệ": "38,42%",
        "Quyết định": "HỢP LỆ (ELIGIBLE)",
        "Điều kiện áp dụng": "Bắt buộc ghi công tác giả (Attribution), chỉ dùng phi thương mại (NC) và chia sẻ tương tự nếu phát sinh tác phẩm phái sinh (SA).",
    },
    {
        "Giấy phép": "CC BY-SA",
        "Số bản ghi": "9.933",
        "Tỷ lệ": "17,83%",
        "Quyết định": "HỢP LỆ (ELIGIBLE)",
        "Điều kiện áp dụng": "Bắt buộc ghi công tác giả và tuân thủ chia sẻ tương tự (ShareAlike).",
    },
    {
        "Giấy phép": "CC BY",
        "Số bản ghi": "3.122",
        "Tỷ lệ": "5,60%",
        "Quyết định": "HỢP LỆ (ELIGIBLE)",
        "Điều kiện áp dụng": "Bắt buộc ghi công tác giả, nguồn gốc bản nhạc và liên kết giấy phép theo quy định Attribution.",
    },
    {
        "Giấy phép": "CC BY-NC",
        "Số bản ghi": "2.274",
        "Tỷ lệ": "4,08%",
        "Quyết định": "HỢP LỆ (ELIGIBLE)",
        "Điều kiện áp dụng": "Bắt buộc ghi công tác giả và giới hạn nghiêm ngặt trong nghiên cứu phi thương mại.",
    },
    {
        "Giấy phép": "CC BY-NC-ND",
        "Số bản ghi": "15.584",
        "Tỷ lệ": "27,98%",
        "Quyết định": "LOẠI / CẦN RÀ SOÁT",
        "Điều kiện áp dụng": "Mang điều khoản NoDerivatives (ND); bị loại khỏi tập sử dụng theo chính sách thận trọng của dự án.",
    },
    {
        "Giấy phép": "CC BY-ND",
        "Số bản ghi": "3.303",
        "Tỷ lệ": "5,93%",
        "Quyết định": "LOẠI / CẦN RÀ SOÁT",
        "Điều kiện áp dụng": "Mang điều khoản NoDerivatives (ND); bị loại khỏi tập sử dụng theo chính sách thận trọng của dự án.",
    },
    {
        "Giấy phép": "Khác (License Art Libre)",
        "Số bản ghi": "86",
        "Tỷ lệ": "0,15%",
        "Quyết định": "LOẠI / CẦN RÀ SOÁT",
        "Điều kiện áp dụng": "Ngoài nhóm CC chuẩn áp dụng cho Pilot; giữ ở trạng thái REQUIRES_REVIEW.",
    },
)


AUDIO_ACCESS_ROWS: tuple[dict[str, str], ...] = (
    {
        "Kênh phân phối": "GitHub MTG-Jamendo Metadata & Splits",
        "Địa chỉ / Mã tham chiếu": "https://github.com/MTG/mtg-jamendo-dataset",
        "Kết quả quan sát": "HTTP 200 — Tải thành công 31 tệp TSV siêu dữ liệu, split-0 và SHA-256",
        "Trạng thái": "ĐÃ XÁC MINH (Chỉ Metadata)",
    },
    {
        "Kênh phân phối": "MTG Fast / Freesound CDN",
        "Địa chỉ / Mã tham chiếu": "cdn.freesound.org/mtg-jamendo/raw_30s/audio/raw_30s_audio-10.tar",
        "Kết quả quan sát": "HTTP 403 Forbidden (Content-Length: 0)",
        "Trạng thái": "ĐANG BỊ CHẶN (BLOCKED)",
    },
    {
        "Kênh phân phối": "UPF Essentia Audio URL",
        "Địa chỉ / Mã tham chiếu": "essentia.upf.edu/documentation/datasets/mtg-jamendo/",
        "Kết quả quan sát": "Chuyển hướng về cdn.freesound.org và trả HTTP 403",
        "Trạng thái": "ĐANG BỊ CHẶN (BLOCKED)",
    },
    {
        "Kênh phân phối": "Google Drive Official IDs (*_gids.txt)",
        "Địa chỉ / Mã tham chiếu": "raw_30s_audio_gids.txt",
        "Kết quả quan sát": "HTTP 404 Not Found (tùy chọn --from gdrive đã bị MTG tắt từ 2022)",
        "Trạng thái": "KHÔNG KHẢ DỤNG",
    },
    {
        "Kênh phân phối": "Zenodo Record 10.5281/zenodo.3826813",
        "Địa chỉ / Mã tham chiếu": "https://zenodo.org/api/records/3826813",
        "Kết quả quan sát": "HTTP 200 — Chỉ chứa data.zip (34,9 MB metadata archive), không chứa archive audio",
        "Trạng thái": "KHÔNG CÓ AUDIO ARCHIVE",
    },
)


RESEARCH_PIPELINE_STAGES: tuple[PipelineStage, ...] = (
    PipelineStage(
        step_no=1,
        name="MTG-Jamendo Metadata",
        status_code="done",
        status_label_vi="ĐÃ HOÀN THÀNH",
        summary="Thu thập 31 tệp TSV/SHA-256 chính thức từ kho MTG-Jamendo (55.609 bản nhạc, 3.565 nghệ sĩ, 195 nhãn).",
        verified_output="data/raw/metadata/download_manifest.json & reports/metadata_audit.md",
    ),
    PipelineStage(
        step_no=2,
        name="Data Validation",
        status_code="done",
        status_label_vi="ĐÃ HOÀN THÀNH",
        summary="Kiểm tra schema, UTF-8, 0 ID trùng, đối chiếu tách biệt nghệ sĩ 0/0/0 trên split-0 và gắn cờ 25 nhóm trùng SHA-256.",
        verified_output="data/splits/split_audit.json (PASS cho ID & artist overlap)",
    ),
    PipelineStage(
        step_no=3,
        name="License Filtering",
        status_code="done",
        status_label_vi="ĐÃ HOÀN THÀNH",
        summary="Kiểm toán 55.701 bản ghi giấy phép; chọn 36.728 hợp lệ (36.664 giao clean-tags), loại 18.973 ND/Other, chốt 349 ứng viên Pilot (211/61/77).",
        verified_output="data/manifests/audio_licenses.csv & pilot_candidates_proposed.csv",
    ),
    PipelineStage(
        step_no=4,
        name="Data Cleaning",
        status_code="done",
        status_label_vi="ĐÃ HOÀN THÀNH (METADATA)",
        summary="Chuẩn hóa bảng metadata_catalog.parquet (55.609 × 24 cột) và cài sẵn bộ lọc imputer / chống rò rỉ cột cho đặc trưng audio.",
        verified_output="data/metadata/metadata_catalog.parquet",
    ),
    PipelineStage(
        step_no=5,
        name="Audio Feature Extraction (khi có audio hợp lệ)",
        status_code="blocked",
        status_label_vi="CHƯA THỂ THỰC HIỆN TRÊN AUDIO THẬT",
        summary="0/349 tệp MP3 Pilot được tải hoặc giải nén; bộ trích xuất 65 đặc trưng Librosa mới kiểm chứng trên sóng hài mẫu và Trang 10.",
        verified_output="data/interim/raw_30s_audio-10.tar: CHƯA CÓ TỆP (BLOCKED)",
    ),
    PipelineStage(
        step_no=6,
        name="Statistical Analysis",
        status_code="partial",
        status_label_vi="MỘT PHẦN (CHỜ AUDIO THẬT)",
        summary="Hoàn thiện bộ kiểm định Shapiro–Wilk, Kruskal–Wallis, Pearson/Spearman + BH-FDR và chạy thử nghiệm trên dữ liệu tổng hợp.",
        verified_output="src/statistical_analysis/ (Chưa chạy trên audio MTG-Jamendo)",
    ),
    PipelineStage(
        step_no=7,
        name="Visualization",
        status_code="partial",
        status_label_vi="MỘT PHẦN (METADATA ĐÃ XÁC MINH)",
        summary="Biểu đồ siêu dữ liệu thật (Trang 01–02) đã xác minh; biểu đồ đặc trưng/cụm/PCA đang chạy trên xem trước tổng hợp có cảnh báo.",
        verified_output="outputs/charts/ (Metadata thật) & Plotly UI (Trang 01–10)",
    ),
    PipelineStage(
        step_no=8,
        name="Clustering / Classification",
        status_code="blocked",
        status_label_vi="CHƯA THỂ THỰC HIỆN TRÊN AUDIO THẬT",
        summary="Pipeline K-Means và OVR Classification đã kiểm thử logic, nhưng chưa có bất kỳ mô hình nào được huấn luyện trên MTG-Jamendo.",
        verified_output="models/trained/ TRỐNG (0 mô hình thật)",
    ),
    PipelineStage(
        step_no=9,
        name="Model Evaluation",
        status_code="blocked",
        status_label_vi="CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ",
        summary="Chưa phát sinh điểm F1, Precision, Recall, PR-AUC hay Hamming Loss thực nghiệm do chưa giải mã được âm thanh Pilot.",
        verified_output="Trang 09 giữ cảnh báo MODEL_BLOCKED_FULL",
    ),
    PipelineStage(
        step_no=10,
        name="Research Conclusions",
        status_code="partial",
        status_label_vi="KẾT LUẬN SIÊU DỮ LIỆU / CHỜ AUDIO",
        summary="Chỉ kết luận phần kiểm toán siêu dữ liệu, giấy phép CC và toàn vẹn split-0; chưa kết luận hiệu năng nhận diện âm thanh thật.",
        verified_output="reports/PHASE2_FINAL_REPORT.md, PHASE2_1 & PHASE2_2",
    ),
)
