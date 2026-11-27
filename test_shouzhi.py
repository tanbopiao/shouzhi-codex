# -*- coding: utf-8 -*-
"""shouzhi-codex 自测：selftest + 回归。

直接运行：python test_shouzhi.py
"""

from __future__ import annotations

import sys
import unittest

from shouzhi_codex import Article, Codex, CodexError, Ledger, Verdict


def always_pass(evidence):
    return True


def require_name(evidence):
    return "name" in evidence


def require_score_at_least(threshold):
    def judge(evidence):
        return evidence.get("score", 0) >= threshold
    return judge


def boom(evidence):
    raise RuntimeError("判定函数炸了")


class TestArticle(unittest.TestCase):
    def test_条款构造校验(self):
        with self.assertRaises(CodexError):
            Article("", "条文", always_pass)
        with self.assertRaises(CodexError):
            Article("A1", "", always_pass)
        with self.assertRaises(CodexError):
            Article("A1", "条文", "不是函数")

    def test_判定函数执行(self):
        a = Article("A1", "证据须含 name", require_name)
        self.assertTrue(a.evaluate({"name": "元枢"}))
        self.assertFalse(a.evaluate({}))

    def test_判定函数异常视为不通过(self):
        a = Article("A1", "判定函数不得抛异常", boom)
        self.assertFalse(a.evaluate({"anything": 1}))


class TestCodex(unittest.TestCase):
    def setUp(self):
        self.codex = Codex("测试法典")
        self.codex.promulgate(Article("A1", "证据须含 name", require_name), note="首条")
        self.codex.promulgate(Article("A2", "score 不得低于 60",
                                      require_score_at_least(60)))

    def test_重复颁布驳回(self):
        dup = Article("A1", "重复编号", always_pass)
        with self.assertRaises(CodexError):
            self.codex.promulgate(dup)

    def test_裁决通过入册(self):
        v = self.codex.adjudicate("A1", {"name": "元枢"})
        self.assertTrue(v.passed)
        self.assertEqual(len(self.codex.ledger), 1)

    def test_裁决驳回入册(self):
        v = self.codex.adjudicate("A2", {"score": 59})
        self.assertFalse(v.passed)
        self.assertEqual(len(self.codex.ledger), 1)

    def test_查无条款(self):
        with self.assertRaises(CodexError):
            self.codex.adjudicate("A99", {})

    def test_修订留痕且版本递增(self):
        self.codex.amend("A2", "score 不得低于 80", require_score_at_least(80), note="收紧")
        v = self.codex.adjudicate("A2", {"score": 70})
        self.assertFalse(v.passed)  # 新标准 80，70 不再通过
        self.assertEqual(v.article_version, 2)
        amendments = self.codex.amendments()
        self.assertEqual(len(amendments), 3)  # 颁布×2 + 修订×1
        self.assertEqual(amendments[-1]["action"], "amend")
        self.assertIn("old_fingerprint", amendments[-1])

    def test_废止后不得据以裁决(self):
        self.codex.revoke("A1", note="过时")
        v = self.codex.adjudicate("A1", {"name": "元枢"})
        self.assertFalse(v.passed)
        self.assertEqual(v.reason, "条款已废止，不得据以裁决")
        with self.assertRaises(CodexError):
            self.codex.amend("A1", "改文", always_pass)

    def test_检索(self):
        hits = self.codex.search("score")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0].article_id, "A2")
        self.assertEqual(len(self.codex.active_articles()), 2)

    def test_法典自检(self):
        self.codex.adjudicate("A1", {"name": "元枢"})
        report = self.codex.audit()
        self.assertTrue(report["ledger_intact"])
        self.assertEqual(report["precedents"], 1)
        self.assertEqual(report["articles_total"], 2)


class TestLedger(unittest.TestCase):
    def _verdict(self, passed=True):
        return Verdict("A1", 1, {"k": "v"}, passed, "测试")

    def test_链条完整(self):
        ledger = Ledger()
        for i in range(5):
            ledger.append(self._verdict(i % 2 == 0), tick=i + 1)
        self.assertTrue(ledger.verify())
        self.assertEqual(len(ledger), 5)

    def test_篡改现形(self):
        ledger = Ledger()
        for i in range(3):
            ledger.append(self._verdict(), tick=i + 1)
        # 篡改中间一条判词的证据
        ledger._entries[1]["verdict"]["evidence"]["k"] = "被改过"
        self.assertFalse(ledger.verify())

    def test_删除现形(self):
        ledger = Ledger()
        for i in range(3):
            ledger.append(self._verdict(), tick=i + 1)
        del ledger._entries[0]
        self.assertFalse(ledger.verify())


def run(verbosity=2):
    suite = unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__])
    runner = unittest.TextTestRunner(verbosity=verbosity)
    result = runner.run(suite)
    return result


if __name__ == "__main__":
    result = run()
    sys.exit(0 if result.wasSuccessful() else 1)
