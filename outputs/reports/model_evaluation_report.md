# MusicScope AI — Báo cáo Huấn luyện & Đánh giá Phân loại Đa nhãn

- **Thời điểm tạo (UTC):** `2026-11-28T08:09:27.940513+00:00`

```text
MÔ HÌNH CHƯA ĐƯỢC HUẤN LUYỆN | CHƯA CÓ KẾT QUẢ ĐÁNH GIÁ | LÝ DO: THỬ NGHIỆM AUDIO ĐANG BỊ CHẶN
```

## Quy trình Đã Sẵn sàng cho Dữ liệu Thật
- Khớp từ vựng nhãn chỉ từ tập `train` (`MultiLabelBinarizer`), huấn luyện `DummyPriorBaseline`, `LogisticRegression_OVR`, `RandomForest_OVR`, `LinearSVC_Calibrated_OVR`.
- Tinh chỉnh ngưỡng theo nhãn trên tập `validation`; đánh giá duy nhất một lần trên tập `test` với Điểm F1 Micro/Macro/Weighted, Precision, Recall, Hamming Loss, Subset Accuracy, Ma trận nhầm lẫn và Đường cong PR.
