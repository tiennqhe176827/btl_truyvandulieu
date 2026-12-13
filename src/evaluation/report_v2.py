"""Offline Vietnamese classroom report generated exclusively from verified runs."""
from html import escape
from src.common import ROOT, file_hash, read_jsonl
from src.retrieval.pipeline import METHODS, RUN, OUTPUT, read_json


def number(x, sign=False):
    return format(x, "+.4f" if sign else ".4f").replace(".", ",")


def pct(x):
    return f"{x * 100:.2f}%".replace(".", ",")


def points(x):
    return f"{100*x:+.2f}".replace(".", ",")


def comparison(pair, metric):
    v = pair["metrics"][metric]
    lo, hi = v["ci95"]
    fmt = points if metric != "MRR@100" else lambda n: number(n, True)
    suffix = " đpt" if metric != "MRR@100" else ""
    return f"<b>{fmt(v['delta'])}{suffix}</b><small>[{fmt(lo)} … {fmt(hi)}]</small>"


def train_section(name, title):
    history = read_json(RUN / name / "epochs.json")
    meta = read_json(RUN / name / "selection.json")
    selected = meta["selected_epoch"]
    restart = meta["restart"]
    rows = []
    for h in history:
        m = h["validation"]
        flag = " class=chosen" if h["epoch"] == selected else ""
        rows.append(f"""<tr{flag}><td>{h['epoch']}</td><td>{h['updates']}</td><td>{number(h['loss'])}</td>
                        <td>{number(m['MRR@100'])}</td><td>{pct(m['Recall@10'])}</td></tr>""")
    return f"""<article><h3>{title}</h3><p>Chọn epoch <b>{selected}/{len(history)}</b>
    · {meta['updates']} lần cập nhật · {meta['seconds']/60:.1f} phút</p>
    <p>Sau epoch {restart['after_epoch']}, nạp lại trọng số của epoch {restart['from_epoch']}.
    MRR cao nhất trên validation là {number(meta['validation_mrr'])}.</p>
    <table><thead><tr><th>Epoch</th><th>Bước</th><th>Loss</th><th>MRR</th><th>Recall@10</th></tr></thead>
    <tbody>{''.join(rows)}</tbody></table></article>"""


def main():
    audit = read_json(OUTPUT / "audit.json")
    if audit["status"] != "passed" or any(file_hash(OUTPUT / s / "comparison.json") != sha
                                            for s, sha in audit["hashes"].items()):
        raise ValueError("Re-run audit before reporting")
    rows = {r["experiment"]: r for r in read_json(OUTPUT / "test/comparison.json")}
    val = {r["experiment"]: r for r in read_json(OUTPUT / "validation/comparison.json")}
    pairs = read_json(OUTPUT / "paired.json")["comparisons"]
    selected = audit["recommended"]
    selection = read_json(OUTPUT / "selection.json")
    n = audit["test"]
    report = ROOT / "reports/ket_qua_v2.html"
    base, new = rows["E2"], rows["E7"]
    gain = pairs["E7-E2"]
    results = []
    for code, r in rows.items():
        flag = " class=chosen" if code == selected else ""
        results.append(f"""<tr{flag}><td><b>{code}</b>　{escape(r['method'])}</td>
            <td>{number(val[code]['MRR@100'])}</td><td>{number(r['MRR@100'])}</td>
            <td>{pct(r['Recall@10'])}</td><td>{round(n*r['Hit@1'])}/{n}</td>
            <td>{pct(r['Hit@10'])}</td><td>{number(r['nDCG@10'])}</td><td>{number(r['MAP@100'])}</td></tr>""")
    tests = []
    for key, pair in pairs.items():
        tests.append(f"""<tr><td>{pair['before']} → {pair['after']}</td>
            <td>{comparison(pair,'MRR@100')}</td><td>{comparison(pair,'Recall@10')}</td>
            <td>{comparison(pair,'Hit@1')}</td>
            <td>{pair['improved']} / {pair['tied']} / {pair['worse']}</td></tr>""")
    examples = read_json(OUTPUT / "examples.json")
    wanted = {x[k] for x in examples for k in ("first_before", "first_after")}
    corpus = {p["passage_id"]:p for p in read_jsonl(ROOT / "data/processed/corpus.jsonl") if p["passage_id"] in wanted}
    cases = []
    for x in examples:
        views = []
        for side in ("before", "after"):
            p = corpus[x["first_" + side]]
            rank = x["rank_" + side]
            label = str(rank) if rank <= 100 else "ngoài top 100"
            views.append(f"""<div><h3>{x[side]} · Đoạn có nhãn đầu tiên ở hạng {label}</h3>
                <b>Top 1 · {escape(p['title'])}</b><p>{escape(p['text'])}</p></div>""")
        arrow = "Tăng hạng" if x["rank_after"] < x["rank_before"] else "Giảm hạng"
        cases.append(f"""<details><summary>{x['before']} → {x['after']} · {arrow}　{escape(x['query'])}</summary>
                     <div class=cols>{''.join(views)}</div></details>""")
    mining = read_json(OUTPUT / "mining.json")
    ce = pairs["E11-E10"]["metrics"]["MRR@100"]
    def bars(key, fmt):
        output = []
        for code in dict.fromkeys(["E2","E7","E11",selected]):
            value = rows[code][key]
            output.append(f'<div class=bar><b>{code}</b><div><i style="width:{value*100:.3f}%"></i></div><b>{fmt(value)}</b></div>')
        return "".join(output)
    body = f"""
    <header><div class=kicker>IT5411　/　NATURAL QUESTIONS　/　20 EPOCH</div>
    <h1>Fine-tuning giúp tìm đúng đoạn văn đến đâu?</h1>
    <p>{audit['train']} câu huấn luyện　·　{audit['validation']} câu validation　·　{n} câu test nội bộ　·　{audit['passages']:,} đoạn văn</p></header>
    <section><h2>01　Tác động của fine-tuning</h2>
    <p class=lead>Giữ nguyên corpus và cách tính cosine, MiniLM chuyển từ
    <b>{pct(base['Recall@10'])}</b> sang <b>{pct(new['Recall@10'])}</b> về Recall@10
    ({points(gain['metrics']['Recall@10']['delta'])} điểm phần trăm).
    MRR@100 thay đổi từ {number(base['MRR@100'])} thành {number(new['MRR@100'])}.</p>
    <div class=cols><article><h3>Recall@10</h3>{bars('Recall@10',pct)}</article>
    <article><h3>MRR@100</h3>{bars('MRR@100',number)}</article></div>
    <p>Chỉ xét truy xuất trực tiếp, số câu đúng ngay hạng 1 chuyển từ
    <b>{round(n * base['Hit@1'])}/{n}</b> sang <b>{round(n * new['Hit@1'])}/{n}</b>.</p>
    <p>E2 là MiniLM gốc, E7 là MiniLM tinh chỉnh và E11 kết hợp hai tầng đã tinh chỉnh.
    Cấu hình được chọn theo MRR validation là <b>{selected} · {escape(METHODS[selected].name)}</b>.
    Chỉ cặp E2 → E7 đo thay đổi giữa MiniLM gốc và MiniLM mới khi truy xuất trực tiếp.</p>
    <p>Giữ cố định top 40 của E7, thay Cross-Encoder gốc bằng bản fine-tuned làm MRR@100
    thay đổi {number(ce['delta'],True)}. Khoảng tin cậy 95% từ {number(ce['ci95'][0],True)}
    đến {number(ce['ci95'][1],True)}.</p></section>
    <section><h2>02　Vì sao cần đoạn âm cùng bài?</h2>
    <p>Ở validation, MiniLM gốc đưa đúng bài Wikipedia lên đầu với
    <b>{audit['val_top1_article']}/{audit['validation']}</b> câu, nhưng chỉ
    <b>{audit['val_top1_positive']}</b> câu có đoạn được gán nhãn ở hạng 1.
    Nhóm dùng mẫu âm cùng bài để mô hình học phân biệt các đoạn gần nghĩa.</p>
    <p>Chỉ khai thác {mining['train_passages']:,} đoạn thuộc train. MiniLM gốc tìm được {mining['same_pairs']:,} cặp âm cùng bài
    và {mining['other_pairs']:,} cặp khác bài. Loại đoạn trùng, giao vùng dương, cùng ứng viên long answer hoặc chứa cụm đáp án ngắn.
    Bộ lọc vẫn có thể bỏ sót đoạn liên quan. Với nhiều đoạn dương, ưu tiên đoạn có đáp án ngắn rồi đến cosine cao.</p>
    <p>MiniLM dùng 12 câu mỗi batch, mỗi câu có một đoạn dương và hai đoạn âm.
    Tối đa 36 ứng viên cạnh tranh trong batch, có che đoạn cùng tài liệu của câu khác và bản sao đoạn dương.
    Cross-Encoder học xếp một đoạn dương trên ba đoạn âm. E12 và E13 cộng điểm của bộ xếp hạng tuyến tính học từ vị trí và độ dài đoạn.
    Hệ số chọn trên validation lần lượt là {selection['E12']['scale']} và {selection['E13']['scale']}.
    E14 và E15 dùng mô hình gốc với cùng bộ đặc trưng và cùng lưới hệ số, chọn được
    {selection['E14']['scale']} và {selection['E15']['scale']}.</p></section>
    <section><h2>03　Chọn trọng số trong 20 epoch</h2>
    <p>Hai mô hình được chọn riêng bằng MRR@100 validation. MiniLM tìm trên toàn corpus.
    Cross-Encoder xếp lại top 40 cố định của E2. Giai đoạn hai tiếp tục từ checkpoint tốt nhất của giai đoạn đầu,
    khởi tạo lại AdamW và giảm learning rate từ 1,5×10⁻⁵ xuống 5×10⁻⁶ cho MiniLM, từ 8×10⁻⁶ xuống 3×10⁻⁶ cho Cross-Encoder.
    Giai đoạn này kết thúc sau tối đa 8 epoch bổ sung hoặc 3 epoch không cải thiện.
    Giai đoạn cuối tiếp tục từ trọng số tốt nhất, dùng learning rate 3×10⁻⁶ và 2×10⁻⁶ tương ứng, chạy đủ
    20 epoch cộng dồn mỗi mô hình. Mỗi lần bắt đầu giai đoạn mới đều khởi tạo lại AdamW.</p>
    <div class=cols>{train_section('dense','MiniLM')}{train_section('cross','Cross-Encoder')}</div>
    <p>GPU {escape(read_json(RUN / 'dense/selection.json')['gpu'])} · seed 5411 · chọn checkpoint với FP16 tự động.
    Bảng so sánh cuối dùng FP32, có thể có khác biệt nhỏ về thứ hạng. Các đoạn âm thay đổi qua từng epoch.</p></section>
    <section><h2>04　Kết quả trên cùng bộ kiểm thử</h2>
    <p>Cột đầu tiên sau tên phương pháp là MRR@100 validation. Các cột còn lại đo trên {n} câu test.
    Dòng tô màu được chọn theo validation. Hit@1 đếm số câu có đoạn đúng ở vị trí đầu tiên.</p>
    <div class=scroll><table><thead><tr><th>Phương pháp</th><th>MRR val</th><th>MRR@100</th><th>Recall@10</th>
    <th>Hit@1</th><th>Hit@10</th><th>nDCG@10</th><th>MAP@100</th></tr></thead><tbody>{''.join(results)}</tbody></table></div>
    <p>Recall@10 là tỷ lệ đoạn dương tìm được trong top 10, tính trung bình theo câu.
    Hit@10 chỉ cần tìm được một đoạn. MRR@100 lấy nghịch đảo hạng của đoạn dương đầu tiên, bằng 0 nếu ngoài top 100.
    E8–E11 xếp lại 40 đoạn đầu và giữ nguyên hạng 41–100.</p></section>
    <section><h2>05　Mức thay đổi và độ bất định</h2>
    <p>Chênh lệch sau trừ trước. Đơn vị đpt là điểm phần trăm.
    Ngoặc vuông biểu thị khoảng bootstrap 95% theo cụm tài liệu, lấy mẫu lại 10.000 lần với seed 5411.
    Khi khoảng chứa 0, chưa đủ bằng chứng kết luận có cải thiện ổn định. Cột cuối đếm số câu theo thay đổi hạng đoạn dương đầu tiên.
    So sánh E8 → E11 giữ cùng thiết kế hai tầng và thay trọng số cả hai mô hình.
    Các cặp E14 → E12 và E15 → E13 cùng dùng mô hình vị trí, mỗi bên được chọn hệ số riêng trên validation.</p>
    <div class=scroll><table><thead><tr><th>Cặp</th><th>Δ MRR@100</th><th>Δ Recall@10</th><th>Δ Hit@1</th><th>Tốt hơn / Bằng / Kém</th></tr></thead>
    <tbody>{''.join(tests)}</tbody></table></div>
    <p>Tập kiểm thử nội bộ tách từ Natural Questions development theo tài liệu và đã được sử dụng nhiều lần.
    Nhãn long answer chưa bao quát mọi đoạn có thể trả lời. Các khoảng trên chỉ phản ánh biến thiên của mẫu câu hỏi với một seed huấn luyện,
    chưa hiệu chỉnh cho nhiều phép so sánh. Kết quả cần được kiểm tra lại trên tập mới trước khi khái quát.</p></section>
    <section><h2>06　Đọc các trường hợp tăng và giảm hạng</h2>
    <p>Mở từng câu để đối chiếu đoạn đầu tiên. Ví dụ được chọn theo thay đổi MRR lớn nhất mỗi chiều nên không đại diện cho toàn bộ tập.</p>
    {''.join(cases)}</section>
    <footer>IT5411 · Dữ liệu Natural Questions / Wikipedia · Số liệu được tính lại từ thứ hạng đã lưu · Có AI hỗ trợ</footer>"""
    template = (ROOT / "src/evaluation/report_template.html").read_text(encoding="utf-8")
    report.write_text(template.replace("<!--CONTENT-->", body), encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
