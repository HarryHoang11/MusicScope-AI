"""Từ điển bản địa hóa tiếng Việt tập trung cho toàn bộ giao diện và báo cáo MusicScope AI."""

from __future__ import annotations

import pandas as pd

# Nhãn điều hướng đa trang trong Sidebar (giữ nguyên tên file Python vật lý pages/*.py)
NAV_PAGES: list[tuple[str, str, str]] = [
    ("app.py", "🏠", "Trang chủ · Trung tâm điều hành"),
    ("pages/01_Overview.py", "📊", "01 · Tổng quan"),
    ("pages/02_Dataset_Explorer.py", "🔍", "02 · Khám phá dữ liệu"),
    ("pages/03_Audio_Features.py", "🎛️", "03 · Đặc trưng âm thanh"),
    ("pages/04_Statistical_Analysis.py", "📐", "04 · Phân tích thống kê"),
    ("pages/05_Correlation_Analysis.py", "🔗", "05 · Phân tích tương quan"),
    ("pages/06_KMeans_Clustering.py", "🧩", "06 · Phân cụm K-Means"),
    ("pages/07_PCA_Analysis.py", "📉", "07 · Phân tích thành phần chính"),
    ("pages/08_Genre_Classification.py", "🏷️", "08 · Phân loại thể loại nhạc"),
    ("pages/09_Model_Evaluation.py", "🎯", "09 · Đánh giá mô hình"),
    ("pages/10_Audio_Analyzer.py", "🎧", "10 · Phân tích tệp âm thanh"),
    ("pages/11_Research_FAQ.py", "📚", "Research & FAQ — Câu hỏi và phương pháp nghiên cứu"),
    ("pages/12_Listener_Trends.py", "📈", "Listener Trends — Phân tích xu hướng và hành vi người nghe"),
    ("pages/13_Music_Similarity.py", "🧬", "Music Similarity — Phân tích độ tương đồng âm nhạc"),
    ("pages/14_Research_Reports.py", "📝", "Research Reports — Báo cáo nghiên cứu tự động"),
    ("pages/15_Linear_Regression.py", "📏", "Linear Regression Analysis — Phân tích Hồi quy Tuyến tính"),
]

STATUS_TEXT: dict[str, str] = {
    "DATA_AVAILABLE": "DỮ LIỆU KHẢ DỤNG",
    "METADATA_VERIFIED": "SIÊU DỮ LIỆU ĐÃ XÁC MINH",
    "METADATA_MISSING": "THIẾU SIÊU DỮ LIỆU",
    "VERIFIED": "ĐÃ XÁC MINH",
    "BLOCKED": "ĐANG BỊ CHẶN",
    "NOT VERIFIED": "CHƯA XÁC MINH",
    "NOT_VERIFIED": "CHƯA XÁC MINH",
    "MISSING": "CHƯA CÓ TỆP",
    "PASS": "ĐẠT KIỂM ĐỊNH",
    "PARTIALLY_RESOLVED": "GIẢI QUYẾT MỘT PHẦN",
    "ACCESS_RESOLVED": "ĐÃ MỞ KHÓA TRUY CẬP",
    "AUDIO_PILOT_BLOCKED": "THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN",
    "MODEL_NOT_TRAINED": "MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN",
    "EVALUATION_NOT_AVAILABLE": "CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ",
    "NO_DATA_AVAILABLE": "HIỆN CHƯA CÓ DỮ LIỆU",
    "LOADING_DATA": "ĐANG TẢI DỮ LIỆU",
    "EXPORT_SUCCESSFUL": "XUẤT DỮ LIỆU THÀNH CÔNG",
    "SPOTIFY_PROHIBITED": "CẤM SỬ DỤNG (ĐÃ DÙNG: 0)",
    "SYNTHETIC_ORIGIN": "DỮ LIỆU MÔ PHỎNG — CHỈ DÙNG CHO KIỂM THỬ VÀ MINH HỌA | DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA) — CHỈ PHỤC VỤ KIỂM THỬ VÀ GIAO DIỆN",
    "SYNTHETIC_BANNER": (
        "DỮ LIỆU MÔ PHỎNG — CHỈ DÙNG CHO KIỂM THỬ VÀ MINH HỌA | "
        "DỮ LIỆU TỔNG HỢP (SYNTHETIC DATA) — CHỈ PHỤC VỤ KIỂM THỬ VÀ GIAO DIỆN. "
        "Các giá trị này được sinh ra riêng để kiểm thử thuật toán và giao diện, KHÔNG phải kết quả MTG-Jamendo thật."
    ),
    "AUDIO_BLOCKED_BANNER": "AUDIO PILOT: BLOCKED — AWAITING OFFICIAL DATA ACCESS",
    "MODEL_BLOCKED_FULL": (
        "MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN | CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ | "
        "LÝ DO: THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN"
    ),
}

COMMON: dict[str, str] = {
    "brand_title": "MusicScope AI",
    "brand_subtitle": "Nền tảng Khoa học Dữ liệu Âm nhạc & Học máy Đa nhãn Độc lập",
    "sidebar_nav_header": "Điều hướng phân tích",
    "sidebar_gov_header": "Quản trị & Nguồn gốc Dữ liệu",
    "sidebar_compliance": (
        "Chỉ dùng cho nghiên cứu học thuật phi thương mại (siêu dữ liệu CC BY-NC-SA 4.0 "
        "kèm giấy phép Creative Commons theo từng bản nhạc). Tuyệt đối không sử dụng nội dung hay đặc trưng Spotify."
    ),
    "banner_dataset": "TRẠNG THÁI DỮ LIỆU",
    "banner_audio": "TRẠNG THÁI AUDIO",
    "banner_ml": "THỰC NGHIỆM HỌC MÁY",
    "banner_spotify": "DỮ LIỆU SPOTIFY",
    "footer_text": (
        "MusicScope AI · Nền tảng Phân tích Dữ liệu Âm thanh & Phân loại Đa nhãn · "
        "Nguồn: MTG-Jamendo (`cafd8e20c2`) · Giao diện Dark-Navy Scientific Analytics"
    ),
    "synth_toggle": "Bật Chế độ Xem trước Dữ liệu Tổng hợp (Chỉ dùng kiểm thử UI & thuật toán)",
    "synth_prompt_info": "Hãy bật **Chế độ Xem trước Dữ liệu Tổng hợp** ở trên để trải nghiệm biểu đồ và thuật toán trên dữ liệu kiểm thử.",
    "blocked_prefix": "Nghiên cứu Audio Thật Đang Bị Chặn",
    "no_fabricated_note": "Hệ thống không lưu trữ hay ngụy tạo bất kỳ đặc trưng âm thanh MTG-Jamendo giả nào.",
    "export_success": "XUẤT DỮ LIỆU THÀNH CÔNG — Tệp CSV và siêu dữ liệu nguồn gốc đã sẵn sàng tải về.",
    "correlation_caution": "Lưu ý khoa học: Tương quan (Correlation) chỉ phản ánh mức độ liên kết, KHÔNG đồng nghĩa với quan hệ nhân quả (Causation).",
}

PAGE_TEXT: dict[str, dict[str, str]] = {
    "home": {
        "page_title": "Trang chủ",
        "hero_title": "MusicScope AI — Nền tảng Phân tích Âm nhạc & Học máy Hiện đại",
        "hero_sub": "Kiểm toán siêu dữ liệu MTG-Jamendo có thể tái lập, trích xuất đặc trưng Librosa độc lập, phân cụm K-Means, PCA và Phân loại Đa nhãn Thể loại.",
    },
    "01": {
        "page_title": "Tổng quan",
        "hero_title": "01 · Tổng quan Dự án & Tập dữ liệu MTG-Jamendo",
        "hero_sub": "Kiểm toán siêu dữ liệu đã xác minh, điều kiện giấy phép Creative Commons, tính toàn vẹn tập chia split-0 và mức độ sẵn sàng nghiên cứu.",
    },
    "02": {
        "page_title": "Khám phá dữ liệu",
        "hero_title": "02 · Khám phá Siêu dữ liệu MTG-Jamendo (Dữ liệu Thật Đã Xác minh)",
        "hero_sub": "Khám phá 55.609 bản nhạc, 3.565 nghệ sĩ, hệ phân loại nhãn, tập chia không trùng nghệ sĩ (split-0) và giấy phép Creative Commons.",
    },
    "03": {
        "page_title": "Đặc trưng âm thanh",
        "hero_title": "03 · Kỹ thuật Đặc trưng Âm thanh Độc lập (Librosa)",
        "hero_sub": "65 đặc trưng tín hiệu độc lập thuộc các nhóm Miền thời gian, Phổ tần, Nhịp điệu, Hòa âm và Cepstral. Tuyệt đối không dùng đặc trưng Spotify.",
    },
    "04": {
        "page_title": "Phân tích thống kê",
        "hero_title": "04 · Phân tích Thống kê Mô tả & Suy diễn",
        "hero_sub": "Thống kê tóm tắt (Trung bình, Trung vị, Yếu vị, Độ lệch chuẩn, Phương sai, Tứ phân vị, IQR, Độ lệch, Độ nhọn, Ngoại lai) và kiểm định phi tham số.",
    },
    "05": {
        "page_title": "Phân tích tương quan",
        "hero_title": "05 · Phân tích Tương quan (Pearson, Spearman & Hiệu chỉnh BH-FDR)",
        "hero_sub": "Đo lường liên kết tuyến tính và đơn điệu với khoảng tin cậy 95%, kích thước ảnh hưởng và kiểm soát tỷ lệ phát hiện sai Benjamini–Hochberg FDR.",
    },
    "06": {
        "page_title": "Phân cụm K-Means",
        "hero_title": "06 · Phân cụm Âm thanh Không giám sát K-Means",
        "hero_sub": "Phân cụm thuần túy theo đặc trưng âm thanh với khảo sát Khuỷu tay (Elbow) & Silhouette, hồ sơ tâm cụm và đối chiếu hậu nghiệm theo thể loại.",
    },
    "07": {
        "page_title": "Phân tích thành phần chính",
        "hero_title": "07 · Phân tích Thành phần Chính (PCA) & Nén Không gian Đặc trưng",
        "hero_sub": "Khớp bộ chuẩn hóa StandardScaler + PCA hoàn toàn trên tập huấn luyện (train), biểu đồ Scree, không gian 2D/3D, trọng số tải (Loadings) và so sánh trước/sau PCA.",
    },
    "08": {
        "page_title": "Phân loại thể loại nhạc",
        "hero_title": "08 · Phân loại Đa nhãn Thể loại Nhạc (Multi-label Classification)",
        "hero_sub": "So sánh mô hình One-vs-Rest (OVR) trên tập chia không trùng nghệ sĩ, tinh chỉnh ngưỡng quyết định trên validation và đánh giá chuẩn trên tập test.",
    },
    "09": {
        "page_title": "Đánh giá mô hình",
        "hero_title": "09 · Đánh giá Mô hình Đa nhãn & Phân tích Lỗi",
        "hero_sub": "Điểm F1 (Micro/Macro/Weighted), Hamming Loss, Độ chính xác khớp toàn tập nhãn (Subset Accuracy), ma trận nhầm lẫn từng thể loại, đường cong PR và độ nhạy ngưỡng.",
    },
    "10": {
        "page_title": "Phân tích tệp âm thanh",
        "hero_title": "10 · Bộ Phân tích Tệp Âm thanh Tức thời (Librosa DSP)",
        "hero_sub": "Tải lên tệp âm thanh cục bộ (.wav, .mp3, .flac, .ogg <= 50 MB) để trực quan hóa tức thời Dạng sóng, Phổ Mel, MFCC và 65 đặc trưng âm thanh. Tệp tải lên được xóa ngay sau xử lý.",
    },
    "11": {
        "page_title": "Research & FAQ",
        "hero_title": "Research & FAQ — Câu hỏi Nghiên cứu, Phương pháp & Nguồn Dữ liệu",
        "hero_sub": "Hỏi đáp Định tính & Định lượng kèm công thức minh bạch, kiểm toán nguồn MTG-Jamendo, quyền giấy phép, trạng thái truy cập audio và quy trình nghiên cứu khoa học.",
    },
    "12": {
        "page_title": "Listener Trends",
        "hero_title": "Listener Trends — Phân tích Xu hướng & Hành vi Người nghe",
        "hero_sub": "Tách biệt siêu dữ liệu MTG-Jamendo với khảo sát tự nguyện ẩn danh và nhật ký phiên nghe hợp lệ theo nguyên tắc Privacy by Design (Không thu thập PII, không Spotify).",
    },
    "13": {
        "page_title": "Music Similarity",
        "hero_title": "Music Similarity — Phân tích Độ tương đồng Âm nhạc",
        "hero_sub": "Tính toán khoảng cách Cosine, Euclidean, Manhattan và Mahalanobis trên không gian đặc trưng chuẩn hóa fit theo tập Train, kèm PCA 2D, Heatmap cục bộ và Radar trực quan (tách biệt rõ phân tích siêu dữ liệu với mẫu 65 đặc trưng tổng hợp).",
    },
    "14": {
        "page_title": "Research Reports",
        "hero_title": "Research Reports — Tự động hóa Báo cáo & Quy trình Nghiên cứu",
        "hero_sub": "Sinh 7 loại báo cáo học thuật chuẩn tái lập (Markdown, HTML, PDF đa trang có biểu đồ, CSV, JSON) kèm kiểm toán provenance SHA-256 và pipeline nghiên cứu 10 bước kích hoạt theo yêu cầu.",
    },
    "15": {
        "page_title": "Linear Regression Analysis",
        "hero_title": "15 · Linear Regression Analysis — Phân tích Hồi quy Tuyến tính (y = ax + b)",
        "hero_sub": "Mô hình hóa liên kết tuyến tính đơn biến trên đặc trưng âm thanh hoặc siêu dữ liệu đã xác minh (Exploratory / Train-Test OLS), kèm phân tích phần dư và cảnh báo ngoại suy.",
    },
}

FEATURE_GROUP_VI: dict[str, str] = {
    "Rhythm": "Nhịp điệu",
    "Time-domain": "Miền thời gian",
    "Spectral": "Phổ tần",
    "Cepstral": "Cepstral (MFCC)",
    "Harmonic": "Hòa âm (Chroma)",
}

EFFECT_SIZE_VI: dict[str, str] = {
    "strong": "Mạnh",
    "moderate": "Trung bình",
    "weak": "Yếu",
    "negligible": "Không đáng kể",
}

METRIC_LABELS: dict[str, str] = {
    "micro_f1": "Điểm F1 Micro",
    "macro_f1": "Điểm F1 Macro",
    "weighted_f1": "Điểm F1 có trọng số",
    "micro_precision": "Độ chính xác dự đoán (Micro Precision)",
    "micro_recall": "Độ bao phủ (Micro Recall)",
    "macro_precision": "Độ chính xác dự đoán (Macro Precision)",
    "macro_recall": "Độ bao phủ (Macro Recall)",
    "hamming_loss": "Tổn thất Hamming",
    "subset_accuracy": "Độ chính xác khớp toàn tập nhãn",
}

# Ánh xạ tên cột chỉ dùng ở TẦNG HIỂN THỊ (Bảng Streamlit), tuyệt đối giữ nguyên schema gốc trong DataFrame/Parquet/CSV
COLUMN_DISPLAY_MAP: dict[str, str] = {
    "name": "Tên đặc trưng",
    "group": "Nhóm đặc trưng",
    "meaning": "Ý nghĩa âm học",
    "unit": "Đơn vị",
    "method": "Phương pháp tính (Librosa)",
    "sample_rate_hz": "Tần số lấy mẫu (Hz)",
    "frame_length": "Độ dài khung FFT",
    "hop_length": "Bước nhảy khung (Hop)",
    "software_version": "Phiên bản thư viện",
    "extracted_value": "Giá trị trích xuất",
    "feature": "Đặc trưng",
    "count": "Kích thước mẫu",
    "missing_count": "Giá trị bị thiếu",
    "mean": "Giá trị trung bình",
    "median": "Trung vị",
    "mode_approx": "Yếu vị xấp xỉ",
    "std": "Độ lệch chuẩn",
    "variance": "Phương sai",
    "min": "Giá trị nhỏ nhất",
    "q25": "Tứ phân vị 25% (Q1)",
    "q75": "Tứ phân vị 75% (Q3)",
    "max": "Giá trị lớn nhất",
    "iqr": "Khoảng tứ phân vị (IQR)",
    "skewness": "Độ lệch phân bố (Skewness)",
    "kurtosis": "Độ nhọn phân bố (Kurtosis)",
    "outlier_count_iqr": "Số ngoại lai (IQR)",
    "outlier_pct_iqr": "Tỷ lệ ngoại lai (%)",
    "test": "Kiểm định thống kê",
    "n": "Kích thước mẫu (n)",
    "statistic": "Giá trị thống kê",
    "p_value": "Giá trị p (gốc)",
    "reject_normality_at_alpha": "Bác bỏ phân bố chuẩn (α=0.05)",
    "note": "Ghi chú khoa học",
    "feature_a": "Đặc trưng A",
    "feature_b": "Đặc trưng B",
    "method_corr": "Phương pháp tương quan",
    "correlation": "Hệ số tương quan (r / ρ)",
    "abs_correlation": "Độ lớn |r / ρ|",
    "effect_size": "Mức độ ảnh hưởng",
    "ci_95_low": "Khoảng tin cậy 95% (Dưới)",
    "ci_95_high": "Khoảng tin cậy 95% (Trên)",
    "adjusted_p_value_fdr_bh": "Giá trị q hiệu chỉnh (BH-FDR)",
    "significant_fdr_bh": "Ý nghĩa thống kê sau FDR",
    "model": "Mô hình",
    "micro_precision": "Độ chính xác Micro",
    "micro_recall": "Độ bao phủ Micro",
    "micro_f1": "Điểm F1 Micro",
    "macro_precision": "Độ chính xác Macro",
    "macro_recall": "Độ bao phủ Macro",
    "macro_f1": "Điểm F1 Macro",
    "weighted_f1": "Điểm F1 có trọng số",
    "hamming_loss": "Tổn thất Hamming",
    "subset_accuracy": "Khớp toàn tập nhãn",
    "label": "Thể loại nhạc",
    "support": "Số mẫu thực tế",
    "predicted_positives": "Số mẫu dự đoán dương",
    "precision": "Độ chính xác dự đoán (Precision)",
    "recall": "Độ bao phủ (Recall)",
    "f1": "Điểm F1",
    "average_precision": "PR-AUC (AP)",
    "tn": "Âm tính đúng (TN)",
    "fp": "Dương tính giả (FP)",
    "fn": "Âm tính giả (FN)",
    "tp": "Dương tính đúng (TP)",
    "n_features_full": "Số đặc trưng gốc",
    "n_components_pca": "Số thành phần PCA (PC)",
    "pca_retained_variance": "Tỷ lệ phương sai giữ lại",
    "full_silhouette": "Silhouette (Không gian gốc)",
    "pca_silhouette": "Silhouette (Sau PCA)",
    "full_davies_bouldin": "Davies-Bouldin (Không gian gốc)",
    "pca_davies_bouldin": "Davies-Bouldin (Sau PCA)",
    "partition_agreement_ari": "Độ đồng thuận cụm (ARI)",
    "fit_seconds_full": "Thời gian chạy gốc (giây)",
    "fit_seconds_pca": "Thời gian chạy PCA (giây)",
    "cluster": "Cụm",
    "track_count": "Số lượng bản nhạc",
    "share_pct": "Tỷ lệ (%)",
}


UI_STATUS_CATALOG: dict[str, dict[str, str]] = {
    "AVAILABLE": {
        "vi": "Sẵn sàng",
        "en": "Available",
        "level": "success",
        "detail_vi": "Dữ liệu hoặc thành phần đã được kiểm định đầy đủ và sẵn sàng sử dụng.",
        "detail_en": "Verified data or component is ready for analysis.",
    },
    "INTERNAL_POC_ONLY": {
        "vi": "Mô hình thử nghiệm nội bộ",
        "en": "Internal POC Only",
        "level": "poc",
        "detail_vi": "Chỉ dùng nghiên cứu thử nghiệm nội bộ (INTERNAL_POC_ONLY), chưa đạt chuẩn triển khai sản xuất.",
        "detail_en": "Restricted to internal proof-of-concept research, not approved for production deployment.",
    },
    "METADATA_ONLY": {
        "vi": "Chỉ có metadata",
        "en": "Metadata Only",
        "level": "info",
        "detail_vi": "Chỉ phân tích trên siêu dữ liệu danh mục đã xác minh, không phải tín hiệu âm thanh thô.",
        "detail_en": "Analysis runs strictly on verified catalog metadata rather than decoded audio waveforms.",
    },
    "AUDIO_MISSING": {
        "vi": "Chưa có dữ liệu âm thanh",
        "en": "Audio Missing",
        "level": "warning",
        "detail_vi": "Chưa có tệp âm thanh gốc cục bộ để trích xuất đặc trưng waveform.",
        "detail_en": "Local raw audio files are absent for waveform feature extraction.",
    },
    "EXTRACTION_PENDING": {
        "vi": "Chưa hoàn tất trích xuất",
        "en": "Extraction Pending",
        "level": "info",
        "detail_vi": "Chưa hoàn tất trích xuất đặc trưng âm thanh trên tệp âm thanh đã xác minh.",
        "detail_en": "Audio feature extraction from verified waveforms has not finished.",
    },
    "BLOCKED_BY_LICENSE": {
        "vi": "Chưa xác minh quyền sử dụng",
        "en": "License Review Pending",
        "level": "warning",
        "detail_vi": "Tài nguyên đang được giữ lại do ràng buộc giấy phép hoặc chưa đủ điều kiện tái phân phối.",
        "detail_en": "Resource is held due to unresolved license constraints or redistribution restrictions.",
    },
    "VALIDATION_FAILED": {
        "vi": "Dữ liệu chưa vượt qua kiểm định",
        "en": "Validation Failed",
        "level": "error",
        "detail_vi": "Dữ liệu hoặc tệp đầu vào không đạt yêu cầu kiểm định toàn vẹn.",
        "detail_en": "Input artifact failed integrity or schema validation checks.",
    },
    "NOT_TRAINED": {
        "vi": "Chưa huấn luyện",
        "en": "Not Trained",
        "level": "info",
        "detail_vi": "Chưa huấn luyện mô hình sản xuất trên âm thanh đa nhãn đã xác minh.",
        "detail_en": "No production multi-label audio model has been trained yet.",
    },
    "NOT_AVAILABLE": {
        "vi": "Chưa khả dụng",
        "en": "Not Available",
        "level": "info",
        "detail_vi": "Thành phần tùy chọn hiện chưa được kích hoạt trong môi trường thực thi này.",
        "detail_en": "Optional component or capability is not available in the active runtime.",
    },
    "SYNTHETIC_ONLY": {
        "vi": "Chỉ có dữ liệu mô phỏng",
        "en": "Synthetic Data Only",
        "level": "warning",
        "detail_vi": "Dữ liệu mô phỏng cô lập, chỉ dùng minh họa giao diện và kiểm thử thuật toán.",
        "detail_en": "Isolated synthetic fixture strictly for UI demonstration and testing.",
    },
    "PARTIALLY_RESOLVED": {
        "vi": "Đã xử lý một phần",
        "en": "Partially Resolved",
        "level": "info",
        "detail_vi": "Một phần quy trình dữ liệu đã hoàn tất kiểm định; các phần còn lại đang chờ bổ sung dữ liệu.",
        "detail_en": "Part of the pipeline is verified while remaining inputs await data access.",
    },
}

_STATUS_ALIAS_MAP: dict[str, str] = {
    "AVAILABLE": "AVAILABLE",
    "VERIFIED": "AVAILABLE",
    "PASS": "AVAILABLE",
    "ACCESS_RESOLVED": "AVAILABLE",
    "METADATA_VERIFIED": "AVAILABLE",
    "DATA_AVAILABLE": "AVAILABLE",
    "INTERNAL_POC_ONLY": "INTERNAL_POC_ONLY",
    "REAL_INTERNAL_POC_ONLY": "INTERNAL_POC_ONLY",
    "REAL_AUDIO_FEATURES_INTERNAL_POC_ONLY": "INTERNAL_POC_ONLY",
    "METADATA_ONLY": "METADATA_ONLY",
    "METADATA_ONLY_VERIFIED": "METADATA_ONLY",
    "METADATA-BASED ANALYSIS — NOT REAL AUDIO ANALYSIS": "METADATA_ONLY",
    "AUDIO_MISSING": "AUDIO_MISSING",
    "AUDIO_NOT_AVAILABLE": "AUDIO_MISSING",
    "BLOCKED_NO_REAL_AUDIO": "AUDIO_MISSING",
    "REAL AUDIO FEATURES NOT AVAILABLE": "AUDIO_MISSING",
    "MISSING": "AUDIO_MISSING",
    "METADATA_VERIFIED_AUDIO_BLOCKED": "AUDIO_MISSING",
    "METADATA_VERIFIED_AUDIO_MISSING": "AUDIO_MISSING",
    "EXTRACTION_PENDING": "EXTRACTION_PENDING",
    "PENDING_AUDIO_CHECK": "EXTRACTION_PENDING",
    "REAL_PRECOMPUTED_FEATURES_AUDIO_MISSING": "EXTRACTION_PENDING",
    "BLOCKED_BY_LICENSE": "BLOCKED_BY_LICENSE",
    "RIGHTS_CONFLICT_HOLD": "BLOCKED_BY_LICENSE",
    "HOLD": "BLOCKED_BY_LICENSE",
    "BLOCKED": "BLOCKED_BY_LICENSE",
    "HOLD_PENDING_AUDIO_AND_RIGHTS_REVIEW": "BLOCKED_BY_LICENSE",
    "VALIDATION_FAILED": "VALIDATION_FAILED",
    "FAIL_SOUNDFILE_DECODE": "VALIDATION_FAILED",
    "NOT VERIFIED": "VALIDATION_FAILED",
    "NOT_VERIFIED": "VALIDATION_FAILED",
    "NOT_TRAINED": "NOT_TRAINED",
    "MODEL_NOT_TRAINED": "NOT_TRAINED",
    "NOT_AVAILABLE": "NOT_AVAILABLE",
    "MODEL_NOT_PACKAGED": "NOT_AVAILABLE",
    "MODEL_NOT_AVAILABLE": "NOT_AVAILABLE",
    "EVALUATION_NOT_AVAILABLE": "NOT_AVAILABLE",
    "DEPENDENCY_UNAVAILABLE": "NOT_AVAILABLE",
    "NO_DATA_AVAILABLE": "NOT_AVAILABLE",
    "SYNTHETIC_ONLY": "SYNTHETIC_ONLY",
    "SYNTHETIC_DEMO": "SYNTHETIC_ONLY",
    "SYNTHETIC DATA": "SYNTHETIC_ONLY",
    "SYNTHETIC DATA — NOT VALID FOR EMPIRICAL RESEARCH CONCLUSIONS": "SYNTHETIC_ONLY",
    "INSUFFICIENT REAL LISTENER DATA": "SYNTHETIC_ONLY",
    "PARTIALLY_RESOLVED": "PARTIALLY_RESOLVED",
}


def get_ui_status_meta(raw_status: str, lang: str = "vi") -> dict[str, str]:
    """Chuẩn hóa mọi mã trạng thái kỹ thuật nội bộ thành nhãn, mức cảnh báo và mô tả dễ hiểu."""
    norm_raw = str(raw_status or "").strip()
    upper_raw = norm_raw.upper()
    canonical = _STATUS_ALIAS_MAP.get(upper_raw) or _STATUS_ALIAS_MAP.get(upper_raw.replace(" ", "_"))
    if canonical is None:
        if "SYNTHETIC" in upper_raw:
            canonical = "SYNTHETIC_ONLY"
        elif "POC" in upper_raw:
            canonical = "INTERNAL_POC_ONLY"
        elif "METADATA" in upper_raw and "AUDIO" not in upper_raw:
            canonical = "METADATA_ONLY"
        elif "BLOCKED" in upper_raw or "HOLD" in upper_raw:
            canonical = "BLOCKED_BY_LICENSE"
        elif "AUDIO" in upper_raw and ("MISSING" in upper_raw or "NOT AVAILABLE" in upper_raw):
            canonical = "AUDIO_MISSING"
        else:
            canonical = "NOT_AVAILABLE"
    entry = UI_STATUS_CATALOG[canonical]
    use_lang = "en" if str(lang).lower().startswith("en") else "vi"
    return {
        "canonical_code": canonical,
        "label": entry[use_lang],
        "level": entry["level"],
        "detail": entry[f"detail_{use_lang}"],
    }


def translate_runtime_status(raw_status: str, lang: str = "vi") -> str:
    """Dịch chuỗi mã trạng thái kỹ thuật nội bộ sang nhãn hiển thị nhất quán."""
    raw = str(raw_status or "").strip()
    key = raw.upper().replace(" ", "_")
    if lang == "vi" and key in STATUS_TEXT:
        return STATUS_TEXT[key]
    if raw == "MTG_JAMENDO_VERIFIED_PILOT":
        return "Dữ liệu Pilot MTG-Jamendo đã xác minh" if lang == "vi" else "Verified MTG-Jamendo Audio Pilot"
    if raw == "BLOCKED_NO_REAL_AUDIO":
        return STATUS_TEXT["AUDIO_PILOT_BLOCKED"] if lang == "vi" else get_ui_status_meta("AUDIO_MISSING", "en")["label"]
    if "SYNTHETIC" in key:
        return STATUS_TEXT["SYNTHETIC_ORIGIN"] if lang == "vi" else get_ui_status_meta("SYNTHETIC_ONLY", "en")["label"]
    return get_ui_status_meta(raw, lang=lang)["label"]


def rename_columns_for_display(df: pd.DataFrame) -> pd.DataFrame:
    """Trả về bản sao DataFrame đã đổi tên cột hiển thị tiếng Việt, bảo toàn dữ liệu gốc."""
    out = df.copy()
    rename_map = {col: COLUMN_DISPLAY_MAP[col] for col in out.columns if col in COLUMN_DISPLAY_MAP}
    if "effect_size" in out.columns:
        out["effect_size"] = out["effect_size"].map(lambda x: EFFECT_SIZE_VI.get(str(x), str(x)))
    if "group" in out.columns:
        out["group"] = out["group"].map(lambda x: FEATURE_GROUP_VI.get(str(x), str(x)))
    return out.rename(columns=rename_map)


FEATURE_UNIT_VI: dict[str, str] = {
    "BPM": "nhịp/phút (BPM)",
    "relative": "đơn vị tương đối",
    "amplitude": "biên độ",
    "ratio/frame": "tỷ lệ/khung",
    "Hz": "Hz",
    "dB": "dB",
    "log-energy": "năng lượng logarit",
    "normalized energy": "năng lượng chuẩn hóa",
}


def _translate_feature_meaning(name: str, fallback: str) -> str:
    direct = {
        "tempo_bpm": "Nhịp độ ước lượng (BPM)",
        "onset_strength_mean": "Trung bình cường độ khởi phát dòng phổ (Onset Strength)",
        "onset_strength_std": "Độ lệch chuẩn cường độ khởi phát dòng phổ",
        "rms_mean": "Trung bình năng lượng hiệu dụng RMS",
        "rms_std": "Độ lệch chuẩn năng lượng hiệu dụng RMS",
        "zcr_mean": "Trung bình tỷ lệ điểm cắt qua trục 0 (ZCR)",
        "zcr_std": "Độ lệch chuẩn tỷ lệ điểm cắt qua trục 0",
        "spectral_centroid_mean": "Trung bình trọng tâm phổ (độ sáng âm sắc)",
        "spectral_centroid_std": "Độ lệch chuẩn trọng tâm phổ",
        "spectral_bandwidth_mean": "Trung bình độ rộng băng thông phổ",
        "spectral_bandwidth_std": "Độ lệch chuẩn độ rộng băng thông phổ",
        "spectral_rolloff_mean": "Trung bình tần số suy giảm phổ 85%",
        "spectral_rolloff_std": "Độ lệch chuẩn tần số suy giảm phổ",
        "spectral_contrast_mean": "Trung bình độ tương phản phổ đỉnh-đáy",
        "spectral_contrast_std": "Độ lệch chuẩn độ tương phản phổ qua các dải",
    }
    if name in direct:
        return direct[name]
    if name.startswith("mfcc_"):
        idx = name.split("_")[1]
        stat_lbl = "Trung bình" if name.endswith("_mean") else "Độ lệch chuẩn"
        return f"{stat_lbl} hệ số cepstral tần số Mel (MFCC) thứ {int(idx)}"
    if name.startswith("chroma_"):
        idx = name.split("_")[1]
        stat_lbl = "Trung bình" if name.endswith("_mean") else "Độ lệch chuẩn"
        return f"{stat_lbl} năng lượng hòa âm (Chroma) bậc cao độ {int(idx)}"
    return fallback


def format_feature_catalog_vi(catalog_df: pd.DataFrame) -> pd.DataFrame:
    """Bổ sung mô tả ý nghĩa âm học, đơn vị và nhóm đặc trưng tiếng Việt cho bảng danh mục."""
    df = catalog_df.copy()
    if "name" in df.columns and "meaning" in df.columns:
        df["meaning"] = [
            _translate_feature_meaning(str(n), str(m))
            for n, m in zip(df["name"], df["meaning"])
        ]
    if "unit" in df.columns:
        df["unit"] = df["unit"].map(lambda u: FEATURE_UNIT_VI.get(str(u), str(u)))
    return rename_columns_for_display(df)
