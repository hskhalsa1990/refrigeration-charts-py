% Draws the JSON of `coolplot R290 3D:pvT -o r290.json` in 3-D (MATLAB or Octave 7+).
%   plot3d('r290.json')
function plot3d(input)
  d = jsondecode(fileread(input));
  figure; hold on;
  surf(nan2(d.surface.x), nan2(d.surface.y), nan2(d.surface.z), 'FaceAlpha', 0.5, 'EdgeColor', 'none');
  if isfield(d, 'dome')
    surf(nan2(d.dome.x), nan2(d.dome.y), nan2(d.dome.z), 'FaceColor', [1 0.65 0.2], 'FaceAlpha', 0.4, 'EdgeColor', 'none');
  end
  plot3(d.liquid.x, d.liquid.y, d.liquid.z, 'b', 'LineWidth', 2);
  plot3(d.vapour.x, d.vapour.y, d.vapour.z, 'r', 'LineWidth', 2);
  plot3(d.critical(1), d.critical(2), d.critical(3), 'ko', 'MarkerFaceColor', 'k');
  xlabel(d.labels{1}); ylabel(d.labels{2}); zlabel(d.labels{3}); title(d.title);
  view(-58, 24); grid on; legend('single phase', 'two phase', 'saturated liquid', 'saturated vapour', 'critical point');
end

function m = nan2(m)   % null in the JSON becomes NaN or [] depending on the decoder
  if iscell(m), m = cell2mat(cellfun(@(c) double(c), m, 'UniformOutput', false)); end
end
