"""Compare v6 and v8 at the PICO candidate settings and package the run."""
import csv
import json
from pathlib import Path
import zipfile

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from train_lighter_v8 import OUT, RUN, SUBSETS, workflow

BASE = workflow.RUNS / 'lighter-yolo26n-assgn2-v6-50e'
COLORS = {'v6': '#2563eb', 'v8': '#f97316'}


def load_history(directory):
    with (directory / 'results.csv').open(newline='') as stream:
        return list(csv.DictReader(stream))


def plot_training(histories):
    columns = [key for key in histories['v8'][0] if 'loss' in key or key.startswith('metrics/')]
    fig, axes = plt.subplots(2, 5, figsize=(20, 8), layout='constrained')
    for ax, column in zip(axes.flat, columns):
        for version, history in histories.items():
            ax.plot([int(row['epoch']) for row in history],
                    [float(row[column]) for row in history], color=COLORS[version], label=version)
        ax.set(title=column, xlabel='Epoch')
        ax.grid(alpha=.2)
    axes.flat[0].legend()
    fig.suptitle('v6 and v8 training histories (different validation mixes)')
    fig.savefig(RUN / 'training_v6_vs_v8.png', dpi=150)
    plt.close(fig)


def evaluate_candidates():
    from ultralytics import YOLO
    results = {}
    for version, directory in (('v6', BASE), ('v8', RUN)):
        model = YOLO(str(directory / 'weights/best.pt'))
        for subset in SUBSETS:
            metrics = model.val(data=str(OUT / f'{subset}_eval.yaml'), split='test',
                                device=0, imgsz=640, iou=.7, conf=.28, max_det=5,
                                plots=True, batch=16, workers=0, verbose=False,
                                project=str(RUN / 'evaluation'), name=f'{subset}_{version}_pico_candidates')
            matrix = metrics.confusion_matrix.matrix
            tp, fp, fn = map(int, (matrix[0, 0], matrix[0, -1], matrix[-1, 0]))
            results[f'{subset}_{version}'] = dict(tp=tp, fp=fp, fn=fn,
                                                   precision=tp / (tp + fp) if tp + fp else 0,
                                                   recall=tp / (tp + fn) if tp + fn else 0)
    (RUN / 'pico_candidate_metrics.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
    return results


def replay_captures():
    import cv2
    from ultralytics import YOLO
    from compare_follow_continuity import continuity, extract_boxes

    source = Path(__file__).resolve().parents[1] / '.codex-tmp/follow-continuity-20261112/input-frames.json'
    if not source.is_file():
        return None
    frames = json.loads(source.read_text(encoding='utf-8'))
    images = []
    for frame in frames:
        image = cv2.imread(frame['image'])
        if image is None:
            return None
        ok, packed = cv2.imencode('.jpg', image, [cv2.IMWRITE_JPEG_QUALITY, 90])
        if not ok:
            return None
        images.append(cv2.imdecode(packed, cv2.IMREAD_COLOR))
    replay = {}
    for version, directory in (('v6', BASE), ('v8', RUN)):
        model = YOLO(str(directory / 'weights/best.pt'))
        rows = []
        for frame, image in zip(frames, images):
            result = model.predict(image, conf=.28, max_det=5, imgsz=640, iou=.7, device=0, verbose=False)[0]
            height, width = image.shape[:2]
            rows.append(dict(timestamp_s=frame['timestamp_s'], frame_id=frame['frame_id'],
                             width=width, height=height, detections=extract_boxes(result)))
        replay[version] = dict(frames=rows, thresholds=[continuity(rows, threshold) for threshold in (.28, .5)])
    result = dict(scope='Sparse unlabeled PICO images captured 2026-11-03. Prediction presence only.',
                  models=replay)
    (RUN / 'pico_replay.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    return result


def plot_comparison(metrics, candidates):
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6), layout='constrained')
    for index, (version, color) in enumerate(COLORS.items()):
        ticks = np.arange(len(SUBSETS)) + (index - .5) * .32
        for ax, title, values in (
            (axes[0], 'mAP50–95 (%)', [metrics[f'{s}_{version}']['metrics/mAP50-95(B)'] * 100 for s in SUBSETS]),
            (axes[1], 'False positives', [candidates[f'{s}_{version}']['fp'] for s in SUBSETS]),
            (axes[2], 'Missed objects', [candidates[f'{s}_{version}']['fn'] for s in SUBSETS]),
        ):
            bars = ax.bar(ticks, values, .32, label=version, color=color)
            ax.bar_label(bars, fmt='%.1f' if ax is axes[0] else '%.0f', padding=3)
            ax.set(title=title, xticks=range(len(SUBSETS)), xticklabels=SUBSETS)
            ax.grid(axis='y', alpha=.2)
            ax.margins(y=.18)
    axes[0].legend()
    fig.suptitle('v6 vs v8 on the same test images | Error counts at conf=0.28, max_det=5')
    fig.savefig(RUN / 'v6_vs_v8_summary.png', dpi=160)
    plt.close(fig)


def main():
    histories = {'v6': load_history(BASE), 'v8': load_history(RUN)}
    assert len(histories['v8']) == 50
    metrics = json.loads((RUN / 'comparison_metrics.json').read_text(encoding='utf-8'))
    prep = json.loads((OUT / 'preparation.json').read_text(encoding='utf-8'))
    candidates = evaluate_candidates()
    replay = replay_captures()
    plot_training(histories)
    plot_comparison(metrics, candidates)
    counts = prep['new_counts']
    lines = [
        '# YOLO26n v8 训练与评估',
        '',
        '从 v6 最佳权重初始化，在 RTX 5070 上训练 50 轮。输入尺寸 640，batch 16，AdamW，初始学习率 0.0005，seed 42。',
        '',
        f"从 Khnh 候选素材中目视选择 {sum(counts.values())} 张图，训练 {counts['train']} 张、验证 {counts['valid']} 张、测试 {counts['test']} 张。"
        f"用感知哈希额外过滤了 {prep['similarity_excluded']} 张疑似相似图。"
        f"目视识别出的同一办公室来源保留 {prep['office_train']} 帧用于训练。"
        '其余选中图片取自多种公开场景，按固定随机种子划分，仍可能含有感知哈希未发现的关联图片。',
        '',
        '合并 v6 的数据后，训练 783 张、验证 180 张、测试 125 张。原始、freeze 和 assgn2 用于回归检查。Khnh 留出集较小，且与新增训练图片来自同一公开数据源。',
        '',
        '| 测试集 | 模型 | mAP50 | mAP50–95 | 误检 @0.28 | 漏检 @0.28 | 误检 @0.399 | 漏检 @0.399 |',
        '|---|---|---:|---:|---:|---:|---:|---:|',
    ]
    for subset in SUBSETS:
        for version in COLORS:
            key = f'{subset}_{version}'
            m = metrics[key]
            candidate = candidates[key]
            fixed = metrics[key + '_conf0399']
            lines.append(f"| {subset} | {version} | {m['metrics/mAP50(B)']:.2%} | {m['metrics/mAP50-95(B)']:.2%} | "
                         f"{candidate['fp']} | {candidate['fn']} | {fixed['fp']:.0f} | {fixed['fn']:.0f} |")
    lines += ['', '误检和漏检计数的匹配 IoU 为 0.45。0.28 的候选框上限为 5，0.399 的候选框上限为 300。']
    if replay:
        lines += ['', '## 历史 PICO 画面离线回放', '',
                  '使用 2026 年 11 月 3 日的 26 张稀疏采样画面。该批画面无人工标注，以下按是否有预测计数。', '',
                  '| 模型 | 有预测的画面 @0.28 | 有预测的画面 @0.50 |', '|---|---:|---:|']
        for version, result in replay['models'].items():
            counts = [f"{item['detected_frames']}/{item['frames']}" for item in result['thresholds']]
            lines.append(f"| {version} | {' | '.join(counts)} |")
    lines += ['', '现场跟随的冻结时间、深度稳定性和锚点更新仍需用带真实目标标注的连续录像或 PICO 实机测量。']
    (RUN / 'TRAINING_REPORT.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    (RUN / 'data_preparation.json').write_text(json.dumps(prep, indent=2), encoding='utf-8')
    archive = workflow.RUNS / 'lighter_v8_results_and_curves.zip'
    with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED) as bundle:
        for path in sorted(RUN.rglob('*')):
            if path.is_file():
                bundle.write(path, path.relative_to(RUN.parent).as_posix())
    with zipfile.ZipFile(archive) as bundle:
        assert bundle.testzip() is None
    print(archive)


if __name__ == '__main__':
    main()
