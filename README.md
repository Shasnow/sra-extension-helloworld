# SRA 扩展仓库模板

这是一个最小可用的 SRA 扩展仓库，示例代码是一个简单的 HelloWorld 扩展。把本目录内容复制到
你自己的仓库（或设为 GitHub 模板仓库）后按下面步骤修改即可。

## 1. 修改标识

编辑 `extension.json`：

| 字段 | 要求 |
|---|---|
| `identifier` | `Publisher.Extension`，只能有一个点，每段只含字母、数字、下划线 |
| `extension_id` | 运行时 id，需与 `__init__.py` 中 `@extension(extension_id=...)` 一致 |
| `version` | 与 Release 标签一致，例如 `1.0.0` |
| `display` | 至少包含一种语言的展示名与说明 |
| `author` / `license` | 作者与 SPDX 许可证 |

`extension_id` 不能占用内置扩展的 id。
同时修改 `locales/*.json` 中的展示名、说明与配置字段文案。

## 2. 本地调试

把整个仓库目录放到 SRA 的扩展目录下，目录名必须等于 `identifier`：

```text
<SRA>/extensions/Example.HelloWorld/
```

启动 SRA 后执行：

```text
extension reload
extension run HelloWorldExample
```

`extension config` 可以查看/修改扩展配置，`extension schema` 可以查看配置表单结构。

## 3. 发布产物

更新 `extension.json` 的 `version` 后打标签并推送：

```bash
git tag 1.0.0
git push origin 1.0.0
```

GitHub Actions 会运行 `scripts/build_release.py`，生成
`dist/<identifier>-<version>.zip` 并创建同名 Release。本地也可以手动打包：

```bash
python scripts/build_release.py
```

输出中的 `size` 与 `sha256` 即索引清单需要的值。

## 4. 提交到索引仓库

在 [sra-extensions](https://github.com/StarRailAssistant/sra-extensions) 中运行：

```bash
python scripts/submit.py --interactive
```

填入 Release zip 的 HTTPS 直链，脚本会自动读取包内 `extension.json` 并计算校验值，
按提示补齐兼容范围、权限与发布时间后生成清单，提交 PR 即可。

## 包结构要求

- zip 顶层必须只有一个目录，且目录名等于 `identifier`；
- 包内必须包含 `__init__.py` 与 `extension.json`；
- 包内 `extension.json` 的 `identifier`、`extension_id`、`version` 必须与索引清单一致；
- 不要包含 `.exe`、`.dll`、`.pyd`、`.pyc`、`.so`、`.dylib` 或 `__pycache__`；
- 扩展在 SRA 进程内运行，请只声明实际需要的 `capabilities`。
