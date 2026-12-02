# AGENTS.md — model-photogrammetry

Локальные правила для MATLAB/Simulink/Simscape/Blender-части проекта.
Дополняет `../AGENTS.md`; при конфликте для файлов этого каталога действует
этот файл. Физика, маркеры, камеры и ground truth задаются здесь, а
`../algo-photogrammetry` их только читает.

**Любая правка должна быть минимальной для выполнения текущей задачи.**

## Назначение

`model-photogrammetry` — модель двухкоординатного ОПУ и генератор синтетических
данных:

```text
Simulink/Simscape
    ├── animation.csv / animation_data.mat
    ├── rotor_angles_true.csv
    └── scene.json
            │
            ▼
        Blender ──► PNG-кадры ──► MP4
```

На выходе получается самодостаточный прогон в `../output/runs/<run_id>/`,
который затем обрабатывает `../algo-photogrammetry` (ArUco + PnP + сравнение).

## Актуальное состояние

| Параметр | Значение |
|---|---|
| Основная модель | `opu_export.slx` |
| Длительность | `StopTime = 10 с` |
| Решатель | `ode23t`, variable-step, `MaxStep = 0.01 с` |
| Частота кадров | `30 fps`, 301 кадр (0…300) |
| Закон движения | `phi(t) = theta(t) = 30° · sin(t)` |
| Маркеры | 12 всего: 11 роторных + 1 опорный статорный `id=5` |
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

1. `sim2blender/params_markers.m` — маркеры;
2. `sim2blender/params_cameras.m` — камеры;
3. `run_render.m` — режимы, проценты, FPS, путь Blender;
4. `sim2blender/export_*.m` — фактическая логика экспорта;
5. `sim2blender/scene.json` и `config/scene.json` прогона — снимок сцены;
6. `README.md`, `../AGENTS.md`, отчёты — вторичны и могут отставать.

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
требуют установки пакетов в системный Python. `requirements.txt` перечисляет
пакеты для внешнего Python, но в самом пайплайне рендера не используется.

## Структура

```text
model-photogrammetry/
    opu_export.slx                  # основная кинематическая модель
    opu_export_errors.slx           # вспомогательная WIP-модель, не в основном пайплайне
    opu_export_errors_commands.mat  # Scenario для неё
    run_render.m                    # полный цикл: экспорт → Blender → MP4 → run.json
    sim2blender/
        export_all.m                # export_scene + export_animation + export_ground_truth
        export_scene.m              # scene.json из params_*.m
        export_animation.m          # sim(opu_export) → animation.csv/.mat + rotor_angles_true.csv
        export_ground_truth.m       # проекции и 3D-углы маркеров по камерам
        export_rotor_angles.m       # резервный матричный расчёт углов, не вызывается
        params_markers.m            # источник истины по маркерам
        params_cameras.m            # источник истины по камерам
        scene_definition.m          # тела, материалы, сборка scene.json
        scene.json                  # сгенерированный снимок сцены (tracked)
        lighting.json               # источники света и world
        blender/
            build_scene.py          # создаёт opu_scene.blend
            make_animation.py       # запекает animation.csv в opu_scene_animated.blend
            render_baked.py         # рендерит PNG из анимированного .blend
            render_scene.py         # legacy/debug: применяет матрицы без запекания
        textures/aruco_00.png … aruco_11.png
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
opu_export.slx
    │
    ├─ export_scene.m
    │      └─ sim2blender/scene.json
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
            build_scene.py ──► blends/opu_scene.blend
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

## Модель Simscape

Файл: `opu_export.slx`.

Основные тела:

| Тело | Геометрия | Положение в экспорте, м |
|---|---|---|
| `Stator` | цилиндр, радиус `0.16`, длина `0.10` | `[0, 0, 0]` |
| `RightCol` | `0.16 × 0.03 × 0.30` | `[0, +0.16, 0.20]` |
| `LeftCol` | `0.16 × 0.03 × 0.30` | `[0, -0.16, 0.20]` |
| `Rotor` | `0.34 × 0.40 × 0.05` | `[0, 0, 0.43]` |

`RightCol` и `LeftCol` — часть азимутальной сборки: они прикреплены к выходу
`JointAz` и вращаются вместе с `phi`. В таблице указаны их начальные
положения при `phi = 0`. `Stator` неподвижен; `Rotor` вращается по обоим
шарнирам.

Имена тел — контракт для `export_animation.m`, `scene_definition.m`,
`params_markers.m`, `build_scene.py` и ground truth. Не переименовывать
`Stator`/`RightCol`/`LeftCol`/`Rotor` без синхронной правки всех мест.

Кинематическая цепь от статора к ротору:

```text
Stator frame
    → RT_JointBase          (поворот I, смещение 0)
    → RT_AzNom              (смещение +0.10 по Z)
    → JointAz               (Rz(phi), InputMotion)
    → RT_ElNom              (Rx(90°), смещение +0.28 по Z)
    → JointEl               (Rz(theta), InputMotion)
    → RT_Payload            (Rx(-90°))
    → " RT_RotorGeom"       (смещение +0.10 по Z)
    → Rotor
```

Важно: блок `RT_RotorGeom` в модели называется с **ведущим пробелом** —
`' RT_RotorGeom'`. При программном поиске использовать точное имя
`'opu_export/ RT_RotorGeom'`, иначе `find_system`/`get_param` не найдут блок.

`RT_StatorGeom` имеет смещение `[0, 0, 0.05]` и задаёт положение статора
относительно `World Frame`. Поэтому «сырые» координаты Simscape и
экспортированные координаты различаются на `0.05 м`:

- в сырых координатах ротор при нулевых углах стоит примерно на `z = 0.48`;
- после пересчёта в систему статора — на `z = 0.43`.

Не смешивать эти две системы.

Параметры модели:

- `Mechanism Configuration`: `UniformGravity = None` — гравитация отключена;
- `JointAz`, `JointEl`: revolute, `MotionActuationMode = InputMotion`,
  `SensePosition = on`;
- `Sine Wave`, `Sine Wave1`: амплитуда `0.5236 рад` (30°), частота `1 рад/с`,
  фаза 0, смещение 0;
- `AngleJointAz` → `angle_true`, `AngleJointEl` → `theta_true`,
  `SampleTime = 0.01`;
- `TW_<Body>_p` / `TW_<Body>_R` → `out.<Body>_p` / `out.<Body>_R`,
  `SampleTime = 1/30`.

При `t = 10 с` текущий закон даёт `30° · sin(10) ≈ -16.27°`, а не `±30°`:
амплитуда 30° достигается в `t = π/2`, но за 10 с проходит примерно 1.59
периода.

`opu_export_errors.slx` — вспомогательная/экспериментальная модель: в ней есть
`RT_AzOffset`, `RT_ElOffset`, `Bias_Az`, `Bias_El`, `AngleEncoderAz/El` и
`Command_scenario`, читающий `Scenario` из `opu_export_errors_commands.mat`
(`Azimuth 0…360°`, `Elevation -20…20°`, 10 с, 501 отсчёт). В текущем виде у
`RT_AzOffset`/`RT_ElOffset` стоит `RotationMethod = None`, поэтому заданные
углы `0.08°`/`90.06°` не применяются — активны только смещения. Это WIP, не
часть основного пайплайна; не смешивать её результаты с `opu_export`.

## Системы координат и кинематика

Соглашение — `T_AB`: переход из системы `B` в систему `A`.

| Система | Смысл |
|---|---|
| `W` | лабораторная/мировая |
| `S` | статор |
| `R` | ротор |
| `M` | маркер |
| `C` | камера |
| `(u, v)` | пиксели изображения |

В экспортированных данных:

```text
T_WS = I
```

То есть система статора совпадает с лабораторной. Это достигается не
начальными координатами модели, а пересчётом в `export_animation.m`:

```matlab
T_WS0 = [R_stator(:,:,1), P_stator(:,1); 0 0 0 1];
T = inv(T_WS0) * T_raw;
```

`T_WS = I` точно выполняется потому, что статор неподвижен. Если статор
начнёт двигаться, этот пересчёт даст `T_WS = I` только в первом кадре, а
дальше нужно будет пересчитывать позы иначе.

Связь ротора и статора:

```text
R_SR(phi, theta) = Rz(phi) · Rx(90°) · Rz(theta) · Rx(-90°)

T_SR = [ R_SR  p_SR ]
       [  0     1  ]

p_SR = [0, 0, 0.43]^T
```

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

Эти формулы проверены по `animation_data.mat`. Не менять их без сверки:
`../algo-photogrammetry` использует то же соглашение, и сравнение с ground
truth потеряет смысл.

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
| 0 | Rotor | `[-0.12, -0.14, +0.0252]` | `+Z` |
| 1 | Rotor | `[+0.1702, 0, 0]` | `+X` |
| 2 | Rotor | `[-0.1702, 0, 0]` | `-X` |
| 3 | Rotor | `[0, +0.2002, 0]` | `+Y` |
| 4 | Rotor | `[0, -0.2002, 0]` | `-Y` |
| 5 | Stator | `[+0.1602, 0, 0]` | `+X` |
| 6 | Rotor | `[+0.12, -0.14, +0.0252]` | `+Z` |
| 7 | Rotor | `[-0.12, +0.14, +0.0252]` | `+Z` |
| 8 | Rotor | `[+0.12, +0.14, +0.0252]` | `+Z` |
| 9 | Rotor | `[0, -0.16, +0.0252]` | `+Z` |
| 10 | Rotor | `[0, +0.16, +0.0252]` | `+Z` |
| 11 | Rotor | `[0, 0, +0.0252]` | `+Z` |

Маркер `5` — опорный маркер статора. Он не входит в 11 маркеров ротора,
не должен попадать в object points общего PnP и не попадает в ground truth.

### Индексация `T_RM` / `T_SM`

`m.T_RM` и `m.T_SM` — cell-массивы, индексируемые **по позиции в `m.ids`**,
а не по ID маркера. Это главный источник ошибок при добавлении маркеров:

| Индекс `k` | ID | Тело | Заполненная матрица |
|---|---|---|---|
| 1 | 0 | Rotor | `m.T_RM{1}` |
| 2 | 1 | Rotor | `m.T_RM{2}` |
| 3 | 2 | Rotor | `m.T_RM{3}` |
| 4 | 3 | Rotor | `m.T_RM{4}` |
| 5 | 4 | Rotor | `m.T_RM{5}` |
| 6 | 5 | Stator | `m.T_SM{6}` |
| 7 | 6 | Rotor | `m.T_RM{7}` |
| 8 | 7 | Rotor | `m.T_RM{8}` |
| 9 | 8 | Rotor | `m.T_RM{9}` |
| 10 | 9 | Rotor | `m.T_RM{10}` |
| 11 | 10 | Rotor | `m.T_RM{11}` |
| 12 | 11 | Rotor | `m.T_RM{12}` |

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
только ground truth `cam1` (см. подводные камни).

## Экспорт

### `export_scene.m`

Собирает `scene.json` из `scene_definition()`, который берёт данные из
`params_markers()` и `params_cameras()`.

Структура `scene.json`:

```text
schema      = "opu-model/1"
name        = "opu_v1"
units       = "m"
dictionary  = "DICT_4X4_50"
bodies[]    = name, shape, radius/length или dimensions, color
markers[]   = id, body, size, plane_size, T_RM, T_SM,
              texture, corners_local, plane_corners_local
cameras[]   = name, resolution, K, dist, T_WC
render      = engine, fps, resolution_percentage, file_format
```

`scene.json` — сгенерированный и при этом tracked файл. Не редактировать его
вручную как основной способ работы; менять `params_*.m`/`scene_definition.m`
и перегенерировать. Поле `render` в JSON — снимок, а не управляющий параметр:
`build_scene.py` всё равно задаёт engine/fps/percent жёстко.

### `export_animation.m`

Запускает `sim('opu_export')` и пишет:

| Файл | Содержимое |
|---|---|
| `ground_truth/animation.csv` | `frame,t,body,m00…m33`; 4 тела × 301 кадр, порядок body-major |
| `ground_truth/animation_data.mat` | `data.time`, `data.bodies`, `data.T` (`4×4×301×4`) |
| `ground_truth/rotor_angles_true.csv` | `frame,t,phi_rad,theta_rad,phi_deg,theta_deg` |

Порядок тел в `data.bodies` и в CSV:
`{'Stator','RightCol','LeftCol','Rotor'}`. В CSV строки идут body-major:
сначала все 301 кадр `Stator`, затем `RightCol` и т.д.

Матрицы тел пересчитываются в систему статора через `T_WS0_inv`, поэтому
`T_WS = I`. Истинные углы берутся из датчиков сочленений `out.angle_true` и
`out.theta_true` и интерполируются на времена кадров `out.Rotor_p.Time`.
Матричный расчёт углов — только резервный (`export_rotor_angles.m`).

### `export_ground_truth.m`

Читает `animation_data.mat`, `params_markers()` и `params_cameras()`.

Для каждого кадра и каждого маркера **не-`Stator`** (то есть для 11 маркеров
ротора):

```text
X_W = T_WR · T_RM · X_M
X_C = T_WC^(-1) · X_W

depth = -X_C(3,:)
u = fx · X_C(1,:) / depth + cx
v = -fy · X_C(2,:) / depth + cy
```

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

Важное ограничение: код пропускает только `body == 'Stator'`, а все остальные
маркеры преобразует через `T_WR`. Если добавить маркер на `RightCol`/`LeftCol`,
он будет ошибочно обработан как роторный. Для нового тела нужно менять
`export_ground_truth.m`.

### `export_rotor_angles.m`

Резервный матричный расчёт:

```matlab
R = Rs' * Rr;
phi = atan2(-R(1,2), R(2,2));
theta = atan2(R(3,1), R(3,3));
```

Не вызывается из `export_all`. Если вызвать вручную, он перезапишет
`rotor_angles_true.csv`, посчитанный по датчикам. Основной пайплайн использует
датчики, а не эту функцию.

## Blender

### `build_scene.py`

Аргументы после `--`:

```text
--scene   путь к scene.json
--blend   путь к opu_scene.blend
--lighting путь к lighting.json
```

Что делает:

- очищает сцену через `read_factory_settings(use_empty=True)`;
- создаёт пустой объект тела и дочерний mesh;
- применяет масштаб к brick-мешам;
- создаёт материалы `Principled BSDF`;
- создаёт плоскости маркеров `plane_size` и накладывает текстуры
  (`Closest`, `EXTEND`); пути текстур считаются относительно каталога
  `scene.json` (`scene_dir`);
- создаёт камеры с `T_WC` и вычисленным `lens`;
- создаёт area-светильники из `lighting.json` и настраивает world;
- сохраняет `blends/opu_scene.blend`.

Тела анимируются через пустые объекты, а не через mesh. Маркеры — дочерние
объекты тел.

`build_scene.py` задаёт `BLENDER_EEVEE`, PNG RGB, `fps = 30`, Standard view
transform и `taa_render_samples = 32`. Он **не** выставляет `resolution_x/y` —
это делает `render_baked.py` по свойствам камеры.

Текущий `lighting.json`: три area-светильника по `200 Вт`, размер `2.5 м`;
world — цвет `[0.15, 0.15, 0.15]`, strength `1.0`. Светильники направлены в
начало координат; при изменении `lighting.json` сцену нужно пересобрать.

### `make_animation.py`

- читает `animation.csv`;
- для каждого тела ставит `location` и `rotation_quaternion` на кадрах;
- включает линейную интерполяцию;
- сохраняет `blends/opu_scene_animated.blend`;
- выставляет `scene.frame_start/end`, `fps = 30` и камеру `cam1` по умолчанию.

Ключи ставятся для `location` и `rotation_quaternion`; масштаб не
анимируется.

### `render_baked.py`

Аргументы: `--blend`, `--out`, `--start`, `--end`, `--step`, `--percent`,
`--cameras`.

Для каждого кадра и каждой камеры:

- `scene.frame_set(frame)`;
- `scene.camera = cam`;
- `resolution_x/y` из `res_x`/`res_y` камеры;
- `resolution_percentage = percent`;
- сохраняет `out/<cam>/frame_%04d.png`.

Именно этот скрипт используют `run_render`. При ручном рендере из открытого
`.blend` разрешение может остаться дефолтным — использовать
`render_baked.py`, а не `Render Image` в GUI.

### `render_scene.py`

Legacy/debug-скрипт: открывает `opu_scene.blend`, применяет матрицы из
`animation.csv` напрямую и рендерит выбранные кадры. Всегда работает на
`100 %`, не использует `percent` и не является частью `run_render`. Полезен
для отладочного рендера отдельных кадров.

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
        cam1/frame_0000.png … frame_0300.png
    videos/
        cam1.mp4
    blender/
        opu_scene.blend
        opu_scene_animated.blend
    textures/
        aruco_00.png … aruco_11.png
```

`run_render` создаёт папку с timestamp-именем прямо в `../output/runs/`.
Исторические экспериментальные серии разложены по подпапкам (`эталон/`,
`прогоны_по_.../`) вручную; `run.json.run_id` при этом остаётся исходным
timestamp. Для `../algo-photogrammetry` `RUN_ID` — это имя папки прогона, а не
обязательно `run.json.run_id`.

`config/params_markers.m` и `config/params_cameras.m` — снимки исходных
параметров, а не фактический конфиг рендера. В частности,
`config/params_cameras.m` хранит полное разрешение и полную `K`, тогда как
`config/scene.json` уже отмасштабирован под `percent`. Для детекции и PnP
использовать `config/scene.json`.

`config/` не содержит `export_*.m` и Blender-скриптов; для долговременной
воспроизводимости нужен ещё commit/версия репозитория. `run.json` — краткая
сводка, а не полный конфиг: словарь, размер маркера и `T_WC` искать в
`config/scene.json`.

`run.json`:

```json
{
  "run_id": "20261124_145919_full",
  "created_at": "20261124T145919",
  "status": "completed",
  "mode": "full",
  "percent": 75,
  "model": "opu_export",
  "cameras": ["cam1"],
  "frames": 301,
  "fps": 30,
  "resolution": [1836, 1536],
  "marker_count": 12,
  "lighting": "lighting.json"
}
```

`marker_count` — общее число маркеров сцены (12), а не число роторных (11).
`frames` — число отрендеренных кадров; в preview это 60, хотя ground truth
по-прежнему содержит 301 кадр.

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
подпапкам:

```text
7-маркеров/
7-маркеров-разнесенные(разрешение 100%)/
7-маркеров-разнесенные(разрешение 75%)/
7-маркеров-стандарт(разрешение 50%)/
прогоны_по-кол-ву_верхних_маркеров/
прогоны_по_алгоритмам_pnp/
прогоны_по_библиотекам_маркеров/
прогоны_по_освещению/
прогоны_по_размеру_маркеров/
прогоны_по_разрешению_видео/
эталон/
```

Сводные материалы — `../report_assets/varying_markers_number`,
`varying_markers_layout`, `varying_marker_size`, `varying_marker_dictionary`,
`varying_resolution`, `varying_lighting`, `varying_pnp`; отчёт —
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
   `animation_data.mat` и тестовому прогону.
2. Опорный маркер `5` — статорный. Не включать его в object points общего PnP
   и в ground truth ротора.
3. Помнить, что `m.T_RM{k}`/`m.T_SM{k}` индексируются по позиции в `m.ids`,
   а не по ID.
4. Геометрия тела задаётся в трёх местах: блоки Simscape, `scene_definition.m`
   и смещения в `params_markers.m`. Менять синхронно.
5. `FPS = 30` задан в `run_render.m`, `scene_definition.m`, `make_animation.py`
   и в `SampleTime` блоков `TW_<Body>_p`/`TW_<Body>_R` (`1/30`). При смене FPS
   обновить все места.
6. `scene.json` и `.blend` — генерируемые артефакты. Не редактировать их
   вручную как основной способ работы; менять `params_*.m`,
   `scene_definition.m`, `lighting.json` и пересобирать.
7. Не изменять `../output/runs/` вручную: это результаты экспериментов.
8. Новые эксперименты — отдельный прогон, а не перезапись старого.
9. При смене словаря/ID/размера маркеров перегенерировать текстуры и
   синхронно обновить `params_markers.m`.
10. `export_ground_truth.m` считает все не-`Stator` маркеры роторными. При
    добавлении маркеров на другие тела обновить код.
11. Не менять имена ToWorkspace-переменных (`<Body>_p`, `<Body>_R`,
    `angle_true`, `theta_true`) без обновления `export_animation.m`.
12. Не запускать два `run_render` одновременно: `sim2blender/scene.json`,
    `blends/` и `ground_truth/` общие и перезаписываются.
13. Пути в MATLAB — через `fullfile` и `mfilename('fullpath')`; жёсткий путь
    только у Blender.
14. Blender-скрипты должны оставаться CLI-совместимыми: аргументы после `--`,
    без жёстких абсолютных путей внутри.
15. В Blender использовать типы узлов, а не имена (`BSDF_PRINCIPLED`), и
    учитывать layered actions в Blender 5.x.
16. Комментарии и отчёты — на русском; сохранять существующий стиль.
17. `build_scene.py` выбирает `T_RM` только для `body == "Rotor"`, иначе
    `T_SM`. Для маркеров на новых телах (например, `RightCol`) эту логику
    нужно расширить.
18. Изменения `lighting.json` и текстур применяются только при пересборке
    сцены (`build_scene.py`/`run_render`), а не при повторном рендере старого
    `.blend`.

## Проверка изменений

Формальных тестов нет. Минимальная проверка:

1. `run_render('preview')` завершается без ошибок.
2. В новом прогоне есть `run.json`, `config/scene.json`,
   `ground_truth/summary.txt`, `frames/cam1`, `videos/cam1.mp4`.
3. `ground_truth/summary.txt`:

   ```text
   frames: 301, markers: 11, cameras: 3
   cam1: visible=1 for all markers
   cam2: visible=1 for all markers
   cam3: visible=1 for all markers
   ```

4. `rotor_angles_true.csv` содержит 301 строку данных (плюс заголовок);
   первая строка — `frame=0`, `phi=theta=0`; последняя — около `-16.27°` для
   текущего закона движения.
5. `run.json.frames` совпадает с числом PNG в `frames/cam1`
   (preview — 60, full — 301).
6. Размер PNG совпадает с `run.json.resolution`
   (preview — `1224×1024`, full — `1836×1536`).
7. В логе Blender есть `SCENE_OK`, `BAKED`, `RENDER_BAKED_OK`.
8. `config/scene.json` содержит `K`, масштабированную под `percent`, и
   `render.resolution_percentage = percent`.
9. `ground_truth/cam1/projections.csv` в прогоне соответствует разрешению
   `run.json.resolution`.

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
   `run_render.m`, `scene_definition.m`.
3. Понять слой: Simscape-модель, экспорт, сцена Blender, ground truth,
   рендер, упаковка прогона.
4. Не менять `T_AB`, формулы `phi`/`theta`, порядок углов маркеров и
   соглашение камер без проверки на тестовом прогоне.
5. После изменения выполнить `run_render('preview')` и проверить пункты из
   раздела «Проверка изменений».
6. Если изменились параметры или результаты — обновить README, отчёт
   `../theory-photogrammetry/REPORT.md` и материалы `../report_assets/`.
