clc;
clear all;

% Load the .mat file
[file, path] = uigetfile('*.mat', 'Select a .mat file');
if isequal(file, 0)
    disp('User canceled the file selection.');
else
    data = load(fullfile(path, file));
    if isfield(data, 'rfData2D')
        rf_data = data.rfData2D;
        disp('File loaded successfully.');

        % Preprocessing: Remove DC component and apply envelope detection
        rf_data = rf_data - mean(rf_data, 1);
        envelope_data = abs(hilbert(rf_data));

        disp('Envelope data computed successfully.');
    else
        disp('The variable "rfData2D" was not found in the selected file.');
    end
end

% Define block size
block_size = [32, 32];

% Pad the envelope_data with zeros around the edges
[rows, cols] = size(envelope_data);
padded_data = padarray(envelope_data, [block_size(1)-1, block_size(2)-1], 'post');

% Initialize output images to match the original data size
m_image = zeros(rows, cols);
Omega_image = zeros(rows, cols);

% Calculate moment-based initial guess
mean_val = mean(envelope_data(:));
variance_val = var(envelope_data(:));
m_initial = (mean_val^2) / (variance_val - mean_val^2);
Omega_initial = mean_val^2;

% Visualization: Plot histogram of envelope data with initial Nakagami PDF
figure;
histogram(envelope_data(:), 'Normalization', 'pdf');
hold on;
x_vals = linspace(min(envelope_data(:)), max(envelope_data(:)), 100);
nakagami_pdf = @(x) 2 * (m_initial^m_initial / (gamma(m_initial) * Omega_initial)) * x.^(2 * m_initial - 1) .* exp(-m_initial * x.^2 / Omega_initial);
plot(x_vals, nakagami_pdf(x_vals), 'r', 'LineWidth', 1.5);
title('Envelope Data Histogram with Initial Nakagami PDF');
xlabel('Envelope Data');
ylabel('Probability Density');
legend('Envelope Data Histogram', 'Initial Nakagami PDF');
hold off;

% Set optimization options for fmincon
options = optimoptions('fmincon', 'MaxIterations', 100, 'Display', 'off');

% Iterate over each block of the envelope data
for i = 1:(rows - block_size(1) + 1)
    for j = 1:(cols - block_size(2) + 1)
        % Extract the current block
        block = padded_data(i:i+block_size(1)-1, j:j+block_size(2)-1);
        X = block(:);  % Reshape block into a vector

        % Use moment-based initial guess
        x0 = [m_initial, Omega_initial];

        % Define bounds to ensure m > 0 and Omega > 0
        lb = [0.1, 0.1];
        ub = [10, 10 * Omega_initial];

        % Minimize the negative log-likelihood using fmincon
        params_mle = fmincon(@(params) log_likelihood(params, X), x0, [], [], [], [], lb, ub, [], options);

        % Assign computed parameters to the output images
        m_image(i, j) = params_mle(1);
        Omega_image(i, j) = params_mle(2);
    end
end

% Display Nakagami m-Parameter Image
figure;
imagesc(m_image);
colormap('jet');
colorbar;
title('Nakagami m-Parameter Image');

% Display Nakagami Ω-Parameter Image
figure;
imagesc(Omega_image);
colormap('gray');
colorbar;
title('Nakagami Ω-Parameter Image');

function L = log_likelihood(params, X)
    m = params(1);
    Omega = params(2);

    % Ensure m and Omega are positive
    if m <= 0 || Omega <= 0
        L = Inf;
        return;
    end

    % Check for non-positive values in X
    if any(X <= 0)
        L = Inf;
        return;
    end

    n = length(X);
    term1 = n * log(2 * m^m / (gamma(m) * Omega));
    term2 = (2 * m - 1) * sum(log(X));
    term3 = - (m / Omega) * sum(X.^2);

    L = -(term1 + term2 + term3);  % Negative for minimization
end
