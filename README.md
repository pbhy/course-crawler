# Canadian Course Excel Enricher

批量读取加拿大大学课程列表 Excel，输出符合模板字段的新 Excel，并在 `Field Sources` sheet 中记录字段来源。

## 当前可运行能力

- 支持单个 `.xlsx` 文件或一个文件夹批量处理。
- 输出主表 `Courses`，包含第一版模板字段。
- 输出 `Field Sources`，记录从输入表复制得到的字段来源。
- 没有明确来源的字段保持空白。

## 使用方式

```bash
python -m course_excel_enricher --input path/to/input.xlsx --output-dir outputs
```

也可以处理文件夹：

```bash
python -m course_excel_enricher --input path/to/input_folder --output-dir outputs
```

本项目依赖 `openpyxl` 读写 Excel。后续阶段会加入官网页面抓取、字段提取和学校通用页面复用。
