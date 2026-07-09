# Canadian Course Excel Enricher

批量读取加拿大大学课程列表 Excel，输出符合模板字段的新 Excel，并在 `Field Sources` sheet 中记录字段来源。

## 当前可运行能力

- 支持单个 `.xlsx` 文件或一个文件夹批量处理。
- 输出主表 `Courses`，包含第一版模板字段。
- 读取课程官网页面，尽量提取 intake、application deadline、tuition、duration、introduction 和英语成绩。
- 可配置学校通用官网页面，用于批量补全 tuition、English requirements、country-specific admissions、deadlines 等字段。
- URL 去重、并发抓取，并把页面文本缓存到 `.course-page-cache`，降低重复运行成本。
- 输出 `Field Sources`，记录从输入表或官网页面得到的字段来源。
- 没有明确来源的字段保持空白。

## 使用方式

## 安装 uv

如果本机还没有 `uv`，可以任选一种方式安装：

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

macOS 也可以用 Homebrew：

```bash
brew install uv
```

安装后检查版本：

```bash
uv --version
```

## 安装项目

第一次使用前，在项目目录同步依赖：

```bash
uv sync
```

这会创建本项目专用的 `.venv`，并安装 `openpyxl` 等依赖。

## 运行项目

处理单个 Excel：

```bash
uv run enrich-courses --input path/to/input.xlsx --output-dir outputs
```

也可以处理文件夹：

```bash
uv run enrich-courses --input path/to/input_folder --output-dir outputs
```

如需加入学校通用页面，先参考 `examples/school_sources.example.json` 创建配置文件：

```json
{
  "Example University": {
    "tuition": ["https://example.edu/international/tuition-fees"],
    "english": ["https://example.edu/admissions/english-language-requirements"],
    "academic": ["https://example.edu/admissions/country-specific-requirements"],
    "deadlines": ["https://example.edu/admissions/application-deadlines"]
  }
}
```

然后运行：

```bash
uv run enrich-courses \
  --input path/to/input_folder \
  --output-dir outputs \
  --school-sources path/to/school_sources.json
```

如需只做模板转换、不访问网站：

```bash
uv run enrich-courses --input path/to/input.xlsx --output-dir outputs --offline
```

本项目依赖 `openpyxl` 读写 Excel。网页抓取和文本解析使用 Python 标准库。

## 测试

```bash
uv run python -m unittest discover -s tests
```
