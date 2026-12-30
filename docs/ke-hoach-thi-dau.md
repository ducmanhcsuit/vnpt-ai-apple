# Kế hoạch thi đấu – VNPT AI Hackathon 2026, Track 2: The Builder

> Lập ngày 18/12/2026 (thứ Sáu). Dựa trên bản tổng hợp thể lệ hiện có; các mục đánh dấu **[GIẢ ĐỊNH]** cần xác nhận lại sau buổi khai mạc 22/12.

---

## 1. Mục tiêu và nguyên tắc chiến lược

**Mục tiêu:** Vào Top 3 Private Test (thứ hạng chỉ do Private Test quyết định; pitching không cộng điểm).

| # | Nguyên tắc | Lý do |
|---|---|---|
| 1 | **Đúng và ổn định trước, tiết kiệm token sau** | Accuracy 70% + Stability 20% = 90% điểm |
| 2 | **Harness tổng quát, không "học tủ" 100 bài public** | Private Test có biến thể và dạng bài mới; hardcode lời giải bị loại |
| 3 | **Kết quả phải nằm trong môi trường** | Grader kiểm tra file/trạng thái thực tế, không đọc câu trả lời của agent |
| 4 | **Mỗi task luôn để lại output tốt nhất có thể trước 600 giây** | Timeout = 0 điểm; output dở dang vẫn có cơ hội đúng một phần |
| 5 | **Mọi thay đổi phải được đo bằng eval cục bộ** | Chỉ có 5 lượt nộp/ngày; không đoán mò |
| 6 | **Nộp bản cuối sớm** | Hòa điểm thì đội nộp bản cuối sớm hơn thắng |

---

## 2. Lịch tổng thể

```mermaid
gantt
    title Lộ trình 18/12/2026 – 07/01/2027
    dateFormat YYYY-MM-DD
    axisFormat %d/%m

    section Chuẩn bị
    Đăng ký, lập đội, phân vai            :p0a, 2026-12-18, 2d
    Skeleton harness + tool layer          :p0b, 2026-12-18, 4d
    Eval runner + logging                  :p0c, 2026-12-19, 3d

    section Public Test (Vòng 1)
    Khai mạc, khảo sát model & môi trường  :milestone, m1, 2026-12-22, 0d
    Baseline end-to-end                    :p1, 2026-12-22, 2d
    Vòng lặp tăng Accuracy                 :p2, 2026-12-24, 4d
    Stability & tổng quát hóa              :p3, 2026-12-28, 2d
    Tối ưu token, đóng băng tính năng      :p4, 2026-12-30, 1d
    Đóng Public Test                       :milestone, m2, 2026-12-30, 0d

    section Private Test (Vòng 2)
    Technical Report (≤5 trang)            :p5, 2026-12-30, 2d
    Đóng gói Docker + nộp (≤3 lần)         :crit, p6, 2026-12-31, 1d
    BTC chạy Private Test                  :milestone, m3, 2027-01-01, 0d

    section Chung kết
    Công bố Top 3                          :milestone, m4, 2027-01-04, 0d
    Chuẩn bị slide + demo                  :p7, 2027-01-04, 3d
    Chung kết                              :milestone, m5, 2027-01-07, 0d
```

### 2.1. Chi tiết từng giai đoạn

#### Giai đoạn 0 – Chuẩn bị trước khai mạc (18/12 – 21/12)

Chưa có model và bộ đề, nên tập trung làm những phần **không phụ thuộc vào BTC**.

| Việc | Đầu ra | Xong khi |
|---|---|---|
| Hoàn tất đăng ký, chốt đội hình (sau khi BTC xác nhận thì không đổi được) | Đội hình chính thức | BTC xác nhận |
| Dựng repo, quy ước code, CI build Docker | Repo + Dockerfile chạy được | `docker build` xanh |
| Skeleton harness: vòng lặp agent, lớp `ModelClient` trừu tượng (giao diện kiểu OpenAI-compatible, đổi endpoint bằng config) | Harness chạy được với model giả lập | Chạy hết 1 task mẫu tự viết |
| Tool layer v0: shell, Python sandbox, đọc/ghi file, đọc PDF/Excel/Word/ảnh, Playwright | Bộ tool có test | Mỗi tool có unit test |
| Eval runner: chạy N task song song, log trajectory dạng JSONL, đếm token, đo thời gian | Script `run_eval` + báo cáo tổng hợp | Chạy được bộ task tự viết |
| Tự viết 15–20 task mẫu tiếng Việt theo 7 nhóm (file, PDF, web, GUI, ảnh, terminal, đa bước) kèm checker | Bộ "dev set" nội bộ | Mỗi task có checker tự động |
| Đọc nhanh kiến trúc các agent mạnh trên OSWorld, Terminal-Bench, WebArena, GAIA | Ghi chú 1 trang: những gì nên áp dụng | Cả đội đã đọc |
| Soạn danh sách câu hỏi gửi BTC (mục 7) | Danh sách câu hỏi | Gửi ngay khi có kênh hỏi đáp |

> Lưu ý: trong lúc phát triển có thể dùng model bất kỳ để thử pipeline, nhưng **bản nộp chỉ được gọi 3 model VNPT qua gateway của BTC**. Lớp `ModelClient` phải đảm bảo không còn đường gọi nào khác trong image nộp.

#### Giai đoạn 1 – Khai mạc và baseline (22/12 – 23/12)

| Việc | Đầu ra |
|---|---|
| Đọc kỹ tài liệu kỹ thuật, CLI `btc`, giao diện Harness ↔ Environment | Ghi chú "luật chơi kỹ thuật" 1 trang, cập nhật lại các mục **[GIẢ ĐỊNH]** |
| **Khảo sát 3 model** bằng bộ probe cố định: context window, function calling, JSON output, vision, tiếng Việt, độ trễ, rate limit, độ ổn định ở temperature 0 | Bảng năng lực model → quyết định định tuyến model |
| Phân loại 100 task public theo nhóm, độ khó, loại output | Bảng phân loại (dùng cho phân tích lỗi) |
| Cả 100 task public là task phát triển; đo tổng quát hoá bằng task đội tự viết có bộ chấm (từ 29/12, QD-023; trước đó chia 70/30) | `eval/split.json`, `eval/tasks/tu-viet/` |
| Chạy baseline toàn bộ 100 task cục bộ, nộp **lượt đầu tiên** lên leaderboard | Điểm baseline + đối chiếu điểm local với leaderboard |

**Mốc 23/12:** chạy hết 100 task không crash, có điểm leaderboard đầu tiên.

#### Giai đoạn 2 – Vòng lặp tăng Accuracy (24/12 – 27/12)

Mỗi ngày lặp một chu trình:

```mermaid
flowchart LR
    A["Chạy eval<br/>dev + tu-viet + bien-the"] --> B["Gán nhãn lỗi<br/>từng task fail"]
    B --> C["Chọn 2–3 nhóm lỗi<br/>ảnh hưởng nhiều nhất"]
    C --> D["Sửa harness / tool / prompt<br/>(chỉ sửa tổng quát)"]
    D --> E["Chạy lại tu-viet + bien-the"]
    E -->|Không tụt| F["Merge + nộp leaderboard"]
    E -->|Tụt| D
```

Bảng phân loại lỗi dùng thống nhất:

| Mã | Nhóm lỗi | Hướng sửa điển hình |
|---|---|---|
| E1 | Hiểu sai đề tiếng Việt / bỏ sót yêu cầu | Task Analyzer trích "điều kiện hoàn thành" dạng checklist |
| E2 | Sai đường dẫn, tên file, định dạng output | Chuẩn hóa output, verifier kiểm tra tồn tại + định dạng |
| E3 | Tool lỗi / thiếu tool | Sửa tool, thêm tool, thông báo lỗi rõ cho model |
| E4 | Model gọi tool sai cú pháp | Parser chịu lỗi, sửa JSON, ví dụ few-shot |
| E5 | Tuyên bố xong khi chưa xong | Verifier bắt buộc kiểm tra trạng thái thật trước khi kết thúc |
| E6 | Lặp vô hạn / kẹt | Phát hiện lặp hành động, buộc đổi chiến lược |
| E7 | Timeout | Budget manager, cắt vòng lặp, ghi output dự phòng |
| E8 | Lỗi API (rate limit, 5xx, timeout mạng) | Retry có backoff, giới hạn song song |
| E9 | Hiểu sai nội dung ảnh / PDF / GUI | Đổi model vision, OCR dự phòng, cắt vùng ảnh |
| E10 | Đọc đúng dữ liệu nhưng tính hoặc lọc sai (script lỗi, cộng trừ nhầm dòng) | Tính bằng script, in từng dòng được tính và bị loại, kiểm giá trị rỗng |

**Mốc 27/12:** đã xử lý các nhóm lỗi lớn nhất; điểm tăng ổn định so với baseline.

#### Giai đoạn 3 – Stability và tổng quát hóa (28/12 – 29/12)

| Việc | Cách đo |
|---|---|
| Chạy mỗi task **3 lần**, đo tỉ lệ task đúng cả 3/3 (mô phỏng cách chấm Stability) | `stability = số task đúng 3/3 ÷ số task` |
| Tìm task "lúc đúng lúc sai", tìm nguồn ngẫu nhiên: temperature, thứ tự tool, timing của web/GUI | Danh sách task dao động |
| Cố định: temperature 0 (hoặc thấp nhất), prompt cố định, chờ trang tải xong theo điều kiện thay vì `sleep` | Tỉ lệ 3/3 tăng |
| Viết **biến thể** cho 10–15 task public (đổi dữ liệu, đổi cách diễn đạt, đổi định dạng) để kiểm tra tổng quát hóa | Điểm trên biến thể ≈ điểm trên bản gốc |
| Rà soát code: không có nhánh xử lý riêng cho task cụ thể, không đọc/chạm vào grader | Checklist tuân thủ đã ký |

**Mốc 29/12:** tỉ lệ 3/3 ≥ 85% số task đã đúng ít nhất 1 lần **[mục tiêu nội bộ, điều chỉnh theo baseline]**.

#### Giai đoạn 4 – Tối ưu token và đóng băng (30/12)

- Chỉ áp dụng tối ưu **không làm giảm accuracy trên `tu-viet` và `bien-the`**: rút gọn observation (cắt output shell dài, dùng accessibility tree thay screenshot khi đủ), nén lịch sử cũ, dùng model nhỏ/rẻ cho bước đơn giản.
- 30/12 chiều: **đóng băng tính năng**. Sau mốc này chỉ sửa lỗi crash.
- Bắt đầu viết Technical Report (≤5 trang) — **phải xong trước khi nộp ngày 31/12**, vì `bao_cao_ky_thuat.pdf` là thành phần bắt buộc của `code.zip` ([luật chơi](luat-choi-ky-thuat.md)).

#### Giai đoạn 5 – Nộp Private Test (31/12, 00:00 – 23:59)

| Giờ | Việc |
|---|---|
| Sáng | Build image từ commit đã đóng băng, chạy thử trong môi trường sạch (không cache, không mạng ngoài danh sách cho phép) |
| Trước 12:00 | **Nộp lần 1** (bản an toàn) — đảm bảo luôn có bài hợp lệ |
| Chiều | Chỉ nộp lần 2 nếu có bản sửa lỗi đã qua đủ eval |
| Trước 18:00 | Chốt bản cuối; giữ lần nộp thứ 3 cho sự cố. Nộp sớm có lợi khi hòa điểm |

Checklist đóng gói: image build từ đầu thành công · mọi thư viện cài sẵn trong image (không `pip install` lúc chạy) · API key/gateway lấy từ biến môi trường theo hướng dẫn BTC · không còn đường gọi model ngoài danh sách · source code + tài liệu đủ theo quy định · `code.zip` và `image.tar.gz` đúng cấu trúc trong [luật chơi](luat-choi-ky-thuat.md), qua lệnh tự kiểm của BTC · đã thử harness với môi trường task không có mạng.

#### Giai đoạn 6 – Chung kết (04/01 – 07/01/2027)

Nếu vào Top 3: chuẩn bị slide kiến trúc, phương pháp, phân tích lỗi, hướng phát triển và một demo quay sẵn (dự phòng demo trực tiếp lỗi). Có thể làm song song từ 01/01 trong lúc chờ kết quả.

---

## 3. Phân vai đội

| Vai | Trách nhiệm chính | Đội 3 người | Đội 5 người |
|---|---|---|---|
| **Harness Lead** | Vòng lặp agent, planner, verifier, budget, định tuyến model | A | A |
| **Tools & Env** | Shell/Python, file/PDF/Excel, Playwright, GUI, Docker | B | B |
| **GUI & Vision** | Tương tác desktop, screenshot, OCR, model vision | B | C |
| **Eval & Infra** | Eval runner, dashboard lỗi, quản lý lượt nộp, CI | C | D |
| **Prompt & Report** | Prompt tiếng Việt, phân tích lỗi E1/E9, Technical Report, slide | C | E |

Quy tắc chung:
- Mỗi PR phải kèm kết quả eval trước/sau.
- Chỉ **Eval & Infra** bấm nộp leaderboard, để tránh lãng phí lượt.
- Họp 15 phút đầu ngày: điểm hôm qua, 3 nhóm lỗi lớn nhất, ai sửa gì.

---

## 4. Định hướng kiến trúc kỹ thuật

```mermaid
flowchart TD
    T["Task tiếng Việt"] --> A["Task Analyzer<br/>→ checklist điều kiện hoàn thành<br/>→ loại output, đường dẫn"]
    A --> L["Agent Loop<br/>(ReAct + hành động bằng code)"]
    L <--> R["Model Router<br/>3 model VNPT"]
    L --> TL["Tools"]
    TL --> S["Shell / Python"]
    TL --> D["Đọc tài liệu & ảnh"]
    TL --> W["Browser (Playwright)"]
    TL --> G["GUI (screenshot + chuột/phím)"]
    S & D & W & G --> O["Observation<br/>(đã rút gọn)"]
    O --> L
    L -->|Model báo xong| V["Verifier<br/>kiểm tra trạng thái thật theo checklist"]
    V -->|Thiếu| L
    V -->|Đạt| F["Kết thúc"]
    B["Budget Manager<br/>thời gian + token"] -.->|Sắp hết giờ| FB["Ghi output dự phòng"]
    B -.-> L
```

| Quyết định | Lựa chọn đề xuất | Lý do |
|---|---|---|
| Kiểu vòng lặp | Một agent ReAct, hành động chủ yếu bằng **viết và chạy code Python/Bash** | Phần lớn task là xử lý file/terminal; code linh hoạt hơn nhiều tool nhỏ, ít bước hơn → ít token hơn |
| Planner | Lập checklist ngắn ở đầu, cập nhật khi cần; không tách multi-agent phức tạp | Ít thành phần = ít nguồn dao động = ổn định hơn |
| Web | Playwright + accessibility tree / DOM rút gọn; screenshot chỉ khi cần | Tiết kiệm token, ổn định hơn so với click theo tọa độ |
| GUI | Screenshot + model vision, có lưới tọa độ / đánh dấu phần tử | Chỉ dùng khi không có cách lập trình |
| Định tuyến model | Quyết định sau khi khảo sát 22/12: model mạnh nhất cho lập kế hoạch & verify, model vision cho ảnh, model nhẹ cho bước đơn giản **[GIẢ ĐỊNH]** | Cân bằng accuracy và token |
| Verifier | Kiểm tra bằng code (file tồn tại, mở được, đúng cột/định dạng, giá trị hợp lý) + model đối chiếu checklist | Chặn lỗi E2, E5 |
| Thời gian | Ngân sách nội bộ ~480 giây; từ ~540 giây bắt buộc dừng và ghi output tốt nhất | Không bao giờ chạm 600 giây trắng tay |
| Ổn định | Temperature thấp nhất, prompt cố định, retry API có backoff, sửa JSON hỏng, phát hiện lặp | Phục vụ Stability 20% |
| Tiếng Việt | Giữ nguyên dấu, chuẩn hóa Unicode NFC khi so khớp tên file/chuỗi | Tránh lỗi so khớp vô hình |

---

## 5. Quản lý lượt nộp và eval

- Vòng 1: tối đa **5 lượt/ngày × 9 ngày ≈ 45 lượt**. Dùng 1–2 lượt/ngày cho bản tốt nhất, giữ phần còn lại cho thử nghiệm có chủ đích.
- Mỗi lượt nộp ghi lại: commit, thay đổi, điểm local, điểm leaderboard → theo dõi **độ lệch local vs. leaderboard**. Nếu lệch lớn, ưu tiên sửa eval cục bộ trước.
- Ước lượng thời gian một lần chạy đủ 100 task: tuần tự có thể tới ~16 giờ (trường hợp xấu nhất); cần chạy song song 8–16 task tùy rate limit để một vòng eval còn **dưới 1 giờ** **[GIẢ ĐỊNH, phụ thuộc rate limit]**.
- Chỉ số theo dõi trên dashboard: tỉ lệ đúng (tổng, theo nhóm), tỉ lệ 3/3, token trung bình mỗi task đúng, thời gian trung bình, tỉ lệ timeout, phân bố mã lỗi E1–E9.

---

## 6. Rủi ro và phương án

| Rủi ro | Khả năng | Phương án |
|---|---|---|
| Model VNPT không hỗ trợ function calling chuẩn | Trung bình | Định dạng hành động dạng text/code block + parser chịu lỗi |
| Không có model vision hoặc vision yếu | Trung bình | OCR (Tesseract có tiếng Việt), trích văn bản PDF trực tiếp, ưu tiên DOM thay ảnh |
| Rate limit thấp làm eval chậm | Cao | Cache phản hồi khi debug, eval trên tập con 30 task đại diện, chạy đêm |
| Overfit bộ public | Cao | 20 task tổng hợp và bộ biến thể tự viết, có bộ chấm, cấm logic riêng cho task |
| Lỗi đóng gói Docker phút chót | Trung bình | Build image trong CI từ ngày đầu, nộp thử sớm, nộp bản an toàn trước 12:00 ngày 31/12 |
| Thiếu thư viện do internet bị giới hạn | Trung bình | Cài sẵn mọi thứ trong image, kiểm thử với mạng bị chặn |
| Thông tin thể lệ chưa thống nhất (ngày chung kết 30/12 hay 07/01) | Đã biết | Hỏi BTC; lập kế hoạch theo 07/01 |
| Quên Technical Report vòng 1 → bị loại | Thấp nhưng nghiêm trọng | Bắt đầu viết từ 29/12, có người phụ trách riêng |

---

## 7. Câu hỏi cần xác nhận với BTC

1. Tên, context window, khả năng vision và function calling của 3 model.
2. Rate limit, quota token theo đội/ngày; có tính token của lượt chạy local không.
3. CPU/RAM của container; số task chạy song song khi chấm.
4. Giao diện chính xác giữa Harness và Environment (agent chạy trong container hay điều khiển từ ngoài; có màn hình ảo/GUI không).
5. Công thức chuẩn hóa điểm Stability và Token Efficiency (task sai có tính token không).
6. Danh sách dịch vụ internet và nguồn pip/apt được phép.
7. Task có chấm điểm một phần không, hay chỉ đúng/sai.
8. Ngày chung kết chính xác.
9. Lượt nộp Private Test thứ 3 có bị tính "thời điểm nộp" cho tie-break không.

---

## 8. Việc cần làm ngay (18/12 – 21/12)

- [ ] Hoàn tất đăng ký, chốt đội hình và phân vai theo mục 3
- [ ] Tạo repo, Dockerfile, CI build
- [ ] Skeleton harness với `ModelClient` có thể đổi endpoint bằng config
- [ ] Tool layer v0 + unit test
- [ ] Eval runner song song + log JSONL + đếm token
- [ ] Dev set 15–20 task tự viết có checker
- [ ] Ghi chú 1 trang về OSWorld / Terminal-Bench / WebArena / GAIA
- [ ] Gửi danh sách câu hỏi mục 7 khi có kênh hỏi đáp
