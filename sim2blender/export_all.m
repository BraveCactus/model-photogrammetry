function export_all()
%   Полный экспорт улучшенной модели:
%   scene.json + ground_truth/animation.csv + rotor_angles_true.csv + camX.

fprintf('=== 1. Создание конфигурационного файла сцены (scene.json) ===\n');
export_scene();

fprintf('\n=== 2. Создание ground_truth/animation.csv для частей ОПУ ===\n');
export_animation();

fprintf('\n=== 3. Создание ground truth для маркеров ===\n');
export_ground_truth();

fprintf('\nЭкспорт завершён.\n');
end
