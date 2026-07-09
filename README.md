# Canadian Course Excel Enricher

批量读取加拿大大学课程列表 Excel，输出符合模板字段的新 Excel，并在 `Field Sources` sheet 中记录字段来源。

## 当前可运行能力

- 支持单个 `.xlsx` 文件或一个文件夹批量处理。
- 输出主表 `Courses`，包含第一版模板字段。
- 读取课程官网页面，尽量提取 intake、application deadline、tuition、duration、introduction 和英语成绩。
- 输出 `Field Sources`，记录从输入表或官网页面得到的字段来源。
- 没有明确来源的字段保持空白。

## 使用方式

```bash
python -m course_excel_enricher --input path/to/input.xlsx --output-dir outputs
```

也可以处理文件夹：

```bash
python -m course_excel_enricher --input path/to/input_folder --output-dir outputs
```

如需只做模板转换、不访问网站：

```bash
python -m course_excel_enricher --input path/to/input.xlsx --output-dir outputs --offline
```

本项目依赖 `openpyxl` 读写 Excel。网页抓取和文本解析使用 Python 标准库。
