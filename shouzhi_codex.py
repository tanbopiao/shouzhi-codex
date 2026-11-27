# -*- coding: utf-8 -*-
"""shouzhi-codex · 手知法典

命名即种子的道统映射：
  手知 —— 亲手可验。一切判定不诉诸权威断言，而诉诸可执行验证：
          条款自带判定函数，证据交进去，判词自己长出来。
  法典 —— 规则全集。条款化立规、修订留痕、废止可查，
          法典是活的规则集，不是死文档。

四个算子：
  Article  条款    —— 编号 + 条文 + 可执行判定函数
  Codex    法典    —— 条款集的颁布 / 修订 / 废止 / 查询，全程留痕
  Verdict  判词    —— 通过或驳回，附证据与所依条款
  Ledger   判例册  —— 链式哈希留痕，篡改现形

纯标准库，无第三方依赖。
"""

from __future__ import annotations

import hashlib
import json
from typing import Any, Callable, Dict, List, Optional


# ---------------------------------------------------------------------------
# 基础工具
# ---------------------------------------------------------------------------

def _canonical(obj: Any) -> str:
    """规范化序列化：键排序、无空格，保证哈希确定性。"""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _digest(obj: Any) -> str:
    return hashlib.sha256(_canonical(obj).encode("utf-8")).hexdigest()


class CodexError(Exception):
    """法典操作违规。"""


# ---------------------------------------------------------------------------
# Article · 条款
# ---------------------------------------------------------------------------

class Article:
    """一条法条：编号、条文、可执行判定函数。

    judge 接收证据字典，返回 bool。判定函数必须纯函数：
    同样的证据永远得到同样的结果——这是"手知"的底线。
    """

    def __init__(self, article_id: str, text: str,
                 judge: Callable[[Dict[str, Any]], bool]):
        if not article_id or not isinstance(article_id, str):
            raise CodexError("条款编号不得为空")
        if not text or not isinstance(text, str):
            raise CodexError("条文明文不得为空")
        if not callable(judge):
            raise CodexError("条款必须携带可执行判定函数")
        self.article_id = article_id
        self.text = text
        self.judge = judge
        self.version = 1
        self.revoked = False

    def evaluate(self, evidence: Dict[str, Any]) -> bool:
        """执行判定。判定函数抛出的异常一律视为不通过——
        亲手可验的另一半含义：验不了，就等于没验过。"""
        try:
            result = self.judge(evidence)
        except Exception:
            return False
        return bool(result)

    def fingerprint(self) -> str:
        return _digest({
            "article_id": self.article_id,
            "text": self.text,
            "version": self.version,
            "revoked": self.revoked,
        })


# ---------------------------------------------------------------------------
# Verdict · 判词
# ---------------------------------------------------------------------------

class Verdict:
    """一次裁决的完整记录：谁、依何条、凭何证据、判了什么。"""

    def __init__(self, article_id: str, article_version: int,
                 evidence: Dict[str, Any], passed: bool, reason: str):
        self.article_id = article_id
        self.article_version = article_version
        self.evidence = evidence
        self.passed = passed
        self.reason = reason

    def to_dict(self) -> Dict[str, Any]:
        return {
            "article_id": self.article_id,
            "article_version": self.article_version,
            "evidence": self.evidence,
            "passed": self.passed,
            "reason": self.reason,
        }

    def __repr__(self) -> str:
        mark = "通过" if self.passed else "驳回"
        return f"<Verdict {self.article_id} v{self.article_version} {mark}>"


# ---------------------------------------------------------------------------
# Ledger · 判例册（链式哈希）
# ---------------------------------------------------------------------------

class Ledger:
    """判例册：每条判例的哈希锚定前一条，篡改任何一条都会断链现形。"""

    def __init__(self):
        self._entries: List[Dict[str, Any]] = []
        self._head: str = "0" * 64

    @property
    def head(self) -> str:
        return self._head

    def __len__(self) -> int:
        return len(self._entries)

    def append(self, verdict: Verdict, tick: int) -> str:
        entry = {
            "seq": len(self._entries) + 1,
            "tick": tick,
            "verdict": verdict.to_dict(),
            "prev": self._head,
        }
        entry["digest"] = _digest(entry)
        self._entries.append(entry)
        self._head = entry["digest"]
        return entry["digest"]

    def entries(self) -> List[Dict[str, Any]]:
        return [dict(e) for e in self._entries]

    def verify(self) -> bool:
        """逐条重算链式哈希。任何一条被改动，链条即断。"""
        prev = "0" * 64
        for entry in self._entries:
            check = {k: entry[k] for k in ("seq", "tick", "verdict", "prev")}
            if entry["prev"] != prev:
                return False
            if _digest(check) != entry["digest"]:
                return False
            prev = entry["digest"]
        return prev == self._head


# ---------------------------------------------------------------------------
# Codex · 法典
# ---------------------------------------------------------------------------

class Codex:
    """法典：条款集 + 修订留痕 + 判例册。

    用法：
        codex = Codex()
        codex.promulgate(Article("A1", "证据须含 name", lambda e: "name" in e))
        verdict = codex.adjudicate("A1", {"name": "元枢"})
    """

    def __init__(self, name: str = "手知法典"):
        self.name = name
        self._articles: Dict[str, Article] = {}
        self._amendments: List[Dict[str, Any]] = []
        self.ledger = Ledger()
        self._tick = 0

    # -- 条款管理 ----------------------------------------------------------

    def promulgate(self, article: Article, note: str = "") -> None:
        """颁布新条款。编号已存在时驳回——修订请走 amend。"""
        if article.article_id in self._articles:
            raise CodexError(f"条款 {article.article_id} 已存在，修订请走 amend")
        self._articles[article.article_id] = article
        self._amendments.append({
            "action": "promulgate",
            "article_id": article.article_id,
            "version": article.version,
            "fingerprint": article.fingerprint(),
            "note": note,
        })

    def amend(self, article_id: str, new_text: str,
              new_judge: Callable[[Dict[str, Any]], bool], note: str = "") -> None:
        """修订条款：版本号递增，旧版指纹留痕。"""
        article = self._require(article_id)
        if article.revoked:
            raise CodexError(f"条款 {article_id} 已废止，须先重新颁布")
        old_fp = article.fingerprint()
        article.text = new_text
        article.judge = new_judge
        article.version += 1
        self._amendments.append({
            "action": "amend",
            "article_id": article_id,
            "version": article.version,
            "old_fingerprint": old_fp,
            "new_fingerprint": article.fingerprint(),
            "note": note,
        })

    def revoke(self, article_id: str, note: str = "") -> None:
        """废止条款：废止后不得再据以裁决。"""
        article = self._require(article_id)
        if article.revoked:
            raise CodexError(f"条款 {article_id} 已废止")
        article.revoked = True
        self._amendments.append({
            "action": "revoke",
            "article_id": article_id,
            "version": article.version,
            "fingerprint": article.fingerprint(),
            "note": note,
        })

    def _require(self, article_id: str) -> Article:
        if article_id not in self._articles:
            raise CodexError(f"查无条款 {article_id}")
        return self._articles[article_id]

    # -- 查询 --------------------------------------------------------------

    def get(self, article_id: str) -> Optional[Article]:
        return self._articles.get(article_id)

    def search(self, keyword: str) -> List[Article]:
        """按条文关键词检索（含已废止条款，废止状态随条可见）。"""
        return [a for a in self._articles.values() if keyword in a.text]

    def active_articles(self) -> List[Article]:
        return [a for a in self._articles.values() if not a.revoked]

    def amendments(self) -> List[Dict[str, Any]]:
        return [dict(a) for a in self._amendments]

    # -- 裁决 --------------------------------------------------------------

    def adjudicate(self, article_id: str, evidence: Dict[str, Any],
                   reason: str = "") -> Verdict:
        """依条款裁决。流程：查条 → 验废止 → 执行判定 → 判词入册。"""
        article = self._require(article_id)
        if article.revoked:
            verdict = Verdict(article_id, article.version, evidence,
                              False, "条款已废止，不得据以裁决")
        else:
            passed = article.evaluate(evidence)
            verdict = Verdict(article_id, article.version, evidence,
                              passed, reason or ("判定函数执行通过" if passed else "判定函数执行不通过"))
        self._tick += 1
        self.ledger.append(verdict, self._tick)
        return verdict

    def audit(self) -> Dict[str, Any]:
        """法典自检：判例册验链 + 修订留痕完整性。"""
        return {
            "name": self.name,
            "articles_total": len(self._articles),
            "articles_active": len(self.active_articles()),
            "amendments": len(self._amendments),
            "precedents": len(self.ledger),
            "ledger_intact": self.ledger.verify(),
            "ledger_head": self.ledger.head,
        }
