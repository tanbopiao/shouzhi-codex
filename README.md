# shouzhi-codex · 手知法典

> **命名即种子（Naming as Seed）**：本仓从道统命名生长而来——名字承载「命名 → 逻辑本体 → 架构 → 算子」的映射，架构从名字里长出来。
> 理念全文：《[命名即种子：从道统长出的软件生长范式](https://www.huodouai.com/whitepaper/naming-as-seed-article-20261128.html)》 · 仓库全景：[开源窗户](https://www.huodouai.com/whitepaper/opensource-window-20261128.html)


> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
**Shouzhi Codex · Compendium of Mythical Beasts**

A reserved project for a structured compendium of mythical beasts: entries, illustrations, attributes and lineage, designed to be machine-readable.

> This repository is a placeholder. Implementation, assets and documentation will be published here in future releases.

- Status: reserved / early design
- License: Apache-2.0
- Homepage: https://huodouai.com

---

## 命名即种子

**手知**（shǒuzhī）——亲手可验。判定不诉诸权威断言，而诉诸可执行验证：条款自带判定函数，证据交进去，判词自己长出来。验不了，就等于没验过。

**法典**（codex）——规则全集。条款化立规、修订留痕、废止可查，法典是活的规则集，不是死文档。

### 道统映射表

| 汉字 | 道统 | 算子 | 职责 |
|------|------|------|------|
| 手 | 亲手可验 | `Article.evaluate` | 判定函数亲手执行，异常视为不通过 |
| 知 | 可执行验证 | `Article.judge` | 条款自带判定函数，同证据同结果 |
| 法 | 规则全集 | `Codex` | 颁布 / 修订 / 废止 / 查询，全程留痕 |
| 典 | 条款化判定 | `Verdict` + `Ledger` | 判词附证据所依，判例册链式哈希、篡改现形 |

## 四个算子

- **Article · 条款** —— 编号 + 条文 + 可执行判定函数。判定函数必须纯：同样的证据永远得到同样的结果。
- **Codex · 法典** —— 条款集的生命周期管理：`promulgate` 颁布、`amend` 修订（版本递增、旧版指纹留痕）、`revoke` 废止（废止后不得据以裁决）、`search` 检索。
- **Verdict · 判词** —— 一次裁决的完整记录：依何条、何版本、凭何证据、判了什么、理由为何。
- **Ledger · 判例册** —— 链式哈希留痕，每条判例锚定前一条，篡改或删除任何一条都会断链现形。

## 快速上手

```python
from shouzhi_codex import Article, Codex

codex = Codex("我的法典")
codex.promulgate(Article(
    "A1", "交付物须含自测",
    lambda e: e.get("has_test", False),
))

verdict = codex.adjudicate("A1", {"has_test": True})
print(verdict.passed)   # True
print(codex.audit())    # 法典自检：判例册验链 + 修订留痕
```

## 设计底线

1. 纯标准库，零第三方依赖。
2. 判定函数异常一律视为不通过——验不了等于没验过。
3. 一切裁决入判例册，链式哈希，篡改现形。
4. 废止条款不得据以裁决，修订必须留旧版指纹。

## 自测

```bash
python test_shouzhi.py
```

## License

Apache-2.0

<!-- PORTAL:START (auto portal links, do not remove) -->

---

<p align="center">🧩 <a href="https://www.modelscope.cn/profile/zongyuanroot">魔搭 · ModelScope 作品页</a></p>
<!-- PORTAL:END -->


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is shouzhi-codex?**
shouzhi-codex · 手知法典 (shouzhi-codex) — A reserved project for a structured compendium of mythical beasts: entries, illustrations, attributes and lineage, desig. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

## Agent 一键接入

```bash
# 安装与使用见 README 快速开始节
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
