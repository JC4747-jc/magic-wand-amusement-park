"""Check the r24 physical observation sheet without accepting device evidence."""
import csv, hashlib, io, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEMPLATE = '0bf58e45e74c470cd5964314e65a7c88ab6ece37ed8fcae534f41f75031b73f9'


def rows(blob):
    return list(csv.reader(io.StringIO(blob.decode('utf-8-sig'), newline=''), strict=True))


def inspect(blob):
    raw = (HERE / 'YOLO.csv').read_bytes()
    if hashlib.sha256(raw).hexdigest() != TEMPLATE:
        raise ValueError('原始表格已改变，请用未填的原版 YOLO.csv 作对照')
    reference = rows(raw)
    data = rows(blob)
    if not data or data[0] != reference[0]:
        raise ValueError('表头不符，请使用实物测试 CSV')
    expected = {tuple(row[:6]) for row in reference[1:]}
    result = dict(scope='仅核对实物自报表，未验收设备、录屏或日志', recorded=0, untested=0,
                  missingFields={}, review=[], accepted=False)
    for line, row in enumerate(data[1:], 2):
        key = tuple(row[:6])
        if len(row) != len(reference[0]) or key not in expected:
            raise ValueError(f'第 {line} 行重复、列数错误或版本、入口、案例与动作不符')
        expected.remove(key)
        label = row[2] + '-' + row[3]
        status = row[6].strip()
        if not status:
            raise ValueError(f'{label} 需要填写状态，未测试请保留未测')
        if status == '未测':
            result['untested'] += 1
            continue
        result['recorded'] += 1
        required = [7, 8, 9, 10, 13, 14]
        if row[2] != '实物识别':
            required += [11, 12]
        missing = [reference[0][i] for i in required if not row[i].strip()]
        if missing:
            result['missingFields'][label] = missing
        if status != '符合预期':
            result['review'].append(label)
    if expected:
        raise ValueError(f'缺少 {len(expected)} 项，未测行也请保留')
    return result


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit('请指定回传 CSV 的位置')
    try:
        print(json.dumps(inspect(Path(sys.argv[1]).read_bytes()), ensure_ascii=False, indent=2))
    except (ValueError, csv.Error, OSError) as error:
        sys.exit(str(error))
