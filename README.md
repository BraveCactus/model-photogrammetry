# model-photogrammetry

Модель двухкоординатного ОПУ: Simulink/Simscape → Blender → синтетические
кадры, видео и ground truth.

## Запуск

```matlab
cd('D:\My\Projects\diplom\photogram\model-photogrammetry')
run_render('preview')   % 60 кадров, cam1, 50 %
run_render('full')      % 301 кадр, cam1, 75 %
```

`run_render` выполняет экспорт, собирает сцену Blender, запекает анимацию,
рендерит PNG и собирает MP4. Blender: `D:\Programs\blender\blender.exe`
(5.2.2).

Только экспорт без рендера (из корня проекта):

```matlab
addpath('sim2blender')
export_all()
```

## Результаты

`../output/runs/<run_id>/`:

```text
run.json
config/          # scene.json с K и разрешением под percent
ground_truth/    # animation.csv, animation_data.mat, rotor_angles_true.csv, cam1/*
frames/cam1/     # frame_0000.png ...
videos/cam1.mp4
blender/         # opu_scene.blend, opu_scene_animated.blend
textures/
```

`run_render` не запускает детекцию и сравнение. Детекция ArUco, PnP и
сравнение — в `../algo-photogrammetry`.

## Текущая конфигурация

- Модель: `opu_export.slx`, 10 с, 30 fps, 301 кадр.
- Движение: `phi(t) = theta(t) = 30° · sin(t)`.
- Маркеры: 12 ArUco `DICT_4X4_50`, полезная площадь 30 мм, рамка 20 %.
  11 на роторе + 1 опорный (`id=5`) на статоре.
  Верхние: `0, 6, 7, 8, 9, 10, 11`; боковые: `1–4`; опорный: `5`.
- Камеры: `cam1…cam3`, `2448×2048`, фокус 16 мм, пиксель 3.45 мкм.
  По умолчанию рендерится только `cam1`.
- `sim2blender/scene.json` — сгенерированный снимок сцены; источники истины —
  `sim2blender/params_markers.m` и `params_cameras.m`.