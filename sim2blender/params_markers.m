function m = params_markers()
%   ArUco-маркеры improved_model.blend.
%
%   11 маркеров на platform:
%     id 0, 6, 7, 8 — верхние углы;
%     id 9, 10     — середина передней/задней стороны;
%     id 11        — центр;
%     id 1..4      — боковые грани platform.
%
%   1 опорный маркер на stator:
%     id 5 — боковая грань основания +X.
%
%   Плоскость маркера — локальная XY, нормаль +Z.
%   T_RM — маркер -> platform, T_SM — маркер -> stator.

m.model = 'improved';
m.dictionary = 'DICT_4X4_50';
m.ids = 0:11;
m.count = numel(m.ids);

m.size = 0.03;
m.margin = 0.20;
m.plane_size = m.size * (1 + 2*m.margin);

m.body = { ...
    'platform', 'platform', 'platform', 'platform', 'platform', 'stator', ...
    'platform', 'platform', 'platform', 'platform', 'platform', 'platform'};

m.top_z = 0.025;
m.top_x = 0.09;
m.top_y = 0.15;
m.top_mid_y = 0.19;
m.side_x = 0.14;
m.side_y = 0.24;
m.side_z = 0.0;
m.stator_radius = 0.12;
m.stator_z = -0.035;
m.z_offset = 0.0002;

m.corner_order = [-1 1; 1 1; 1 -1; -1 -1] * (m.size/2);
m.corner_order(:,3) = 0;

m.plane_corners = [-1 1; 1 1; 1 -1; -1 -1] * (m.plane_size/2);
m.plane_corners(:,3) = 0;

m.textureDir = 'textures';
m.texture_px = 512;
m.margin_px = round(m.margin * m.texture_px);
m.T_RM = cell(1, m.count);
m.T_SM = cell(1, m.count);
m.texture = cell(1, m.count);

% Верхняя грань: передний левый маркер 0.
T = eye(4);
T(1:3,4) = [-m.top_x; -m.top_y; m.top_z + m.z_offset];
m.T_RM{1} = T;

% Верхняя грань: передний правый маркер 6.
T = eye(4);
T(1:3,4) = [m.top_x; -m.top_y; m.top_z + m.z_offset];
m.T_RM{7} = T;

% Верхняя грань: задний левый маркер 7.
T = eye(4);
T(1:3,4) = [-m.top_x; m.top_y; m.top_z + m.z_offset];
m.T_RM{8} = T;

% Верхняя грань: задний правый маркер 8.
T = eye(4);
T(1:3,4) = [m.top_x; m.top_y; m.top_z + m.z_offset];
m.T_RM{9} = T;

% Верхняя грань: середина передней стороны, маркер 9.
T = eye(4);
T(1:3,4) = [0; -m.top_mid_y; m.top_z + m.z_offset];
m.T_RM{10} = T;

% Верхняя грань: середина задней стороны, маркер 10.
T = eye(4);
T(1:3,4) = [0; m.top_mid_y; m.top_z + m.z_offset];
m.T_RM{11} = T;

% Верхняя грань: центральный маркер 11.
T = eye(4);
T(1:3,4) = [0; 0; m.top_z + m.z_offset];
m.T_RM{12} = T;

% Грань +X.
T = eye(4);
T(1:3,1:3) = [0 0 1; 1 0 0; 0 1 0];
T(1:3,4) = [m.side_x + m.z_offset; 0; m.side_z];
m.T_RM{2} = T;

% Грань -X.
T = eye(4);
T(1:3,1:3) = [0 0 -1; -1 0 0; 0 1 0];
T(1:3,4) = [-m.side_x - m.z_offset; 0; m.side_z];
m.T_RM{3} = T;

% Грань +Y.
T = eye(4);
T(1:3,1:3) = [-1 0 0; 0 0 1; 0 1 0];
T(1:3,4) = [0; m.side_y + m.z_offset; m.side_z];
m.T_RM{4} = T;

% Грань -Y.
T = eye(4);
T(1:3,1:3) = [1 0 0; 0 0 -1; 0 1 0];
T(1:3,4) = [0; -m.side_y - m.z_offset; m.side_z];
m.T_RM{5} = T;

% Маркер на боковой поверхности статора +X.
T = eye(4);
T(1:3,1:3) = [0 0 1; 1 0 0; 0 1 0];
T(1:3,4) = [m.stator_radius + m.z_offset; 0; m.stator_z];
m.T_SM{6} = T;

for k = 1:m.count
    m.texture{k} = sprintf('%s/aruco_%02d.png', m.textureDir, m.ids(k));
end
end
