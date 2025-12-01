clc;
clear all;

% Load data
[file, path] = uigetfile('*.mat', 'Select a .mat file');
if isequal(file, 0)
    disp('User canceled the file selection.');
else
    data = load(fullfile(path, file));  % Load the file using the full path
    if isfield(data, 'rfData2D')
        rf_data = data.rfData2D;  % Access the rfData2D variable
        disp('File loaded successfully.');

        % Preprocessing: Remove DC component and apply envelope detection
        rf_data = rf_data - mean(rf_data, 1);
        envelope_data = abs(hilbert(rf_data));
        disp('Envelope data computed successfully.');
    else
        disp('The variable "rfData2D" was not found in the selected file.');
    end
end

% Parameters for windowing and block processing
block_size = [24,24];  % Define block size
stepX = 1;  % Step size in X direction for block iteration
stepY = 1;  % Step size in Y direction for block iteration
winWidth = block_size(2);  % Window width for block processing
winHeight = block_size(1);  % Window height for block processing

% Padding the envelope data
[rows, cols] = size(envelope_data);
padded_data = padarray(envelope_data, [winHeight/2, winWidth/2], 'replicate');  % Padding edges

% Compute Nakagami m parameter
resX = 1:stepX:size(padded_data,2)-winWidth;
resY = 1:stepY:size(padded_data,1)-winHeight;

shapeImg = zeros(length(resY), length(resX));   % Image for Nakagami m (shape parameter)

% Apply a threshold to the intensity values to remove extreme noise
threshold = prctile(envelope_data(:), 95);

% Define Nakagami PDF
nakagami_pdf = @(x, m) (2 * m^m * x.^(2*m-1) .* exp(-m * x.^2)) / gamma(m);

% Loop over each block in the padded data
for y = 1:length(resY)
    for x = 1:length(resX)
        % Extract the current block from the padded envelope data
        sampleData = padded_data(resY(y):resY(y)+winHeight-1, resX(x):resX(x)+winWidth-1);
        
        % Apply the threshold to remove extreme values
        sampleData = sampleData(sampleData <= threshold);

        % Normalize the sample data
        sampleData = (sampleData - min(sampleData(:))) ./ max(sampleData(:)) * 999 + 1;
        
        % Ensure data is non-zero by adding a small offset
        sampleData = sampleData + eps;

        % Skip if sampleData is empty or too small for MLE
        if isempty(sampleData) || all(sampleData <= 0)
            shapeImg(y, x) = NaN;
            continue;
        end
        
        % Define negative log-likelihood function for Nakagami m estimation
        neg_log_likelihood = @(m) -sum(log(nakagami_pdf(sampleData(:), m)));

        % Set constraints and initial guess for m
        initial_m = 1;
        lb = 0.5;   % Lower bound for m
        ub = 5;     % Upper bound for m

        % Use fmincon to estimate m by minimizing the negative log-likelihood
        options = optimoptions('fmincon', 'Display', 'off');
        try
            m_est = fmincon(neg_log_likelihood, initial_m, [], [], [], [], lb, ub, [], options);
        catch
            % In case of an error during optimization, skip this block
            m_est = NaN;
        end
        
        % Store the estimated Nakagami m parameter
        shapeImg(y, x) = m_est;
    end
end

% Display Nakagami m-parameter Image (shape parameter) with jet colormap
figure;
imagesc(shapeImg);
colormap('jet');
axis off;  % Hide axis
set(gca, 'XColor', 'none', 'YColor', 'none');  % Remove all axis elements
