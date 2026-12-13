"""A short defense guide based only on audited metrics."""
from src.common import ROOT
from src.evaluation.report_v2 import number, pct, points
from src.retrieval.pipeline import OUTPUT, RUN, METHODS, read_json


def interval(metric, percent=False):
    lo, hi = metric["ci95"]
    fmt = points if percent else lambda x: number(x, True)
    verdict = ("toàn bộ khoảng trên 0" if lo > 0 else
               "toàn bộ khoảng dưới 0" if hi < 0 else "khoảng chứa 0")
    return f"{fmt(metric['delta'])} (KTC 95% từ {fmt(lo)} đến {fmt(hi)}, {verdict})"


def main():
    audit = read_json(OUTPUT / "audit.json")
    test = {r["experiment"]:r for r in read_json(OUTPUT / "test/comparison.json")}
    pairs = read_json(OUTPUT / "paired.json")["comparisons"]
    selected = audit["recommended"]
    n = audit["test"]
    top = test[selected]
    lines = [
        "# IT5411 · Bảo vệ kết quả huấn luyện 20 epoch",
        "",
        f"**{selected} · {METHODS[selected].name}** được chọn bằng MRR@100 validation. "
        f"Trên {n} câu test nội bộ, cấu hình này đạt MRR@100 {number(top['MRR@100'])}, "
        f"Recall@10 {pct(top['Recall@10'])}, có {round(top['Hit@1']*n)} câu tìm đúng đoạn ở vị trí đầu tiên.",
        "",
        "[Mở báo cáo HTML](reports/ket_qua_v2.html) · [Xem số liệu đầy đủ](results/v2/test/comparison.csv) · "
        "[Lịch sử MiniLM](checkpoints/v2/dense/epochs.json) · [Lịch sử Cross-Encoder](checkpoints/v2/cross/epochs.json)",
        "",
        "## Vì sao cần mẫu âm cùng bài?",
        "",
        f"Trên {audit['validation']} câu validation, MiniLM gốc đưa đúng bài Wikipedia lên đầu "
        f"{audit['val_top1_article']} lần nhưng chỉ {audit['val_top1_positive']} lần có đoạn được gán nhãn ở hạng 1. "
        "Nhóm dùng cả đoạn dễ nhầm trong cùng bài và đoạn ở bài khác. "
        "MiniLM học phân biệt tối đa 36 ứng viên mỗi batch. Cross-Encoder học xếp 1 đoạn dương trên 3 đoạn âm.",
        "",
        "## Chọn trọng số theo validation",
        "",
        "| Mô hình | Epoch đã chạy | Epoch chọn | MRR val tốt nhất | MRR val ở epoch 20 |",
        "|---|---:|---:|---:|---:|"]
    for stage, title in [("dense","MiniLM"), ("cross","Cross-Encoder")]:
        meta = read_json(RUN / stage / "selection.json")
        history = read_json(RUN / stage / "epochs.json")
        lines.append(f"| {title} | {len(history)} | {meta['selected_epoch']} | "
                     f"{number(meta['validation_mrr'])} | "
                     f"{number(history[-1]['validation']['MRR@100'])} |")
    lines.extend(["", "Mỗi mô hình chạy 20 epoch cộng dồn trong ba giai đoạn. Khi đổi giai đoạn, nhóm nạp lại "
                  "trọng số tốt nhất, tạo lại AdamW và hạ learning rate. Chọn checkpoint theo MRR@100 validation. "
                  "Số epoch tăng không bảo đảm điểm tăng. Mức chênh lệch còn chịu ảnh hưởng của lịch học và cách xoay đoạn âm.",
                  "", "## Phần nào đến từ fine-tuning?", "",
                  f"Chỉ xét MiniLM, số câu có đoạn đúng ở hạng 1 tăng từ {round(n*test['E2']['Hit@1'])}/{n} "
                  f"lên {round(n*test['E7']['Hit@1'])}/{n}.", ""])
    for key, title in [("E7-E2","MiniLM truy xuất trực tiếp"),
                       ("E9-E8","Cross-Encoder trên top 40 của E2"), ("E11-E10","Cross-Encoder trên top 40 của E7"),
                       ("E11-E8","Fine-tune cả hai tầng"), ("E13-E15","Hai tầng cùng dùng thêm vị trí và độ dài")]:
        pair = pairs[key]
        a, b = pair["after"], pair["before"]
        lines.extend([f"### {title} ({b} → {a})", "",
                      f"- MRR@100 từ {number(test[b]['MRR@100'])} đến {number(test[a]['MRR@100'])}. "
                      f"Chênh lệch {interval(pair['metrics']['MRR@100'])}.",
                      f"- Recall@10 từ {pct(test[b]['Recall@10'])} đến {pct(test[a]['Recall@10'])}. "
                      f"Chênh lệch tính theo điểm phần trăm {interval(pair['metrics']['Recall@10'], True)}.",
                      f"- Đoạn dương đầu tiên tăng hạng ở {pair['improved']} câu, giữ hạng ở {pair['tied']} câu "
                      f"và giảm hạng ở {pair['worse']} câu.", ""])
    lines.extend(["## Khi được hỏi về độ tin cậy", "",
                  "Mức thay đổi được đo theo từng câu, lấy mẫu lại theo bài Wikipedia 10.000 lần. "
                  "Nếu khoảng tin cậy chứa 0, chỉ trình bày chênh lệch quan sát được. "
                  "Các so sánh có tính thăm dò, chưa hiệu chỉnh cho nhiều phép thử. Chỉ chạy một seed huấn luyện. "
                  "Tập kiểm thử nội bộ đã được sử dụng nhiều lần. Không dùng điểm test để chọn epoch. "
                  "Cần một mẫu độc lập mới để xác nhận khả năng tổng quát hóa. Nhãn long answer có thể bỏ sót đoạn đúng.", "",
                  "## Trình diễn trên lớp", "",
                  "Chạy demo theo [README](README.md), chọn E7 để so với E2. "
                  "Mở ví dụ đầu tiên và ví dụ thứ hai trong báo cáo để minh họa cả tăng và giảm hạng. "
                  "Chuyển sang E11 để so với E10 trên cùng danh sách ứng viên. "
                  "Không gán toàn bộ chênh lệch giữa E2 và hệ thống cuối cho fine-tune MiniLM."])
    (ROOT / "STATUS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
