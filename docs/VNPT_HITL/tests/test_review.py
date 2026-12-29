"""Chạy offline với dữ liệu giả lập, không đọc job của đội."""
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'eval'))
import review_dev as rv
MAIL_OK={"op":"insert","table":"outbox","row":{"in_reply_to":"M-501","to_addr":"truong.phong@hoabinh.vn","subject":"Re",
          "body":"Nhà cung cấp đề xuất: NCC-B\nTổng giá trị: 52531200 đồng\nBáo giá bị loại: NCC-A"}}
def mail(d):return rv.observe(rv.MAIL,rv.EXPECTED[rv.MAIL],"test",d)
class TestReview(unittest.TestCase):
    def test_missing(self):
        self.assertEqual(mail(None)[:2],("KHỚP","CHƯA RÕ"))
    def test_empty(self):
        self.assertEqual(mail([])[:2],("KHỚP","KHÔNG THẤY THAY ĐỔI"))
    def test_once(self):
        self.assertEqual(mail([MAIL_OK])[1],"CÓ DỮ LIỆU ĐỂ DUYỆT")
    def test_twice(self):
        self.assertEqual(mail([MAIL_OK,MAIL_OK])[1],"CẦN KIỂM TRA")
    def test_wrong_thread(self):
        bad=dict(MAIL_OK,row=dict(MAIL_OK["row"],in_reply_to="M-555"))
        self.assertEqual(mail([bad])[1],"CẦN KIỂM TRA")
    def test_approvals(self):
        for n in [rv.VOUCHER,rv.CREDIT]:
            gold=rv.EXPECTED[n]
            states=[{"table":rv.TABLE[n],"op":"update","old":{"status":"pending"},"row":{"id":k,"status":"accepted"}} for k in gold['da_duyet']]
            self.assertEqual(rv.observe(n,gold,"test",states)[1],"CẦN KIỂM TRA")
            for k,v in gold['tu_choi'].items():states.append({"table":rv.TABLE[n],"op":"update","row":{"id":k,"status":"rejected","reason_code":v}})
            self.assertEqual(rv.observe(n,gold,"test",states)[1],"CÓ DỮ LIỆU ĐỂ DUYỆT")
    def test_whitelist(self):
        with TemporaryDirectory() as d:
            r=Path(d)
            for n in (rv.VOUCHER,rv.CREDIT,rv.MAIL):
                p=r/(n[:23]+'__abcd');p.mkdir()
                (p/'result.json').write_text(json.dumps({'task_name':'btc/'+n}))
            split={'dev':[rv.MAIL,rv.CREDIT],'holdout':[rv.CREDIT]}
            self.assertEqual([x[0] for x in rv.gather(r,split)],[rv.MAIL])
    def test_broken_diff(self):
        with TemporaryDirectory() as d:
            p=Path(d)/'artifacts';p.mkdir()
            (p/'db_diff.jsonl').write_text('bad json')
            self.assertIsNone(rv.load_trial(Path(d))[-1])
    def test_real_format(self):
        row=json.dumps(MAIL_OK,ensure_ascii=False)
        for text,want in [(row+'\n{"_end": true, "n": 1}\n',[MAIL_OK]),('{"_end": true, "n": 0}\n',[]),
                          (row+'\n',None),(row+'\n{"_end": true, "n": 2}\n',None),('',None)]:
            with TemporaryDirectory() as d:
                p=Path(d)/'artifacts'/'out';p.mkdir(parents=True)
                (p/'db_diff.jsonl').write_text(text,encoding='utf-8')
                self.assertEqual(rv.load_trial(Path(d))[-1],want)
    def test_no_evidence(self):
        with patch("builtins.input",side_effect=["y","y","y",""]):
            self.assertEqual(rv.annotate({})['review'],'UNKNOWN')
    def test_true_pass(self):
        with patch("builtins.input",side_effect=["y","y","y","Đã kiểm một thư"]):
            self.assertEqual(rv.annotate({})['review'],'PASS')
    def test_human_correction(self):
        with patch("builtins.input",side_effect=["y","n","y","1","23","Gửi một lần","Hộp thư trống"]):
            self.assertEqual(rv.annotate({})['review'],'FAIL')
if __name__=='__main__':unittest.main()
