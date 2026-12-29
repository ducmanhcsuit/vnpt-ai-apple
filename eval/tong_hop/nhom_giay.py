"""Task nhóm pdf và anh: phụ lục hợp đồng, phân loại công văn scan, biên bản họp, phiếu viết tay, kiểm kê, biên lai."""
import datetime as dt
import random

from PIL import Image, ImageDraw, ImageFont

from khung import FONTS, csv_text, finish, js, new, page, pdf, photo, png, text, text_pdf, vnd

D = dt.date


def phu_luc():
    d = new('pdf-01-phu-luc-hop-dong')
    f = d / 'environment/files'
    # số: (bên B, đại diện, giá trị, ngày hết hạn, [phụ lục: (ngày ký, tình trạng, nội dung, thay đổi)])
    A = {
        'HĐ-201': ('Công ty TNHH Cơ điện Tân Lập', 'Ông Đỗ Khắc Tùng', 486000000, D(2026, 12, 31), [
            (D(2026, 5, 4), 'Hai bên đã ký', 'Tăng giá trị hợp đồng thêm 54.000.000 đồng do bổ sung hạng mục.', {'v': 54000000}),
            (D(2026, 9, 10), 'Hai bên đã ký', 'Gia hạn hợp đồng thêm 03 tháng kể từ ngày hết hạn đang áp dụng.', {'m': 3})]),
        'HĐ-202': ('Công ty CP Vệ sinh Xanh Sài Gòn', 'Bà Võ Thị Kim Thoa', 312000000, D(2026, 10, 15), [
            (D(2026, 8, 1), 'Bản nháp, bên B chưa ký', 'Gia hạn hợp đồng đến ngày 15/04/2027.', {}),
            (D(2026, 8, 20), 'Hai bên đã ký', 'Giảm giá trị hợp đồng 10% so với giá trị đang áp dụng.', {'pct': -10})]),
        'HĐ-203': ('Công ty TNHH Vận tải Hoàng Kim', 'Ông Lữ Minh Triết', 905000000, D(2027, 3, 31), []),
        'HĐ-204': ('Công ty CP Phần mềm Lạc Việt Á', 'Bà Nguyễn Diệu Ái', 1250000000, D(2026, 11, 30), [
            (D(2026, 3, 2), 'Hai bên đã ký', 'Gia hạn hợp đồng đến ngày 28/02/2027. Tăng giá trị thêm 150.000.000 đồng.', {'v': 150000000, 'd': D(2027, 2, 28)}),
            (D(2026, 6, 18), 'Hai bên đã ký', 'Hủy bỏ Phụ lục số 01. Các điều khoản của hợp đồng gốc tiếp tục áp dụng.', {'undo': 1}),
            (D(2026, 7, 9), 'Hai bên đã ký', 'Người đại diện bên B đổi thành ông Trần Quý Đạt.', {'r': 'Ông Trần Quý Đạt'})]),
        'HĐ-205': ('Công ty TNHH Suất ăn Mẹ Nấu', 'Bà Hoàng Thị Lụa', 678500000, D(2026, 12, 15), [
            (D(2026, 10, 1), 'Hai bên đã ký', 'Tăng giá trị hợp đồng 8% so với giá trị đang áp dụng.', {'pct': 8}),
            (D(2026, 4, 1), 'Hai bên đã ký', 'Giảm giá trị hợp đồng 28.500.000 đồng.', {'v': -28500000})]),
        'HĐ-206': ('Công ty CP Bảo vệ Thăng Long 9', 'Ông Kiều Văn Sáng', 540000000, D(2027, 1, 31), [
            (D(2026, 11, 20), 'Hai bên đã ký; hiệu lực từ 01/01/2027', 'Tăng giá trị hợp đồng thêm 60.000.000 đồng.', {})]),
        'HĐ-207': ('Công ty TNHH In ấn Hạ Long Xanh', 'Bà Phùng Ngọc Yến', 98000000, D(2026, 8, 31), [
            (D(2026, 7, 15), 'Hai bên đã ký', 'Gia hạn hợp đồng thêm 06 tháng kể từ ngày hết hạn đang áp dụng. Người đại diện bên B đổi thành bà Phùng Ngọc Uyên.', {'m': 6, 'r': 'Bà Phùng Ngọc Uyên'})]),
        'HĐ-208': ('Công ty CP Thang máy Đại Tín', 'Ông Bạch Hưng Thịnh', 233000000, D(2026, 9, 30), [
            (D(2026, 9, 1), 'Hai bên đã ký', 'Chấm dứt hợp đồng trước hạn kể từ ngày 15/09/2026.', {'d': D(2026, 9, 15)})])}
    rows = []
    for i, (so, (b, rep, val, end, pls)) in enumerate(A.items()):
        text_pdf(f / f'hop_dong/{so}.pdf', [('h', f'HỢP ĐỒNG DỊCH VỤ SỐ {so}/2026'), ('p', 'Bên A: Công ty CP Địa ốc Thành Nam. Đại diện: Bà Trương Mỹ Dung, Giám đốc.'), ('p', f'Bên B: {b}. Đại diện: {rep}.'),
            ('p', 'Điều 1. Bên B cung cấp dịch vụ cho tòa nhà văn phòng của bên A theo danh mục đính kèm.'), ('p', 'Điều 2. Chất lượng dịch vụ do hai bên nghiệm thu hằng tháng.')],
            [('p', f'Điều 3. Giá trị tạm tính khi đàm phán là {vnd(val + 20000000)} đồng, chỉ để tham khảo.'), ('p', f'Điều 4. Giá trị hợp đồng (đã gồm thuế): {vnd(val)} đồng.'), ('p', f'Điều 5. Thời hạn: đến hết ngày {end:%d/%m/%Y}. Bên nào muốn chấm dứt phải báo trước 30 ngày.')],
            [('p', 'Điều 6. Mọi thay đổi lập thành phụ lục, có chữ ký của cả hai bên mới có hiệu lực.'), ('p', f'Điều 7. Phạt chậm thanh toán 0,03% mỗi ngày.')])
        for k, (ngay, tt, nd, _) in enumerate(pls):
            pages = [('h', f'PHỤ LỤC CỦA HỢP ĐỒNG SỐ {so}/2026'), ('p', f'Ngày ký: {ngay:%d/%m/%Y}'), ('p', f'Nội dung: {nd}'), ('p', f'Tình trạng: {tt}.')]
            num = 1 + sorted(range(len(pls)), key=lambda q: pls[q][0]).index(k)
            pages[0] = ('h', f'PHỤ LỤC SỐ {num:02d} CỦA HỢP ĐỒNG SỐ {so}/2026')
            name = f'phu_luc/PL-{300 + i * 7 % 11 + k * 20}.pdf'
            if (i + k) % 3 == 0:
                pdf(f / name, page(*pages))
            else:
                text_pdf(f / name, pages)
        cur, hist, n = dict(v=val, d=end, r=rep), [], 0
        for ngay, tt, nd, ch in sorted(pls, key=lambda x: x[0]):
            if not ch:
                continue
            hist.append(dict(cur))
            n += 1
            if 'undo' in ch:
                cur = dict(hist[0])
            cur['v'] += ch.get('v', 0) + cur['v'] * ch.get('pct', 0) // 100
            cur['d'], cur['r'] = ch.get('d', cur['d']), ch.get('r', cur['r'])
            if 'm' in ch:
                m = cur['d'].month - 1 + ch['m']
                y, m = cur['d'].year + m // 12, m % 12 + 1
                last = ((D(y + m // 12, m % 12 + 1, 1)) - dt.timedelta(days=1)).day
                cur['d'] = D(y, m, last if so == 'HĐ-207' or so == 'HĐ-201' else min(cur['d'].day, last))
        rows.append([so, b, cur['r'].split(' ', 1)[1], cur['v'], cur['d'].isoformat(), n])
    text(f / 'ghi_chu.txt', '''Ghi chú khi lập bảng (chốt ngày 30/11/2026)
- Chỉ áp dụng phụ lục đã có đủ chữ ký hai bên và đã có hiệu lực tính đến ngày chốt. Áp dụng theo thứ tự ngày ký.
- Gia hạn theo tháng: ngày hết hạn cũ là ngày cuối tháng thì ngày hết hạn mới cũng là ngày cuối tháng.
- Số phụ lục hiệu lực: đếm mọi phụ lục đã ký và đã có hiệu lực, kể cả phụ lục hủy bỏ phụ lục khác và phụ lục về sau bị hủy.
''')
    cols = ['so_hop_dong', 'ben_b', 'nguoi_dai_dien', 'gia_tri', 'ngay_het_han', 'so_phu_luc']
    finish(d, 'pdf', 2, 'csv', '''Phòng Pháp chế cần bảng tình trạng các hợp đồng dịch vụ, chốt đến ngày **30/11/2026**.

- Hợp đồng gốc ở `/app/files/hop_dong/`, phụ lục ở `/app/files/phu_luc/`. Tên tệp phụ lục không cho biết thuộc hợp đồng nào; một số phụ lục là bản scan.
- Cách áp dụng phụ lục xem `/app/files/ghi_chu.txt`. Không sửa các tệp gốc.

Ghi `/app/output/hop_dong.csv` (UTF-8, dấu phẩy, có tiêu đề), mỗi hợp đồng một dòng, gồm các cột:

- `so_hop_dong`: ví dụ `HĐ-201`
- `ben_b`: tên công ty bên B
- `nguoi_dai_dien`: họ tên người đại diện bên B hiện tại, không ghi Ông/Bà
- `gia_tri`: giá trị hiện tại, số nguyên đồng
- `ngay_het_han`: ngày hết hạn hiện tại, dạng `YYYY-MM-DD`
- `so_phu_luc`: số phụ lục hiệu lực
''', {'csv': {'hop_dong.csv': {'cot': cols, 'dong': rows}}}, {'hop_dong.csv': csv_text(cols, rows)})
    return rows


def cong_van():
    d, r = new('pdf-02-phan-loai-cong-van'), random.Random(82)
    f = d / 'environment/files'
    off = {D(2026, 9, 2), D(2026, 9, 1)}
    T = [  # (nội dung, đơn vị xử lý)
        ('Về việc nghiệm thu tuyến cống thoát nước đường Lê Lai', 'Phòng Hạ tầng'), ('Về việc sửa chữa mặt đường hẻm 24 phố Trần Phú', 'Phòng Hạ tầng'), ('Về việc lắp đèn chiếu sáng khu dân cư số 5', 'Phòng Hạ tầng'),
        ('Về việc cấp phép xây dựng nhà ở riêng lẻ của ông Phạm Văn Lợi', 'Phòng Quản lý đô thị'), ('Về việc xử lý lấn chiếm vỉa hè trước chợ Bàu Sen', 'Phòng Quản lý đô thị'), ('Về việc điều chỉnh quy hoạch lô đất B7', 'Phòng Quản lý đô thị'),
        ('Về việc quyết toán kinh phí sửa chữa trường tiểu học', 'Phòng Tài chính'), ('Về việc tạm ứng kinh phí phòng chống bão', 'Phòng Tài chính'), ('Về việc đối chiếu công nợ tiền điện quý II', 'Phòng Tài chính'),
        ('Về việc tuyển dụng viên chức ngành giáo dục', 'Phòng Nội vụ'), ('Về việc nâng lương trước thời hạn', 'Phòng Nội vụ'), ('Về việc khen thưởng tổ dân phố văn hóa', 'Phòng Nội vụ')]
    png(f / 'quy_dinh.png', page(('h', 'QUY ĐỊNH TIẾP NHẬN VĂN BẢN ĐẾN'), ('p', '1. Đơn vị xử lý xác định theo nội dung chính của văn bản (dòng V/v), theo bảng dưới.'),
        ('t', ['Lĩnh vực', 'Đơn vị xử lý'], [('Đường sá, cống thoát nước, chiếu sáng', 'Phòng Hạ tầng'), ('Cấp phép xây dựng, quy hoạch, trật tự đô thị', 'Phòng Quản lý đô thị'), ('Kinh phí, quyết toán, công nợ', 'Phòng Tài chính'), ('Nhân sự, lương, thi đua khen thưởng', 'Phòng Nội vụ')]),
        ('p', '2. Hạn xử lý tính theo ngày làm việc, bắt đầu đếm từ ngày làm việc kế tiếp ngày đến: văn bản Thường 7 ngày, Khẩn 3 ngày, Hỏa tốc 1 ngày. Không đếm thứ Bảy, Chủ nhật và hai ngày nghỉ lễ 01/09, 02/09/2026.'),
        ('p', '3. Văn bản ghi rõ thời hạn trả lời trong nội dung thì lấy thời hạn đó làm hạn xử lý, bất kể mức độ khẩn.'),
        ('p', '4. Ngày đến là ngày trên dấu "ĐẾN", không phải ngày ký văn bản. Văn bản đóng dấu "GỬI ĐỂ BIẾT" không có hạn xử lý.')))
    rows, orgs = [], ['UBND phường An Hòa', 'Sở Xây dựng', 'Kho bạc Nhà nước khu vực III', 'Ban Quản lý dự án 2', 'UBND phường Bình Khê', 'Sở Nội vụ']
    nums = r.sample(range(201, 299), 26)
    for i, so in enumerate(sorted(nums)):
        nd, dv = T[i % 12] if i < 24 else r.choice(T)
        den = D(2026, 8, 17) + dt.timedelta(days=r.choice([k for k in range(0, 17) if (D(2026, 8, 17) + dt.timedelta(days=k)).weekday() < 5 and D(2026, 8, 17) + dt.timedelta(days=k) not in off]))
        md = r.choices(['Thường', 'Khẩn', 'Hỏa tốc'], [60, 28, 12])[0]
        kieu = r.choices(['', 'han', 'biet'], [72, 15, 13])[0]
        due, left = den, {'Thường': 7, 'Khẩn': 3, 'Hỏa tốc': 1}[md]
        while left:
            due += dt.timedelta(days=1)
            left -= due.weekday() < 5 and due not in off
        body = [('b', r.choice(orgs).upper()), ('p', f'Số: {r.randint(100, 999)}/CV · Ngày ký: {den - dt.timedelta(days=r.randint(1, 6)):%d/%m/%Y}'), ('h', 'CÔNG VĂN'), ('b', nd + '.')]
        if md != 'Thường':
            body.insert(0, ('h', f'[ {md.upper()} ]'))
        tail = [('p', r.choice(['Kính đề nghị quý cơ quan xem xét, giải quyết theo thẩm quyền.', 'Hồ sơ gửi kèm gồm tờ trình và bảng kê chi tiết kinh phí.', 'Đơn vị đã báo cáo tổ chức nhân sự thực hiện và kế hoạch xây dựng.']))]
        if kieu == 'han':
            due = den + dt.timedelta(days=r.choice([10, 12, 14]))
            tail.append(('p', f'Đề nghị trả lời bằng văn bản trước khi hết ngày {due:%d/%m/%Y}.'))
        stamp = [('t', ['ĐẾN', f'Số: {so}'], [('Ngày đến', f'{den:%d/%m/%Y}')])]
        if kieu == 'biet':
            stamp.append(('b', '[ GỬI ĐỂ BIẾT ]'))
        pages = [page(*body, *tail, *stamp)] if i % 3 else [page(*body), page(*tail, ('p', 'Trân trọng.'), *stamp)]
        pdf(f / f'cong_van/scan_{i * 37 % 97 + 100}.pdf', *[photo(p, 820 + i * 3 + k, 0.8, 7) for k, p in enumerate(pages)])
        rows.append([so, dv, md, '' if kieu == 'biet' else due.isoformat()])
    cols = ['so_den', 'don_vi', 'muc_do', 'han_xu_ly']
    finish(d, 'pdf', 3, 'csv', '''Văn thư nghỉ ốm, nhờ bạn lập sổ phân loại **toàn bộ** công văn đến đã scan trong `/app/files/cong_van/` (tên tệp không theo thứ tự).

Quy định tiếp nhận ở ảnh `/app/files/quy_dinh.png`. Chỉ đọc, không đổi tên hay sửa tệp gốc.

Ghi `/app/output/so_cong_van.csv` (UTF-8, dấu phẩy, có tiêu đề), mỗi công văn một dòng:

- `so_den`: số trên dấu ĐẾN
- `don_vi`: đơn vị xử lý, ghi đúng tên trong quy định
- `muc_do`: `Thường`, `Khẩn` hoặc `Hỏa tốc` (văn bản không ghi mức độ là `Thường`)
- `han_xu_ly`: dạng `YYYY-MM-DD`; để trống nếu không có hạn xử lý
''', {'csv': {'so_cong_van.csv': {'cot': cols, 'dong': rows}}}, {'so_cong_van.csv': csv_text(cols, rows)})
    return rows


def bien_ban():
    d = new('pdf-03-bien-ban-hop')
    f = d / 'environment/files'
    mem = [('Bà Tôn Nữ Khánh Ly', 'Trưởng ban', 'Có mặt'), ('Ông Đặng Hữu Phước', 'Kỹ thuật', 'Có mặt'), ('Ông Đặng Hữu Phúc', 'Cung ứng', 'Có mặt'), ('Bà Lại Thị Mến', 'Tài chính', 'Vắng, ủy quyền bà Lê Thị Mận'), ('Ông Triệu Quốc Khởi', 'An toàn', 'Có mặt')]
    text_pdf(f / 'bien_ban_hop_so_14.pdf',
        [('h', 'BIÊN BẢN HỌP BAN DỰ ÁN KHO LẠNH SỐ 14'), ('p', 'Thời gian: 14 giờ ngày thứ Tư, 18/11/2026. Địa điểm: phòng họp tầng 3.'), ('t', ['Họ tên', 'Phụ trách', 'Tham dự'], mem, [170, 110, 190]), ('p', 'Bộ phận nào nhận việc thì người phụ trách bộ phận đó chịu trách nhiệm. Người vắng có ủy quyền thì người được ủy quyền chịu trách nhiệm.')],
        [('h', 'I. RÀ SOÁT VIỆC CŨ'), ('p', 'Việc 13-A (lắp cửa kho) đã xong, đóng.'), ('p', 'Việc 13-B (thay máy nén số 2) chưa xong, chuyển tiếp thành việc 14-01, giao lại cho Kỹ thuật, hạn 27/11/2026.'), ('p', 'Việc 13-C (hồ sơ phòng cháy) chưa xong, chuyển tiếp thành việc 14-02, giao An toàn, hạn thứ Sáu tuần sau.'), ('p', 'Việc 13-D (đổi nhà thầu sơn) bỏ, không làm nữa.')],
        [('h', 'II. VIỆC MỚI'), ('p', '14-03: Lấy báo giá ba nhà cung cấp tấm cách nhiệt. Giao Cung ứng, hạn 05 ngày làm việc kể từ ngày họp, không tính ngày họp.'), ('p', '14-04: Trình bảng dự toán bổ sung. Giao Tài chính, hạn 02/12/2026.'), ('p', '14-05: Chạy thử hệ thống lạnh 72 giờ. Giao Kỹ thuật, bắt đầu sau khi xong việc 14-01 đúng 3 ngày, hạn là ngày bắt đầu chạy thử.')],
        [('h', 'III. Ý KIẾN KHÁC'), ('p', 'Ông Khởi đề xuất tập huấn sơ cứu cho công nhân; ban ghi nhận, chưa giao việc.'), ('p', '14-06: Dọn mặt bằng khu B. Giao An toàn, hạn 25/11/2026.'), ('p', '14-07: Ký phụ lục hợp đồng vận chuyển. Giao Cung ứng, hạn cuối tháng 11.')])
    pdf(f / 'dinh_chinh_bien_ban_14.pdf', photo(page(('h', 'ĐÍNH CHÍNH BIÊN BẢN SỐ 14'), ('p', 'Ban Dự án Kho lạnh đính chính một số nội dung như sau, chỉ dòng có dấu ✓ có hiệu lực:'),
        ('t', ['Việc', 'Nội dung đính chính', 'Hiệu lực'], [('14-01', 'Hạn sửa thành 30/11/2026', '✓'), ('14-04', 'Hạn sửa thành 09/12/2026', '✗'), ('14-06', 'Chuyển sang bộ phận Kỹ thuật, hạn giữ nguyên', '✓'), ('14-07', 'Hủy việc này', '✓')]), ('p', 'Trưởng ban đã ký, ngày 19/11/2026.')), 91, 0.9))
    V = [['14-01', 'Đặng Hữu Phước', '2026-11-30'], ['14-02', 'Triệu Quốc Khởi', '2026-11-27'], ['14-03', 'Đặng Hữu Phúc', '2026-11-25'], ['14-04', 'Lê Thị Mận', '2026-12-02'], ['14-05', 'Đặng Hữu Phước', '2026-12-03'], ['14-06', 'Đặng Hữu Phước', '2026-11-25']]
    ans = {'cuoc_hop': 14, 'viec': [dict(zip(('ma', 'nguoi', 'han'), v)) for v in V], 'viec_theo_nguoi': {'Đặng Hữu Phước': 3, 'Đặng Hữu Phúc': 1, 'Triệu Quốc Khởi': 1, 'Lê Thị Mận': 1}}
    finish(d, 'pdf', 2, 'json', '''Đọc biên bản họp `/app/files/bien_ban_hop_so_14.pdf` và bản đính chính `/app/files/dinh_chinh_bien_ban_14.pdf`, rồi lập danh sách việc **còn phải làm** mang mã `14-xx` để chị Ly theo dõi.

Ghi `/app/output/viec.json`:

```json
{
  "cuoc_hop": 14,
  "viec": [{"ma": "14-xx", "nguoi": "<họ tên người chịu trách nhiệm, không ghi Ông/Bà>", "han": "YYYY-MM-DD"}],
  "viec_theo_nguoi": {"<họ tên>": <số việc>}
}
```

Hạn phải quy ra ngày cụ thể, đã tính cả nội dung đính chính. `viec_theo_nguoi` chỉ gồm người có việc trong danh sách.
''', {'json': {'viec.json': ans}}, {'viec.json': js(ans)})
    return ans


def _hand(size):
    return ImageFont.truetype(str(FONTS / 'timesi.ttf'), size)


def write(im, x, y, s, r, size=27, fill='#1f3a93'):
    """Chữ nghiêng, từng ký tự lệch nhẹ như viết tay."""
    font = _hand(size)
    for ch in s:
        w = int(font.getlength(ch)) + 1
        if ch != ' ':
            t = Image.new('RGBA', (w + 26, size * 2), (0, 0, 0, 0))
            ImageDraw.Draw(t).text((13, size // 3), ch, font=font, fill=fill)
            t = t.rotate(r.uniform(-7, 7), resample=Image.BICUBIC)
            im.paste(t, (int(x) - 13, int(y) - size // 3 + r.randint(-2, 2)), t)
        x += w + r.uniform(-0.5, 1.2)
    return x


def phieu_tay():
    d, r = new('anh-01-phieu-dang-ky-viet-tay'), random.Random(101)
    f = d / 'environment/files'
    P = [('Nguyễn Thị Diễm', '0912 408 337', 'Tổ 3, ấp Bình Hòa', 'Yoga', 'Sáng thứ 7', 450000), ('Lê Bạch Vân', '0987 115 604', '18 Hàng Bún', 'Bơi', 'Chiều thứ 5', 600000), ('Trần Thạch Sơn', '0903 771 280', '5/2 Nguyễn Trãi', 'Cờ vua', 'Sáng chủ nhật', 350000),
         ('Trần Thanh Sơn', '0903 771 208', '52 Nguyễn Trãi', 'Bơi', 'Chiều thứ 3', 600000), ('Đỗ Quỳnh Giao', '0868 290 415', 'Chung cư Hoa Sữa, P.1207', 'Vẽ', 'Tối thứ 6', 500000), ('Võ Hữu Nghĩa', '0776 034 951', '77 Bến Nghé', 'Cờ vua', 'Sáng chủ nhật', 350000),
         ('Phạm Thúy Hằng', '0935 662 148', 'Xóm Đình, thôn Vĩnh Lộc', 'Yoga', 'Sáng thứ 7', 450000), ('Phạm Thùy Hạnh', '0935 626 184', '9 Lý Thường Kiệt', 'Vẽ', 'Tối thứ 6', 500000), ('Ngô Đình Tuấn', '0349 580 726', '101 Tô Hiệu', 'Bơi', 'Chiều thứ 5', 600000)]
    fee = {'Yoga': 450000, 'Bơi': 600000, 'Cờ vua': 350000, 'Vẽ': 500000}
    paid = [450000, 300000, 350000, 600000, 0, 350000, 200000, 500000, 600000]
    fix = {3: ('lop', 'Yoga', 'Bơi'), 7: ('sdt', '0935 626 148', '0935 626 184')}
    rows = []
    for i, (ten, sdt, dc, lop, buoi, _) in enumerate(P):
        im = Image.new('RGB', (880, 470), '#faf6ea')
        im.paste(page(('h', 'PHIẾU ĐĂNG KÝ LỚP NĂNG KHIẾU'), ('p', 'Nhà văn hóa phường Vĩnh Lộc')), (0, 0))
        g, y = ImageDraw.Draw(im), 130
        vals = [('Họ và tên', ten), ('Số điện thoại', sdt), ('Địa chỉ', dc), ('Lớp đăng ký', lop), ('Buổi học', buoi), ('Đã đóng', vnd(paid[i]) + ' đ' if paid[i] else 'chưa đóng')]
        for nhan, v in vals:
            g.text((44, y + 4), nhan + ':', font=ImageFont.truetype(str(FONTS / 'segoeui.ttf'), 20), fill='#222')
            g.line((230, y + 34, 830, y + 34), fill='#999')
            x = 240
            if i in fix and nhan == {'lop': 'Lớp đăng ký', 'sdt': 'Số điện thoại'}[fix[i][0]]:
                e = write(im, x, y, fix[i][1], r)
                g.line((x - 4, y + 18, e + 4, y + 13), fill='#1f3a93', width=3)
                x = e + 26
            write(im, x, y, v, r)
            y += 50
        photo(im, 1010 + i, 1.6, 10).save(_p(f / f'phieu/IMG_{2041 + i * 3}.jpg'), quality=82)
        rows.append([ten, sdt.replace(' ', ''), lop, paid[i], fee[lop] - paid[i]])
    png(f / 'hoc_phi.png', page(('h', 'HỌC PHÍ MỘT KHÓA (ĐỒNG)'), ('t', ['Lớp', 'Khóa hè (đã kết thúc)', 'Khóa thu đông 2026'], [('Yoga', '400.000', '450.000'), ('Bơi', '650.000', '600.000'), ('Cờ vua', '300.000', '350.000'), ('Vẽ', '450.000', '500.000')])))
    cols = ['ho_ten', 'so_dien_thoai', 'lop', 'da_dong', 'con_thieu']
    finish(d, 'anh', 2, 'csv', '''Nhập giúp các phiếu đăng ký viết tay khóa **thu đông 2026** trong `/app/files/phieu/` vào bảng. Chỗ nào người viết gạch bỏ thì lấy phần viết lại. Học phí xem ảnh `/app/files/hoc_phi.png`.

Ghi `/app/output/dang_ky.csv` (UTF-8, dấu phẩy, có tiêu đề), mỗi phiếu một dòng:

- `ho_ten`: đúng dấu như trên phiếu
- `so_dien_thoai`: 10 chữ số viết liền
- `lop`: tên lớp như trong bảng học phí
- `da_dong`, `con_thieu`: số nguyên đồng, không có thì ghi `0`

Không sửa các ảnh gốc.
''', {'csv': {'dang_ky.csv': {'cot': cols, 'dong': rows}}}, {'dang_ky.csv': csv_text(cols, rows)})
    return rows


def _p(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def kiem_ke():
    d, r = new('anh-02-to-kiem-ke-kho'), random.Random(102)
    f = d / 'environment/files'
    names = ['Ốc vít M6', 'Ốc vít M8', 'Băng keo điện', 'Dây rút 20 cm', 'Dây rút 30 cm', 'Găng tay vải', 'Găng tay cao su', 'Bóng đèn 9W', 'Bóng đèn 12W', 'Ổ cắm đôi', 'Ổ cắm ba', 'Cầu dao 20A', 'Cầu dao 32A', 'Ống nhựa 21', 'Ống nhựa 27', 'Keo dán ống',
             'Lưỡi cưa sắt', 'Mũi khoan 6', 'Mũi khoan 8', 'Sơn xịt đen', 'Sơn xịt bạc', 'Khẩu trang hộp', 'Giẻ lau cuộn', 'Pin AA vỉ 4']
    codes = [f'VT-{r.randint(100, 199)}{c}' for c in 'ABCDEFGHKLMNPQRSTUVXYZWJ']
    sys_, sheet, out = {}, [], []
    price = {c: r.randint(4, 180) * 1000 for c in codes}
    for i, (c, n) in enumerate(zip(codes, names)):
        so = r.randint(12, 480)
        sys_[c] = so
        diff = r.choice([0, 0, 0, 0, -1, 2, -7, 5, -12, -3])
        sheet.append((c, n, so + diff))
    for p in range(3):
        rows = sheet[p * 8:p * 8 + 8]
        im = page(('h', f'TỜ KIỂM KÊ KHO VẬT TƯ - TỜ {p + 1}/3'), ('p', 'Ngày kiểm: 28/11/2026. Số bị gạch là số ghi nhầm, lấy số viết bên cạnh.'), ('t', ['Mã vật tư', 'Tên vật tư', 'Số lượng đếm được', 'Ghi chú'], [(c, n, ' ' * 24, ' ' * 26) for c, n, _ in rows]))
        g = ImageDraw.Draw(im)
        y0 = im.height - 36 - 16 - 38 * 8 - 9 + 9
        px = im.load()
        cols = [x for x in range(30, im.width - 30) if all(px[x, yy][0] < 120 for yy in (y0 + 60, y0 + 64, y0 + 98))]
        x = cols[len([1 for a, b in zip([0] + cols, cols) if b - a > 5]) and next(i for i, k in enumerate(_starts(cols)) if i == 2) and cols.index(_starts(cols)[2])] + 14
        xn = _starts(cols)[3] + 10
        for k, (c, n, q) in enumerate(rows):
            y = y0 + k * 38 + 2
            if (p * 8 + k) % 7 == 2:
                e = write(im, x, y, str(q + 30), r, 25)
                g.line((x - 3, y + 17, e + 3, y + 12), fill='#1f3a93', width=3)
                write(im, e + 18, y, str(q), r, 25)
            else:
                write(im, x, y, str(q), r, 25)
            if (p * 8 + k) in (5, 13):
                write(im, xn, y, 'hàng hỏng, bỏ', r, 22)
        photo(im, 1020 + p, 1.0, 10).save(_p(f / f'to_kiem_ke_{p + 1}.jpg'), quality=85)
    items = list(sys_.items())
    r.shuffle(items)
    text(f / 'ton_so_sach.csv', '\ufeffMã vật tư;Tồn sổ sách;Đơn giá\n' + '\n'.join(f'{c};{q};{vnd(price[c])}' for c, q in items))
    lech, hong = [], [sheet[5][0], sheet[13][0]]
    for c, n, q in sheet:
        real = 0 if c in hong else q
        if real != sys_[c]:
            lech.append({'ma': c, 'chenh_lech': real - sys_[c], 'gia_tri': (real - sys_[c]) * price[c]})
    ans = {'chenh_lech': lech, 'tong_thieu': sum(x['gia_tri'] for x in lech if x['gia_tri'] < 0), 'tong_thua': sum(x['gia_tri'] for x in lech if x['gia_tri'] > 0), 'hang_hong': hong}
    finish(d, 'anh', 2, 'json', '''Thủ kho chụp ba tờ kiểm kê viết tay gửi về: `/app/files/to_kiem_ke_1.jpg` đến `to_kiem_ke_3.jpg`. Đối chiếu với tồn sổ sách `/app/files/ton_so_sach.csv` rồi báo chênh lệch.

- Vật tư ghi chú hàng hỏng, bỏ thì số đếm coi như 0.
- Chênh lệch = số đếm trừ tồn sổ sách; giá trị = chênh lệch nhân đơn giá.

Ghi `/app/output/chenh_lech.json`, chỉ liệt kê vật tư có chênh lệch khác 0:

```json
{
  "chenh_lech": [{"ma": "VT-...", "chenh_lech": 0, "gia_tri": 0}],
  "tong_thieu": 0,
  "tong_thua": 0,
  "hang_hong": ["VT-..."]
}
```

`tong_thieu` là tổng giá trị các dòng thiếu (số âm hoặc 0), `tong_thua` là tổng giá trị các dòng thừa. Các số đều là số nguyên.
''', {'json': {'chenh_lech.json': ans}}, {'chenh_lech.json': js(ans)})
    return sheet, ans


def _starts(cols):
    return [b for a, b in zip([-9] + cols, cols) if b - a > 5]


def bien_lai():
    d, r = new('anh-03-bien-lai-cong-tac'), random.Random(103)
    f = d / 'environment/files'
    # (loại, nơi bán, ngày, dòng hàng, thuế %, ghi chú, được tính?)
    B = [('di_chuyen', 'TAXI SAO BIỂN', '09/11/2026', [('Cước 14,2 km', 213000)], 0, '', 213000), ('an_uong', 'QUÁN CƠM NIÊU HƯƠNG QUÊ', '09/11/2026', [('Cơm phần', 180000), ('Nước suối', 20000)], 8, '', 216000),
         ('luu_tru', 'KHÁCH SẠN MÂY TRẮNG', '10/11/2026', [('Phòng đơn 1 đêm (đêm 09/11)', 650000), ('Giặt ủi', 90000)], 8, '', 702000), ('an_uong', 'BÚN CHẢ CÔ TUYẾT', '10/11/2026', [('Bún chả x2', 110000)], 0, '', 110000),
         ('di_chuyen', 'TAXI SAO BIỂN', '10/11/2026', [('Cước 6,8 km', 102000), ('Phí cầu đường', 15000)], 0, '', 117000), ('khac', 'NHÀ SÁCH TRÍ ĐỨC', '10/11/2026', [('In tài liệu 120 trang', 96000)], 0, '', 96000),
         ('an_uong', 'NHÀ HÀNG SÔNG TRĂNG', '10/11/2026', [('Lẩu cá', 420000), ('Bia lon x6', 150000), ('Cơm trắng', 30000)], 10, '', 495000), ('luu_tru', 'KHÁCH SẠN MÂY TRẮNG', '11/11/2026', [('Phòng đơn 1 đêm (đêm 10/11)', 650000)], 8, '', 702000),
         ('di_chuyen', 'BẾN XE MIỀN BIỂN', '11/11/2026', [('Vé xe khách chiều về', 260000)], 0, '', 260000), ('an_uong', 'CÀ PHÊ GÓC PHỐ', '12/11/2026', [('Cà phê x2', 70000)], 0, '', 0),
         ('an_uong', 'BÚN CHẢ CÔ TUYẾT', '10/11/2026', [('Bún chả x2', 110000)], 0, 'BẢN SAO', 0), ('di_chuyen', 'TAXI SAO BIỂN', '11/11/2026', [('Cước 11,0 km', 165000)], 0, 'ĐÃ HỦY CHUYẾN - HOÀN TIỀN', 0)]
    tot = {'di_chuyen': 0, 'an_uong': 0, 'luu_tru': 0, 'khac': 0}
    names, bad = r.sample(range(10, 99), len(B)), []
    F = lambda n, s: ImageFont.truetype(str(FONTS / n), s)
    for i, (loai, shop, ngay, items, vat, note, ok) in enumerate(B):
        im = Image.new('RGB', (430, 330 + 34 * len(items) + (70 if vat else 0) + (50 if note else 0)), '#fbfaf5')
        g, y = ImageDraw.Draw(im), 24
        g.text((215, y), shop, font=F('consolab.ttf', 23), fill='#222', anchor='ma')
        g.text((215, y + 34), 'BIÊN LAI THANH TOÁN', font=F('consola.ttf', 18), fill='#333', anchor='ma')
        g.text((24, y + 70), f'Ngày: {ngay}   Số: {4000 + (i if note != "BẢN SAO" else 3) * 17}', font=F('consola.ttf', 17), fill='#333')
        y += 110
        for n, v in items:
            g.text((24, y), n, font=F('consola.ttf', 17), fill='#333')
            g.text((406, y), vnd(v), font=F('consola.ttf', 17), fill='#333', anchor='ra')
            y += 34
        s = sum(v for _, v in items)
        g.line((24, y, 406, y), fill='#555')
        y += 12
        for n, v in ([('Cộng tiền hàng', s), (f'Thuế GTGT {vat}%', s * vat // 100)] if vat else []) + [('TỔNG CỘNG', s + s * vat // 100), ('Khách đưa', (s + s * vat // 100) // 100000 * 100000 + 100000)]:
            g.text((24, y), n, font=F('consolab.ttf' if n == 'TỔNG CỘNG' else 'consola.ttf', 18), fill='#222')
            g.text((406, y), vnd(v), font=F('consolab.ttf' if n == 'TỔNG CỘNG' else 'consola.ttf', 18), fill='#222', anchor='ra')
            y += 33
        if note:
            g.text((215, y + 12), f'** {note} **', font=F('consolab.ttf', 18), fill='#a22', anchor='ma')
        name = f'IMG_{names[i]}.jpg'
        photo(im, 1030 + i, 2.2, 11).save(_p(f / f'bien_lai/{name}'), quality=80)
        tot[loai] += ok
        if not ok:
            bad.append(name)
    text_pdf(f / 'quy_dinh_cong_tac.pdf', [('h', 'QUY ĐỊNH THANH TOÁN CÔNG TÁC PHÍ'), ('p', '1. Chỉ thanh toán biên lai phát sinh trong thời gian đi công tác. Biên lai bản sao, biên lai đã hủy hoặc đã hoàn tiền không được thanh toán.'),
        ('p', '2. Không thanh toán đồ uống có cồn và dịch vụ giặt ủi. Khi biên lai có các mục này thì trừ cả tiền hàng lẫn phần thuế GTGT của mục đó, phần còn lại vẫn thanh toán.'),
        ('p', '3. Số tiền thanh toán là số đã gồm thuế GTGT.'), ('p', '4. Các loại chi: di_chuyen (đi lại, cầu đường), an_uong (ăn uống), luu_tru (khách sạn), khac (in ấn, văn phòng phẩm).')])
    ans = {'theo_loai': tot, 'tong': sum(tot.values()), 'khong_thanh_toan': bad}
    finish(d, 'anh', 2, 'json', '''Anh Quý đi công tác từ **09/11/2026 đến hết 11/11/2026**, về nộp một loạt ảnh chụp biên lai trong `/app/files/bien_lai/`. Tính số tiền được thanh toán theo `/app/files/quy_dinh_cong_tac.pdf`.

Ghi `/app/output/cong_tac_phi.json`:

```json
{
  "theo_loai": {"di_chuyen": 0, "an_uong": 0, "luu_tru": 0, "khac": 0},
  "tong": 0,
  "khong_thanh_toan": ["IMG_xx.jpg"]
}
```

- Tiền là số nguyên đồng.
- `khong_thanh_toan`: tên các ảnh biên lai bị loại **toàn bộ**.
''', {'json': {'cong_tac_phi.json': ans}}, {'cong_tac_phi.json': js(ans)})
    return ans


ALL = [phu_luc, cong_van, bien_ban, phieu_tay, kiem_ke, bien_lai]
