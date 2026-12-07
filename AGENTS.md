# AGENTS.md — model-photogrammetry

Локальные правила для MATLAB/Simulink/Simscape/Blender-части проекта.
Дополняет `../AGENTS.md`; при конфликте для файлов этого каталога действует
этот файл. Физика, маркеры, камеры и ground truth задаются здесь, а
`../algo-photogrammetry` их только читает.

**Любая правка должна быть минимальной для выполнения текущей задачи.**

## Назначение

`model-photogrammetry` — генератор синтетических данных для задачи определения
углов ротора двухкоординатного ОПУ:

```text
opu_export.slx
    │  phi(t), theta(t)
    ├── rotor_angles_true.csv
    │
reference_model/improved_model.blend
    │  геометрия ОПУ
    ├── build_scene.py  ──► сцена с маркерами и камерами
    ├── make_animation.py ─► анимация по phi/theta
    └── export_ground_truth.m ─► проекции маркеров

Blender ──► PNG-кадры ──► MP4
```

Simscape формирует закон движения и эталонные углы. Визуальная геометрия,
маркеры и ground truth строятся по `improved_model.blend`. Старого
упрощённого визуального варианта модели в проекте нет.

На выходе получается самодостаточный прогон в `../output/runs/<run_id>/`,
который затем обрабатывает `../algo-photogrammetry` (ArUco + PnP + сравнение).

## Актуальное состояние

| Параметр | Значение |
|---|---|
| Кинематическая модель | `opu_export.slx` |
| Визуальная модель | `reference_model/improved_model.blend` + STL в `sim2blender/meshes/` |
| Длительность | `StopTime = 10 с` |
| Решатель | `ode23t`, variable-step, `MaxStep = 0.01 с` |
| Частота кадров | `30 fps`, 301 кадр (0…300) |
| Закон движения | `phi(t) = theta(t) = 30° · sin(t)` |
| Тел в `animation.csv` | 10: `table`, `stator`, `rotor_azimuth`, `foundation`, `left_col`, `right_col`, `rotor_elevation`, `left_col_upper`, `right_col_upper`, `platform` |
| Маркеры | 12 всего: 11 на `platform` + 1 опорный `id=5` на `stator` |
| Словарь | `DICT_4X4_50` |
| Размер маркера | полезная площадь `0.03 м`, белая рамка `20 %` |
| Камеры | `cam1…cam3`, `2448×2048`, `fx=fy≈4637.68`, дисторсия нулевая |
| Режимы `run_render` | `preview`: 60 кадров, 50 %, `cam1`; `full`: 301 кадр, 75 %, `cam1` |
| Выход | `../output/runs/<run_id>/` |
| Blender | `D:\Programs\blender\blender.exe`, версия 5.2.2 LTS |
| MATLAB | R2024a, Simscape Multibody 24.1 |

`phi` и `theta` в текущей модели совпадают, потому что на оба шарнира подаётся
одинаковый синус. Не считать это общим свойством модели.

Источники истины по убыванию приоритета:

1. `reference_model/improved_model.blend` — геометрия и иерархия;
2. `sim2blender/params_markers.m` — маркеры;
3. `sim2blender/params_cameras.m` — камеры;
4. `run_render.m` — режимы, проценты, FPS, путь Blender;
5. `sim2blender/export_*.m` — фактическая логика экспорта;
6. `sim2blender/scene.json` и `config/scene.json` прогона — снимок сцены;
7. `README.md`, `../AGENTS.md`, отчёты — вторичны и могут отставать.

## Стек и окружение

| Компонент | Значение |
|---|---|
| MATLAB | R2024a |
| Simulink / Simscape Multibody | 24.1 |
| Blender | 5.2.2 LTS |
| Python | только встроенный Python Blender для `bpy`/`mathutils` |
| `sim2blender/requirements.txt` | `opencv-contrib-python`, `numpy`, `scipy`; Blender-скрипты их не импортируют |
| Тесты / CI | отсутствуют |

Blender-скрипты запускаются через `blender --background --python ...` и не
требуют установки пакетов в системный Python.

## Структура

```text
model-photogrammetry/
    opu_export.slx                  # полная кинематика improved-модели
    opu_export_errors.slx           # вспомогательная WIP-модель, не в пайплайне
    opu_export_errors_commands.mat  # Scenario для неё
    run_render.m                    # полный цикл: экспорт → Blender → MP4 → run.json
    reference_model/
        improved_model.blend        # целевая геометрия ОПУ
        improved_model.md           # описание геометрии и иерархии
    opu_coordinate_systems.blend    # анимированная копия ОПУ со всеми СК
    sim2blender/
        export_all.m                # export_scene + export_animation + export_ground_truth
        export_scene.m              # scene.json из params_*.m
        export_animation.m          # sim(opu_export) → animation.csv/.mat + rotor_angles_true.csv
        export_ground_truth.m       # проекции и 3D-углы маркеров по камерам
        improved_bodies_pose.m      # контрольный аналитический расчёт поз
        params_markers.m            # источник истины по маркерам
        params_cameras.m            # источник истины по камерам
        scene_definition.m          # сборка scene.json (маркеры, камеры)
        scene.json                  # сгенерированный снимок сцены (tracked)
        lighting.json               # источники света и world
        blender/
            build_scene.py          # шаблон + маркеры + камеры + свет
            make_animation.py       # запекает rotor_angles_true.csv в анимацию
            render_baked.py         # рендерит PNG из анимированного .blend
            export_meshes.py        # STL-меши для File Solid из improved_model.blend
        textures/aruco_00.png … aruco_11.png
        meshes/                     # точные STL-меши для File Solid
        ground_truth/               # генерируется, в .gitignore
        blends/                     # генерируется, в .gitignore
    output/                         # старые артефакты, не текущий output
```

Это отдельный git-репозиторий (`origin` → GitHub `BraveCactus/model-photogrammetry`,
ветка `main`), вложенный в рабочую папку `photogram`. `output/`,
`sim2blender/blends/` и `sim2blender/ground_truth/` исключены через
`.gitignore`.

## Быстрый запуск

```matlab
cd('D:\My\Projects\diplom\photogram\model-photogrammetry')
run_render('preview')   % 60 кадров, cam1, 50 %
run_render('full')      % 301 кадр, cam1, 75 %
```

`run_render` без аргумента запускает `preview`. Полный прогон — 301 кадр
`1836×1536` на камеру, это заметное время и место на диске; сначала лучше
проверять `preview`.

Только экспорт без Blender:

```matlab
cd('D:\My\Projects\diplom\photogram\model-photogrammetry')
addpath('sim2blender')
export_all()
```

Проверка Blender:

```powershell
& "D:\Programs\blender\blender.exe" --version
```

Если Blender установлен в другое место, править `BLENDER` в `run_render.m`.

## Пайплайн `run_render`

```text
params_markers.m / params_cameras.m
    └─ export_scene.m ──► sim2blender/scene.json

opu_export.slx
    │
    ├─ export_animation.m
    │      ├─ ground_truth/animation.csv
    │      ├─ ground_truth/animation_data.mat
    │      └─ ground_truth/rotor_angles_true.csv
    │
    └─ export_ground_truth.m
           └─ ground_truth/camX/{projections,camera_corners,world_corners}.csv
                    │
                    ▼
reference_model/improved_model.blend
                    │
                    ▼
            build_scene.py ──► blends/opu_improved_scene.blend
                    │
                    ▼
            make_animation.py ──► blends/opu_scene_animated.blend
                    │
                    ▼
            render_baked.py ──► frames/cam1/frame_XXXX.png
                    │
                    ▼
            encode_video (MATLAB) ──► videos/cam1.mp4
                    │
                    ▼
            run.json + снимки config/, ground_truth/, blender/, textures/
```

`run_render` всегда сначала выполняет полный `export_all()`, даже в режиме
`preview`. То есть Simulink-модель и ground truth всегда считаются на все
301 кадр; ограничение preview действует только на рендер.

`run_render` не запускает детекцию и сравнение. После прогона нужно отдельно
запускать `../algo-photogrammetry/main.ipynb` с нужным `RUN_ID`.

## Модель improved

Геометрия и иерархия описаны в `reference_model/improved_model.md`.
Кратко:

```text
table                         (fixed)
stator                        (fixed)
rotor_azimuth                 (Z, азимут)
├── foundation
├── left_col
├── right_col
└── rotor_elevation           (Y, угол места)
    ├── left_col_upper
    ├── right_col_upper
    └── platform
```

Основные размеры:

| Объект | Размер, м | Положение / уровни, м |
|---|---|---|
| `table` | `4.00 × 4.00` | плоскость `z = 0` |
| `stator` | `0.24 × 0.24 × 0.15` | `z = 0.00 … 0.15` |
| `rotor_azimuth` | `Ø0.12 × 0.02` | `z = 0.15 … 0.17` |
| `foundation` | `0.16 × 0.35 × 0.02` | `z = 0.17 … 0.19` |
| `left_col` / `right_col` | `0.16 × 0.02 × 0.28` | `z = 0.19 … 0.47`, `y = ∓0.165` |
| `left_col_upper` / `right_col_upper` | `0.16 × 0.02 × 0.20` | `z = 0.34 … 0.54` |
| `platform` | `0.28 × 0.48 × 0.05` | `z = 0.54 … 0.59` |
| `rotor_elevation` | `Ø0.08 × 0.02` | ось `Y`, центр `[0, -0.205, 0.405]` |

Начала координат тел находятся в геометрических центрах bounding box:

```text
stator           [0, 0, 0.075]
rotor_azimuth    [0, 0, 0.16]
rotor_elevation  [0, -0.205, 0.405]
platform         [0, 0, 0.565]
```

Функциональные кадры `CS_Stator` (`z = 0.15`) и `CS_RotorElevation`
(`z = 0.405`) — Blender-кадры визуализации; в Simscape-модели отдельных
блоков `CS_*` нет.

`platform` утолщена до `0.05 м`, чтобы боковые маркеры `30 мм` с рамкой
помещались на боковую грань. Верхняя сборка (`rotor_elevation`, верхние
секции и `platform`) опущена на `0.03 м` относительно исходного эскиза.
Платформа при `theta = ±30°` не пересекается с нижними колоннами.

Движение:

```text
rotor_azimuth.rotation_euler[2]   = phi
rotor_elevation.rotation_euler[1] = -theta
```

Знак `-theta` сохраняет соглашение восстановления углов:

```text
R_SR = Rz(phi) · Ry(-theta)
```

Позы центров тел в мировой СК считает `improved_bodies_pose.m`:

```text
T_W_az     = [Rz(phi), (0, 0, 0.16)]
T_az_el    = [Ry(-theta), (0, -0.205, 0.245)]
T_W_elev   = T_W_az · T_az_el          // Blender payload frame

T_W_rotor_azimuth            = T_W_az
T_W_rotor_elevation_blender  = T_W_elev
T_W_rotor_elevation_sim      = T_W_elev · Rx(90°)  // body frame в Simscape
T_W_platform                 = T_W_elev · [I, (0, 0.205, 0.16)]
T_W_upper_left               = T_W_elev · [I, (0, 0.02, 0.035)]
T_W_upper_right              = T_W_elev · [I, (0, 0.39, 0.035)]
```

`improved_bodies_pose.m` возвращает Blender-frame `T_W_elev`; в
`animation_data.mat` для `rotor_elevation` пишется Simscape body frame
`T_W_elev_sim`. Позы `platform` и верхних колонн в обоих случаях совпадают.

Основной источник поз — `opu_export.slx` и его `Transform Sensor` блоки.
`improved_bodies_pose.m` оставлен как контрольный аналитический расчёт для
сверки; в `export_animation.m` и `export_ground_truth.m` он не используется.
При изменении иерархии или локальных смещений обновлять `.blend`,
Simscape-модель и `improved_bodies_pose.m` синхронно; для
`rotor_elevation` явно фиксировать, какой frame возвращает функция
(Blender payload `T_W_elev` или Simscape body `T_W_elev_sim`).

### Порядок тел

`data.bodies` и `animation.csv` используют порядок:

```text
table, stator, rotor_azimuth, foundation, left_col, right_col,
rotor_elevation, left_col_upper, right_col_upper, platform
```

`data.T` имеет размер `4×4×301×10`. Строки CSV идут body-major: сначала все
301 кадр `table`, затем `stator` и т.д.

## Модель Simscape

Файл: `opu_export.slx`. Модель содержит полную кинематику improved-модели:
стол, статор, азимутальный ротор, нижнюю сборку, ротор угла места, верхние
секции и платформу.

Иерархия:

```text
World Frame
└── table (Rigid Transform, без solid)
    └── RT_Table_Stator (T_WS, 0.075)
        └── stator (центр, z = 0.075)
            └── RT_Stator_AzimuthBase (T_SA, 0.085)
                └── Joint_Azimuth (Z, z = 0.16)
                    └── rotor_azimuth (центр, z = 0.16)
                        ├── RT_Azimuth_Foundation (T_FA, 0.02) → foundation
                        ├── RT_Azimuth_LeftCol (T_LCA) → left_col
                        ├── RT_Azimuth_RightCol (T_RCA) → right_col
                        └── RT_Azimuth_ElevationBase (T_EA, Rx(90°))
                            └── Joint_Elevation (Z, [0, -0.205, 0.405])
                                └── rotor_elevation (центр, [0, -0.205, 0.405])
                                    ├── RT_Elevation_LeftColUpper (T_LCUE, Rx(-90°)) → left_col_upper
                                    ├── RT_Elevation_RightColUpper (T_LRUE, Rx(-90°)) → right_col_upper
                                    └── RT_Elevation_Platform (T_PE, Rx(-90°)) → platform
```

Для роторов центры тел и начала шарниров совпадают. `CS_Stator` (`z = 0.15`),
`CS_RotorAzimuth` и `CS_RotorElevation` — Blender-кадры визуализации;
в Simscape-модели отдельных блоков `CS_*` нет.

`stator`, `left_col_upper` и `right_col_upper` — `File Solid` с точными
STL-мешами; остальные тела — `Brick Solid`/`Cylindrical Solid` с теми же
размерами. Имена блоков совпадают с именами объектов Blender.
`table` в Blender — плоскость, поэтому в Simscape это именованный кадр без
объёма; все тела ОПУ крепятся к нему через статор.

### Обозначения T_AB и шарниры

`T_AB` — переход из `B` в `A`. У `Rigid Transform` база = `A`,
follower = `B`, параметры = поза `B` в `A`. Поэтому имя блока
`RT_<A>_<B>` и `T_AB` имеют обратный порядок букв: например,
`RT_Table_Stator (T_WS)` — база W, follower S, `T_WS = S → W`.

На шарнирах одна и та же буква используется для базы и для body:

- `T_SA` — `A` = база азимутального шарнира; `T_FA` — `A` = body.
  Между ними вставляется `Rz(phi)`.
- `T_EA` — `E` = база шарнира угла места; `T_LCUE` — `E` = body
  (`rotor_elevation`). Между ними вставляется `Rz(theta)`.

Поэтому цепочка:

```text
T_WA  = T_WS · T_SA · Rz(phi)
T_WF  = T_WA · T_FA
T_WLC = T_WA · T_LCA
T_WRC = T_WA · T_RCA
T_WE  = T_WA · T_EA · Rz(theta)
T_WLCU = T_WE · T_LCUE
T_WRCU = T_WE · T_LRUE
T_WP   = T_WE · T_PE
```

Выходы:

```text
angle_true  — phi(t)
theta_true  — theta(t)
<body>_p, <body>_R — позы тел из Transform Sensor
```

Все `Transform Sensor`, `PS-Simulink Converter` и `To Workspace` для поз
объединены в подсистему `Pose_Measurements` с 10 физическими портами:
`World` и 9 тел. На верхнем уровне остаются только кинематическая цепь,
подсистема измерений и сигналы шарниров. Внутри подсистемы — по одной
строке на тело.

`Transform Sensor` блоки измеряют позы центров тел относительно
`World Frame`; `export_animation.m` сохраняет их в мировой СК.

Ось угла места: `RT_Azimuth_ElevationBase (T_EA, Rx(90°)) →
Joint_Elevation (Z) → rotor_elevation` (body = follower). Дочерние
`RT_Elevation_LeftColUpper (T_LCUE)`, `RT_Elevation_RightColUpper
(T_LRUE)` и `RT_Elevation_Platform (T_PE)` имеют `Rx(-90°)`.
Между `T_EA` и `T_LCUE` (а также `T_LRUE`/`T_PE`) вставляется `Rz(theta)`.
Примитив `rotor_elevation` имеет ось локальной Z; в нулевом положении
(body frame `Rx(90°)`) она совпадает с мировой Y, как у Blender-объекта.

Закон движения:

```text
phi(t)   = 30° · sin(t)
theta(t) = 30° · sin(t)
```

Параметры:

- `StopTime = 10 с`;
- `ode23t`, `MaxStep = 0.01 с`;
- `Sine Wave`: амплитуда `0.5236 рад`, частота `1 рад/с`, фаза 0, смещение 0;
- `AngleJointAz` → `angle_true`, `AngleJointEl` → `theta_true`,
  `SampleTime = 0.01`;
- `SampleTime` блоков экспорта углов — `0.01 с`;
- кадры — `30 fps`, 301 кадр.

При `t = 10 с` закон даёт `30° · sin(10) ≈ -16.27°`, а не `±30°`:
амплитуда достигается в `t = π/2`.

`opu_export_errors.slx` — вспомогательная/экспериментальная модель, не часть
основного пайплайна.

## Системы координат и кинематика

Соглашение — `T_AB`: переход из системы `B` в систему `A`.

| Система | Смысл |
|---|---|
| `W` | лабораторная/мировая |
| `S` | статор |
| `R` | ротор (платформа) |
| `M` | маркер |
| `C` | камера |
| `(u, v)` | пиксели изображения |

В экспортированных данных:

```text
T_WS = Trans(0, 0, 0.075)
```

Это поза **центра тела статора**. Функциональный кадр `CS_Stator` находится
выше:

```text
T_W_CS_Stator = Trans(0, 0, 0.15)
```

`export_animation.m` сохраняет позы тел сразу в мировой СК, без пересчёта
в систему статора.

Связь ротора и статора:

```text
R_SR(phi, theta) = Rz(phi) · Ry(-theta)

T_SR = [ R_SR  p_SR ]
       [  0     1  ]

p_SR(0, 0) = [0, 0, 0.565]^T
```

При ненулевых углах начало платформы движется по иерархии
`rotor_azimuth → rotor_elevation → platform`; для ground truth используется
`T_W_platform`, а не постоянный `p_SR`.

Восстановление углов (MATLAB, индексация с 1):

```matlab
phi   = atan2(-R_SR(1,2), R_SR(2,2));
theta = atan2( R_SR(3,1), R_SR(3,3));
```

Эквивалент для Python/NumPy (индексация с 0):

```python
phi   = atan2(-R_SR[0, 1], R_SR[1, 1])
theta = atan2( R_SR[2, 0], R_SR[2, 2])
```

Эти формулы проверены по `animation_data.mat` и позе `platform` в Blender.
Не менять их без сверки: `../algo-photogrammetry` использует то же
соглашение, и сравнение с ground truth потеряет смысл.

### Камера Blender и OpenCV

Blender: локальная `+Y` вверх, `-Z` вперёд.
OpenCV: локальная `+Y` вниз, `+Z` вперёд.

Переход между координатами:

```text
D = diag(1, -1, -1)
```

Поэтому в `ground_truth/camX/camera_corners.csv` координата `Z_C` отрицательна
для точек перед камерой; проекция считается через `depth = -Z_C`. Это
ожидаемое поведение, а не ошибка.

## Маркеры

Источник истины: `sim2blender/params_markers.m`.

Текущая конфигурация:

```text
dictionary = DICT_4X4_50
ids        = 0:11
size       = 0.03 м      (полезная площадь)
margin     = 0.20        (20 %)
plane_size = 0.042 м     (с белой рамкой)
```

Расположение:

| ID | Тело | Позиция в системе тела, м | Нормаль |
|---|---|---|---|
| 0 | `platform` | `[-0.09, -0.15, +0.0252]` | `+Z` |
| 1 | `platform` | `[+0.1402, 0, 0.0]` | `+X` |
| 2 | `platform` | `[-0.1402, 0, 0.0]` | `-X` |
| 3 | `platform` | `[0, +0.2402, 0.0]` | `+Y` |
| 4 | `platform` | `[0, -0.2402, 0.0]` | `-Y` |
| 5 | `stator` | `[+0.1202, 0, -0.035]` | `+X` |
| 6 | `platform` | `[+0.09, -0.15, +0.0252]` | `+Z` |
| 7 | `platform` | `[-0.09, +0.15, +0.0252]` | `+Z` |
| 8 | `platform` | `[+0.09, +0.15, +0.0252]` | `+Z` |
| 9 | `platform` | `[0, -0.19, +0.0252]` | `+Z` |
| 10 | `platform` | `[0, +0.19, +0.0252]` | `+Z` |
| 11 | `platform` | `[0, 0, +0.0252]` | `+Z` |

Маркер `5` — опорный маркер статора. Он не входит в 11 маркеров ротора,
не должен попадать в object points общего PnP и не попадает в ground truth.

### Индексация `T_RM` / `T_SM`

`m.T_RM` и `m.T_SM` — cell-массивы, индексируемые **по позиции в `m.ids`**,
а не по ID маркера. Это главный источник ошибок при добавлении маркеров:

| Индекс `k` | ID | Тело | Заполненная матрица |
|---|---|---|---|
| 1 | 0 | `platform` | `m.T_RM{1}` |
| 2 | 1 | `platform` | `m.T_RM{2}` |
| 3 | 2 | `platform` | `m.T_RM{3}` |
| 4 | 3 | `platform` | `m.T_RM{4}` |
| 5 | 4 | `platform` | `m.T_RM{5}` |
| 6 | 5 | `stator` | `m.T_SM{6}` |
| 7 | 6 | `platform` | `m.T_RM{7}` |
| 8 | 7 | `platform` | `m.T_RM{8}` |
| 9 | 8 | `platform` | `m.T_RM{9}` |
| 10 | 9 | `platform` | `m.T_RM{10}` |
| 11 | 10 | `platform` | `m.T_RM{11}` |
| 12 | 11 | `platform` | `m.T_RM{12}` |

Соответственно `m.T_RM{6}`, `m.T_SM{1:5}` и `m.T_SM{7:12}` пустые; в
`scene.json` они кодируются как `[]`. `m.body{k}` использует тот же индекс
`k`.

### Углы маркера и текстуры

`m.corner_order` задаёт порядок углов полезной площади:

```text
(-1, +1), (+1, +1), (+1, -1), (-1, -1)   × size/2
```

Это порядок TL, TR, BR, BL в локальной системе маркера (локальные `+X` вправо,
`+Y` вверх). Он должен совпадать с порядком, который возвращает OpenCV.
`m.plane_corners` — те же углы, но по `plane_size/2`, для плоскости Blender.

Текстуры:

```text
sim2blender/textures/aruco_00.png … aruco_11.png
```

Фактический размер файлов — `716×716` px: полезная площадь `512×512` плюс
белая рамка по `102` px с каждой стороны (`m.texture_px = 512`,
`m.margin_px = 102`). `m.texture_px` — это размер полезной площади, а не
размер PNG.

Текстуры генерируются в `../algo-photogrammetry/aruco_generation.ipynb`:

```python
generate_aruco_markers(
    count=12,
    marker_type="4x4",
    output_dir=Path(r"...\model-photogrammetry\sim2blender\textures"),
)
```

`marker_type="4x4"` соответствует `DICT_4X4_50`. При смене словаря, ID или
количества маркеров текстуры нужно перегенерировать, а `params_markers.m`
синхронно обновить.

### Правила изменения маркеров

1. Менять `m.ids`, `m.count`, `m.body`, `m.T_RM`, `m.T_SM` синхронно.
2. Помнить про индексацию по позиции, а не по ID.
3. После изменения вызвать `export_scene` (или `run_render`) и проверить
   `scene.json`.
4. Перегенерировать текстуры, если изменились словарь/ID/размер.
5. Согласовать изменения с `../algo-photogrammetry`: `scene.json` — контракт
   для детекции и PnP.

## Камеры

Источник истины: `sim2blender/params_cameras.m`.

| Камера | Позиция, м |
|---|---|
| `cam1` | `[1.35, -1.15, 1.40]` |
| `cam2` | `[1.35, 0.00, 1.45]` |
| `cam3` | `[1.35, +1.15, 1.40]` |

Все камеры направлены в `[0, 0, 0.30]`, верх — `+Z`.

Параметры:

```text
resolution = [2448, 2048]   % ширина, высота
pixel_mm   = 3.45e-3        % мм, то есть 3.45 мкм
focal      = 16 мм
fx = fy    = 16 / 3.45e-3 ≈ 4637.68115942029 px
cx         = 1224
cy         = 1024
dist       = [0 0 0 0 0]
```

`T_WC` строится функцией `look_at`:

```matlab
z = (pos - target) / norm(pos - target);   % локальная +Z (назад)
x = cross(up, z); x = x / norm(x);
y = cross(z, x);
T_WC = [x y z pos; 0 0 0 1];
```

В Blender:

- `sensor_width = 36 мм`, `sensor_fit = "HORIZONTAL"`, `shift_x = shift_y = 0`;
- `lens = fx * 36 / resolution_x` (для полного разрешения ≈ `68.2 мм`);
- `res_x`, `res_y` — пользовательские свойства объекта камеры, хранят **полное**
  разрешение `2448×2048`.

`render_baked.py` выставляет `resolution_x/y` из этих свойств и применяет
`resolution_percentage`. Поэтому нельзя пересчитывать `lens` под уменьшенное
разрешение: фокусное расстояние остаётся тем же, а `K` масштабируется.

По умолчанию `run_render` рендерит только `cam1`:

```matlab
CAMERAS_PREVIEW = {'cam1'};
CAMERAS_FULL    = {'cam1'};
```

`cam2`/`cam3` существуют в сцене и в ground truth, но в прогон копируется
только ground truth `cam1`.

## Экспорт

### `export_scene.m`

Собирает `scene.json` из `scene_definition()`, который берёт данные из
`params_markers()` и `params_cameras()`.

Структура `scene.json`:

```text
schema      = "opu-model/1"
name        = "opu_improved"
model       = "improved"
units       = "m"
dictionary  = "DICT_4X4_50"
source      = "reference_model/improved_model.blend"
markers[]   = id, body, size, plane_size, T_RM, T_SM,
              texture, corners_local, plane_corners_local
cameras[]   = name, resolution, K, dist, T_WC
render      = engine, fps, resolution_percentage, file_format
```

Геометрии тел в `scene.json` нет: она берётся из `improved_model.blend`.
Поле `body` маркера — реальное имя объекта Blender (`platform` или `stator`).

`scene.json` — сгенерированный и при этом tracked файл. Не редактировать его
вручную как основной способ работы; менять `params_*.m`/`scene_definition.m`
и перегенерировать. Поле `render` в JSON — снимок, а не управляющий параметр:
`build_scene.py` всё равно задаёт engine/fps/percent жёстко.

### `export_animation.m`

Запускает `sim('opu_export')`, читает `out.angle_true`, `out.theta_true` и
позы центров тел `out.<body>_p`/`out.<body>_R` из Transform Sensor и пишет
их в мировой СК:

| Файл | Содержимое |
|---|---|
| `ground_truth/animation.csv` | `frame,t,body,m00…m33`; 10 тел × 301 кадр, порядок body-major |
| `ground_truth/animation_data.mat` | `data.time`, `data.bodies`, `data.T` (`4×4×301×10`) |
| `ground_truth/rotor_angles_true.csv` | `frame,t,phi_rad,theta_rad,phi_deg,theta_deg` |

Порядок тел в `data.bodies` и в CSV:

```text
table, stator, rotor_azimuth, foundation, left_col, right_col,
rotor_elevation, left_col_upper, right_col_upper, platform
```

Позы тел берутся из `Transform Sensor` блоков Simscape, а истинные углы —
из датчиков сочленений `out.angle_true` и `out.theta_true`.
`improved_bodies_pose.m` используется только для контрольной сверки.

### `export_ground_truth.m`

Читает `animation_data.mat`, `params_markers()` и `params_cameras()`.
Для каждого кадра берёт позу `platform` из `data.T` и для каждого маркера с
`body == "platform"`:

```text
X_W = T_W_platform · T_RM · X_M
X_C = T_WC^(-1) · X_W

depth = -X_C(3,:)
u = fx · X_C(1,:) / depth + cx
v = -fy · X_C(2,:) / depth + cy
```

Маркер `5` (`body == "stator"`) пропускается: в ground truth участвуют только
11 маркеров ротора.

Выходные файлы для каждой камеры:

```text
ground_truth/camX/projections.csv
ground_truth/camX/camera_corners.csv
ground_truth/camX/world_corners.csv
ground_truth/summary.txt
```

`projections.csv` — 2D-проекции в пикселях; `camera_corners.csv` — 3D в
Blender-системе камеры (`Z_C < 0` перед камерой); `world_corners.csv` — 3D в
лабораторной системе.

`export_ground_truth.m` считает проекции по полной `K` (`2448×2048`).
`run_render` масштабирует копию `ground_truth/cam1/projections.csv` под
`percent`; исходные файлы в `sim2blender/ground_truth` остаются полными.

Все маркеры помечаются `visible = 1`; перекрытия не моделируются. Это не
значит, что маркер реально виден в кадре.

### `export_all.m`

Вызывает только:

```text
export_scene
export_animation
export_ground_truth
```

## Blender

### `build_scene.py`

Аргументы после `--`:

```text
--scene    путь к scene.json
--blend    путь к выходному .blend
--lighting путь к lighting.json
--template путь к improved_model.blend (обязателен)
```

Что делает:

- открывает `improved_model.blend`;
- удаляет старые объекты `Marker_*`;
- создаёт плоскости маркеров `plane_size` и накладывает текстуры
  (`Closest`, `EXTEND`); пути текстур считаются относительно каталога
  `scene.json` (`scene_dir`);
- добавляет маркер дочерним объектом к `marker["body"]`
  (`platform` или `stator`);
- создаёт или обновляет камеры с `T_WC` и вычисленным `lens`;
- создаёт area-светильники из `lighting.json` и настраивает world;
- сохраняет рабочую сцену (`blends/opu_improved_scene.blend`).

Геометрию старых тел скрипт не создаёт: она уже есть в шаблоне.

`build_scene.py` задаёт `BLENDER_EEVEE`, PNG RGB, `fps = 30`, Standard view
transform и `taa_render_samples = 32`. Он **не** выставляет `resolution_x/y` —
это делает `render_baked.py` по свойствам камеры.

Текущий `lighting.json`: три area-светильника по `60 Вт`, размер `2.5 м`;
world — цвет `[0.10, 0.10, 0.10]`, strength `0.35`. Светильники направлены в
начало координат; при изменении `lighting.json` сцену нужно пересобрать.

### `make_animation.py`

- читает `rotor_angles_true.csv`;
- для каждого кадра ставит `rotor_azimuth.rotation_euler[2] = phi` и
  `rotor_elevation.rotation_euler[1] = -theta`;
- включает линейную интерполяцию;
- сохраняет `blends/opu_scene_animated.blend`;
- выставляет `scene.frame_start/end`, `fps = 30` и камеру `cam1` по умолчанию.

Дочерние объекты и маркеры наследуют движение через иерархию; отдельно
анимировать их не нужно.

### `render_baked.py`

Аргументы: `--blend`, `--out`, `--start`, `--end`, `--step`, `--percent`,
`--cameras`.

Для каждого кадра и каждой камеры:

- `scene.frame_set(frame)`;
- `scene.camera = cam`;
- `resolution_x/y` из `res_x`/`res_y` камеры;
- `resolution_percentage = percent`;
- сохраняет `out/<cam>/frame_%04d.png`.

Именно этот скрипт использует `run_render`. При ручном рендере из открытого
`.blend` разрешение может остаться дефолтным — использовать
`render_baked.py`, а не `Render Image` в GUI.

### `export_meshes.py`

Экспортирует локальные меши объектов `improved_model.blend` в ASCII STL для
`File Solid`:

```powershell
& "D:\Programs\blender\blender.exe" --background --python `
  sim2blender/blender/export_meshes.py -- `
  --blend reference_model/improved_model.blend `
  --out sim2blender/meshes
```

Экспорт выполняется в локальных координатах объектов, поэтому начало STL
совпадает с Blender-origin и с кадром `File Solid` в Simscape.

## Прогон и форматы

`run_render` создаёт:

```text
../output/runs/<run_id>/
    run.json
    config/
        scene.json
        params_markers.m
        params_cameras.m
        scene_definition.m
        lighting.json
        improved_model.blend
        improved_model.md
    ground_truth/
        animation.csv
        animation_data.mat
        rotor_angles_true.csv
        summary.txt
        cam1/
            projections.csv
            camera_corners.csv
            world_corners.csv
    frames/
        cam1/frame_0000.png … frame_0059.png (preview)
    videos/
        cam1.mp4
    blender/
        opu_scene.blend
        opu_scene_animated.blend
    textures/
        aruco_00.png … aruco_11.png
```

`run_render` создаёт папку с timestamp-именем прямо в `../output/runs/`.
Исторические экспериментальные серии разложены по подпапкам вручную;
`run.json.run_id` при этом остаётся исходным timestamp. Для
`../algo-photogrammetry` `RUN_ID` — это имя папки прогона, а не обязательно
`run.json.run_id`.

`config/params_markers.m` и `config/params_cameras.m` — снимки исходных
параметров, а не фактический конфиг рендера. В частности,
`config/params_cameras.m` хранит полное разрешение и полную `K`, тогда как
`config/scene.json` уже отмасштабирован под `percent`. Для детекции и PnP
использовать `config/scene.json`.

`run.json`:

```json
{
  "run_id": "20261206_121637_preview",
  "created_at": "20261206T111911",
  "status": "completed",
  "mode": "preview",
  "percent": 50,
  "model": "improved_model",
  "cameras": ["cam1"],
  "frames": 60,
  "fps": 30,
  "resolution": [1224, 1024],
  "marker_count": 12,
  "body_count": 10,
  "lighting": "lighting.json"
}
```

`marker_count` — общее число маркеров сцены (12), а не число роторных (11).
`body_count` — число тел в `animation_data.mat` (10). `frames` — число
отрендеренных кадров; в preview это 60, хотя ground truth по-прежнему
содержит 301 кадр.

Во всех файлах модели кадры нумеруются с 0: `frame = 0` соответствует `t = 0`,
`frame = 300` — `t = 10 с`. В `../algo-photogrammetry` `frame_index` в
`*_poses.csv` 1-based; при сравнении это учитывается. Не менять нумерацию
кадров в модели без синхронной правки потребителей.

`config/scene.json` — копия сцены с уже применённым масштабом:

```text
s = percent / 100
K(1,1) *= s; K(2,2) *= s; K(1,3) *= s; K(2,3) *= s
resolution = round(resolution * s)
render.resolution_percentage = percent
```

Исходный `sim2blender/scene.json` остаётся на `100 %`.

## Эксперименты

Готовые прогоны лежат в `../output/runs/`; исторические серии разложены по
подпапкам. Сводные материалы — `../report_assets/varying_*`; отчёт —
`../theory-photogrammetry/REPORT.md`.

Текущая конфигурация (`12 маркеров`, 7 верхних, `4x4`, `30 мм`, `75 %`,
`cam1`) не совпадает со всеми экспериментальными прогонами. Перед выводами
всегда смотреть `run.json` и `config/scene.json` конкретного прогона, а не
название папки.

## Правила изменения

**Любая правка должна быть минимальной для выполнения текущей задачи.** Не
делать попутных рефакторингов, переименований, переформатирования и
«улучшений» соседнего кода.

1. Не менять формулы `phi`/`theta` и соглашение `T_AB` без проверки по
   `animation_data.mat`, позе `platform` в Blender и тестовому прогону.
2. Опорный маркер `5` — статорный. Не включать его в object points общего PnP
   и в ground truth ротора.
3. Помнить, что `m.T_RM{k}`/`m.T_SM{k}` индексируются по позиции в `m.ids`,
   а не по ID.
4. Геометрия и иерархия задаются в `reference_model/improved_model.blend`.
   STL-меши в `sim2blender/meshes/` — её производные для `File Solid`.
   Блоки `opu_export.slx`, смещения в `params_markers.m` и
   `improved_bodies_pose.m` должны соответствовать этой геометрии.
5. `FPS = 30` задан в `run_render.m`, `scene_definition.m`,
   `make_animation.py` и в `SampleTime` блоков экспорта углов (`1/30` или
   `0.01`). При смене FPS обновить все места.
6. `scene.json` — генерируемый артефакт. `reference_model/improved_model.blend`
   — источник геометрии. При изменении `.blend` перегенерировать STL-меши,
   проверить блоки `File Solid` и сохранить модель.
7. Не изменять `../output/runs/` вручную: это результаты экспериментов.
8. Новые эксперименты — отдельный прогон, а не перезапись старого.
9. При смене словаря/ID/размера маркеров перегенерировать текстуры и
   синхронно обновить `params_markers.m`.
10. `export_ground_truth.m` обрабатывает только маркеры с
    `body == "platform"`. При добавлении маркеров на другие тела обновить код.
11. Не менять имена ToWorkspace-переменных `angle_true`, `theta_true`,
    `<body>_p` и `<body>_R` без обновления `export_animation.m`.
12. Не запускать два `run_render` одновременно: `sim2blender/scene.json`,
    `blends/` и `ground_truth/` общие и перезаписываются.
13. Пути в MATLAB — через `fullfile` и `mfilename('fullpath')`; жёсткий путь
    только у Blender. `File Solid` использует относительные пути
    `sim2blender/meshes/*.stl`; `export_animation.m` временно переходит в
    корень проекта перед `sim`, чтобы они разрешались.
14. Blender-скрипты должны оставаться CLI-совместимыми: аргументы после `--`,
    без жёстких абсолютных путей внутри.
15. В Blender использовать типы узлов, а не имена (`BSDF_PRINCIPLED`), и
    учитывать layered actions в Blender 5.x.
16. Комментарии и отчёты — на русском; сохранять существующий стиль.
17. `build_scene.py` ищет родителя маркера по полю `body`. Если объекта с
    таким именем нет в `.blend`, сборка падает с `KeyError` — это ожидаемо.
18. Изменения `lighting.json` и текстур применяются только при пересборке
    сцены (`build_scene.py`/`run_render`), а не при повторном рендере старого
    `.blend`.

## Проверка изменений

Формальных тестов нет. Минимальная проверка:

1. `run_render('preview')` завершается без ошибок.
2. В новом прогоне есть `run.json`, `config/scene.json`,
   `config/improved_model.blend`, `ground_truth/summary.txt`,
   `ground_truth/animation.csv`, `ground_truth/animation_data.mat`,
   `frames/cam1`, `videos/cam1.mp4`.
3. `ground_truth/summary.txt`:

   ```text
   frames: 301, bodies: 10, markers: 11, cameras: 3
   cam1: visible=1 for all markers
   cam2: visible=1 for all markers
   cam3: visible=1 for all markers
   ```

4. `rotor_angles_true.csv` содержит 301 строку данных (плюс заголовок);
   первая строка — `frame=0`, `phi=theta=0`; последняя — около `-16.27°` для
   текущего закона движения.
5. `animation.csv` содержит 10 тел и 3010 строк данных; `data.T` в
   `animation_data.mat` имеет размер `4×4×301×10`.
6. `run.json.frames` совпадает с числом PNG в `frames/cam1`
   (preview — 60, full — 301), `run.json.body_count = 10`.
7. Размер PNG совпадает с `run.json.resolution`
   (preview — `1224×1024`, full — `1836×1536`).
8. В логе Blender есть `SCENE_OK`, `BAKED`, `RENDER_BAKED_OK`.
9. `config/scene.json` содержит `K`, масштабированную под `percent`, и
   `render.resolution_percentage = percent`.
10. `ground_truth/cam1/projections.csv` в прогоне соответствует разрешению
    `run.json.resolution`.
11. Позы всех 10 тел из `animation_data.mat` совпадают с
    `matrix_world` в Blender и с `improved_bodies_pose.m` на нескольких
    кадрах, кроме ориентации `rotor_elevation`: Simscape body frame
    отличается от Blender на `Rx(90°)`. Позиция `rotor_elevation` и позы
    `platform`/`left_col_upper`/`right_col_upper` совпадают. Проверенный
    пример: кадры 0 и 30, расхождение меньше `1e-6` (для остальных тел).

`run.json.status = "completed"` сам по себе не гарантирует успех: `run_render`
не проверяет код возврата `system(cmd)`, а `encode_video` требует лишь
наличия хотя бы одного PNG. Проверять лог и число кадров.

## Коммиты

Следовать `CONTRIBUTING.md`: Conventional Commits, заголовок на английском,
с маленькой буквы, без точки, в повелительном наклонении:

```text
feat(model): add reference marker
fix(render): scale camera matrix for render percent
```

`output/`, `sim2blender/blends/` и `sim2blender/ground_truth/` не коммитить.
`scene.json` и текстуры — tracked; коммитить только осознанные изменения
конфигурации.

## Чек-лист перед изменением

1. Прочитать `../AGENTS.md` и этот файл; правка должна быть минимальной для
   текущей задачи.
2. Проверить актуальные `params_markers.m`, `params_cameras.m`,
   `run_render.m`, `scene_definition.m`, `improved_bodies_pose.m`.
3. Понять слой: Simscape-углы, экспорт, сцена Blender, ground truth, рендер,
   упаковка прогона.
4. Не менять `T_AB`, формулы `phi`/`theta`, порядок углов маркеров и
   соглашение камер без проверки на тестовом прогоне.
5. После изменения выполнить `run_render('preview')` и проверить пункты из
   раздела «Проверка изменений».
6. Если изменились параметры или результаты — обновить README, отчёт
   `../theory-photogrammetry/REPORT.md` и материалы `../report_assets/`.
