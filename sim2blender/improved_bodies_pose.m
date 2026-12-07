function [bodies, T] = improved_bodies_pose(phi, theta)
%   Позы центров тел improved_model.blend в мировой системе координат.
%
%   phi   — азимут, рад;
%   theta — угол места, рад (соглашение R_SR).
%
%   T(:,:,k) — поза центра тела bodies{k} в мировой СК.

bodies = { ...
    'table', 'stator', 'rotor_azimuth', 'foundation', ...
    'left_col', 'right_col', 'rotor_elevation', ...
    'left_col_upper', 'right_col_upper', 'platform'};

T = zeros(4, 4, numel(bodies));

T(:,:,1) = eye(4);                         % table
T(:,:,2) = translation([0; 0; 0.075]);     % stator center

T_az = eye(4);
T_az(1:3, 1:3) = Rz(phi);
T_az(1:3, 4) = [0; 0; 0.16];

T_el = eye(4);
T_el(1:3, 1:3) = Ry(-theta);
T_el(1:3, 4) = [0; -0.205; 0.245];

T(:,:,3) = T_az;                                    % rotor_azimuth center
T(:,:,4) = T_az * translation([0; 0; 0.02]);        % foundation
T(:,:,5) = T_az * translation([0; -0.165; 0.17]);   % left_col
T(:,:,6) = T_az * translation([0; 0.165; 0.17]);    % right_col
T_elev = T_az * T_el;                               % rotor_elevation center
T(:,:,7) = T_elev;
T(:,:,8) = T_elev * translation([0; 0.02; 0.035]);  % left_col_upper
T(:,:,9) = T_elev * translation([0; 0.39; 0.035]);  % right_col_upper
T(:,:,10) = T_elev * translation([0; 0.205; 0.16]); % platform center
end

function T = translation(v)
T = eye(4);
T(1:3, 4) = v;
end

function R = Rz(a)
R = [cos(a), -sin(a), 0;
     sin(a),  cos(a), 0;
     0,       0,      1];
end

function R = Ry(a)
R = [cos(a), 0, sin(a);
     0,      1, 0;
     -sin(a), 0, cos(a)];
end
