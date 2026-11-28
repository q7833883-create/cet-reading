# 四六级每日阅读 — 编辑指南

网站：https://kingwang.me ，源码就是这个仓库。

## 能改什么

- **改文章内容**：改 `data/` 里对应的 JSON。文件名就是规则：`cet4-202106-p1.json` = 四级 / 2021 年 6 月 / 第 1 篇，`cet6-202506-p2.json` = 六级 / 2025 年 6 月 / 第 2 篇；`cet4-d1.json` 这种是每日阅读。字段照着原来的格式改，别改字段名。
- **改样式 / 功能**：改 `site-template.html`。
- **不要直接改 `index.html`**：它是生成文件，下次构建会被覆盖掉。

## 改完怎么生效

在 GitHub 网页上改完点提交就行，但**自动构建还没开通**（GitHub 要求一次 workflow 授权，当前登录没有这个权限）。开通前：改完跟 Muse 说一声，他来重新生成并上线（半分钟的事）。开通后：提交即自动上线，不用找人。

自动构建的配置文件已备好（`.github/workflows/build.yml`），等 workflow 授权开通后推送即生效。

## 本地改（电脑上有源码时）

```bash
python3 validate.py data/*.json   # 先校验，全部通过再继续
python3 build-site.py              # 生成 site.html
cp site.html index.html            # 覆盖上线文件
git add -A && git commit -m "更新内容" && git push
```

## 懒得动手

直接跟 Muse 说改什么，他改完同步到这里。
