# tools/ - 文本提取与翻译工具链（开发用）

这些脚本在本机以硬编码的 `D:\YandereSimLauncher\YandereSimulator` 路径运行，
移植到别的机器改开头的 `DLL` / `DATA` 常量即可。

| 脚本 | 作用 |
|---|---|
| `us_heap.py` | 手写 PE/CLI metadata 解析器，读取 Assembly-CSharp.dll 的 `#US` UTF-16 字符串堆 |
| `extract_strings.py` | 导出 `strings_all.json` 与 `ui_candidates.tsv` |
| `scan_scene_texts.py` / `scan_scene_texts2.py` | 扫 `level*` 场景里的文本（后者允许内嵌换行） |
| `scan_big_levels.py` | 专扫被之前 200MB 限制跳过的 level12 / level63 |
| `scan_all_assets.py` | 扫全部 *.assets / globalgamemanagers / StreamingAssets JSON |
| `mt_translate.py` | 批量机翻（Google `clients5` 端点，走代理），带缓存 `mt_cache.json` |
| `translate_*.py` / `scene_translate*.py` | 各批次的补翻脚本（场景、dump、全量、大场景） |
| `translate_dump.py` | 把运行时 dump 的未翻译文本补进缓存 |
| `glossary_fix.py` | 术语统一（Senpai→前辈、rival→情敌…） |
| `fix_junk_tails.py` | 清理扫描时尾部粘连杂字符的 key（如 `…utility.M`） |
| `write_translation_file.py` | 生成 XUnity 格式的 `zz_build535.txt`（含 `\n`/`%3D`/`%2F%2F` 转义） |
| `apply_inplace.py` / `make_starter.py` | 早期方案：不改 DLL 资源的 #US 堆原地等长替换（保留供参考） |

数据文件：`strings_all.json`（#US 全量）、`ui_candidates.tsv`（筛选后的候选）、`starter_zh.json`、`stats.txt`。

流程（复现用）：extract → scan → mt_translate / translate_* → glossary_fix → fix_junk_tails → write_translation_file。
