function scene = scene_definition()
%   Описание улучшенной сцены ОПУ для Blender.
%
%   Геометрия берётся из reference_model/improved_model.blend.
%   scene.json содержит только маркеры и камеры.

m = params_markers();
c = params_cameras();

markers = struct('id', {}, 'body', {}, 'size', {}, 'plane_size', {}, ...
    'T_RM', {}, 'T_SM', {}, 'texture', {}, 'corners_local', {}, ...
    'plane_corners_local', {});

for k = 1:m.count
    markers(k).id = m.ids(k);
    markers(k).body = m.body{k};
    markers(k).size = m.size;
    markers(k).plane_size = m.plane_size;
    markers(k).T_RM = m.T_RM{k};
    markers(k).T_SM = m.T_SM{k};
    markers(k).texture = m.texture{k};
    markers(k).corners_local = m.corner_order;
    markers(k).plane_corners_local = m.plane_corners;
end

cameras = struct('name', {}, 'resolution', {}, 'K', {}, ...
    'dist', {}, 'T_WC', {});
for i = 1:numel(c)
    cameras(i).name = c(i).name;
    cameras(i).resolution = c(i).resolution;
    cameras(i).K = c(i).K;
    cameras(i).dist = c(i).dist;
    cameras(i).T_WC = c(i).T_WC;
end

scene = struct();
scene.schema = 'opu-model/1';
scene.name = 'opu_improved';
scene.model = 'improved';
scene.units = 'm';
scene.dictionary = m.dictionary;
scene.source = 'reference_model/improved_model.blend';
scene.markers = markers;
scene.cameras = cameras;
scene.render = struct( ...
    'engine', 'BLENDER_EEVEE', ...
    'fps', 30, ...
    'resolution_percentage', 100, ...
    'file_format', 'PNG');
end
